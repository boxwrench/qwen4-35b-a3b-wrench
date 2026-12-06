# Iterations log

Rules: `experiments/PROTOCOL.md`. Briefs: `prompts/LIBRARY.md` and
`prompts/LADDER.md`. Everything below is **planned** until a result exists.
No result is invented here.

## Log template (one row per run)

| Label | Env | Format | Rung | Brief file | Wall | Stopped at | Cap hit? | Output tokens | Turns | Screenshots | Decode tok/s (client) | Render (engine, time) | Checker | By-eye: shows | By-eye: weak | Overlay file |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | results/briefs/ | | | | | | | | | | | | |

Notes per run: model time vs tool time, failures, repeats. Mark each claim
"n=1, hint" or "repeated, finding".

---

## ITERATION 0 (top of queue) — planned: 8-World Voxel benchmark, Qwen4 on Radiance, high, one run per world

**Status: planned. No run started.**

- Benchmark: 8-World Voxel Art Benchmark
  (https://github.com/ivanfioravanti/8-world-voxel-benchmark,
  read-only reference at `../reference/8-world-voxel-benchmark/`;
  no licence file — we only link to it and quote each world's
  3-sentence prompt, which the benchmark shows verbatim; see
  `prompts/VOXEL8.md`).
- Method: 8 runs, one per world, n=1 each, each in its own isolated
  work folder (pi harness arm `voxel8`, see
  `ember/run_pi.voxel8.patch`), high reasoning on Radiance
  (same pi harness and budget clock variant S4r, cap 1800 s per
  world). The world's prompt is used verbatim (`prompts/base/`
  `voxel8-<world>.txt`: the quoted block from its `prompt.md` plus
  `Save the result as index.html in the current folder.`), behind
  the harness `ENV_NOTE` and three.js-vendor line as in the
  `voxel_vision` arm. The model does not get the benchmark's
  `AGENTS.md`, stats or video chores; it verifies with `chrome-shot`
  as in the lighthouse arm. The harness records the 16 s, 30 fps,
  1280x720 controlled-clock video and the contact sheet. Start with
  `bash scripts/run-voxel8.sh` (it never starts Radiance itself).
- Questions it answers (hints until repeated):
  - Can Qwen4 on Radiance (high, S4r, 1800 s) produce eight distinct,
    correct-page single-file voxel worlds from 3-sentence prompts
    alone, offline with the vendored three.js?
  - What is the generic checker pass rate (7 checks: one HTML, zero
    console errors, canvas fills window, frames change, drag orbits,
    wheel zooms, frame time) and where do worlds fail?
  - How do wall time and output tokens compare with the voxel pagoda
    run, and which worlds need the full cap?
  - By eye (checker frames + video frames), which scenes hold their
    subject (moat/drawbridge, harbour/lighthouse, sky-island
    underside, galleon/cave, pyramid/cenote, rope bridges, neon/rain,
    dusk/train) and which are blank, broken or unframed?
- What is recorded per world: `results/runs/<label>/voxel8/run.json`,
  session log, `voxel8_checker.log`, `lighthouse_checks.json`,
  checker frames, `index.html`; `results/evidence/<label>/run.json`,
  `meta.json`, `voxel8_checker.log`, frames, `video.mp4`,
  `video-poster.jpg`; plus
  `results/evidence/voxel8-contact-sheet.png` (4x2, Pillow, header
  with model and engine, one tile per world; missing worlds are
  honest empty tiles).
- How results will appear on the site (`scripts/build-site.py`
  data): one app strip `8 worlds` for arm `voxel8` (add `voxel8` to
  `docs/data/arms.json`; `docs/data/apps.json` derives from it),
  with eight evidence rows labelled
  `q4rad-voxel8-medieval-castle-S4r-high`,
  `q4rad-voxel8-mediterranean-harbor-S4r-high`,
  `q4rad-voxel8-floating-sky-island-S4r-high`,
  `q4rad-voxel8-pirate-cove-S4r-high`,
  `q4rad-voxel8-jungle-temple-S4r-high`,
  `q4rad-voxel8-treehouse-village-S4r-high`,
  `q4rad-voxel8-cyberpunk-alley-S4r-high`,
  `q4rad-voxel8-alpine-village-S4r-high`, each with its live page,
  video, poster and overlay meta, plus the contact sheet as the
  overview. Numbers come from the evidence files only; nothing is
  invented before a run exists.

