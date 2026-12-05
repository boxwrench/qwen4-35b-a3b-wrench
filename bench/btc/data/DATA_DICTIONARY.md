# Bitcoin, one year: data dictionary

`btc_usd_coingecko.csv`: Bitcoin price, market cap and 24-hour trading volume in USD from the CoinGecko public API
(`coins/bitcoin/market_chart`, 365 days, daily), downloaded 2026-12-05 (UTC) and converted from JSON to CSV, otherwise
unchanged. One row per day stamped 00:00:00 UTC; the last row is an intraday reading taken at download time.

## Definitions (use these exactly)

- **Window:** 2025-12-06 to 2026-12-04, both days included (364 days).
- **Daily value:** `price_usd` (or `volume_usd`, `market_cap_usd`) of the row stamped `<date> 00:00:00`. Ignore any row
  not stamped 00:00:00.
- **Daily return:** (p_d - p_{d-1}) / p_{d-1} x 100, for every window day after the first (363 returns).
- **Max drawdown:** the largest fall from a running peak to a later low, in percent of the peak.
- **Annualised volatility:** the standard deviation (sample, n-1) of the daily log returns, ln(p_d / p_{d-1}), times
  sqrt(365), times 100.
- **External series** you bring in: save each as `data/external/<name>.csv` with exactly two columns, `date`
  (YYYY-MM-DD) and `value`, one row per date the series has, plus an entry in `data/external/SOURCES.md` (URL, what it
  is, date fetched). **Correlation with an external series:** Pearson correlation over the window dates both series
  have; `basis` is `returns` (percent change between consecutive shared dates) or `levels`; `lag_days` = k means the
  external series' date d is paired with Bitcoin's date d + k (k > 0: the external series leads).
