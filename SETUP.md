# Qwen4-35B-A3B standalone repo — setup

Standalone repo: https://github.com/boxwrench/qwen4-35b-a3b-wrench (page https://boxwrench.github.io/qwen4-35b-a3b-wrench/).
This folder was split out of the Inkling repo https://github.com/boxwrench/inkling-2-mini-wrench (page https://boxwrench.github.io/inkling-2-mini-wrench/).
Old paths with the `qwen4/` prefix are now the repo root: `qwen4/results/x` is `results/x`, `qwen4/scripts/x` is `scripts/x`.

## What is NOT included

- Weights (the GGUF files). They sit in the repo root and are git-ignored.
- The benchmark harness. The harness (the pi launcher `run_pi.sh`, `tools/`, the checker, the budget-clock extension, the Loom launchers) stays in the Inkling repo checkout.

## Prerequisites

- A checkout of the Inkling repo for the harness. Found through `INKLING_REPO` (default `$HOME/models/inkling-2-mini-3d-coder`). The scripts check that `$HARNESS/bench-suite-local/run_pi.sh` exists and stop with an error naming `INKLING_REPO` if it does not.
- pi 1.7.0 as installed in that harness checkout (`tools/pi-1.7.0/node_modules/.bin/pi`).
- An upstream llama.cpp Vulkan build. Default `LLAMA_BIN` is `/ai/github/llama.cpp-qwen4/build/bin` (override with the `LLAMA_BIN` env var). The server binary is `llama-server` inside it. See `results/setup-log.md` for the recorded build (`-DGGML_VULKAN=ON`, Release, detached HEAD `59b71652`).
- The GGUF files from `ggml-org/Qwen4-35B-A3B-GGUF`. Names and sizes are in `FACTS.md` and `results/setup-log.md`:
  - `Qwen4-35B-A3B-Q4_K_M.gguf` (36,007,915,136 bytes in `results/setup-log.md`; 36.0 GB on disk in `FACTS.md`)
  - `mtp-Qwen4-35B-A3B-Q4_K_M.gguf` (1.29 GB in `results/setup-log.md`; 1.3 GB in `FACTS.md`)
  - `mmproj-Qwen4-35B-A3B-BF16.gguf` (0.90 GB in `results/setup-log.md`)

Run outputs land under the repo root: `results/runs/<label>` (instead of the old `bench-runs/capability`), work dirs `results/pi-iso-<label>`, per-run agent homes `results/agents/<label>`, logs `results/logs`. `run_pi.sh` in the harness is called with `ISO_BASE` and `OUT` set to those, and `PI_BIN`/`PI_EXT`/budget-extension paths taken from `$HARNESS`.

Caveat: results are n=1, and model, runtime and quantisation all differ from the Inkling runs (Inkling on Loom in its own quantisation, Qwen through llama.cpp Vulkan in Q4_K_M). See `FACTS.md`.

## Commands, in order

All commands run from the repo root.

Start the server:

```bash
bash scripts/start-qwen4.sh
```

(not run in this session)

Smoke test:

```bash
python3 scripts/smoke.py 18497 100000 > results/smoke-1.jsonl
```

(not run in this session)

Depth curve:

```bash
python3 scripts/depth-curve.py 18497 qwen4-35b-a3b qwen4
```

(not run in this session)

One bench run:

```bash
bash scripts/run-qwen4-bench.sh q4-lighthouse-S4r-low lighthouse S4r low 1200
```

(not run in this session)

Batches:

```bash
bash scripts/run-qwen4-batch1.sh A
bash scripts/run-qwen4-batch1.sh B
bash scripts/run-qwen4-batch2.sh
```

(not run in this session)

Collect:

```bash
bash scripts/collect.sh
```

(not run in this session)

## Environment variables

- `INKLING_REPO` — checkout of the Inkling repo for the harness. Default `$HOME/models/inkling-2-mini-3d-coder`. Used by `scripts/run-qwen4-bench.sh`, `scripts/collect.sh`, `scripts/start-loom-bench2.sh`.
- `Q4_MODEL_DIR` — weights directory. Default is the repo root. Used by `scripts/run-qwen4-server.sh`.
- `LLAMA_BIN` — llama.cpp `build/bin` directory. Default `/ai/github/llama.cpp-qwen4/build/bin`. Used by `scripts/run-qwen4-server.sh` (forwarded by `scripts/start-qwen4.sh`).
- `Q4_PORT` — server port. Default 18497. Chain B uses 18498.
- `Q4_DEVICE` — llama.cpp device. Default Vulkan1. Chain B uses Vulkan0.
- `Q4_UNIT` — systemd unit name. Default `qwen4-bench`. Chain B uses `qwen4-bench2`.
- `Q4_CTX` — server context. Default 131072.
- `Q4_MTP` — set to 1 to enable the MTP speculative head.
- `Q4_EFFORT` — server default reasoning effort. Default low.
- `DRY_RUN` — set to 1 to print the bench plan and start nothing.

Variants are unchanged: S0, S1, S2, S4r, S4v2. Arms, caps and efforts, the batch1/batch2 chains, ports 18497 and 18498, and unit names are unchanged.
