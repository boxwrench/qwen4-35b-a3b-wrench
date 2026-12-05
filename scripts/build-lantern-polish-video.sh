#!/usr/bin/env bash
# Lantern Keeper before/after: the graded build and Qwen's visual pass, both driven by the same demo script through the
# game's Game hooks (menu, a spirit noticing the keeper, every lantern lit, each exit), recorded with Godot's movie writer.
set -eu
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"
FB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; FR=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
E=results/evidence; A=$E/q4rad-gd-t2-S4r-high/video.mp4; B=$E/q4rad-sc-lantern-polish-S4r-high/video.mp4
T=$(for v in $A $B; do ffprobe -v error -show_entries format=duration -of csv=p=0 $v; done | sort -n | head -1)
txt(){ echo "drawtext=fontfile=$1:text='$2':fontsize=$3:fontcolor=$4:x=$5:y=$6"; }
f="color=c=0x111317:s=1920x1080:d=$T:r=30[bg];[0:v]scale=944:531,setsar=1[v0];[1:v]scale=944:531,setsar=1[v1];"
f+="[bg][v0]overlay=11:230[a];[a][v1]overlay=965:230[c];[c]"
f+="$(txt $FB 'Can Qwen turn its working Godot game into a real-looking one?' 44 white '(w-tw)/2' 60),"
f+="$(txt $FR 'Lantern Keeper, then one visual pass that named what we wanted (light and shadow, characters, a temple, life)' 24 0xb8bec9 '(w-tw)/2' 130),"
f+="$(txt $FB 'Before  graded build' 30 white 31 785),$(txt $FR '2874 s of work' 22 0xb8bec9 31 828),"
f+="$(txt $FB 'After  visual pass' 30 white 985 785),$(txt $FR '1158 s more' 22 0xb8bec9 985 828),"
f+="$(txt $FB 'Which temple would you rather explore?' 40 0xffb347 '(w-tw)/2' 900),"
f+="$(txt $FR 'Same demo script for both: menu, a spirit noticing the keeper, every lantern lit, each exit.' 26 white '(w-tw)/2' 962),"
f+="$(txt $FR 'Both pass the same 22 hidden Godot tests, so the visual pass broke nothing. One run each.' 22 0xb8bec9 '(w-tw)/2' 1010)[o]"
ffmpeg -v error -y -i $A -i $B -filter_complex "$f" -map "[o]" -t "$T" -an -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart $E/lantern-polish-ba.mp4
mkdir -p docs/assets/game; cp $E/lantern-polish-ba.mp4 docs/assets/game/lantern.mp4
ffmpeg -v error -y -ss 14 -i $E/lantern-polish-ba.mp4 -frames:v 1 -q:v 2 docs/assets/game/lantern-poster.jpg
echo "wrote docs/assets/game/lantern.mp4 (${T}s)"
