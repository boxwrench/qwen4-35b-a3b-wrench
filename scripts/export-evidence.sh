#!/usr/bin/env bash
# Copy the small evidence files of every finished Qwen4 run into results/evidence/<label>/ (the full run folders are git-ignored).
# Looks in results/runs/<label>/<arm>/ (this repo) and, for the first batch that ran from the Inkling checkout, in
# $INKLING_REPO/bench-runs/capability/<label>/<arm>/. Copies run.json, checker logs, budget.log, index.html, the saved checker frames.
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; HARNESS="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
mkdir -p "$Q4_HOME/results/evidence"
for root in "$Q4_HOME/results/runs" "$HARNESS/bench-runs/capability"; do
  for d in "$root"/q4-*/; do
    [ -d "$d" ] || continue; label=$(basename "$d"); arm=$(ls -d "$d"*/ 2>/dev/null | head -1); [ -n "$arm" ] && [ -f "$arm/run.json" ] || continue
    out="$Q4_HOME/results/evidence/$label"; mkdir -p "$out"
    for f in run.json scene_checker.log lighthouse_checker.log lighthouse_checks.json budget.log index.html scene_frame_5s.png scene_frame_30s.png lighthouse_frame_5s.png lighthouse_frame_120s.png; do [ -f "$arm/$f" ] && cp "$arm/$f" "$out/"; done
  done
done
echo "evidence: $(ls "$Q4_HOME/results/evidence" | wc -l) runs"
