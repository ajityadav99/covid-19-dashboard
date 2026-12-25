import io

import pandas as pd
import pytest

from src.build import summarise
from src.data import clean, read_who

CSV = """Date_reported,Country_code,Country,WHO_region,New_cases,Cumulative_cases,New_deaths,Cumulative_deaths
2020-01-05,NA,Namibia,AFRO,10,10,,0
2020-01-12,NA,Namibia,AFRO,0,10,1,1
2020-01-05,TR,T?rkiye,EURO,,0,,0
2020-01-12,TR,T?rkiye,EURO,5,5,-2,0
2020-01-05,GI,Gibraltar,,3,3,,0
2020-01-12,GI,Gibraltar,,,3,,0
"""
POP = pd.DataFrame({"entity": ["Namibia", "Turkey", "Gibraltar"], "population": [2_500_000, 85_000_000, 32_000]})


@pytest.fixture
def df():
    return clean(read_who(io.StringIO(CSV)), POP)


def test_namibia_code_is_not_read_as_missing(df):
    assert "Namibia" in set(df.country)


def test_damaged_name_is_repaired_and_gets_a_population(df):
    assert df[df.country == "Turkey"].population.eq(85_000_000).all()


def test_blank_stays_unreported_while_zero_counts_as_a_report(df):
    data = summarise(df)
    assert data["countries"]["Turkey"]["cases"] == [None, 5]
    assert data["countries"]["Namibia"]["cases"] == [10, 0]
    assert data["reporting"] == [2, 2]


def test_world_includes_places_without_a_region(df):
    data = summarise(df)
    assert data["world"]["cases"] == [13, 5]
    assert data["regions"]["Africa"]["cases"] == [10, 0]


def test_small_places_are_left_out_of_country_rankings(df):
    assert "Gibraltar" not in summarise(df)["countries"]


def test_corrections_are_kept(df):
    assert summarise(df)["countries"]["Turkey"]["deaths"] == [None, -2]


def test_missing_column_is_reported():
    with pytest.raises(RuntimeError, match="New_deaths"):
        read_who(io.StringIO(CSV.replace("New_deaths", "Other")))
