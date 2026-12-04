#!/usr/bin/env bash
# Helper for after a run finishes: publish one run to the Runs log.
#
# Usage:
#   scripts/publish-run.sh <label> [--video <mp4>] [--poster <png>] [--no-push]
#
# What it does, in order:
#   1. Runs scripts/export-evidence.sh (refreshes results/evidence/<label>/).
#   2. Builds results/evidence/<label>/meta.json with scripts/overlay-meta.py
#      if that file is missing. Flags from env with defaults noted below.
#   3. Copies --video to docs/assets/runs/<label>/video.mp4 and --poster to
#      docs/assets/runs/<label>/poster.jpg. If only a video is given, the
#      poster is made from the video frame at 40% with ffmpeg.
#   4. Runs python3 scripts/build-runs-log.py (regenerates docs/runs.html).
#   5. Stages exactly the paths for this label (never git add -A, never *.rad,
#      *.gguf or radiance-compose files), commits naming the label, pushes
#      unless --no-push.
#
# Env defaults for overlay-meta.py flags (override before calling):
#   RUN_MODEL  default: Qwen4-35B-A3B
#   RUN_ENGINE default: llama.cpp Vulkan (set RUN_ENGINE for Radiance etc.)
#   RUN_GPUS   default: 1x R9700
#   RUN_RENDER default: n/a
#
# Refuses to run if staged files exist outside the allowed paths.
# Run from the repo root; all paths are relative.
set -uo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <label> [--video <mp4>] [--poster <png>] [--no-push]" >&2
  exit 2
fi
LABEL="$1"; shift
VIDEO=""; POSTER=""; PUSH=1
while [ "$#" -gt 0 ]; do
  case "$1" in
    --video) [ "$#" -ge 2 ] || { echo "--video needs a path" >&2; exit 2; }; VIDEO="$2"; shift 2 ;;
    --poster) [ "$#" -ge 2 ] || { echo "--poster needs a path" >&2; exit 2; }; POSTER="$2"; shift 2 ;;
    --no-push) PUSH=0; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
case "$LABEL" in ""|*/*|*..*) echo "Bad label: $LABEL" >&2; exit 2 ;; esac

RUN_MODEL="${RUN_MODEL:-Qwen4-35B-A3B}"
RUN_ENGINE="${RUN_ENGINE:-llama.cpp Vulkan}"
RUN_GPUS="${RUN_GPUS:-1x R9700}"
RUN_RENDER="${RUN_RENDER:-n/a}"

ALLOWED_EVIDENCE="results/evidence/$LABEL"
ALLOWED_ASSETS="docs/assets/runs/$LABEL"
ALLOWED_HTML="docs/runs.html"
# Extra allowed only if they are touched by this script's flow (log rebuild).
ALLOWED_CSS="docs/runs.css"
ALLOWED_MD="docs/RUNS-LOG.md"

allowed_path() {
  case "$1" in
    "$ALLOWED_EVIDENCE"/*|"$ALLOWED_EVIDENCE"|"$ALLOWED_ASSETS"/*|"$ALLOWED_ASSETS"|"$ALLOWED_HTML"|"$ALLOWED_CSS"|"$ALLOWED_MD") return 0 ;;
    *) return 1 ;;
  esac
}

# Guard: refuse if staged files exist outside the allowed paths.
STAGED="$(git diff --cached --name-only)"
if [ -n "$STAGED" ]; then
  BAD=""
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    if ! allowed_path "$f"; then BAD="$BAD $f"; fi
  done <<< "$STAGED"
  if [ -n "$BAD" ]; then
    echo "Refusing: staged files outside allowed paths:$BAD" >&2
    echo "Allowed: $ALLOWED_EVIDENCE/* $ALLOWED_ASSETS/* $ALLOWED_HTML ($ALLOWED_CSS $ALLOWED_MD)" >&2
    exit 1
  fi
fi

# 1. Export evidence.
./scripts/export-evidence.sh

EVIDENCE_META="$ALLOWED_EVIDENCE/meta.json"
if [ ! -f "$EVIDENCE_META" ]; then
  echo "Building $EVIDENCE_META with overlay-meta.py (model=$RUN_MODEL engine=$RUN_ENGINE gpus=$RUN_GPUS render=$RUN_RENDER)"
  python3 scripts/overlay-meta.py "$LABEL" --model "$RUN_MODEL" --engine "$RUN_ENGINE" --gpus "$RUN_GPUS" --render "$RUN_RENDER" --out "$EVIDENCE_META"
fi

# 3. Copy video/poster into docs/assets/runs/<label>/.
if [ -n "$VIDEO" ] || [ -n "$POSTER" ]; then
  mkdir -p "$ALLOWED_ASSETS"
  if [ -n "$VIDEO" ]; then
    cp "$VIDEO" "$ALLOWED_ASSETS/video.mp4"
  fi
  if [ -n "$POSTER" ]; then
    cp "$POSTER" "$ALLOWED_ASSETS/poster.jpg"
  elif [ -n "$VIDEO" ]; then
    if ! command -v ffmpeg >/dev/null 2>&1; then
      echo "ffmpeg is required to extract the 40% poster from the video" >&2
      exit 1
    fi
    DUR="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO" 2>/dev/null || true)"
    if [ -z "$DUR" ]; then DUR="0"; fi
    SEC="$(python3 -c "print(float('$DUR')*0.4)" 2>/dev/null || echo 0)"
    ffmpeg -y -ss "$SEC" -i "$VIDEO" -vframes 1 -q:v 3 "$ALLOWED_ASSETS/poster.jpg"
  fi
fi

# 4. Rebuild the log.
python3 scripts/build-runs-log.py

# 5. Stage exactly those paths, commit, push.
# Explicit file lists only: evidence dir for this label, assets dir for this
# label, and the generated page. No git add -A.
ADD_TARGETS=""
if [ -d "$ALLOWED_EVIDENCE" ]; then
  ADD_TARGETS="$ADD_TARGETS $ALLOWED_EVIDENCE"
fi
if [ -d "$ALLOWED_ASSETS" ]; then
  ADD_TARGETS="$ADD_TARGETS $ALLOWED_ASSETS"
fi
if [ -f "$ALLOWED_HTML" ]; then
  ADD_TARGETS="$ADD_TARGETS $ALLOWED_HTML"
fi
if [ -z "$ADD_TARGETS" ]; then
  echo "Nothing to stage for $LABEL" >&2
  exit 1
fi
echo "Staging:$ADD_TARGETS"
git add $ADD_TARGETS

# Re-check staged set after add (belt and braces).
STAGED2="$(git diff --cached --name-only)"
while IFS= read -r f; do
  [ -z "$f" ] && continue
  if ! allowed_path "$f"; then
    echo "Refusing: staged file outside allowed paths: $f" >&2
    exit 1
  fi
done <<< "$STAGED2"

MSG="Add run $LABEL to Runs log"
echo "Committing: $MSG"
git commit -m "$MSG"

if [ "$PUSH" -eq 1 ]; then
  git push
else
  echo "Skipping push (--no-push). Run: git push"
fi
echo "Published $LABEL"
