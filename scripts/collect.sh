#!/usr/bin/env bash
# Summarise finished Qwen4 runs: wall, how it ended, checker, profile. Usage: collect.sh [label-prefix=q4-]
# Env: INKLING_REPO (checkout of the Inkling repo for the harness, default $HOME/models/inkling-2-mini-3d-coder).
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"
HARNESS="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
if [ ! -f "$HARNESS/bench-suite-local/run_pi.sh" ]; then
  echo "ERROR: harness not found at $HARNESS/bench-suite-local/run_pi.sh - set INKLING_REPO to a checkout of the Inkling repo (https://github.com/boxwrench/inkling-2-mini-wrench)" >&2
  exit 1
fi
for d in "$Q4_HOME"/results/runs/${1:-q4-}*; do
  [ -d "$d" ] || continue
  a=$(ls -d "$d"/*/ 2>/dev/null | head -1); [ -n "$a" ] || continue
  j="$a/run.json"; [ -f "$j" ] || { echo "== $(basename $d): running or no run.json"; continue; }
  echo "== $(basename $d)"
  python3 -c "import json;j=json.load(open('$j'));print('  wall',j['wall_s'],'s timed_out',j['timed_out'],'effort',j['effort'])"
  for f in "$a"/scene_checker.log "$a"/lighthouse_checker.log; do [ -f "$f" ] && echo "  $(grep -E '^(scene|lighthouse)-check:' $f | tail -1) | fails: $(grep -E ': fail' $f | tr -d ' ' | tr '\n' ' ') | $(grep 'frame time' $f)"; done
  python3 "$HARNESS/bench-suite-local/tools/run-profile.py" "$a" | sed -n 3,4p
  tail -n1 "$a"/budget.log 2>/dev/null | sed 's/^/  last budget line: /' | cut -c1-110
  echo "  extra html: $(find "$a" -name '*.html' -not -path '*/vendor/*' | wc -l)"
done
