# README change log — 2026-12-04

What changed in the root README and where each new number came from. Every number below is from a file in this folder; nothing was invented. For the Radiance speed headline, the task brief pointed at two files, but the corrected numbers live in a third file; that is recorded here rather than silently attributed to the wrong file.

## What moved

- Kept at the top: the title, the hosted-page note (with its redesign prompt link), the voxel hero image and caption, the hosted page link and the sibling Inkling repo and page links.
- Rewrote the opening as a one-paragraph bench description (Qwen4-35B-A3B on 3D-coding briefs, R9700 hardware, public, reproducible, one run per cell).
- New `Latest — 2026-12-04` section at the top, newest first: Radiance speed (corrected), new Unity run, Radiance quality batch of five, Strix Halo reference measurements, Strix Halo assisted bench, iteration plan and prompt library, and an in-progress and planned note.
- New `Machines and setups` table (single R9700 llama.cpp, two R9700 Radiance, Strix Halo reference, RX 7900 XT planned) and a five-bullet `Limits` section.
- Moved earlier llama.cpp speed, Q4 speed table, low gallery, low and high task tables, Blender, Godot, Python film, 3D film, first Unity run and tour films into a details block titled `Earlier llama.cpp speed and task results on one R9700 (2026-12-03 to 2026-12-04)`. Content is kept from the old README, shortened only where it duplicated the new Limits section.
- Moved repo layout, how to reproduce (SETUP, PLAN, FACTS, NOTICE pointers), licences and acceptable use into a details block titled `How to reproduce and repo layout (2026-12-03 to 2026-12-04)`.
- Dropped the old standalone Caveats section; its points now live as bullets in Limits (n=1, checkers, runtime differences, shader frame time artefact, Loom note kept inside the older details block).

## Source for each new number

### Radiance setup and speed (Latest, Radiance on two R9700s)

- Docker image, file size, tp 2, KV dtype, max length, load time, memory per card: results/optimizations/NOTES.md (first measurements setup paragraph).
- Corrected decode 200 to 245 tok/s, prefill about 13,500 tok/s, TTFT 0.04 s, 0.66 s, 2.7 s, 5.5 s, 9.0 s, and the reason the earlier 745 and 380 figures were corrected: results/optimizations/NOTES.md (What we learned, item 1, and first measurements table). Raw high-reasoning file: results/depth-curve-radiance-code-high.jsonl (0.67 s and 13,671 tok/s at about 8K, 2.74 s and 13,488 tok/s at about 32K). Raw first file: results/depth-curve-radiance.jsonl.
- llama.cpp comparator decode (75.5, 73.7, 73.4, 67.9, 63.8 tok/s) and cold TTFT (0.35 s, 4.05 s, 16.7 s, 37.7 s, 69.2 s): results/speed.md (same values as copied in results/optimizations/NOTES.md).
- Client-side measurement and dashboard skew fault: results/radiance/ACTIVITY.md (issue 793 caution) and results/optimizations/NOTES.md (method paragraph).
- Note on the brief: results/speed.md and results/radiance/ACTIVITY.md do not contain the corrected Radiance band; the band, prefill and TTFT above come from results/optimizations/NOTES.md plus the jsonl files named there.

### New Unity run (Latest, Unity on Radiance)

- Wall 1,922 s of 5,400 s cap, effort high: results/evidence/q4rad-unity-v2-S4r-high/run.json (arm, label, exit, wall_s, effort).
- Turns 212 and screenshots viewed 43: counted in results/runs/q4rad-unity-v2-S4r-high/unity_pagoda/sessions/ (212 assistant messages, 43 image blocks) and stated in docs/index.html facts line for the run. No meta.json exists for this label in results/evidence/q4rad-unity-v2-S4r-high/.
- Scene size 715,093 bytes, first check failed for capture layout, checker now accepts it, one stray magenta capture: results/runs/q4rad-unity-v2-S4r-high/unity_pagoda/unity_checker.log and docs/index.html facts line.
- What it shows and what it lacks (pagoda, pond, path, trees, lanterns, torii, dusk sky, walk camera, no collision, capped lights, emissive-only lanterns, materials must be assets): results/evidence/q4rad-unity-v2-S4r-high/UNITY-README.md. VisualKit dusk profile: same file. Live Editor bridge setup: experiments/ITERATIONS.md (Unity setup assumption) and HANDOFF.md (planned live-bridge run).
- No by-eye note yet: results/byeye.md has no row for q4rad-unity-v2-S4r-high (checked 2026-12-04).
- Still: docs/assets/qwen4/unity-turntable.jpg.

### Earlier Unity iteration

- Wall 2,123 s, 70 turns, 82,576 tokens, 33 screenshots, finish check passed, batch mode, stylised primitives with no real reflections or shadows and no player controller or audio: results/runs-tools.md (Unity pagoda garden section).