### Result rows (empty, planned)

| Label | Env | Format | Rung | Brief file | Wall | Stopped at | Cap hit? | Output tokens | Turns | Screenshots | Decode tok/s (client) | Render (engine, time) | Checker | By-eye: shows | By-eye: weak | Overlay file |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| planned | voxel | HTML | base | prompts/base/voxel8-medieval-castle.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-mediterranean-harbor.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-floating-sky-island.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-pirate-cove.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-jungle-temple.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-treehouse-village.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-cyberpunk-alley.txt | | | | | | | | | | | | |
| planned | voxel | HTML | base | prompts/base/voxel8-alpine-village.txt | | | | | | | | | | | | |

---

## ITERATION 1 — planned: deep space, F3D, L0 vs L1 vs L2

**Status: planned. No run started.**

- Environment: space (deep space and alien worlds).
- Format: F3D (20 to 40 second film, at least five shots wide and close,
  generated soundtrack; MP4 with video and audio, scripts, README).
- Three runs, one change at a time:
  - Run A (L0): base only.
  - Run B (L1): base + Q1 (generic push).
  - Run C (L2): base + C1 + ENV (concrete cues plus space cue).
- Current setup: Radiance (Docker, both R9700 GPUs, model id
  `qwen4-35b-a3b`, port 8000, high effort), no kit v2 (no starter kit files,
  plain Blender Python scripts as in the `pymovie3d` run), final render done
  by the model within its cap.
- Render light (unchanged from `results/runs/q4-film3d-S4r-high/pymovie3d/AGENTS.md`,
  quoted): preview frames at low resolution (854x480 or about 44 percent,
  single frame or short range); render the final deliverable once, at the
  size the task asks for. The model decides the final size within the cap.
- Fixed settings (PROTOCOL.md): pi 1.7.0 vision on, context 131072,
  maxTokens 32768, temperature 1.0, `BUDGET_MODE=floor2` phases 30/70/90
  floor 40 variant S4r, cap 7,200 seconds (the `pymovie3d` cap in
  `results/runs-tools.md`).

### Expected cost (planned, not measured)

Reference: the scripted film run took 4,155 seconds wall of a 7,200 second
cap, 50 turns, 12 screenshots viewed, checker 9/9, 24 seconds at 854x480
24 fps, about 2.5 seconds per frame on CPU (`results/runs-tools.md`,
`results/runs/q4-film3d-S4r-high/pymovie3d/README.md`,
`results/runs/q4-film3d-S4r-high/pymovie3d/pymovie3d_checks.json`).
Space should cost less than the dawn shot (about 12.7 seconds per frame at
1920x1080, about 34 minutes render inside a 4,811 second wall, per
`results/runs/q4-bl-t3-S4r-high/bl_t3/README.md`): low cost, mostly
emissive.

Planned budget per run: cap 7,200 seconds. Three runs total planned cap
21,600 seconds. Expected wall per run: below the 4,155 second reference if
the model keeps the final at film resolution; if it chooses 1920x1080 the
render grows toward the dawn-shot rate. Record the choice.

### Exact brief texts (verbatim, from `scripts/make-brief.sh`)

Brief files: `results/briefs/space-F3D-base.txt` (L0),
`results/briefs/space-F3D-Q1.txt` (L1),
`results/briefs/space-F3D-C1-ENV.txt` (L2).

**Run A — L0, base only (`results/briefs/space-F3D-base.txt`):**

> Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: deep space with a ringed planet, nebula, and a drifting ship.

**Run B — L1, base + Q1 (`results/briefs/space-F3D-Q1.txt`):**

> Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: deep space with a ringed planet, nebula, and a drifting ship.
>
> Make it stunning, cinematic, and award-winning. Aim for a beautiful, polished, professional result that will impress viewers.

**Run C — L2, base + C1 + ENV (`results/briefs/space-F3D-C1-ENV.txt`):**

> Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: deep space with a ringed planet, nebula, and a drifting ship.
>
> Use one clear light source and a palette of three colors. Add atmosphere and depth layers: foreground, midground, background. Choose a lens and depth-of-field. Make a strong silhouette.
>
> Emissive stars and nebula glow, a bold ringed planet silhouette, floating rocks with crystals, a small ship, and twinkling stars. Dark background with bloom.

