"""Download and clean WHO weekly COVID-19 counts and country populations."""
from __future__ import annotations

import os
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.getenv("COVID_DATA_DIR", ROOT / "data" / "raw"))
SOURCES = {
    "who.csv": "https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/WHO-COVID-19-global-data.csv",
    "population_latest.csv": "https://raw.githubusercontent.com/owid/covid-19-data/master/scripts/input/un/population_latest.csv",
}
COLUMNS = {"Date_reported", "Country_code", "Country", "WHO_region", "New_cases", "New_deaths"}
REGIONS = {"AFRO": "Africa", "AMRO": "Americas", "EMRO": "Eastern Mediterranean",
           "EURO": "Europe", "SEARO": "South-East Asia", "WPRO": "Western Pacific"}
# Short names that match the population file. Keyed by code because the WHO file
# has damaged characters in a few names (Türkiye, Côte d'Ivoire, Réunion, Curaçao).
NAMES = {
    "BL": "Saint Barthelemy", "BN": "Brunei", "BO": "Bolivia", "BQ": "Bonaire Sint Eustatius and Saba",
    "CD": "Democratic Republic of Congo", "CI": "Cote d'Ivoire", "CV": "Cape Verde", "CW": "Curacao",
    "FK": "Falkland Islands", "FM": "Micronesia (country)", "FO": "Faeroe Islands", "GB": "United Kingdom",
    "IR": "Iran", "KP": "North Korea", "KR": "South Korea", "LA": "Laos", "MD": "Moldova",
    "NL": "Netherlands", "PS": "Palestine", "RE": "Reunion", "RU": "Russia", "SY": "Syria",
    "TL": "Timor", "TR": "Turkey", "TZ": "Tanzania", "US": "United States", "VA": "Vatican",
    "VE": "Venezuela", "VN": "Vietnam", "XK": "Kosovo",
}


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        path = RAW / name
        if not path.exists():
            part = path.with_suffix(".part")
            urllib.request.urlretrieve(url, part)
            part.replace(path)


def read_who(path) -> pd.DataFrame:
    # "NA" is Namibia's country code, so only empty cells may count as missing
    df = pd.read_csv(path, keep_default_na=False, na_values=[""], parse_dates=["Date_reported"])
    missing = COLUMNS - set(df.columns)
    if missing:
        raise RuntimeError(f"WHO file is missing columns: {sorted(missing)}")
    return df


def clean(who: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    df = who.rename(columns={"Date_reported": "week", "Country_code": "code",
                             "New_cases": "cases", "New_deaths": "deaths"})
    df["country"] = df.code.map(NAMES).fillna(df.Country)
    df["region"] = df.WHO_region.map(REGIONS)
    df["population"] = df.country.map(population.set_index("entity").population)
    return df[["week", "country", "region", "population", "cases", "deaths"]]


def load() -> pd.DataFrame:
    download()
    return clean(read_who(RAW / "who.csv"), pd.read_csv(RAW / "population_latest.csv"))
