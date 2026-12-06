# ADDING — growing this site

Everything on the page is generated. `docs/index.html` is written entirely by
`scripts/build-site.py` (Python stdlib only); the HTML is never hand-edited.
Adding anything is a **data change plus a rebuild**:

```
python3 scripts/build-site.py            # regenerate everything
python3 scripts/build-runs-log.py        # runs.html
python3 scripts/build-all-view.py        # all.html (every run's video; reads site-data.json, so run after build-site)
python3 scripts/build-site.py --today 2026-12-04   # deterministic rebuild
```

The build is deterministic: same data + same `--today` → same bytes. It never
silently drops a machine, a run, a number or a link; any gap stops the build
with an error naming the file and the field.

Data lives in:

| file | what it is |
|---|---|
| `results/evidence/<label>/` | one folder per run: `run.json`, logs, media, stills |
| `docs/data/hardware.json` | the machine list, facts rows, speed data, reference/assisted blocks |
| `docs/data/featured.json` | the lead section (which runs lead, why, with sources) |
| `docs/data/arms.json` | app strips: display name, order, by-eye summary, source |
| `docs/data/run-notes.json` | per-run by-eye notes and process notes, each with a source |
| `docs/data/nimo-tasks.json` | the assisted task group (only for `reference` machines) |
| `results/reference/…` | reference docs, copied unchanged by the build into `docs/assets/reference/` |

Derived (never edit): `docs/data/apps.json`, `docs/data/site-data.json`,
`docs/index.html`, `docs/assets/runs/<label>/meta.json`.

## Adding a run

1. Create `results/evidence/<label>/` containing at least `run.json`:

   ```json
   {
     "label": "q4rad-lighthouse-S4r-high",   // must equal the folder name
     "arm": "lighthouse",                    // an app strip; unknown arms still render
     "effort": "high",                       // low | high (or anything; shown as-is)
     "wall_s": 600,                          // seconds, or null → renders n/a
     "end": 1764892800,                      // unix seconds; drives newest-first sort
     "exit": 0, "timed_out": false
   }
   ```

   Optional in the same folder: `meta.json` (tokens/turns), `*_checks.json` or
   `*_checker.log` or `grade.log` (checker verdict), `budget.log` (stopped-at %),
   `*.mp4` (run video), `*.jpg/*.png` (stills), a live page folder.

2. List the label in the owning machine's `evidence` array in
   `docs/data/hardware.json`. A run not listed for any machine **fails the
   build** — machine membership is data, never guessed from the label name.

3. Rebuild. The run appears in its app strip (newest lead, older iterations
   collapsed) and on `runs.html`'s data. Counts and sort orders are generated;
   you never edit a number into the page.

4. If the run deserves a note, add it to `docs/data/run-notes.json`
   (`eye` or `notes`), each with a `source` string. Notes without a source are
   refused by the build.

The build **fails loudly** on: a run with no `run.json`; a run not listed in
`hardware.json`; a machine with a duplicate label; `speed.json` numbers without
a `source` file; evidence stills or media named in the data but missing on
disk; a broken local `href`/`src` in the generated page.

## Checklist for a new run (2026-12-05)

1. Evidence: `results/evidence/<label>/` with `run.json`, checker log, `meta.json` (`scripts/overlay-meta.py`) and a `video.mp4` that really moves (check two frames 12 s apart differ; a still dressed as a video is a fault).
2. Machine: add the label to the machine's `evidence` list in `docs/data/hardware.json` or the build stops.
3. Rebuild all three pages (above), commit, push.
4. Front page: only the favourite of each iteration is featured (`docs/data/featured.json`); every run stays in the runs log and `all.html`.
5. Showcase tours or extra renders only for the favourite (owner rule, 2026-12-05).
6. Public text names hardware, never local hostnames.

Voxel8 worlds: `bash scripts/publish-voxel8.sh [world ...]` copies evidence and records each world's video; `bash scripts/build-voxel8-grid.sh` builds the all-worlds grid video. Per-world card names come from `docs/data/arms.json` (`voxel8-<world>` keys; `build-site.py` maps a `voxel8` run to its world's key).

