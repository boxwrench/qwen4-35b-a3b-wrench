#!/usr/bin/env bash
# Run the 8-World Voxel Art Benchmark, one run per world, on Radiance.
# Each world goes through scripts/run-qwen4-bench.sh (arm voxel8, variant
# S4r, high effort, cap 1800) with WORLD and VOXEL8_PROMPT_FILE set for
# the voxel8 arm (see ember/run_pi.voxel8.patch). After the runs the
# harness records a 16 s, 30 fps, 1280x720 video per world, exports
# evidence, builds meta.json files and the 4x2 contact sheet.
# The Radiance server must already be running; this script never
# starts or stops it. A missing server stops the run with a clear
# message before any world starts.
# Usage: bash scripts/run-voxel8.sh   (set Q4_API_KEY in the environment)
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${Q4_PORT:-8000}"
Q4_API_KEY="${Q4_API_KEY:-${RADIANCE_API_KEY:-}}"
export Q4_API_KEY
WORLDS="medieval-castle mediterranean-harbor floating-sky-island pirate-cove jungle-temple treehouse-village cyberpunk-alley alpine-village"
HARNESS="${INKLING_REPO:-$Q4_HOME/../inkling-2-mini-3d-coder}"
if [ ! -f "$HARNESS/bench-suite-local/run_pi.sh" ]; then
  echo "ERROR: harness not found at $HARNESS/bench-suite-local/run_pi.sh - set INKLING_REPO to a checkout of the Inkling repo" >&2
  exit 1
fi
if ! grep -q "voxel8" "$HARNESS/bench-suite-local/run_pi.sh"; then
  echo "ERROR: the voxel8 arm is not in bench-suite-local/run_pi.sh." >&2
  echo "Apply the patch first (relative to the Qwen repo root):" >&2
  echo "  cd ../inkling-2-mini-3d-coder && patch -p1 < ../qwen4-35b-a3b/ember/run_pi.voxel8.patch" >&2
  exit 1
fi
if ! curl -s -m 3 -H "Authorization: Bearer $Q4_API_KEY" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen; then
  echo "ERROR: Radiance server not reachable at http://127.0.0.1:$PORT/v1/models." >&2
  echo "Start the Radiance server first, then re-run this script. This script never starts or stops Radiance itself." >&2
  exit 1
fi
if [ -z "$Q4_API_KEY" ]; then
  echo "NOTE: Q4_API_KEY is not set in the environment; continuing (Radiance may reject the runs)." >&2
fi
LABELS=()
for world in $WORLDS; do
  label="q4rad-voxel8-$world-S4r-high"
  LABELS+=("$label")
  prompt_file="$Q4_HOME/prompts/base/voxel8-$world.txt"
  if [ ! -f "$prompt_file" ]; then
    echo "ERROR: missing prompt file $prompt_file" >&2
    exit 1
  fi
  echo "=== $label WORLD=$world ==="
  if [ "${DRY_RUN:-0}" = 1 ]; then
    echo "DRY: WORLD=$world VOXEL8_PROMPT_FILE=$prompt_file bash scripts/run-qwen4-bench.sh $label voxel8 S4r high 1800"
    continue
  fi
  WORLD="$world" VOXEL8_PROMPT_FILE="$prompt_file" Q4_EXTERNAL=1 Q4_PORT="$PORT" Q4_API_KEY="$Q4_API_KEY" \
    bash "$Q4_HOME/scripts/run-qwen4-bench.sh" "$label" voxel8 S4r high 1800
  echo "=== $label exit $? ==="
done
if [ "${DRY_RUN:-0}" = 1 ]; then
  echo "=== VOXEL8 dry run ==="
  exit 0
fi
echo "=== recording 16s 30fps videos ==="
SECS=16 FPS=30 SIZE=1280x720 bash "$Q4_HOME/scripts/record-evidence-videos.sh" "${LABELS[@]}"
echo "=== exporting evidence ==="
bash "$Q4_HOME/scripts/export-evidence.sh"
for label in "${LABELS[@]}"; do
  evidence="$Q4_HOME/results/evidence/$label"
  arm_dir="$(ls -d "$Q4_HOME/results/runs/$label"/*/ 2>/dev/null | head -1)"
  if [ -z "$arm_dir" ]; then
    echo "$label: no run dir (no run)"
    continue
  fi
  mkdir -p "$evidence"
  for f in voxel8_checker.log lighthouse_checks.json scene_checker.log budget.log index.html scene_frame_5s.png scene_frame_30s.png scene_frame_60s.png scene_frame_6s.png; do
    if [ -f "$arm_dir/$f" ]; then cp "$arm_dir/$f" "$evidence/"; fi
  done
  if [ ! -f "$evidence/meta.json" ]; then
    python3 "$Q4_HOME/scripts/overlay-meta.py" "$label" --model "Qwen4-35B-A3B" --engine "Radiance 2.5.0, iq8r int8 + DFlash2" --gpus "2x R9700 (tp 2)" --render "n/a" --wording S4r --out "results/evidence/$label/meta.json"
  fi
done
echo "=== building contact sheet ==="
python3 "$Q4_HOME/scripts/build-voxel8-sheet.py"
echo "=== VOXEL8 done ==="
