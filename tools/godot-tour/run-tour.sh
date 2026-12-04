#!/bin/bash
# Copy the explorable pagoda project to a scratch folder, register Tour as an
# autoload in the COPY, and record the scripted tour. Runs nothing else.
# Usage (from the workspace root): bash tools/godot-tour/run-tour.sh
#   PGTOURFRAMES=120 bash tools/godot-tour/run-tour.sh   # short test render
set -eu

PROJECT="results/runs/q4-gd-t3-S4r-high/gd_t3/game"
DEST="$PWD/results/godot-tour/game"
OUTDIR="$PWD/results/godot-tour"   # absolute: Godot resolves relative movie paths against the project folder

if [ ! -d "$PROJECT" ]; then
  echo "error: project folder not found: $PROJECT (run from the workspace root)" >&2
  exit 1
fi

INKLING_REPO="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
FRAMES="${PGTOURFRAMES:-1440}"
export PGTOUR="1"
export PGTOURFRAMES="$FRAMES"

rm -rf "$DEST"
mkdir -p "$OUTDIR"
cp -R "$PROJECT" "$DEST"
cp tools/godot-tour/tour.gd "$DEST/tour.gd"
# Register the autoload inside the [autoload] section (after the Game line;
# appending at EOF would land under [rendering] and be ignored).
sed -i '/^Game=/a Tour="*res://tour.gd"' "$DEST/project.godot"
# Record at 1280x720: the project default is 1920x1080 and --resolution alone
# did not change the movie size in the test render (UNVERIFIED). Write the
# viewport into the COPY's project.godot (never the original run folder) and
# keep -w/--resolution as well. Movie path stays absolute via $PWD.
sed -i 's/^window\/size\/viewport_width=.*/window\/size\/viewport_width=1280/' "$DEST/project.godot"
sed -i 's/^window\/size\/viewport_height=.*/window\/size\/viewport_height=720/' "$DEST/project.godot"

"$INKLING_REPO/tools/bin/godot" -w --path "$DEST" --write-movie "$OUTDIR/tour.avi" --fixed-fps 24 --quit-after "$FRAMES" --resolution 1280x720
