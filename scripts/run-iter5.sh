#!/usr/bin/env bash
# Iteration 5: one 3D film (F3D, L0 base brief) per remaining environment, Radiance, high, cap 7200 s.
# Usage: Q4_API_KEY=... bash scripts/run-iter5.sh [env ...]
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; PORT="${Q4_PORT:-8000}"
ENVS="${*:-desert arctic tank reef deepsea valley}"
curl -s -m 3 -H "Authorization: Bearer ${Q4_API_KEY:-}" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { echo "ERROR: Radiance not reachable/authorised on $PORT" >&2; exit 1; }
for e in $ENVS; do
  label="q4rad-iter5-$e-F3D-L0-S4r-high"; brief="$Q4_HOME/results/briefs/$e-F3D-base.txt"
  [ -f "$brief" ] || { echo "missing $brief" >&2; continue; }
  echo "=== $label ==="
  BRIEF_FILE="$brief" Q4_EXTERNAL=1 Q4_PORT="$PORT" Q4_API_KEY="$Q4_API_KEY" bash "$Q4_HOME/scripts/run-qwen4-bench.sh" "$label" film_env S4r high 7200
  echo "=== $label exit $? ==="
done
echo "=== ITER5 done ==="