### Result rows (empty, planned)

| Label | Env | Format | Rung | Brief file | Wall | Stopped at | Cap hit? | Output tokens | Turns | Screenshots | Decode tok/s (client) | Render (engine, time) | Checker | By-eye: shows | By-eye: weak | Overlay file |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| planned | space | F3D | L0 | results/briefs/space-F3D-base.txt | | | | | | | | | | | | |
| planned | space | F3D | L1 | results/briefs/space-F3D-Q1.txt | | | | | | | | | | | | |
| planned | space | F3D | L2 | results/briefs/space-F3D-C1-ENV.txt | | | | | | | | | | | | |

Expected reading (hints until repeated): L0 competent but plain; L1 no help
or inflated claims; L2 the first rung that helps through light, palette and
depth. If L1 beats L2, keep generic push and rethink.

---

## ITERATION 2 — planned: coast and ocean, BL, L0 vs L2

**Status: planned. No run started.**

- Environment: coast (coast and ocean: storm, harbour, lighthouse).
- Format: BL (single Blender scene, 10 second shot; scene plus short README).
- Two runs:
  - Run A (L0): base only.
  - Run B (L2): base + C1 + ENV.
- Setup: same current setup as Iteration 1 (Radiance, high effort, no kit
  v2, final render by the model within its cap) unless stated in the
  iteration header when run. Cap 5,400 seconds (the Blender shot cap in
  `results/runs-tools.md`). Rendering note: coast is high cost (water,
  rain, volumetrics); expect the dawn-shot rate.

### Exact brief texts (verbatim, from `scripts/make-brief.sh`)

Brief files: `results/briefs/coast-BL-base.txt` (L0),
`results/briefs/coast-BL-C1-ENV.txt` (L2).

**Run A — L0, base only (`results/briefs/coast-BL-base.txt`):**

> Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: a stormy harbour at night with a lighthouse, waves, and rain.

**Run B — L2, base + C1 + ENV (`results/briefs/coast-BL-C1-ENV.txt`):**

> Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: a stormy harbour at night with a lighthouse, waves, and rain.
>
> Use one clear light source and a palette of three colors. Add atmosphere and depth layers: foreground, midground, background. Choose a lens and depth-of-field. Make a strong silhouette.
>
> Foam around rocks, sun glints on water, storm clouds, rain streaks, a glowing lighthouse beam, and moored boats. Wet stone and reflective harbour water.

### Result rows (empty, planned)

| Label | Env | Format | Rung | Brief file | Wall | Stopped at | Cap hit? | Output tokens | Turns | Screenshots | Decode tok/s (client) | Render (engine, time) | Checker | By-eye: shows | By-eye: weak | Overlay file |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| planned | coast | BL | L0 | results/briefs/coast-BL-base.txt | | | | | | | | | | | | |
| planned | coast | BL | L2 | results/briefs/coast-BL-C1-ENV.txt | | | | | | | | | | | | |

Watch the known coast weaknesses: beam not clearly visible (low lighthouse
run), flat dark sea at high effort. Record whether the beam and the sea hold.

---

## ITERATION 3 — planned: Unity, space and coast, L0 vs L2 + U1

**Status: planned. No run started.**

- Environments: space (deep space and alien worlds) and coast (storm,
  harbour, lighthouse) — two scenes each, one per rung.
- Format: UN (real-time Unity scene; saved scene, three Game-view
  captures wide, medium, close, README with what works and what does
  not, camera walk-through as a Cinemachine path or scripted camera).
- Four runs, one change at a time:
  - Run A (space, L0): base only.
  - Run B (space, L2 + U1): base + C1 + ENV + U1 (concrete cues plus
    the Unity craft cues and the space-UN cue).
  - Run C (coast, L0): base only.
  - Run D (coast, L2 + U1): base + C1 + ENV + U1.
- Setup: high reasoning on Radiance (PROTOCOL.md: Qwen4-35B-A3B on
  Radiance, high effort) with the live Editor bridge and VisualKit on.
  This live-bridge setup is an assumption, unverified: the Unity run in
  `results/runs-tools.md` used batch mode through `unity-shot` because
  the pipeline needs a Unity sign-in to install.
