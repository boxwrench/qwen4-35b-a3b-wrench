# WTF index data dictionary

Five files, downloaded on 2026-12-05 (UTC) from public sources and frozen here unchanged except for format (JSON to CSV for Bitcoin and wages).

| File | Source | What it holds |
|---|---|---|
| `btc_usd_coingecko.csv` | CoinGecko public API, `coins/bitcoin/market_chart`, 365 days, daily | Bitcoin price, market cap and volume in USD, one row per day at 00:00:00 UTC; the last row is an intraday reading taken at download time |
| `ddr5_ramlist.csv` | RAMList RAM Price Index (ramlist.com/ram-price-index.csv) | Daily RAM price index from 2026-06-01; `ddr5_price_per_gb` in USD per GB, `ddr5_32gb_median` and `ddr5_64gb_median` in USD per kit |
| `ddr5_ramradar.csv` | RamRadar RAM Price Index (ramradar.app/ram-price-index/data.csv) | A second, independent daily tracker from 2026-06-04, one row per date, RAM type and form factor |
| `nominal_wages_bls_CES0500000003.csv` | US Bureau of Labor Statistics, series CES0500000003 | Average hourly earnings of all private-sector employees in current US dollars (not inflation-adjusted), monthly; recent months are marked preliminary |
| `real_wages_bls_CES0500000013.csv` | US Bureau of Labor Statistics, series CES0500000013 | Real average hourly earnings of all private-sector employees, in 1982-84 dollars, monthly; the latest month is marked preliminary |

## Definitions (use these exactly)

- **Window:** 2026-06-01 to 2026-12-04, both days included (187 days). Day 0 is 2026-06-01.
- **Bitcoin daily value:** `price_usd` of the row stamped `<date> 00:00:00`. Ignore any row not stamped 00:00:00.
- **DDR5 daily value:** RAMList `ddr5_price_per_gb`. RamRadar is used only where a question names it (its DDR5 desktop series is `ram_type=DDR5`, `form_factor=DIMM`, column `median_price_per_gb`).
- **Real wage daily value:** the month's BLS value, applied to every day of that month. For months with no release yet, use the latest released value.
- **WTF index:** for each day, the simple average of the three daily values, each divided by its day-0 value and multiplied by 100. So the index is 100 on 2026-06-01.
- **Nominal wage daily value:** the month's CES0500000003 value, applied the same way as the real wage (latest released value for months with none).
- **Daily return:** a series' percent change from the previous day, (v_d - v_{d-1}) / v_{d-1} x 100, for every day from 2026-06-02 (186 returns).
- **Return correlation:** the Pearson correlation of Bitcoin's and DDR5's daily returns over those 186 days.
- **30-day rolling correlation:** for each day from the 30th return on, the Pearson correlation of the last 30 daily returns of Bitcoin and DDR5 (ending on that day). Skip a day if either series has zero variance in its 30 returns.
- **DDR5 jump:** a day whose DDR5 daily return is greater than 5 percent.
- **Bitcoin volume:** `volume_usd` of the row stamped `<date> 00:00:00`.
- **Hours of work:** a price divided by the nominal wage daily value on the same day (the price of 1 BTC, or of a 32 GB DDR5 kit = RAMList `ddr5_32gb_median`).
- **Percent change:** (end - start) / start x 100, start = day 0, end = 2026-12-04.

## Known features of the sources

These are real exports, not cleaned for you. Read the files before trusting them.
