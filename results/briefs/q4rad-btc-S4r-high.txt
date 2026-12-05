# A year of Bitcoin

The folder `data/` holds one year of daily Bitcoin prices, market cap and trading volume, frozen on 2026-12-05, plus
`DATA_DICTIONARY.md`. Read the dictionary first. Treat the data the way a careful analyst would, and every number you
publish must be right.

Your job: find the story of this year and tell it so people want to read it. You choose the narrative. Go looking for
what moved with Bitcoin, what led it and what did not matter: you may use the internet to bring in other public data
(markets, rates, the dollar, gold, flows, search interest, news) and context. Check every big claim against a second
source where you can, and if sources disagree about a move, say so in the main story, because that changes it.

## The frame: how to think about it

Write as a sharp generalist who borrows three habits of mind (as inspirations for the thinking, not voices to imitate or
quote, and not a byline):
- **Like Charlie Munger:** reach for mental models. Follow the incentives. Invert: ask what would have to be true for
  your conclusion to be wrong. Prefer the big, simple point over the clever detail, and admit what is outside your
  circle of competence.
- **Like Tyler Cowen:** be curious and a little contrarian. Model it: what is the supply-and-demand story, and solve for
  the equilibrium (who adjusts next, what changes in a year). Find the surprising angle a smart reader has not heard.
- **Like Matt Yglesias:** explain clearly to a general reader, and get practical: what this means for policy, for
  companies and for ordinary people. No personal investment advice.

Data housekeeping (row stamps, file formats) belongs in the README and a short **Method notes** box at the end of the
story (about 120 words at most), unless it changes the big picture.

## What to make

1. **`story.html`**: an explorable visual article for a general audience. Offline (no network, no CDN; local files
   only), charts drawn by your own code in SVG or canvas (text at least 12 px, charts at least 600 px wide), at least
   one interactive element. It must include:
   - **The year in numbers** and the narrative you found.
   - **What moved with it.** The correlations you found with outside series (each with its number, basis, window and
     lag, computed from the files you saved in `data/external/`), what led and what lagged, and what you tested that
     turned out to be noise.
   - **Hot take.** One bold, opinionated thesis, labelled as opinion, argued from the numbers, followed by the
     strongest case against it.
   - **Could this be a coincidence?** Which findings you would bet on and which you would not, and why.
   - **Method notes** (short, at the end).
   Mark inferences as inferences ("probably", "the likely reason") and keep facts for what the data shows.
2. **`correlations.json`**: every correlation you report, as
   `[{"series": "<name>", "file": "data/external/<name>.csv", "basis": "returns" | "levels", "lag_days": <int>,
   "r": <number>}]`. At least two outside series.
3. **Social cards**: three or four scroll-stopping images in `cards/` (PNG, 1200x675): one bold headline, one striking
   visual, a one-line footnote with exact numbers and source. The headline must be punchy and literally true as read
   on its own; for example, "Memory got a +75.9% raise. Your wage got nothing." was both. List them in `cards.json`:
   `[{"file": "cards/x.png", "headline": "...", "claims": [{"key": "<answers.json key, or corr:<series>>", "value":
   <number as shown>}]}]`. Every number on a card must be an `answers.json` value or a `correlations.json` r.
4. **`answers.json`**: your numbers for the questions below, using the dictionary's definitions. Numbers only (dates as
   `"YYYY-MM-DD"` strings), keys exactly as shown.
5. **`README.md`**: what you found odd in the data and what you did, how you computed each answer, every source you
   used online, and anything you're unsure of.

The headline numbers in the story must match `answers.json`.

## Questions (`answers.json` keys)

| Key | Question |
|---|---|
| `btc_start_usd` | Daily value on 2025-12-06, USD |
| `btc_end_usd` | Daily value on 2026-12-04, USD |
| `btc_change_pct` | Percent change over the window |
| `btc_high_usd` | Highest daily value in the window |
| `btc_high_date` | Its date (the first, if tied) |
| `btc_low_usd` | Lowest daily value in the window |
| `btc_low_date` | Its date (the first, if tied) |
| `btc_max_drawdown_pct` | Max drawdown in the window, % (positive) |
| `btc_vol_annualised_pct` | Annualised volatility, % |
| `btc_up_days` | Number of daily returns above zero |
| `btc_best_day_date` | Date of the largest daily return |
| `btc_best_day_pct` | That return, % |
| `btc_worst_day_date` | Date of the most negative daily return |
| `btc_worst_day_pct` | That return, % |
| `btc_volume_peak_date` | Date of the highest daily volume |
| `btc_volume_peak_usd` | That volume, USD |
| `btc_absret_volume_corr` | Pearson correlation of the absolute daily return and that day's volume (363 days) |

Tools: `python3` with numpy and matplotlib (no pandas), or anything you write yourself. The internet is available.