## Adding a machine

Add an entry to `machines` in `docs/data/hardware.json` with `status` one of:

- **`populated`** — needs a non-empty `evidence` list, a `facts` row, and a
  `speed` block whose every number names its source file. Charts are data:
  `line` series need one point per depth, `band` series need `[lo, hi]`.
- **`planned`** — must claim **no** evidence. Needs `planned.status_line` and
  `planned.will_measure`. Shows designed empty states and never a number.
- **`reference`** — numbers measured elsewhere, under a different method.
  Must claim no evidence. Needs a `reference` block (source file, differences,
  tables, quality bullets, chart note) and an `assisted` block (label,
  caveats, task list). Every table cell and bullet is checked **verbatim**
  against the named source file (`results/reference/…`); a number that is not
  in its source fails the build. The reference docs are copied unchanged into
  `docs/assets/reference/`. Assisted runs are never merged into the
  autonomous comparisons, never ranked against other machines, and never enter
  `docs/data/featured.json` (the build checks this too).

## Adding an app

Add a key to `docs/data/arms.json`:
`"arm": ["Display name", <order>, "by-eye summary quoted from the source", "source"]`.
The strip is rendered from this entry; its newest run leads, the rest collapse
under “Earlier iterations”. A run whose `arm` is not in `arms.json` still
renders as a raw strip named after the arm — nothing is hidden, but add the
entry so the page reads properly.

## Adding a featured entry

Edit `docs/data/featured.json`: `lead_count` (how many entries lead) and
`new_window_days`. Ranked entries carry `label` and `reason`; the build checks
ranks, duplicates and `lead_count`, requires the label to exist in evidence,
and verifies that every path token inside the reason (e.g.
`results/optimizations/NOTES.md`) resolves to a real file. Assisted runs have
no evidence folder, so they cannot be featured — the structure refuses them.
The lead stays small regardless of run count: if a day brings a hundred runs,
the lead does not grow; the rest fall into the collapsible older-iteration
sections.

## Adding a note

Per-run notes go in `docs/data/run-notes.json`. Method notes and caveats that
belong to the whole page go in `scripts/build-site.py`'s `METHOD_ITEMS` list
(they are sourced constants; the same rule applies: text + source).

## What the build checks

- missing input file, missing field, bad machine id, duplicate ids or labels;
- `speed.json`: any number without a `source` that exists; placeholder charts
  on populated machines; populated machines with placeholder charts;
- reference tables/quality/caveats: verbatim against the named source file;
- assisted tasks: prompt, video, poster present; wall time, summary, problem,
  deliverables verbatim against `RESULTS.md`; assisted entries absent from
  `featured.json`;
- every media path, poster and evidence still named in the data exists on disk;
- every local link in the generated page resolves to a file under `docs/`;
- featured reasons: every path token they name exists.

## The runs log

`docs/runs.html` is hand-maintained (one row per run, prompts verbatim). The
build does two things to it: it adds the favicon link if missing, and it
rewrites any `../results/evidence/<label>/index.html` link to
`assets/live-evidence/<label>/index.html`, copying the evidence page and the
shared three.js vendor on first use (those folders carry no vendor, so the
evidence copies alone never render). When you add a run with a live page,
link it to `assets/live-evidence/<label>/index.html` and let the build do the
copying, or the link check will fail the build.

## Staying fast at 500 runs

The page source carries the masthead, the lead, one machine panel per machine,
and **one run card per app strip** (the newest). Older iterations are *not*
inlined: each collapsed section loads its runs from `data/site-data.json` the
first time it is opened, and deep links to a collapsed run load it first. So
the HTML stays small no matter how many runs exist, and nothing is ever
removed — only loaded on demand.

## Front page

`docs/index.html` is hand-designed by `scripts/build-front.py` (curated order, categories and blurbs at the top of the script; everything else from the data). Run it after `build-site.py`, whose own page (Qwen's redesign) is kept as `docs/qwen-design.html`.
