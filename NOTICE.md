# Notice

This repo is the standalone Qwen4 bench split out of the Inkling repo. It is not affiliated with the Qwen team or Alibaba.

## What is included

- Bench scripts and configs under `scripts/` and `configs/`.
- Measured results under `results/` (speed, task runs, by-eye notes, setup log) and the docs in this repo.
- Generated pages and stills under `docs/assets/live/` and `docs/assets/qwen4/`.

## What is not included

- No model weights, no GGUF files and no mmproj files. The Qwen4-35B-A3B weights are Apache-2.0 from the Qwen team and are not distributed here.
- No third-party binaries. The benchmark harness (pi launcher, tools, checker, budget-clock extension, Loom launchers) stays in the Inkling repo checkout, found through `INKLING_REPO`.
- No Inkling code. Inkling 2 Mini 3D Coder runs are the comparison target only; their numbers are quoted from the ledger rows cited in [results/runs-low.md](results/runs-low.md).

## Third-party material in this repo

The three.js r160 core module and addons under `docs/assets/live/` are MIT-licensed three.js files copied as is. Their licence is kept in `docs/assets/live/THREE-LICENSE.txt` (created alongside this notice).

## Licence split

- Code (scripts, configs and the generated pages under `docs/assets/live/`): Apache-2.0, see `LICENSE`.
- Docs and results: CC BY 4.0, see `LICENSE-docs`.

## Provenance of the numbers

Every number in this repo comes from a file in this folder and names that file next to it:

- Speed (decode, cold TTFT, prefill): `results/speed.md`, raw `results/depth-curve-qwen4.jsonl` and `results/depth-curve-inkling.jsonl`, cross-check `results/llama-bench-vulkan0.md`.
- Task wall times, caps, stop percentages and checker counts: `results/runs-low.md`.
- By-eye notes from real screenshots: `results/byeye.md`.
- Setup, smoke test and harness wiring: `results/setup-log.md`.
- Model facts and the Inkling single reference numbers: `FACTS.md`.

One run per cell (n=1). Inkling runs on a hand-tuned runtime (Loom) in its own quantisation; Qwen runs through llama.cpp Vulkan in a standard Q4_K_M GGUF, so speed differences mix runtime and model and quality differences mix model and quantisation.
