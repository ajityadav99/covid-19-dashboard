# COVID-19 Dashboard

![CI](https://github.com/ajityadav99/covid-19-dashboard/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![JavaScript](https://img.shields.io/badge/JavaScript-no%20libraries-f7df1e)

An interactive dashboard of weekly COVID-19 cases and deaths reported to the World Health Organization, from January 2020 to December 2026. It shows the waves, compares countries fairly, and makes clear **how much of the later decline comes with countries no longer reporting**.

It is one HTML file with no server and no outside libraries. Download [`docs/index.html`](docs/index.html) and open it in any browser.

![Dashboard](reports/figures/dashboard.png)

## Key findings

- **The worst reported week was 24 January 2021**, with 103,719 deaths. 94% of all 7.12 million reported deaths came in 2020 to 2022.
- **Reporting has faded.** 231 countries and territories reported cases in the best week. An average of 63 did in the last 8 weeks, so recent totals can't be compared directly with earlier ones.
- **Peru has the highest reported death rate** among countries with over 1 million people: 6,493 per million, ahead of Bulgaria (5,718).
- **The deaths-to-cases ratio is misleading on its own.** It fell from 2.36 per 100 cases in 2020 to 0.29 in 2022, then rose to 1.92 in 2024. Changes in who gets tested and which countries report can move this ratio without the virus changing.
- **One huge spike is a reporting effect.** China reported 47,687 deaths in the week of 5 February 2023 after three weeks of zeros.

## What you can do in it

Switch between deaths and cases, pick a year, compare any three countries per million people, hover for exact values, and open the full table. It adapts to phones and to light or dark mode.

## Data problems handled

| Problem | What the code does |
|---|---|
| Blank means "not reported", not zero | Kept as gaps in the charts, never filled with 0 |
| Namibia's code `NA` is read as "missing" by pandas | Only empty cells count as missing |
| Damaged characters in names such as Türkiye and Côte d'Ivoire | Names repaired using country codes |
| Two sources name about 30 places differently | Mapped by country code, so all of them get a population |
| Negative counts (corrections) | Kept, so totals match WHO's own |

## Run it

```bash
pip install -r requirements.txt
python -m src.build      # downloads the latest data and rebuilds docs/index.html
pytest
```

The data is live, so a rebuild may give newer figures than those above.

## Limitations

- Reported counts miss many infections and deaths, and by different amounts in each country. A high rate can partly reflect better counting.
- Rates use one recent population figure per country for all years.
- 18 small places have no WHO region in the file. They count in the world totals but not in the region charts.

## Sources

- [WHO COVID-19 dashboard data](https://data.who.int/dashboards/covid19/data) (CC BY 4.0, with [WHO's terms](https://data.who.int/redirect-pages/footer/learn-more/terms-and-conditions)). WHO does not endorse this project.
- UN population figures via [Our World in Data](https://github.com/owid/covid-19-data) (CC BY 4.0).

The code is under the MIT License.