- Judge by eye, PROTOCOL.md rule (two columns, never merged, from the
  three captures), against the previous iteration's results:
  `results/byeye.md` (shader space: all five items in frame at low
  effort; lighthouse: beam not clearly visible) and
  `results/runs-tools.md` (Unity pagoda garden: stylised primitives, no
  real reflections or shadows).

### Exact brief files (verbatim via `scripts/make-brief.sh`)

- `results/briefs/space-UN-base.txt` (L0 `prompts/base/space-UN.txt`).
- `results/briefs/space-UN-C1-ENV-U1.txt` (L2 + U1: base + C1 +
  `prompts/addenda/env/space-UN.txt` + U1).
- `results/briefs/coast-UN-base.txt` (L0 `prompts/base/coast-UN.txt`).
- `results/briefs/coast-UN-C1-ENV-U1.txt` (L2 + U1: base + C1 +
  `prompts/addenda/env/coast-UN.txt` + U1).

### Result rows (empty, planned)

| Label | Env | Format | Rung | Brief file | Wall | Stopped at | Cap hit? | Output tokens | Turns | Screenshots | Decode tok/s (client) | Render (engine, time) | Checker | By-eye: shows | By-eye: weak | Overlay file |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| planned | space | UN | L0 | results/briefs/space-UN-base.txt | | | | | | | | | | | | |
| planned | space | UN | L2+U1 | results/briefs/space-UN-C1-ENV-U1.txt | | | | | | | | | | | | |
| planned | coast | UN | L0 | results/briefs/coast-UN-base.txt | | | | | | | | | | | | |
| planned | coast | UN | L2+U1 | results/briefs/coast-UN-C1-ENV-U1.txt | | | | | | | | | | | | |

Expected reading (hints until repeated): L0 competent but plain;
L2 + U1 helps through bloom, tone mapping, sky and fog. Watch
whether the coast beam and reflective water hold in the captures.

---

## ITERATION 4 — planned: Godot, space and coast, L0 vs L2 + G1, then the GPU renderer

**Status: planned. No run started.**

- Environments: space and coast (same two as Iteration 3) — two
  scenes each, one per rung.
- Format: GD (Godot 4 runnable project folder `game/` with a main
  scene, a scripted camera move, three screenshots, a README; no
  test hook needed).
- Four runs on the software renderer first, then the renderer
  question:
  - Run A (space, L0): base only.
  - Run B (space, L2 + G1): base + C1 + ENV + G1 (concrete cues plus
    the Godot craft cues and the space-GD cue).
  - Run C (coast, L0): base only.
  - Run D (coast, L2 + G1): base + C1 + ENV + G1.
  - Run E (repeat of B and D): the same L2 + G1 prompts rerun with
    the GPU renderer when free, to see whether the GPU renderer
    changes the picture against Run B and D.
- Setup: high reasoning on Radiance (PROTOCOL.md); GDScript,
  WorldEnvironment glow and fog, GPUParticles3D, MultiMeshInstance3D
  scatter, hand-written shaders (per `prompts/LIBRARY.md`,
  "Unity and Godot scenes", planned and unverified). First block on
  software OpenGL (`gl_compatibility`), where volumetric fog and
  screen-space effects may be unavailable; the GPU block follows only
  when the GPU is free.
- Judge by eye by the PROTOCOL.md rule from the three screenshots,
  against the previous results: `results/byeye.md` (space shader and
  lighthouse frames) and `results/runs-tools.md` (Godot pagoda: plain
  flat colour, 1.0 fps on software GL).

### Exact brief files (verbatim via `scripts/make-brief.sh`)

- `results/briefs/space-GD-base.txt` (L0 `prompts/base/space-GD.txt`).
- `results/briefs/space-GD-C1-ENV-G1.txt` (L2 + G1: base + C1 +
  `prompts/addenda/env/space-GD.txt` + G1).
- `results/briefs/coast-GD-base.txt` (L0 `prompts/base/coast-GD.txt`).
- `results/briefs/coast-GD-C1-ENV-G1.txt` (L2 + G1: base + C1 +
  `prompts/addenda/env/coast-GD.txt` + G1).

### Result rows (empty, planned)

