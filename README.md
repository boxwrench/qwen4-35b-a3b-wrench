# Qwen4-35B-A3B on one R9700: a 3D-coding bench

> **About the hosted page:** [the page](https://boxwrench.github.io/qwen4-35b-a3b-wrench/) was redesigned by Qwen4-35B-A3B itself, in its own style, to show itself off (prompt: `results/redesign/prompt.md`; the page before the redesign is kept as `results/redesign/index.before-redesign.html`). The wording is the model's; the numbers, videos and links are checked against the data files here, and a disclaimer at the top of the page says so.

This repo is a standalone bench for Qwen4-35B-A3B on a single AMD Radeon AI PRO R9700 (32 GB, RDNA 4, gfx1201, Vulkan/RADV). The model is served by llama.cpp Vulkan (Q4_K_M) and driven by the pi coding agent on the same briefs and the same budget clock as the Inkling 2 Mini 3D Coder runs, one run per task at low effort. It is the Qwen4 counterpart to the Inkling bench, not a replacement for it.

**Sibling repo and pages:** Inkling 2 Mini 3D Coder — [repo](https://github.com/boxwrench/inkling-2-mini-wrench) · [page](https://boxwrench.github.io/inkling-2-mini-wrench/). This repo — [Qwen4 repo](https://github.com/boxwrench/qwen4-35b-a3b-wrench) · [hosted page](https://boxwrench.github.io/qwen4-35b-a3b-wrench/).

![Classic voxel pagoda, high-effort run](docs/assets/qwen4/voxel-high.jpg)

*Classic voxel pagoda, high-effort run (q4-voxel-vision-S4r-high, 1,183 s, checker 7/7): a detailed black-and-red five-tier pagoda with a gold finial, voxel cherry trees and petals, and an orange sunset sky. See [results/runs-high.md](results/runs-high.md) and the [live page](https://boxwrench.github.io/qwen4-35b-a3b-wrench/).*

## Speed

One R9700 each, 128K context, same depth-curve script (streaming request, unique filler so no prefix cache, 128 generated tokens, greedy, reasoning off). TTFT is time to first token for a cold prompt of that length. One pass per depth, so treat differences of a few percent as noise. Source: [results/speed.md](results/speed.md).

| Prompt tokens (about) | Inkling decode tok/s | Qwen4 decode tok/s | Inkling cold TTFT | Qwen4 cold TTFT |
|---|---|---|---|---|
| near 0 (150) | 115.0 | 75.5 | 0.15 s | 0.35 s |
| 9.5K | 102.1 | 73.7 | 2.11 s | 4.05 s |
| 37-38K | 72.8 | 73.4 | 9.26 s | 16.74 s |
| 74-76K | 61.6 | 67.9 | 21.73 s | 37.65 s |
| 120-124K | 46.5 | 63.8 | 42.27 s | 69.19 s |

For the single Inkling read values (different shapes, not directly comparable to the TTFTs above): decode about 108 tok/s median, first token 0.42 s, cached 32K prefix 0.40 s versus 7.7 s cold, cold 120K prefill about 40 s, about 27 GiB resident at 128K. Source: [FACTS.md](FACTS.md).

Qwen's decode barely falls with context (about 75 to 64 tok/s across the whole window), as expected from a hybrid with linear attention, while Inkling starts far faster and falls to 46.5 tok/s at 124K; the lines cross near 38K tokens and at 120K Qwen decodes about 37% faster. Inkling's cold prefill is about 1.6 to 2.1 times faster at every depth (for example 42 s against 69 s at 120K). Between 50K and 100K context decode is roughly even to slightly in Qwen's favour and prefill favours Inkling, with prompt caching reducing how often prefill matters, so the task runs below carry the detail.

## Low-effort gallery

All: pi 1.7.0, llama.cpp Vulkan, Q4_K_M, context 131072, `BUDGET_MODE=floor2` phases 30/70/90 floor 40 with the v1 text (variant S4r). Source for wall time and checker: [results/runs-low.md](results/runs-low.md).

|  |  |
|---|---|
| ![Lighthouse, day](docs/assets/qwen4/lighthouse-day.jpg) <br>Lighthouse — 585 s, checker 8/8 | ![Dusk pagoda showpiece](docs/assets/qwen4/showpiece-low.jpg) <br>Showpiece — 2,266 s, checker 7/7 |
| ![Shader space](docs/assets/qwen4/space.jpg) <br>Shader space — 496 s, checker 7/7 | ![Shader cottage](docs/assets/qwen4/cottage.jpg) <br>Shader cottage — 736 s, checker 7/7 |

## Task results (pi, low effort, one run each)

Every run ended by itself (no cap hit). Checker and by-eye are kept in separate columns and never merged. Sources: Qwen columns from [results/runs-low.md](results/runs-low.md) and [results/byeye.md](results/byeye.md); Inkling column from the same briefs (ledger rows E057, E058, E060, E061, E062, E063 and the T36 E-rows), each one run, different model, runtime and quantisation. Short filled table: [results/RESULTS.md](results/RESULTS.md).

| Task | Cap | Wall | Stopped at | Checker | Screenshot | By-eye note | Inkling comparison (same brief, n=1) |
|---|---|---|---|---|---|---|---|
| Lighthouse (`q4-lighthouse-S4r-low`) | 1200 s | 585 s | 47% | 8/8 | 10 | Red-and-white striped lighthouse with lit lamp on low-poly rocky island, sun glow to stars and moon; beam not clearly visible in saved frames | floor/status clock arms at low, 459 to 1,131 s, 7/8 or 8/8 (E057, E058) |
| Shader cottage (`q4-shader-cottage-S4r-low`) | 1200 s | 736 s | 60% | 7/7 | 12 | Proper cottage (roof, chimney, door, glowing windows) on rocky islet, ocean, sun glow, clouds, foam; heavy shader in software Chrome | 555 s 7/7 with no cottage in frame, and 1,113 s 6/7 with a plain box; no-clock 1,200 s cap 6/7 (E062) |
| Shader space (`q4-shader-space-S4r-low`) | 1200 s | 496 s | 41% | 7/7 | 10 | Swirling ringed planet, purple nebula, floating rocks with crystals, small ship, stars: all five items in the brief; heavy shader in software Chrome | 1,067 s 7/7 washed-out pink pattern; 1,156 s 7/7 ringed planet with ball-like islands; 382 s 4/7 black screen (E063) |
| Voxel pagoda (`q4-voxel-vision-S4r-low`) | 1800 s | 833 s | 46% | 7/7 | 20 | Five-tier voxel pagoda with teal roofs and red bands, lanterns, pines, glowing moon, green island; fairly dark overall | earlier pair: low 187 s 4/7 and high 3,217 s 7/7 (E-rows for T36) |
| Dusk pagoda showpiece (`q4-showpiece-S4r-low`) | 3600 s | 2,266 s | 62% | 7/7 | 25 | Four rounded white slabs with perforation grid, thin upturned eaves, ringed spire, huge moon, blue ridges, cloud sea, torii, lanterns, bridge, trees, petals; pond and koi hard to read, waterfall not visible in first frame | low at cap 3,601 s 7/7, high 2,386 s 6/7, low with end-of-run lines 1,902 s 6/7 (E060, E061) |

High-effort results are in the next section.

## High effort: does it help?

The same five briefs at `high` effort, caps somewhat more generous (1,800 s; 2,700 s for the voxel pagoda), one run each, every run ended by itself (data: [results/runs-high.md](results/runs-high.md), by-eye notes: [results/byeye.md](results/byeye.md)).

| Task | Low: wall, checker | High: wall, checker | By eye, high against low |
|---|---|---|---|
| Dusk showpiece | 2,266 s, 7/7 | 2,264 s, 7/7 | Clearly better |
| Voxel pagoda | 833 s, 7/7 | 1,183 s, 7/7 | Better |
| Shader cottage | 736 s, 7/7 | 1,164 s, 7/7 | Somewhat better |
| Shader space | 496 s, 7/7 | 803 s, 7/7 | About even |
| Lighthouse | 585 s, 8/8 | 1,383 s, 8/8 | Worse (flat dark sea, very dark night) |

High looked better on three of five briefs, even on one and worse on one, at 1.0 to 2.4 times the wall time. One run each, so a signal and not a rule. Videos and live pages for every run are on the [hosted page](https://boxwrench.github.io/qwen4-35b-a3b-wrench/).

## Blender and Godot (high effort)

Qwen also took the two engine tasks at `high` (now the default for Qwen), with the starter kits and the same budget clock as the Inkling T38 runs (data: [results/runs-tools.md](results/runs-tools.md)). Neither hit its cap.

| Task | Wall | Result |
|---|---|---|
| Blender cinematic dawn shot | 4,811 s (cap 5,400 s) | Delivered a 10 s 1080p video: a pagoda in still water with real reflections, lanterns, mist and a rising sun (judged by eye; no automatic grader) |
| Godot explorable pagoda | 4,270 s (cap 7,200 s) | Grader 7/7; a walkable voxel pagoda with a day-night cycle and an ending title card; plain flat-colour graphics |

![Blender dawn shot, Qwen4 high effort](docs/assets/qwen4/blender-high.jpg)

One run each. Inkling's earlier Blender and Godot runs are summarised in `results/runs-tools.md`.

## What is in this repo

- `scripts/` — launchers for the server, smoke test, depth curve and bench batches.
- `configs/` — `pi-models.json` for pi and `qwen4-low.cordis.yml` for DSH.
- `results/` — measured outputs: [speed.md](results/speed.md), [runs-low.md](results/runs-low.md), [byeye.md](results/byeye.md), [setup-log.md](results/setup-log.md) and the short table [RESULTS.md](results/RESULTS.md).
- `docs/` — hosted-page assets: stills and videos under `docs/assets/qwen4/` and live pages under `docs/assets/live/`.
- `ember/` — agent prompts that describe how this repo was built and split out.
- [SETUP.md](SETUP.md) — how to build and run the bench on the R9700 (the benchmark harness itself — pi launcher, tools, checker and budget-clock extension — lives in the Inkling repo checkout, found through `INKLING_REPO`).
- [PLAN.md](PLAN.md) — the comparison plan. [FACTS.md](FACTS.md) — the only source of model facts in this repo. [NOTICE.md](NOTICE.md) — what is included and not.

## Caveats

- One run per cell (n=1), so treat differences of a few percent as noise.
- Inkling runs on a hand-tuned runtime (Loom) in its own quantisation. Qwen runs through llama.cpp Vulkan in a standard Q4_K_M GGUF. Speed differences mix runtime and model; quality differences mix model and quantisation.
- The checker cannot see content. A checker pass count is not a quality score; by-eye notes from real screenshots are the quality record, and the two are never merged.
- Heavy shaders are slow in software-rendered Chrome (about 1.1 s per frame for shader cottage, about 0.9 s for shader space in the checker frames). That is a rendering artefact; the pages are fine on a real GPU.
- Qwen is not on Loom. Loom-serve has no models built in; each model is a Loom program written for its architecture, and no program exists for Qwen4. See [FACTS.md](FACTS.md).

## Licences

- Code (scripts, configs and generated pages under `docs/assets/live/`): Apache-2.0, see [LICENSE](LICENSE).
- Docs and results (this file, [FACTS.md](FACTS.md), [results/](results/) and the images under `docs/assets/qwen4/`): CC BY 4.0, see [LICENSE-docs](LICENSE-docs).

## Unofficial project

This is an unofficial bench project, not affiliated with the Qwen team or Alibaba. The Qwen4 weights are Apache-2.0 from the Qwen team and are NOT included in this repo; see [NOTICE.md](NOTICE.md).

## Acceptable use

Use this repo and its published numbers freely, with attribution, for research and evaluation. The results come from one run each on local hardware and say what happened in those runs; they are not a guarantee of what the model will do in another setup. Do not present the by-eye notes or checker counts as endorsements, and keep the caveats above attached when you quote them.
