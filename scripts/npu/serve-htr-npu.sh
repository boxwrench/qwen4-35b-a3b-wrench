#!/usr/bin/env bash
# Serve the NPU Qwen on 127.0.0.1:8102 only (upstream script binds 0.0.0.0). Same env as upstream serve-qwen4-8102.sh.
D=$HOME/Desktop/htr-npu; cd "$D/server"
export ROCR_VISIBLE_DEVICES="" HIP_VISIBLE_DEVICES="" CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=${OMP_NUM_THREADS:-16} OMP_PROC_BIND=close OMP_PLACES=cores \
  GOMP_SPINCOUNT=300000 OPENBLAS_NUM_THREADS=1 PLE_GATHER_NOWAIT_MAX=256 PLE_GATHER_SPIN_ITERS=0 PLE_GATHER_MAX_THREADS=16 HTR_PLE_ROW_CACHE_BYTES=2147483648
exec "$D/.venv/bin/python" -u src/qwen4_server.py --host 127.0.0.1 --port 8102 --model-dir "$D/models/Qwen4-35B-A3B-HTR-SO4" --repo-root "$D/server" \
  --max-seq "${MAX_SEQ:-131072}" --max-batch "${MAX_BATCH:-2}" --ple-cache-mb 2048 --prefix-cache-mb 3072 --lm-mode 2 "$@"