### Radiance quality batch of five

- Walls 744 s, 923 s, 423 s, 1,604 s, 336 s and checkers 8/8, 7/7, 7/7, 7/7, 6/6, the 15 to 44 percent budget range, the 1.9, 1.26, 2.8, 1.4 and 1.25 wall-time ratios, turns 73 to 149 and 53 to 118, screenshots 22 to 78 and 17 to 40, the by-eye reading (richer lighthouse, koi now visible, still-sunset regression), and the method lessons: results/optimizations/NOTES.md (What we learned, items 1 to 4).
- Turns 32, 118, 80, 149, 48 and walls restated: results/evidence/q4rad-lighthouse-S4r-high/meta.json, results/evidence/q4rad-shader-cottage-S4r-high/meta.json, results/evidence/q4rad-voxel-vision-S4r-high/meta.json, results/evidence/q4rad-showpiece-S4r-high/meta.json, results/evidence/q4rad-pymovie-S4r-high/meta.json. Walls in run files: same folders, run.json in each.
- Checkers and frame times (90.2 ms lighthouse, 621.4 ms cottage): checker logs in those evidence folders (lighthouse_checker.log, scene_checker.log). Python movie 6/6: results/runs/q4rad-pymovie-S4r-high/progress.log.
- llama.cpp high comparator walls (1,383 s, 1,164 s, 1,183 s, 2,264 s, 421 s): results/runs-high.md and results/runs-tools.md.

### Strix Halo reference measurements

- Prefill 3,042, 3,063, 2,980, 3,140, 2,786, 3,306, 3,131, 2,888, 2,908, 2,715, 2,388 tok/s; decode plain 58 and MTP 78.1, 94.3, 101.1 with acceptance 0.69, 0.84, 0.83; plain depth 58.2, 54.0, 55.1, 54.1, 51.7; cache restore about 2 ms; edit TTFT 4.8 s to 1.7 s: results/reference/strix-halo/BENCHMARKS.md.
- Machine (128 GB, gfx1151, iGPU plus NPU), gufo engine, UD-Q4_K_XL plus Q8_0 MTP, not measured by this repo's scripts, method differences and not-comparable notice: results/reference/strix-halo/SOURCE.md. Needle, perplexity and task scores not measured: results/reference/strix-halo/QUALITY.md.

### Strix Halo assisted bench

- All eight wall times, deliverable flags (six yes, 04 and 08 no), per-task problems, the coordinator interventions, the transcription deviations and the showcase-video attribution: results/reference/strix-halo-tasks/RESULTS.md and results/reference/strix-halo-tasks/SUMMARY.md. The plain statements (coordinator intervened, nothing produced for Unity and OpenSCAD, not comparable to autonomous runs) are stated in both files.

### Iteration plan, in progress and planned machines

- Wording ladder L0 to L4, eight environments, formats F3D, BL, UN, GD: prompts/LIBRARY.md and prompts/LADDER.md. Iterations 1 to 4 planned with no runs started: experiments/ITERATIONS.md (status lines and empty result rows).
- Runs log page exists as docs/runs.html and is described in docs/RUNS-LOG.md; hosted page is docs/index.html. Neither is linked from the hosted page (checked links in docs/index.html), so the README says in progress, not live.
- RX 7900 XT planned with no engine or quantisation: HANDOFF.md (Strix Halo and RX 7900 XT dispatch still open). No autonomous Strix Halo task runs yet: results/reference/strix-halo/SOURCE.md (no coding-task runs exist).

### Machines table and limits

- Engines and quantisations per machine: results/speed.md and results/runs-high.md for single R9700, results/optimizations/NOTES.md for two R9700, results/reference/strix-halo/SOURCE.md and results/reference/strix-halo/BENCHMARKS.md for Strix Halo, HANDOFF.md for RX 7900 XT planned.
- Limits (n=1, checkers, differing runtimes, assisted exclusion, client-side speed): results/runs-high.md, results/byeye.md, results/optimizations/NOTES.md, results/radiance/ACTIVITY.md, HANDOFF.md and results/reference/strix-halo-tasks/SUMMARY.md.

## Left out for lack of a file

- Screenshot-viewed counts for three of the five Radiance runs (lighthouse, voxel, movie): results/optimizations/NOTES.md states only the showpiece and cottage counts, and the evidence meta files do not state screenshot counts; the README says not stated in evidence rather than guessing.
- A by-eye note for the new Unity run: results/byeye.md has no row for it, so the README says pending in effect (no row) and quotes the run README instead.
- Any RX 7900 XT number: no file in this folder states one.
- A live link to the runs log page: docs/index.html does not link docs/runs.html, so no live claim is made.

