# The WTF index — deliverables

- **`story.html`** — offline explorable article. Open directly in a browser (file://). No network, no CDN;
  all four charts are drawn by inline JavaScript/SVG from data embedded at build time.
- **`answers.json`** — the requested numbers.
- **`data/`** — the four frozen source files (unchanged).

## How to reproduce

```
python3 analyze.py        # reads data/, writes answers.json and tmp/series.json
python3 build_story.py    # injects series + answers into tmp/story_template.html -> story.html
```

## What was odd or wrong in the data, and what I did

1. **Bitcoin file has a non-daily row.** The last row is stamped `2026-12-05 04:22:30` (an intraday reading,
   price $44,372.88 — a further ~16% below the Dec 4 close). The dictionary says to ignore any row not stamped
   `00:00:00`, so it is excluded from every number. It *is* mentioned in the story's closing note as context.
   The file also contains ~178 rows before the window (365-day export); only window days are used.
2. **Wage series has a hole and a preliminary month.** October 2025 is `-` ("Data unavailable due to the 2025
   lapse in appropriations") — outside the window, so no impact, but the parser skips it rather than crashing.
   October 2026 is marked *preliminary* and is used as-is per the dictionary ("latest released value").
   Monthly values are step-applied to every day of their month (June → 11.30 from 2026-06-01).
3. **RamRadar is missing DDR5 medians for 2026-07-08 to 07-13** (median column empty; avg/min/max present).
   The chart shows a gap there instead of interpolating. It does not affect any answer (the only RamRadar
   question asks about 2026-12-04, which is present). RamRadar starts 2026-06-04, three days after the window opens.
4. **RAMList is "flat-heavy":** 78 of the 186 window days repeat the previous day's per-GB price exactly
   (that is the `ddr5_flat_days` answer), including the first three days verbatim and long stretches after the
   June and September jumps. Not an error, just how the tracker publishes; the story calls it out.
5. **The two DDR5 trackers disagree.** On 2026-12-04 RamRadar's DDR5-DIMM median is $18.7497/GB vs RAMList's
   $20.8885/GB → **-10.24%** (`ddr5_tracker_gap_pct_end`). Different shop panels; both are charted side by side.

## How each answer was computed (per DATA_DICTIONARY.md)

- Window 2026-06-01..2026-12-04 (187 days). BTC = `price_usd` of the `00:00:00`-stamped row.
- `btc_change_pct` = (52885.58 − 73598.67)/73598.67 × 100 = **−28.14%**.
- `btc_max_drawdown_pct`: running max over window days; peak $86,596.74 (2026-09-22) → trough $52,885.58
  (2026-12-04) = **38.93%**.
- DDR5 = RAMList `ddr5_price_per_gb`; change = +75.91%. `ddr5_32gb_kit_end_usd` = `ddr5_32gb_median` on
  2026-12-04 = 635.96. `ddr5_flat_days` counts days from 06-02 where per-GB equals the prior day exactly (78).
- Wages: daily value = that month's CES0500000013 value; June = 11.30, latest (Oct 2026, preliminary) = 11.27 → −0.27%.
- WTF index per day = mean of the three series rebased to 100 on 2026-06-01. End **115.83**; max **127.46** on
  2026-10-05; min **92.24** on 2026-06-07 (no ties at either extreme, verified).
- Story headline numbers are injected from the same `answers.json` at build time, so they cannot drift.

## Context lookup

I checked connectivity to the primary sources: `ramlist.com/ram-price-index.csv` and
`ramradar.app/ram-price-index/data.csv` both responded on 2026-12-05 and their contents match the
frozen `data/` files line-for-line (diff of RAMList: zero differences), confirming the freeze is faithful.
A web search for news context returned no usable results in this environment, so I did **not** use any
external news or web data for any number — every figure comes from `data/` only. The June 20 (+47.2%)
and September 11 (+11.5%) DDR5 jumps are described in the story as *typical* supply-shock repricing
patterns; that is interpretation, clearly labelled as such, not a sourced claim.

## Unsure about

- Whether "exactly the same as the day before" for `ddr5_flat_days` means strict equality of the published
  (4-dp) values — I used strict equality on the file's values, which is the only reading the data supports.
- Rounding: percentages and the index are rounded to 2 decimals; per-GB prices keep the file's 4 decimals.
- The wage step-application means the index jumps at month boundaries by a tiny amount (e.g. Oct 1: 11.27
  replaces 11.26). That follows the dictionary's definition literally.