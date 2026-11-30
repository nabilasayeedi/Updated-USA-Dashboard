# US Economy Monitor (Streamlit)

A dashboard of 7 indicators for the United States, sample period January 2015 to the latest release.
Python 3.12 compatible. Files: `app.py`, `requirements.txt`, `README.md`. No other files are needed.

## Deploy
1. Upload the three files to the root of a GitHub repo.
2. On share.streamlit.io choose *Create app*, select the repo, and set the main file to `app.py`.

## Indicators
| Chart | Units | Frequency | Original source | Transformation |
|---|---|---|---|---|
| Real GDP growth | % q/q, SAAR | Quarterly | BEA | None |
| CPI inflation | % y/y | Monthly | BLS (CPI-U, SA) | YoY from index level (1982-84=100) |
| Unemployment rate | % | Monthly | BLS | None |
| Effective fed funds rate | % p.a. | Daily | Federal Reserve Board (H.15) | None |
| 10-year Treasury yield | % p.a. | Daily | Federal Reserve Board (H.15) | None |
| USD per 1 EUR | USD per EUR (euro = base currency; rise = weaker dollar) | Daily | Federal Reserve Board (H.10) | None |
| Broad dollar index | Index, first sample obs = 100 | Daily | Federal Reserve Board (H.10) | Rebased from Jan 2006 = 100 |

Data are downloaded through FRED's public CSV endpoint, which republishes the series above from the original publishers. Each chart shows the units, frequency, source link, transformation and latest observation date.

## Refresh
The app downloads fresh data when it is opened and the cached copy is older than 6 hours, or when someone clicks *Refresh data now*. The header shows the **last successful refresh** (download time, UTC and Chicago), separate from each series' **latest observation date**. A failed download shows an error and is never recorded as a refresh. If the source has released nothing new, a successful refresh simply returns the same values.

Streamlit apps only run when visited, so the refresh happens on the first visit after the 6-hour window, not on a clock. Free-tier apps also go to sleep after inactivity and rerun from scratch when woken.

## Verification (fill in after your first run)
Open *Refresh log and source check* at the bottom of the app and compare each latest value with the publisher page. Screenshot the app with that section expanded as evidence of a successful refresh.

| Series | Publisher page | Obs date checked | App value | Source value | Match? |
|---|---|---|---|---|---|
| GDP growth | bea.gov/data/gdp/gross-domestic-product | | | | |
| CPI | bls.gov/cpi (compare index level; app shows YoY) | | | | |
| Unemployment | bls.gov/cps | | | | |
| Fed funds | federalreserve.gov/releases/h15 | | | | |
| 10Y yield | federalreserve.gov/releases/h15 | | | | |
| USD per EUR | federalreserve.gov/releases/h10 | | | | |
| Broad dollar index | federalreserve.gov/releases/h10 (compare raw value; app shows rebased) | | | | |
