#!/usr/bin/env bash
# Same tasks as the llama.cpp runs, against the Radiance server (iq8r + DFlash2, both GPUs) on port 8000. One run at a time.
# Needs radiance-compose/.env (API key) and the container up: cd radiance-compose && docker compose -f tp2.yaml up -d
set -u
cd "$(dirname "$0")/.."
set -a; . radiance-compose/.env; set +a
export Q4_PORT=8000 Q4_EXTERNAL=1 Q4_API_KEY="$RADIANCE_API_KEY"
R=scripts/run-qwen4-bench.sh
bash $R q4rad-showpiece-S4r-high pagoda_showpiece S4r high 3600
bash $R q4rad-voxel-vision-S4r-high voxel_vision S4r high 2700
bash $R q4rad-shader-cottage-S4r-high shader_cottage S4r high 1800
bash $R q4rad-lighthouse-S4r-high lighthouse S4r high 1800
echo "=== radiance batch done ==="