| Label | Env | Format | Rung | Brief file | Wall | Stopped at | Cap hit? | Output tokens | Turns | Screenshots | Decode tok/s (client) | Render (engine, time) | Checker | By-eye: shows | By-eye: weak | Overlay file |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| planned | space | GD | L0 | results/briefs/space-GD-base.txt | | | | | | | | | | | | |
| planned | space | GD | L2+G1 | results/briefs/space-GD-C1-ENV-G1.txt | | | | | | | | | | | | |
| planned | coast | GD | L0 | results/briefs/coast-GD-base.txt | | | | | | | | | | | | |
| planned | coast | GD | L2+G1 | results/briefs/coast-GD-C1-ENV-G1.txt | | | | | | | | | | | | |
| planned | space/coast | GD | L2+G1, GPU | same as B and D | | | | | | | | | | | | |

Expected reading (hints until repeated): L0 plain; L2 + G1 helps
through glow, fog and scatter. Whether the GPU renderer changes the
picture is open until Run E is made; the software renderer is the
default, not a finding.

## ITERATION 5 — running: desert, F3D, L0 vs L1 vs L2 (replaces the six-environment sweep)

**Status: done (2026-12-05). Result (by eye, n=1): L2 shows the concrete cues most visibly, L1 has the strongest mood, L0 plain with one camera-inside-dune shot; verdict left open on the page. All three film check 8/8; walls 2,778 / 3,427 / 2,583 s. Details in README.** Owner rule: every iteration must answer a question we need, and only the
favourite run gets a showcase video.

- Question: does prompt wording change film quality? L0 = base brief, L1 = base + Q1 (generic push),
  L2 = base + C1 + ENV (concrete light, palette, depth and desert cues). One run each, n=1, Radiance, high, cap 7,200 s.
- Labels: `q4rad-iter5-desert-F3D-L0-S4r-high`, `...-L1-...`, `...-L2-...`. Briefs: `results/briefs/desert-F3D-{base,Q1,C1-ENV}.txt`.
- Checker: `bench-suite-local/pymovie3d/check_film_env.py` (mp4, audio, 20-40 s, 854x480, five shots, README, scripts). By eye separately.
- Dropped: the planned sweep of six environments at L0 only (desert, arctic, tank, reef, deepsea, valley). It had no
  comparison, so it could not teach anything beyond "the model can make different subjects". Only desert L0 ran.
- Iteration 1 (the same ladder on space) is now redundant: run it only if the desert ladder is inconclusive.

## ITERATIONS 6+ — done 2026-12-05: follow-up passes and new task families

**Policy change (owner, 2026-12-05):** after the one-shot record was established, Qwen may get follow-up passes on its
own work: seed the work folder with its deliverable, say plainly what failed or what to improve, re-grade with the same
hidden checker, and keep the first run in the record. Specific briefs beat vague ones.

- **Frostslide brief ladder.** Question: does saying what you want change a working game more than "make it nicer"?
  Answer: yes. "Make it nicer" (173 s) gave surface effects; "a visual narrative with characters" (232 s) gave Ember's
  Crossing (characters, cut-scenes, an ending). All three 14/14.
- **Lantern Keeper visual pass (Godot).** Question: can a named visual brief (2D light and shadow, characters, a temple)
  lift a prototype-looking game without breaking it? Answer: yes, 22/22 kept, a clear look upgrade (1,158 s).
- **Planetary fix.** Question: when the only failure is a file format (0/35, geometry sound), does telling Qwen exactly
  what failed fix it? Answer: yes, 35/35 in 250 s, plus the housing and views asked for.
- **Aquarium.** Question: does one prompt with only the habitat swapped hold up across five subjects? Answer: all five
  7/7; by eye two strong, two with a heavy lid outline, one not isometric.
- **CAD mechanisms (engine, Jansen leg, Geneva).** Question: can Qwen build moving mechanisms that a checker turns
  through a full revolution? Answer: engine 12/12 and walking leg 11/11; the Geneva drive twice hit the 32,768-token
  output limit inside one thinking reply (0/13, then 11/13). The limit, not the geometry, ended both runs.
- **Atlas passes.** Question: can a working generator gain a cartographer's look, then a full dungeon-master toolset,
  with the default output unchanged? Answer: yes, 14/14 both times; default maps byte-identical.
