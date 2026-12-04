# REVIEW — final critical-editor pass

Reviewed with `chrome-shot` (headless Chrome, real HTTP server) at **1280x900**
and **390x844**, in light and dark, per section: masthead + lead, machine
panels (llama.cpp, 7900 XT placeholders, Strix Halo reference group, assisted
task group, task 07 card), apps view, method notes, runs log, and a deep link
into a collapsed older run. Also checked console (0 errors on index and runs
after fixes), keyboard reachability, reduced-motion handling, and page size.

Severity: **high** = wrong or misleading content, dead link, broken page;
**medium** = clarity/hierarchy problem a reader would hit; **low** = cosmetic
or recorded-and-accepted.

## Findings and fixes

1. **high — runs.html linked dead live pages.** Thirteen links pointed at
   `../results/evidence/<label>/index.html`; those folders carry no
   `vendor/three.module.min.js`, so the pages rendered black even over
   `file://`, and 404 over HTTP. *Fixed:* the build now copies each linked
   evidence page plus the shared three.js vendor into
   `docs/assets/live-evidence/<label>/` and rewrites the links (idempotent);
   the link checker now also covers runs.html. Verified: 0 console errors.

2. **medium — older runs were inlined, which would not scale to 500 runs.**
   *Fixed:* strips keep only the newest run in the page source; “Earlier
   iterations” sections load from `data/site-data.json` on first open, and
   `#run-<label>` deep links into a collapsed run load it first, open the
   section and re-center. Verified with a deep link to a non-inlined run: the
   card loads, the overlay “i” chip attaches (overlay.js gained an
   `ovRefresh` hook and a bind guard), nothing is removed.

3. **medium — reference/assisted content had no honest separation in the UI.**
   *Fixed:* Strix Halo is `status: "reference"` — its numbers live in their own
   small tables under a “measured elsewhere — not by this repo's scripts”
   badge, with the SOURCE.md differences as a callout, a quality list, and an
   explicit note on why they stay off the speed chart; the assisted task group
   sits behind a warn banner (“assisted runs, other setup … never ranked”),
   nine caveats, coordinator-made-clip notes on every card, and the prompt for
   every task. Verified in screenshots: no assisted run appears in the lead or
   rankings; the build refuses assisted labels in featured.json (they have no
   evidence folder) and checks every table cell, wall time, summary and
   problem string verbatim against RESULTS.md/BENCHMARKS.md/QUALITY.md.

4. **medium — no documented growth path.** *Fixed:* `docs/ADDING.md` now
   describes adding a run / machine / app / featured entry / note as data
   edits plus `python3 scripts/build-site.py`, what the build fails loudly on
   (missing poster/prompt/source, bad links, un-sourced numbers, verbatim
   mismatches), and how the page stays fast at 500 runs. `arms.json` and
   `run-notes.json` were moved out of the build script into data files so
   adding an app or a note is also a data change.

5. **low — runs.html and classic.html requested /favicon.ico** (the one console
   404). *Fixed:* same inline data-URI icon as index.html.

6. **low — featured side cards clamp the reason text with an ellipsis.** The
   full reason is in `docs/data/featured.json` and the hero shows it complete;
   the clamp is a teaser, not a truncation of a claim. *Left as is.*

7. **low — placeholder-chart x ticks start at “150”.** That is the real first
   context depth (150 tokens), consistent across every chart on the page.
   *Left as is.*

8. **low — external links (GitHub repo, Inkling page) can't be verified
   offline.** They are the owner's own URLs, unchanged. *Left as is.*

## Checked and found good

- **First ten seconds:** masthead (one model, counts generated), then the
  featured lead with the owner's pick first and reasons sourced inline;
  hierarchy reads lead → machines/apps → method. Best work leads: the lead is
  the ranked, sourced list, and assisted runs are structurally excluded.
- **Claims:** every number on the page comes from a named input file (speed
  sources, PROFILE/CHECKER_SOURCED tables, verbatim-checked reference tables);
  unknowns render as n/a; the planned machine shows designed empty states.
- **Caveats visible:** n=1 and depth-curve noise in the lede; method notes
  include the two new ones for Strix Halo reference and assisted runs.
- **Keyboard:** view tabs are `<button aria-pressed>`, prompts/notes are
  native `<details>`, `:focus-visible` styles exist, videos are native
  controls.
- **Light/dark:** both pass; dark is the default, light via
  `prefers-color-scheme` or `data-theme`.
- **Reduced motion:** reveal animation gated in JS on
  `prefers-reduced-motion` and disabled in CSS.
- **Speed:** index.html is ~87 KB with all video `preload="none"`; older runs
  lazy-load; console clean on index, runs, and both view tabs.
- **Empty states:** 7900 XT planned panel shows placeholder charts and a
  “task runs: planned” style status; reference machine shows “task runs:
  planned” for autonomous runs while showing its reference tables.

## Not done / known limits

- No automated click-through of every video in headless Chrome (playback of
  8 nimo clips + run videos verified by poster/controls only; files exist and
  are served).
- The runs log remains a hand-maintained page; the build only rewrites its
  evidence links and adds the icon. Converting it to generated output is a
  future task.
- External links unverified offline (see finding 8).