# Experiment protocol

Rules for every run in `experiments/ITERATIONS.md`. Nothing hidden: every
prompt and every variant is stored verbatim.

## One change per iteration

Each iteration changes one thing: one ladder rung, or one factor from
`prompts/LADDER.md` (effort, kit, render budget, temperature, a repeat).
Two changes at once teaches nothing. If a run also changes the environment or
the format, that is the change; hold everything else fixed.

## Prompt is stored verbatim

Every result folder keeps the exact prompt text the model received: the file
in `results/briefs/<env>-<format>-<ids>.txt` produced by
`scripts/make-brief.sh`. The README of each run must point to it. Do not
retype prompts from memory.

## Fixed settings (change only by stating it as the iteration change)

Current setup, from `results/runs-tools.md`, `results/runs-high.md` and
`results/setup-log.md`:

- Model: Qwen4-35B-A3B, served by Radiance (Docker on both R9700 GPUs, model
  id `qwen4-35b-a3b`, port 8000) unless the iteration says llama.cpp.
- Quant or container: int8 W8A8 `.rad` container on Radiance; llama.cpp
  fallback is `Qwen4-35B-A3B-Q4_K_M.gguf` (Q4_K_M) on one R9700.
- Harness: pi 1.7.0, vision on, model id `qwen4-35b-a3b`.
- Effort: high (the Qwen default). Context 131072, maxTokens 32768,
  temperature 1.0 (top_p 0.95, top_k 20) unless the iteration changes it.
- Budget clock: `BUDGET_MODE=floor2`, phases 30/70/90, floor 40, v1 AGENTS.md
  text, variant S4r (scripts/run-qwen4-bench.sh S4r).
- Caps: F3D scripted film 7,200 seconds; BL Blender shot 5,400 seconds.
- GPUs: both R9700 cards (Radiance holds both). CPU renders run inside the
  model run unless the iteration says deferred (`BL_DEFER=1` + render
  queue).

State any change in the iteration header (for example "effort: xhigh").

## What is recorded per run

One row per run in `experiments/ITERATIONS.md`, from the run folder under
`results/runs/<label>/`. Copying from `run.json`, the checker log and
`run-profile.py` is the source; do not invent numbers.

- Label, environment, format, ladder rung, brief file.
- Wall time (seconds), stopped-at percentage, cap hit or ended itself.
- Model time vs tool time: wall split from the run log (model thinking and
  decoding against Blender, checker and render commands). If the split is not
  in the log, write "not in log".
- Output tokens, turns, screenshots viewed.
- Decode tokens per second measured on the client (streaming request, the
  `scripts/depth-curve.py` method), never the server dashboard.
- Render time and engine (for example Cycles CPU, seconds per frame, how
  many frames).
- Checker result (pass count, file named; for F3D the pymovie3d checker, for
  BL the scene check if any).
- By-eye note with frames (see below).
- Overlay data file: the metrics file (for example `metrics_before.prom` /
  `metrics_after.prom` in the film run) and the budget line.
- Failures, cap hits and retries, with the same rows as successes.

## How a by-eye rating is written

By whom: the owner's assistant, from screenshots of the finished output
(checker frames and headless stills), the same method as `results/byeye.md`.
The checker cannot see content, so the by-eye note is the quality record; the
two are never merged into one score.

Format, two columns, never merged:

- What the picture shows (what is in frame, named plainly).
- What is weak or missing (and which frame shows it).

Example: "What the picture shows: a ringed planet with nebula and a small
ship. What is weak: the ship is a dark speck in the wide frame."

## Repeat before calling it a finding

n=1 is a hint until repeated. A result becomes a finding only when the same
prompt and setup has been run twice and the direction repeats. State
"n=1, hint" or "repeated, finding" on every claim.

## Publish failures too

Log cap hits, render crashes, empty or silent outputs, and checker failures
in the same table as successes. A failed run still gets its wall time, its
checker count, and its by-eye note if there is a picture to judge.
