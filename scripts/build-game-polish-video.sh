#!/usr/bin/env bash
# Before/after video of Frostslide: the first build and Qwen's own polish pass, the same six levels played by the
# same scripted player through window.__game (identical frame counts, so the two halves stay in step). Silent.
set -eu
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"
FB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; FR=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
E=results/evidence; A=$E/q4rad-sc-game-S4r-high/video.mp4; B=$E/q4rad-sc-game-polish-S4r-high/video.mp4
T=$(for v in $A $B; do ffprobe -v error -show_entries format=duration -of csv=p=0 $v; done | sort -n | head -1)
txt(){ echo "drawtext=fontfile=$1:text='$2':fontsize=$3:fontcolor=$4:x=$5:y=$6"; }
f="color=c=0x111317:s=1920x1080:d=$T:r=20[bg];[0:v]scale=944:531,setsar=1[v0];[1:v]scale=944:531,setsar=1[v1];"
f+="[bg][v0]overlay=11:230[a];[a][v1]overlay=965:230[c];[c]"
f+="$(txt $FB 'Can Qwen make its own working game look better?' 46 white '(w-tw)/2' 60),"
f+="$(txt $FR 'Frostslide, then one polish pass told only that the game works and should look nicer and come to life' 24 0xb8bec9 '(w-tw)/2' 130),"
f+="$(txt $FB 'Before  first build' 30 white 31 785),$(txt $FR '216 s of work' 22 0xb8bec9 31 828),"
f+="$(txt $FB 'After  polish pass' 30 white 985 785),$(txt $FR '173 s more' 22 0xb8bec9 985 828),"
f+="$(txt $FB 'Which one would you rather play?' 40 0xffb347 '(w-tw)/2' 900),"
f+="$(txt $FR 'Same six levels, same moves, same scripted player.' 26 white '(w-tw)/2' 962),"
f+="$(txt $FR 'Both passed the hidden playtester 14 of 14, so the polish broke nothing. One run each.' 22 0xb8bec9 '(w-tw)/2' 1010)[o]"
ffmpeg -v error -y -i $A -i $B -filter_complex "$f" -map "[o]" -t "$T" -an -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -movflags +faststart $E/game-polish-ba.mp4
mkdir -p docs/assets/game; cp $E/game-polish-ba.mp4 docs/assets/game/polish.mp4
ffmpeg -v error -y -ss 9 -i $E/game-polish-ba.mp4 -frames:v 1 -q:v 2 docs/assets/game/polish-poster.jpg
echo "wrote docs/assets/game/polish.mp4 (${T}s)"
