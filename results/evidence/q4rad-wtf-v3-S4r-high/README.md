# The WTF index — README

Deliverables: `story.html` (open in any browser, fully offline), `cards/` + `cards.json` (four 1200×675 PNG social
cards), `answers.json` (31 numbers, dictionary definitions), this README. All numbers come from `data/` only.

## What was odd or wrong in the data, and what I did

- **CoinGecko file ends with an intraday row** (`2026-12-05 04:22:30`). The dictionary says to ignore rows not
  stamped `00:00:00`, so it is excluded. Bitcoin's last in-window value is the `2026-12-04 00:00:00` row.
  (Side observation: the intraday row is *below* the 12-04 close, i.e. the crash continued after the window.)
- **RamRadar starts 2026-06-04**, three days after the window opens, and has **empty `median_price_per_gb` on some
  days** (e.g. 2026-07-08 to 07-12 DDR5 DIMM). It is only used where a question names it: the tracker-gap figure
  on 2026-12-04, which is present and clean. Tracker level correlation computed on the 178 clean overlapping days.
- **RAMList repeats prices on 78 of 186 days** (a publishing cadence, not market staleness). This is kept as-is —
  the dictionary defines flat days and returns on the raw series — but it inflates the prominence of single-day
  "jumps", so the story says so explicitly (method notes and hidden signal 2).
- **Real-wage file has a gap** (2025-10, "data unavailable due to the 2025 lapse in appropriations"). It is outside
  the window; per the dictionary rule ("use the latest released value") November and December 2026 carry the
  October 2026 preliminary value (11.27), as does nominal (38.02… see below).
- **Wages are monthly**: June 2026 applies to every day in June. The latest released nominal month is
  November 2026 (**38.10**, preliminary) and it applies to Nov and Dec; the latest released real month is
  October 2026 (**11.27**, preliminary) and it applies to Oct, Nov and Dec. Hence `nominal_wage_latest` = 38.10
  while `real_wage_latest` = 11.27 — different months, per the dictionary's "latest released value" rule.
- **No missing or duplicate dates** in any file within the window (checked programmatically): BTC 187/187 days,
  RAMList 187/187, RamRadar 184/184 from 06-04.
- No zero-variance 30-day windows occurred, so no rolling-correlation days were skipped (157 windows).

## How each answer was computed

All in `tmp/analyze.py` (numpy, no pandas), run on the raw CSVs:

- Prices/values: exact rows named by the dictionary (BTC midnight rows; RAMList `ddr5_price_per_gb`; wages monthly
  values applied to all days of their month).
- `*_change_pct`: (end−start)/start×100 over 2026-06-01 → 2026-12-04.
- `btc_max_drawdown_pct`: running max of BTC price; max of (peak−price)/peak. Peak 2026-09-22 ($86,596.74),
  trough 2026-12-04 ($52,885.58) → 38.93%.
- `ddr5_flat_days`: days from 06-02 where `ddr5_price_per_gb` equals the previous day exactly → 78.
- `ddr5_tracker_gap_pct_end`: RamRadar DDR5/DIMM median 18.7497 vs RAMList 20.8885 on 12-04 → −10.24%.
- `wtf_index_*`: mean of the three rebased (day-0 = 100) series; ties would take the first date (no ties occurred).
- `btc_ddr5_return_corr`: Pearson r of the 186 daily returns → 0.0338.
- `rolling30_corr_*`: Pearson r of trailing 30 daily returns, ending each day from the 30th return (06-02+29 =
  07-01) onward; max +0.3374 ending 2026-10-28, min −0.3091 ending 2026-07-31.
- `ddr5_jump_days`: daily return > 5% → 3 (06-20 +47.16%, 07-09 +5.10%, 09-11 +11.45%).
- `btc_volume_peak_*`: max `volume_usd` among midnight rows → 2026-12-04, $116,710,049,422.
- `hours_*`: price ÷ same-day nominal wage (`ddr5_32gb_median` for the kit; BTC price for the coin).

Extra numbers used in the story but not in answers.json (all from the same files): three jump days = 96% of the
total log move in DDR5; BTC +17.66% June 1 → Sept 22 and +13.56% as of Oct 1; −10.20% on Dec 4; tracker level
correlation 0.89 / return correlation 0.03; geometric "v2" index ending 108.03 (max 124.62 on 10-05, min 91.96 on
06-07); implied price change +1.63% ((1+nominal)/(1+real)−1); lag-correlation scan ±10 days (max |r| = 0.133).

## What I looked up online

I tried (network was available): DuckDuckGo searches for news behind the June 2026 memory jump and the December
2026 Bitcoin decline. **Nothing usable was found** — no results tied to these dates — so the story attributes no
external cause to any move. Explanations for the memory shock ("production cuts or allocation announcements") are
labelled as inferences in the story.

## What I'm unsure of

- The **jump-day framing** rests on a series that repeats its value most days; a 47% "one-day" move may span
  several days of unstated price action. The story flags this.
- **Real-wage direction** in the last months depends on preliminary data (Oct/Nov 2026); a revision could flip
  the −0.27% real change to near zero. The headline "wages did not move" is robust to that; the sign is not.
- The **hot take** is opinion by construction; the data cannot separate "information advantage" from "honest
  scarcity repricing", and the story says so.