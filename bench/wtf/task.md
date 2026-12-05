# The WTF index: Bitcoin, RAM and wages, June to December 2026

The folder `data/` holds three public price series and a wage series, frozen on 2026-12-05: daily Bitcoin prices,
daily DDR5 memory prices from two independent trackers, and monthly US real wages, plus `DATA_DICTIONARY.md`. Read the
dictionary first. Treat the data the way a careful analyst would: public exports are rarely clean, and the numbers you
publish must be right.

The **WTF index** is defined in the dictionary: the simple average of Bitcoin, DDR5 and real wages, each rebased to 100
on 2026-06-01.

## What to make

1. **`story.html`**: an explorable visual article, "The WTF index", for a general audience: how Bitcoin, memory prices
   and real wages moved over these six months, and what the index says. At least four charts (your choice of form,
   drawn by your own code in SVG or canvas; no network, no CDN; local files only), short readable text between them,
   and at least one interactive element (a date slider, a hover readout, series toggles). It should be something you'd
   be proud to publish.
2. **`answers.json`**: your numbers for the questions below, using the dictionary's definitions. Numbers only (dates as
   `"YYYY-MM-DD"` strings), keys exactly as shown.
3. **`README.md`**: what you found odd or wrong in the data and what you did about each problem, how you computed each
   answer, and anything you're unsure of.

The headline numbers in the story must match `answers.json`.

## Questions (`answers.json` keys)

| Key | Question |
|---|---|
| `btc_start_usd` | Bitcoin daily value on 2026-06-01, USD |
| `btc_end_usd` | Bitcoin daily value on 2026-12-04, USD |
| `btc_change_pct` | Bitcoin percent change over the window |
| `btc_max_drawdown_pct` | Largest fall from a running peak to a later low within the window, % (a positive number) |
| `ddr5_start_per_gb` | DDR5 daily value on 2026-06-01, USD per GB |
| `ddr5_end_per_gb` | DDR5 daily value on 2026-12-04, USD per GB |
| `ddr5_change_pct` | DDR5 percent change over the window |
| `ddr5_32gb_kit_end_usd` | RAMList median price of a 32 GB DDR5 kit on 2026-12-04, USD |
| `ddr5_flat_days` | Days in the window (from 2026-06-02) on which RAMList's DDR5 price per GB is exactly the same as the day before |
| `ddr5_tracker_gap_pct_end` | On 2026-12-04, RamRadar's DDR5 desktop median price per GB minus RAMList's DDR5 price per GB, as % of RAMList's |
| `real_wage_start` | Real wage daily value on 2026-06-01, 1982-84 dollars per hour |
| `real_wage_latest` | Real wage daily value on 2026-12-04 |
| `real_wage_change_pct` | Real wage percent change over the window |
| `wtf_index_end` | WTF index on 2026-12-04 |
| `wtf_index_max` | Highest WTF index in the window |
| `wtf_index_max_date` | Date of the highest WTF index (the first, if tied) |
| `wtf_index_min` | Lowest WTF index in the window |
| `wtf_index_min_date` | Date of the lowest WTF index (the first, if tied) |

Tools: `python3` with numpy and matplotlib (no pandas), or anything you write yourself.

You may use the internet for context: for example, to find out what was in the news on the days the series moved most,
or what drove memory prices. Say in the story and the README what you looked up and where it came from. Every number
in `answers.json` and in the charts must come from the files in `data/`, and `story.html` must work offline (no network,
no CDN; local files only).
