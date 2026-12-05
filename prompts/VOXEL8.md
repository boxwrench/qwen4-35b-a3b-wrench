# 8-World Voxel Art Benchmark — Qwen runner notes

What this folder runs. The 8-World Voxel Art Benchmark at
<https://github.com/ivanfioravanti/8-world-voxel-benchmark> (read-only
reference at `../reference/8-world-voxel-benchmark/`). Eight worlds,
each a 3-sentence `prompt.md`: `medieval-castle`,
`mediterranean-harbor`, `floating-sky-island`, `pirate-cove`,
`jungle-temple`, `treehouse-village`, `cyberpunk-alley`,
`alpine-village`. The benchmark's own agent instructions are in its
`AGENTS.md` (one agent builds all eight single-file HTML worlds, checks
zero console errors in a browser, writes `benchmark-stats.json`, a 4x2
contact sheet and a 12–16 s `showcase.mp4` per world plus an optional
highlight reel).

Licence note. The reference repository has no licence file. We only
LINK to it and quote nothing beyond each world's 3-sentence prompt,
which the benchmark page itself shows verbatim. The reference files
are not copied into this repo; this folder keeps only our derived
prompt files below.

## Our method (deviations from the benchmark's AGENTS.md)

- ONE RUN PER WORLD (8 runs, n=1 each). Each world runs in its own
  isolated work folder via the pi harness (`bench-suite-local/run_pi.sh`
  arm `voxel8`, see `ember/run_pi.voxel8.patch`), high reasoning on
  Radiance, budget-clock variant S4r, cap 1800 s per world.
- The world's prompt is used VERBATIM: the quoted sentence block from
  its `prompt.md` plus one fixed neutral line
  (`Save the result as index.html in the current folder.`), stored in
  `prompts/base/voxel8-<world>.txt`. The harness `run_pi.sh` prepends
  its standard `ENV_NOTE` and three.js-vendor line (`The three.js r160
  core module is at ./vendor/three.module.min.js...`, as in the
  `voxel_vision` arm) and copies the vendored three.js core plus
  addons into the work folder for offline use; `overlay-meta.py`
  strips that wrapper, so the reported prompt is the file text.
  Exact file texts are listed below.
- The model does NOT get the benchmark's `AGENTS.md`, stats or video
  chores. It is told to verify in a real browser with the screenshot
  tool `chrome-shot`, as in the lighthouse arm (the `AGENTS.md`
  chrome-shot note). GUIDANCE `guidance_3d` is copied as for other
  scene arms.
- The harness, not the model, records the showcase video with
  `scripts/record-evidence-videos.sh` style controlled-clock
  recording (16 s, 30 fps, 1280x720 via `page-video.py`) and writes
  the contact sheet with `scripts/build-voxel8-sheet.py`. No
  `benchmark-stats.json` or highlight reel is produced by the model.
- Checker: the lighthouse-style generic page checker
  (`lighthouse/check_lighthouse.py --generic`: one HTML file, zero
  console errors, canvas fills window, frames change, drag orbits,
  wheel zooms, frame time; 7 checks), logged as `voxel8_checker.log`
  (plus `lighthouse_checks.json`). The arm leaves `index.html` in the
  run folder.
- Start command (owner's assistant runs it): `bash scripts/run-voxel8.sh`
  — see that script. It never starts or stops Radiance itself.

## What we record

Per world, label `q4rad-voxel8-<world>-S4r-high`:

- `results/runs/<label>/voxel8/` — `run.json` (wall, effort), session
  log (tokens/turns via `overlay-meta.py`), `budget.log`,
  `voxel8_checker.log`, `lighthouse_checks.json`, checker frames,
  `index.html`.
- `results/evidence/<label>/` — `run.json`, `meta.json` (model, engine,
  wall, tokens, turns), `voxel8_checker.log`, checker frames,
  `video.mp4` (16 s, 30 fps, 1280x720), `video-poster.jpg`.
- `results/evidence/voxel8-contact-sheet.png` — 4x2 sheet (Pillow),
  header with model and engine, one tile per world labelled with world
  name, wall time, tokens and checker result; a world with no run is
  shown as an honest empty tile.

Site: results appear via `scripts/build-site.py` (one app strip
`8 worlds`, arm `voxel8`, one evidence row per label). Contact sheet
is the by-eye overview; stills/video are the quality record per
`experiments/PROTOCOL.md` (checker counts never merged with by-eye).

## How to compare with other models later

- Same prompts (`prompts/base/voxel8-<world>.txt`), same arm
  (`voxel8`, cap 1800 s, generic checker), same video settings
  (16 s, 30 fps, 1280x720), same sheet builder. A new model/engine
  runs with a new label prefix (for example `q4rad-` replaced by the
  other model's prefix, effort recorded) and the same world suffix;
  compare checker pass counts, wall time, tokens, decode speed
  (client-measured), and by-eye notes frame by frame.
- n=1 is a hint until repeated (PROTOCOL.md). Re-run the same world
  with the same setup before calling a difference a finding.

## Exact prompt texts (verbatim files in `prompts/base/`)

Each file is the quoted block from its `prompt.md` plus the neutral
line. Files, in benchmark order (code blocks are byte-identical to the
files):

File `prompts/base/voxel8-medieval-castle.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a medieval castle perched on a scenic hillside with a moat, surrounding forest, and lively details like banners and torches. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-mediterranean-harbor.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a Mediterranean cliffside harbor town with colorful pastel houses, terracotta roofs, stone staircases, a turquoise sea, sailboats, and a lighthouse. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-floating-sky-island.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a floating sky island suspended among clouds with waterfalls pouring off the edge, hanging roots, ancient towers or windmills, lush trees, and a docked steampunk airship. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-pirate-cove.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a tropical pirate cove with a hidden sea cave, palm-lined sandy beach, wooden docks, a clifftop fortress, and a detailed pirate galleon moored in turquoise waters. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-jungle-temple.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of an overgrown ancient jungle temple and stepped stone pyramid surrounded by dense tropical foliage, waterfalls, a glowing turquoise cenote, hanging vines, and flickering torches. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-treehouse-village.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a giant treehouse village nestled in an enchanted forest, with gnarled ancient trees, cozy wooden huts, swaying rope bridges, hanging lanterns, glowing mushrooms, and a winding stream. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-cyberpunk-alley.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a rainy cyberpunk neon alley and street-side noodle shop, with stacked vertical architecture, glowing signs, tangled cables, steam vents, wet reflective streets, and hovering vehicles. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

File `prompts/base/voxel8-alpine-village.txt`:

```text
Design and create a very creative, elaborate, and detailed voxel art scene of a cozy snowy alpine village at dusk nestled in the mountains, with timber chalets, warm glowing windows, chimney smoke, snow-laden pine trees, a frozen river, and an arched stone bridge with a tiny train. Make the scene impressive and varied and use colorful voxels. Use whatever libraries to get this done but make sure I can paste it all into a single HTML file.

Save the result as index.html in the current folder.
```

Status: planned (ITERATION 0). No run has executed; all claims above
about the run are unverified until `scripts/run-voxel8.sh` has run
once against a live Radiance server.
