#!/usr/bin/env bash
# Desert wording ladder (replaces the six-environment sweep): L0 is already running as
# q4rad-iter5-desert-F3D-L0-S4r-high; this waits for it, then runs L1 (Q1) and L2 (C1+ENV).
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; PORT="${Q4_PORT:-8000}"
while pgrep -f "[r]un-qwen4-bench.sh q4rad-iter5-desert-F3D-L0" >/dev/null; do sleep 30; done
echo "=== L0 finished $(date +%T) ==="
for rung in "L1 Q1" "L2 C1-ENV"; do
  set -- $rung; label="q4rad-iter5-desert-F3D-$1-S4r-high"; brief="$Q4_HOME/results/briefs/desert-F3D-$2.txt"
  echo "=== $label ==="
  BRIEF_FILE="$brief" Q4_EXTERNAL=1 Q4_PORT="$PORT" Q4_API_KEY="$Q4_API_KEY" bash "$Q4_HOME/scripts/run-qwen4-bench.sh" "$label" film_env S4r high 7200
  echo "=== $label exit $? ==="
done
echo "=== DESERT LADDER done ==="
