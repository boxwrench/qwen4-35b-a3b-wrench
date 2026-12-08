#!/usr/bin/env bash
# Set up HTR-XDNA2 server (Qwen4-35B-A3B on the Strix Halo NPU, zero GPU) in its own folder on the Strix Halo box (owner 2026-12-07:
# "yeah lets try, i know the guy"). Separate venv; does not touch ~/Desktop/qwen-ultra or the qwen-ultra service.
# Pinned: server 8f966ff, hrx-system v0.3.0 headers (matches hrx-loom 0.3.0), model hstolte/Qwen4-35B-A3B-HTR-SO4 bb0a877ae7.
set -euo pipefail
D=$HOME/Desktop/htr-npu; mkdir -p "$D"; cd "$D"; log(){ echo "[$(date +%T)] $*"; }
[ -d server ] || { log "clone server"; git clone -q https://github.com/HawgAuto/HTR-XDNA2-server-.git server; }
git -C server checkout -q 8f966ff
[ -d hrx-system ] || { log "sparse clone hrx-system v0.3.0 runtime headers"; git clone -q --depth 1 --branch v0.3.0 --filter=blob:none --sparse https://github.com/ROCm/hrx-system.git hrx-system; git -C hrx-system sparse-checkout set runtime/src; }
test -f hrx-system/runtime/src/iree/hal/api.h
[ -x .venv/bin/python ] || { log "venv"; python3 -m venv .venv; }
.venv/bin/pip -q install --upgrade pip
.venv/bin/pip -q install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip -q install -r server/requirements.txt 'hrx-loom==0.3.0' 'huggingface_hub[cli]'
LIB=$(find "$D/.venv" -name libiree.so | head -1); log "libiree: $LIB"
.venv/bin/pip freeze > pip-freeze.txt
log "download model (~58 GB)"
.venv/bin/hf download hstolte/Qwen4-35B-A3B-HTR-SO4 --revision bb0a877ae7 --local-dir "$D/models/Qwen4-35B-A3B-HTR-SO4" > download.log 2>&1
log "build"
cd server; PATH="$D/.venv/bin:$PATH" IREE_HEADERS_DIR="$D/hrx-system/runtime/src" LIBIREE_PATH="$LIB" bash scripts/build_hal.sh
PATH="$D/.venv/bin:$PATH" bash scripts/build_qwen4.sh
log "SETUP DONE"
