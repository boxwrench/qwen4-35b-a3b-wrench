# A Year of Bitcoin — README

## What I found odd, and what I did

- The window's **last daily value is also its low** ($52,885.58 on 2026-12-04, a −10.2% day on the
  year's third-highest volume). The year ends mid-slide, with no capitulation bounce. I treated this as a fact
  and built the narrative around it rather than smoothing it away.
- The CSV has **367 rows**: 365 stamped `00:00:00` plus an intraday row (2026-12-05 04:22:30) and one outside
  the window. Per the dictionary I kept only rows stamped `00:00:00` inside 2025-12-06…2026-12-04 → 364 rows,
  363 returns.
- **Feb 6–7** is a textbook forced-exit pair: worst day (−14.07%) on peak volume ($129.13B), best day
  (+11.94%) the next day on the second-highest volume. I used it as the story's centerpiece.
- The macro backdrop is unusual: **rates up (~+91bp on the 10Y), stocks +8.2%, oil +46.9%, gold −10.3%**.
  Bitcoin's −40.75% does not fit a "risk-off year" story; it fits a repricing of non-cash-flow assets.

## How each answer was computed

All from `data/btc_usd_coingecko.csv`, window rows only (see above). Verified twice: pure-Python
(`tmp/compute.py`) and numpy (`tmp/verify.py`); the two agree on every key.

- `btc_start_usd` / `btc_end_usd`: `price_usd` of the 2025-12-06 and 2026-12-04 rows.
- `btc_change_pct`: (end/start − 1) × 100.
- `btc_high_usd`/`date`, `btc_low_usd`/`date`: max/min of the 364 daily values; first occurrence if tied
  (no ties occurred).
- `btc_max_drawdown_pct`: max over days of (running peak − price)/running peak × 100. Equals the
  Jan-15-peak → Dec-4-trough fall: 45.42%.
- `btc_vol_annualised_pct`: sample SD (n−1) of daily **log** returns × √365 × 100.
- `btc_up_days`: count of the 363 simple daily returns > 0 (176).
- best/worst day: max/min simple daily return and its date.
- `btc_volume_peak_*`: max of `volume_usd` in the window.
- `btc_absret_volume_corr`: Pearson r of |simple daily return| vs that day's `volume_usd`, 363 paired days.

## Correlations

`correlations.json` lists every correlation reported in the story (name, file, basis, lag, r), computed from
the saved CSVs in `data/external/` per the dictionary's lag convention (external date d paired with Bitcoin
date d+k; k>0 = external leads). All values re-verified with numpy (`tmp/verify.py`). Robustness numbers
quoted in the story (S&P lag-1 r = +0.50 in H1, +0.37 in H2, +0.427 excluding Feb 5–8 and Dec 3–4) are
sub-window checks of the same +0.43 figure, not separate series; they are not in correlations.json because
the schema has no sub-window field.

## Online sources (fetched 2026-12-05 UTC)

- FRED via `https://fred.stlouisfed.org/graph/fredgraph.csv?id=…`: SP500, VIXCLS, DTWEXBGS (broad dollar),
  DGS10 (10Y yield), DCOILWTICO (WTI). Details in `data/external/SOURCES.md`.
- Yahoo Finance chart API (`query2.finance.yahoo.com/v8/finance/chart/GC=F`) for gold futures, because the
  FRED gold series (GOLDPMGBD228NLBM) returned an error page.
- Stooq was unreachable (JS challenge); CoinGecko's API rejected the ETH request (401), so no ETH series.

## Cross-checks against a second source (fetched 2026-12-05)

- **S&P 500:** FRED `SP500` vs Yahoo `^GSPC` daily closes over the window: mean absolute difference 0.000%,
  daily-return correlation 1.000. The equity series are effectively identical.
- **Bitcoin:** CoinGecko (source of record, per the dictionary) vs Yahoo `BTC-USD` daily closes: same shape,
  but Yahoo's bars align with CoinGecko's *next-day* 00:00 UTC stamps (Yahoo 2026-12-04 close 45,358.29 vs
  CoinGecko 2026-12-05 00:00 price 45,365.09, a 0.015% gap; mean |diff| across the window 1.61%, concentrated
  on volatile days). On Yahoo's own labels the window reads −49.19% with the worst day 2026-02-05 (−14.13%)
  instead of CoinGecko's −40.75% / 2026-02-06. This is stated in the story's "Do the sources agree?" box;
  answers.json follows the dictionary (CoinGecko stamps).
- **Gold:** no working second source (FRED gold series errored); single-sourced from Yahoo GC=F, flagged in
  README and story method context.

## How to regenerate

- `python3 tmp/build_story.py` — injects `tmp/storydata.json` into `tmp/story_template.html` → `story.html`.
- `python3 tmp/cards_gen.py` — writes `tmp/card1..4.html`; then for each card:
  `google-chrome --headless=new --disable-gpu --no-sandbox --screenshot=cards/cardN.png --window-size=1200,675 --virtual-time-budget=2000 "file://$PWD/tmp/cardN.html"`
- `python3 tmp/verify.py` — recomputes every `answers.json` key and every `correlations.json` entry
  (numpy) and prints OK/FAIL per item.
- `python3 tmp/compute.py` — pure-Python re-implementation of the answers, independent of numpy.

## What I'm unsure of

- FRED series are **business-day only**, so a "lag 1" pair can span a weekend (Friday S&P paired with
  Saturday BTC). I kept the dictionary's convention and noted it in the story's method box.
- Gold is a **futures close**, not the LBMA fix; the −10.3% gold figure could differ by a few tenths of a
  point with another source. I did not find a second gold source that worked, so the gold number is
  single-sourced.
- The half-year and ex-crash robustness figures are from my own splits of one year of data; they show
  stability, not independent replication.
- Causal language in the story ("digesting", "forced exits") is inference, flagged as such in the text.