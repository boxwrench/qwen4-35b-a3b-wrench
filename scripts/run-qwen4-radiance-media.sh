#!/usr/bin/env bash
# After the Radiance quality batch: the Python 2D movie on Radiance (for a clean timing comparison with the llama.cpp run: 421 s),
# then re-measure speed at high reasoning on real code generation. Waits for the batch log to say it is done.
set -u
cd "$(dirname "$0")/.."
until grep -q "radiance batch done" results/logs-radiance-batch.log 2>/dev/null; do sleep 20; done
set -a; . radiance-compose/.env; set +a
export Q4_PORT=8000 Q4_EXTERNAL=1 Q4_API_KEY="$RADIANCE_API_KEY"
bash scripts/run-qwen4-bench.sh q4rad-pymovie-S4r-high pymovie S4r high 5400
export API_KEY="$RADIANCE_API_KEY" EFFORT=high TASK=code MAXTOK=600 TEMP=1.0
python3 scripts/depth-curve.py 8000 qwen4-35b-a3b radiance-code-high 100,100,8000,32000 > results/depth-curve-radiance-code-high.jsonl 2>&1
echo "=== radiance media done ==="
