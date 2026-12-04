#!/usr/bin/env bash
# Record a controlled-clock video for each run label given (three.js pages) and drop it into results/evidence/<label>/video.mp4 with a poster.
# usage: record-evidence-videos.sh <label>... ; env SECS (default 20) FPS (24) SIZE (1280x720)
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; H="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
for l in "$@"; do
  d=$(ls -d "$Q"/results/runs/$l/*/ | head -1); t=$(mktemp -d)
  page=""; for c in index.html lighthouse.html pagoda.html; do [ -f "$d/$c" ] && { page="$c"; break; }; done
  [ -z "$page" ] && { echo "$l: no page"; continue; }
  cp -r "$d"/. "$t"/ 2>/dev/null; [ "$page" != index.html ] && cp "$t/$page" "$t/index.html"
  [ -d "$t/vendor" ] || cp -r "$Q/docs/assets/live-evidence/q4rad-showpiece-S4r-high/vendor" "$t/vendor"
  out="$Q/results/evidence/$l"; mkdir -p "$out"
  echo "$l start $(date +%T)"
  python3 "$H/bench-suite-local/tools/page-video.py" "$t" "$out/video.mp4" "${SECS:-20}" "${FPS:-24}" "${SIZE:-1280x720}" 2>&1 | tail -2
  [ -s "$out/video.mp4" ] && ffmpeg -v error -y -ss 8 -i "$out/video.mp4" -frames:v 1 -q:v 3 "$out/video-poster.jpg"
  echo "$l done $(date +%T) $(ls -la "$out/video.mp4" 2>/dev/null | awk '{print $5}')"
  rm -rf "$t"
done
