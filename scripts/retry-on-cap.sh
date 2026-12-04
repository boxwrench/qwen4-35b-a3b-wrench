#!/usr/bin/env bash
# Wait for a bench run to finish; if it hit its time cap, run it once more with the stop-fix wording (variant S4v2: floor2 status
# lines plus the "how to finish" AGENTS.md text). Usage: retry-on-cap.sh <label> <arm> <cap_s> <port> <unit> <device>
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"
label=$1; arm=$2; cap=$3; port=$4; unit=$5; dev=$6
until [ -f "$Q4_HOME/results/logs/$label.done" ]; do sleep 20; done
rj="$Q4_HOME/results/runs/$label/$arm/run.json"
to=$(python3 -c "import json;print(json.load(open('$rj')).get('timed_out'))" 2>/dev/null)
echo "$(date +%T) $label timed_out=$to"
if [ "$to" = "True" ]; then
  Q4_PORT=$port Q4_UNIT=$unit Q4_DEVICE=$dev bash "$Q4_HOME/scripts/run-qwen4-bench.sh" "$label-retry-v2" "$arm" S4v2 high "$cap"
  echo "$(date +%T) retry finished"
else
  echo "no retry needed"
fi
