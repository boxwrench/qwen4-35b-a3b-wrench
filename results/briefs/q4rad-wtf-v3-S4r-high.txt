# The WTF index: Bitcoin, RAM and wages, June to December 2026

The folder `data/` holds public price and wage series frozen on 2026-12-05: daily Bitcoin prices and volume, daily
DDR5 memory prices from two independent trackers, and monthly US wages (real and nominal), plus `DATA_DICTIONARY.md`.
Read the dictionary first. Treat the data the way a careful analyst would: public exports are rarely clean, and every
number you publish must be right.

The **WTF index** is defined in the dictionary: the simple average of Bitcoin, DDR5 and real wages, each rebased to 100
on 2026-06-01. The point of the piece is the "what the..." feeling: memory nearly doubling, a crypto crash, and a pay
packet that did not move. Find out what the data really says about that, and make people want to read it.

## The frame: how to think about it

Write as a sharp generalist who borrows three habits of mind (as inspirations for the thinking, not voices to imitate or
quote, and not a byline):
- **Like Charlie Munger:** reach for mental models. Follow the incentives (who gains from memory scarcity, who carries
  it). Invert: ask what would have to be true for your conclusion to be wrong. Prefer the big, simple point over the
  clever detail, and admit what is outside your circle of competence.
- **Like Tyler Cowen:** be curious and a little contrarian. Model it: what is the supply-and-demand story, and solve for
  the equilibrium (who adjusts next, what changes in a year). Find the surprising angle a smart reader has not heard.
- **Like Matt Yglesias:** explain clearly to a general reader, and get practical: what this means for policy, for
  companies and for an ordinary person, and what could actually be done about it. No personal investment advice.

Spend the story on the big picture: what these six months say about technology, markets and work. Data plumbing (row
stamps, tracker methods, flat days, re-bases) matters for getting the numbers right, but it belongs in the README and a
short **Method notes** box at the end of the story (at most about 120 words), not in the main argument, unless it
changes the big picture.

## What to make

1. **`story.html`**: an explorable visual article, "The WTF index", for a general audience. Offline (no network, no
   CDN; local files only), charts drawn by your own code in SVG or canvas, at least one interactive element, and these
   sections:
   - **The headline numbers** and what happened, in plain words.
   - **How the three move together.** The daily-return correlation and the 30-day rolling correlation are one lens,
     not the verdict: a low same-day correlation does not mean the series are unrelated. Also look at lags (does one
     move days or weeks after another), trends in the levels, possible shared drivers, and what the combination does
     downstream, for example to someone who earns a wage, buys computer hardware or holds Bitcoin, even if the series
     do not move together. The index itself may be a stand-in for a broader point; if the data supports one, make it.
     Give every claim its number, its window and how strong it is.
   - **Hidden signals.** At least three patterns a casual reader would miss that change how you read the big picture
     (not data housekeeping). Report what you tested that turned out to be noise, too.
   - **Your hour of work.** What a 32 GB DDR5 kit and one Bitcoin cost in hours of the average US wage, at the start
     and the end.
   - **Hot take.** One bold, opinionated thesis about what these six months mean, labelled as opinion, argued from the
     numbers, followed by the strongest case against it.
   - **Could this be a coincidence?** Six months of three series invite false patterns. Say which findings you would
     bet on and which you would not, and why.
   You may also propose a sharper **WTF index v2** of your own, shown next to the defined one, with your reasoning.
2. **Social cards**: three or four headline-grabbing images in `cards/` (PNG, 1200x675), the kind that stop a scroll:
   one bold headline, one striking visual, and a one-line footnote with the exact numbers and source. Sensational in
   framing, exact in fact: the headline itself must be literally true as read on its own, not only its numbers. List them in **`cards.json`**: `[{"file": "cards/x.png", "headline": "...", "claims":
   [{"key": "<answers.json key>", "value": <number as shown on the card>}]}]`. Every number on a card must be an
   `answers.json` value.
3. **`answers.json`**: your numbers for the questions below, using the dictionary's definitions. Numbers only (dates as
   `"YYYY-MM-DD"` strings), keys exactly as shown.
4. **`README.md`**: what you found odd or wrong in the data and what you did about each problem, how you computed each
   answer, what you looked up online, and anything you're unsure of.

The headline numbers in the story must match `answers.json`. Mark inferences as inferences ("probably", "the likely
reason") and keep facts for what the data shows. Make every chart readable: text at least 12 px, charts at least
600 px wide.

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
| `btc_ddr5_return_corr` | Return correlation of Bitcoin and DDR5 (dictionary definition) |
| `rolling30_corr_max` | Highest 30-day rolling correlation |
| `rolling30_corr_max_date` | Day it ends on (the first, if tied) |
| `rolling30_corr_min` | Lowest 30-day rolling correlation |
| `rolling30_corr_min_date` | Day it ends on (the first, if tied) |
| `ddr5_jump_days` | Number of DDR5 jump days (daily return above 5 percent) |
| `btc_volume_peak_date` | Day with Bitcoin's highest volume in the window |
| `btc_volume_peak_usd` | That volume, USD |
| `nominal_wage_start` | Nominal wage daily value on 2026-06-01, USD per hour |
| `nominal_wage_latest` | Nominal wage daily value on 2026-12-04 |
| `hours_32gb_kit_start` | Hours of work for a 32 GB DDR5 kit on 2026-06-01 |
| `hours_32gb_kit_end` | The same on 2026-12-04 |
| `hours_1btc_start` | Hours of work for one Bitcoin on 2026-06-01 |
| `hours_1btc_end` | The same on 2026-12-04 |

Tools: `python3` with numpy and matplotlib (no pandas), or anything you write yourself.

You may use the internet for context: for example, to find out what was in the news on the days the series moved most,
or what drove memory prices. Say in the story and the README what you looked up and where it came from. Every number
in `answers.json` and in the charts must come from the files in `data/`, and `story.html` must work offline (no network,
no CDN; local files only).