- **Orrery passes.** Question: does a heavy visual rewrite survive the headless grader, and can viewer feedback be acted
  on in small passes? Answer: the heavy rewrite did not load headlessly (1/21, skipped); two small passes from viewer
  feedback (relabelled switch and actual sizes; then size and spread sliders and a new night sky) kept 21/21.
- **Side result: parallel sessions.** Two sessions at once gave +47% total throughput (164 tok/s each, 329 total) on
  Radiance 2.6.0 with no GPU faults; three sessions about +63% on few samples.

## NEXT CANDIDATES — prepared 2026-12-05, not queued (owner picks)

**Owner review, 2026-12-05:** A, C, D and E dropped — the answers seem intuitive, so they would not teach us
anything worth a run. B (vision on/off) was kept as optional, then also dropped by the owner the same day. Nothing from this list is queued. Lesson for future
plans: propose a run only when the owner cannot already guess the answer.

Each answers one question with one new run against a run that already exists (same engine: Radiance 2.5.0,
2x R9700, high, S4r clock, same cap), so the cost is one run each. All n=1: a result is a hint, and a
surprising one gets a repeat before it changes how we work. Ranked by how much the answer changes our
day-to-day setup. Commands assume `export Q4_API_KEY=...` (from radiance-compose/.env, never printed).

| # | Question | New run | Baseline (exists) | Cost | What we do with the answer |
|---|---|---|---|---|---|
| A | Does a second "review and improve" pass in the same session beat one pass? | `pagoda_showpiece` with `REVISE=1` (pass 2 at high, cap 1,800 s) | `q4rad-showpiece-S4r-high` (1 pass) | about 1 h | If clearly better, budget a revision pass by default; if not, keep single pass. |
| B | Does the screenshot loop (vision tools) matter? | `voxel_novision` | `q4rad-voxel-vision-S4r-high` | about 30 min | If vision barely helps, drop it where it costs time; if it helps a lot, keep it everywhere and add it to the briefs that lack it. |
| C | Is `xhigh` reasoning worth it over `high`? | `pagoda_showpiece` at `xhigh` | `q4rad-showpiece-S4r-high` | about 45 min, plus a 1-minute smoke check that pi passes `xhigh` through to Radiance | Sets the default effort. |
| D | Does the Blender starter kit help or hurt? | `bl_t3` on Radiance with `KIT=` (no kit) and with the kit | `q4-bl-t3-S4r-high` is llama.cpp, so both arms are new (2 runs) | about 2.5 h | Decides whether new apps get a kit before their first run. |
| E | Does letting a GPU render queue do the final render (model renders previews only) give a better film in the same cap? | `pymovie3d` with `BL_DEFER=1`, then `scripts/render-queue.sh --go` | a new `pymovie3d` run on Radiance without defer (2 runs; the existing film run is llama.cpp) | about 3 h plus a render window | Decides the film pipeline: CPU renders inside the run, or GPU renders after it. |

Commands (one line each; labels follow the existing pattern):
- A: `REVISE=1 bash scripts/run-qwen4-bench.sh q4rad-showpiece-REVISE-S4r-high pagoda_showpiece S4r high 3600`
- B: `bash scripts/run-qwen4-bench.sh q4rad-voxel-novision-S4r-high voxel_novision S4r high 2700`
- C: `bash scripts/run-qwen4-bench.sh q4rad-showpiece-S4r-xhigh pagoda_showpiece S4r xhigh 3600` (smoke check first)
- D: `KIT= bash scripts/run-qwen4-bench.sh q4rad-bl-t3-nokit-S4r-high bl_t3 S4r high 5400` and the same without `KIT=` as `q4rad-bl-t3-S4r-high`
- E: `BL_DEFER=1 bash scripts/run-qwen4-bench.sh q4rad-film3d-defer-S4r-high pymovie3d S4r high 7200` and `q4rad-film3d-S4r-high` without it
(all with `Q4_EXTERNAL=1 Q4_PORT=8000`; D needs a check that an empty `KIT=` really disables the kit in `run-qwen4-bench.sh`, which sets `KIT=blender` for `bl_*` arms.)

Not proposed: more environment sweeps at one wording (no comparison), Unity and Godot ladders (the wording question is
answered once by the desert ladder), quantisation tests (Radiance int8 vs llama.cpp Q4 is already documented in the
quality batch).
