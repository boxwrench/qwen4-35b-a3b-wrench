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
