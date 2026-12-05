#!/usr/bin/env bash
# Publish finished voxel8 worlds: evidence + meta + 16 s video. Idempotent (FORCE=1 re-records).
# Then: python3 scripts/build-site.py && python3 scripts/build-runs-log.py
set -u
Q4="$(cd "$(dirname "$0")/.." && pwd)"
WORLDS="${*:-medieval-castle mediterranean-harbor floating-sky-island pirate-cove jungle-temple treehouse-village cyberpunk-alley alpine-village}"
for w in $WORLDS; do
  label="q4rad-voxel8-$w-S4r-high"; arm="$Q4/results/runs/$label/voxel8"; ev="$Q4/results/evidence/$label"
  [ -f "$arm/run.json" ] || { echo "$label: not finished (no run.json), skipped"; continue; }
  mkdir -p "$ev"
  for f in run.json voxel8_checker.log lighthouse_checks.json budget.log index.html scene_frame_5s.png scene_frame_30s.png scene_frame_60s.png scene_frame_6s.png; do [ -f "$arm/$f" ] && cp "$arm/$f" "$ev/"; done
  [ -f "$ev/meta.json" ] || python3 "$Q4/scripts/overlay-meta.py" "$label" --model "Qwen4-35B-A3B" --engine "Radiance 2.5.0, iq8r int8 + DFlash2" --gpus "2x R9700 (tp 2)" --render "n/a" --wording S4r --out "results/evidence/$label/meta.json"
  if [ -f "$ev/video.mp4" ] && [ "${FORCE:-0}" != 1 ]; then echo "$label: video exists"; continue; fi
  SECS=16 FPS=30 SIZE=1280x720 bash "$Q4/scripts/record-evidence-videos.sh" "$label"
  ffprobe -v error -show_entries stream=codec_name,pix_fmt,duration -of csv=p=0 "$ev/video.mp4" 2>&1 | head -2
done
