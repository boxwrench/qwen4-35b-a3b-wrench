#!/usr/bin/env bash
# Serve Qwen4-35B-A3B (Q4_K_M GGUF) with the upstream llama.cpp build (Vulkan) on one R9700.
# Env: Q4_DEVICE (default Vulkan1), Q4_PORT (default 18497), Q4_CTX (default 131072),
#      Q4_UB / Q4_B (micro-batch / batch, default 2048 / 4096: borrowed from the R9700 llama.cpp tuning thread, about +16% prefill on Qwen4, see results/optimizations/NOTES.md),
#      Q4_MTP=1 adds the MTP speculative head, Q4_EFFORT (server default reasoning effort, default high),
#      Q4_MODEL_DIR (weights directory, default repo root), LLAMA_BIN (llama.cpp build/bin directory,
#      default /ai/github/llama.cpp-qwen4/build/bin).
# Run it under systemd-run (see start-qwen4.sh) so benches survive the terminal.
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"
LLAMA_BIN="${LLAMA_BIN:-/ai/github/llama.cpp-qwen4/build/bin}"
M="${Q4_MODEL_DIR:-$Q4_HOME}"
BIN="$LLAMA_BIN/llama-server"
DEV="${Q4_DEVICE:-Vulkan1}"; PORT="${Q4_PORT:-18497}"; CTX="${Q4_CTX:-131072}"; EFF="${Q4_EFFORT:-high}"
args=( -m "$M/Qwen4-35B-A3B-Q4_K_M.gguf" --device "$DEV" -ngl 99 -c "$CTX" -fa on --jinja
       --host 127.0.0.1 --port "$PORT" -np 1 --cache-reuse 256 -ub "${Q4_UB:-2048}" -b "${Q4_B:-4096}"
       --temp 1.0 --top-p 0.95 --top-k 20 --reasoning-effort "$EFF" )
[ -f "$M/mmproj-Qwen4-35B-A3B-BF16.gguf" ] && args+=( --mmproj "$M/mmproj-Qwen4-35B-A3B-BF16.gguf" )
[ "${Q4_MTP:-0}" = 1 ] && args+=( --spec-type draft-mtp --spec-draft-n-max 3 -md "$M/mtp-Qwen4-35B-A3B-Q4_K_M.gguf" )
exec "$BIN" "${args[@]}"
