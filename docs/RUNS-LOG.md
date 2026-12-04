# Runs log — how it works

`docs/runs.html` is generated from the evidence folders. It is **not** hand-edited;
run `python3 scripts/build-runs-log.py` to regenerate it after a run, a note, or a poster is added.

## Styling

The page embeds its CSS inline in a `<style>` block so it is self-contained
with no external requests. `docs/runs.css` is a byte-for-byte copy of that
embedded stylesheet for reference/reuse; the page does not link to it.
Light/dark mode follows `prefers-color-scheme`; a phone-width media query wraps
cards and shrinks the number table. Filters are four `<select>` elements plus a
tiny inline `<script>` that shows/hides cards by `data-task`, `data-engine`,
`data-effort` and `data-outcome`. No external scripts, fonts or images are loaded.

## Which field comes from which file

All paths are relative to the repo root. Missing means `n/a` (never invented).

| Page field | Source |
|---|---|
| Label | folder name under `results/evidence/` |
| Task | `run.json` `arm` via a fixed map (`lighthouse` → Lighthouse, `shader_cottage` → Shader cottage, `shader_space` → Shader space, `pagoda_showpiece` → Dusk showpiece, `voxel_vision` → Voxel pagoda, `pymovie` → PyMovie (2D film), `pymovie3d` → 3D film (Blender/Cycles), `bl_t3` → Blender tour, `gd_t3` → Godot pagoda, `unity_pagoda` → Unity pagoda); otherwise raw `arm` |
| Engine, GPUs, Model, model/tool time, tokens, turns, decode tok/s, render, prompt | `results/evidence/<label>/meta.json` for that run. Fallback: `docs/assets/qwen4/meta-film3d.json` only for `q4-film3d-S4r-high` when its `label` matches. Otherwise `n/a`. Fields used: `engine`, `gpus`, `model`, `model_s`, `tool_s`, `tokens`, `turns`, `decode_tok_s`, `render`, `prompt` |
| Reasoning effort | `run.json` `effort`, else `meta.json` `effort`, else `n/a` |
| Wall time | `meta.json` `wall_s` formatted with minutes, else `run.json` `wall_s`, else `n/a` |
| Checker | scan of `results/evidence/<label>/*.log` for `scene-check: PASS/FAIL n/n`, `lighthouse-check: PASS/FAIL n/n`, `pymovie3d-check: PASS/FAIL n/n`, `unity-check: …`, and bare `n/n passed` (dropped when a specific check already names the count). Joined with `; `; else `n/a` |
| How it ended | `run.json` `timed_out` + `exit`: `timed_out=true` → hit the cap; `exit != 0` → failed; otherwise finished by itself |
| Finished (used for sorting) | `run.json` `end` epoch, shown UTC, newest first |
| Budget at end | last `percent_used` in `results/evidence/<label>/budget.log`, else `n/a` |
| Prompt text | `meta.json` `prompt` (verbatim, in a collapsed `<details>`), else `n/a` |
| Poster image | `docs/assets/runs/<label>/poster.jpg` if it exists; else the `docs/assets/qwen4/*.jpg` entry in `ASSET_MAP` in `scripts/build-runs-log.py` if that file exists; else no image |
| Video / live links | `docs/assets/runs/<label>/video.mp4` if it exists; `docs/assets/qwen4/*.mp4` entries in `ASSET_MAP`; live page `docs/assets/live/<slug>/index.html` from `ASSET_MAP`; plus `results/evidence/<label>/index.html` as a relative `../results/evidence/<label>/index.html` link when it exists. Only existing files get a link |
| By-eye note | `results/byeye.md`: the table row whose cells contain the label in backticks (`` `q4-…` ``). Note = “What the picture shows” + “Weak/missing”. No row → `by-eye note pending`. Runs without a note are shown anyway |

`results/briefs/*.txt` are not used as a prompt fallback: they are recipe files
(`coast-*`, `space-F3D-*`), not per-label prompts, and copying one to a run would
invent data. `budget.log`, `index.html` and saved frames are evidence only;
frames are not shown except through poster/live links.

Sort is numeric `end` descending; runs without an `end` sort last.

## How to add a by-eye note

1. Add a row to `results/byeye.md` tables with the label in backticks, e.g.
   `| Task (`q4-…-high`) | What the picture shows | Weak/missing |`.
2. Re-run `python3 scripts/build-runs-log.py` and commit `docs/runs.html`
   (plus the `results/byeye.md` change).

## How to add a poster or video

- Preferred per-run location: `docs/assets/runs/<label>/poster.jpg` and
  `docs/assets/runs/<label>/video.mp4`. After copying them, re-run
  `python3 scripts/build-runs-log.py`.
- For the older runs whose media already lives in `docs/assets/qwen4/` and
  `docs/assets/live/`, add an entry to `ASSET_MAP` in `scripts/build-runs-log.py`
  and re-run the build. Links are emitted only when the file exists.

## Helper

`scripts/publish-run.sh <label> [--video <mp4>] [--poster <png>] [--no-push]`
exports evidence, builds `meta.json` if missing, copies video/poster into
`docs/assets/runs/<label>/`, rebuilds the log, stages only those paths,
commits and pushes (unless `--no-push`). See the script header for defaults
and the staged-files guard.
