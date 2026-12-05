#!/usr/bin/env bash
# Isometric fish tank (owner request 2026-12-05): one three.js page, Radiance, high, cap 2700 s.
# Uses the voxel8 arm (single-file three.js scene, vendored three.js + addons, generic page checker) with the prompt file below.
# Waits for the desert ladder to finish first.
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; PORT="${Q4_PORT:-8000}"
while pgrep -f "[r]un-desert-ladder.sh" >/dev/null; do sleep 30; done
label="q4rad-fishtank-iso-S4r-high"
echo "=== $label $(date +%T) ==="
WORLD=fish-tank VOXEL8_PROMPT_FILE="$Q4_HOME/prompts/base/fish-tank-iso.txt" Q4_EXTERNAL=1 Q4_PORT="$PORT" Q4_API_KEY="$Q4_API_KEY" \
  bash "$Q4_HOME/scripts/run-qwen4-bench.sh" "$label" voxel8 S4r high 2700
echo "=== $label exit $? $(date +%T) ==="
