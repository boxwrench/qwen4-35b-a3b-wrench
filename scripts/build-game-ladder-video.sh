#!/usr/bin/env bash
# Frostslide brief ladder: the first build, the "make it nicer" pass and the "visual narrative with characters" pass,
# the same six levels played by the same scripted player through window.__game (identical frame counts). Silent.
set -eu
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"
FB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; FR=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
E=results/evidence; V0=$E/q4rad-sc-game-S4r-high/video.mp4; V1=$E/q4rad-sc-game-polish-S4r-high/video.mp4; V2=$E/q4rad-sc-game-story-S4r-high/six-levels.mp4
T=$(for v in $V0 $V1 $V2; do ffprobe -v error -show_entries format=duration -of csv=p=0 $v; done | sort -n | head -1)
txt(){ echo "drawtext=fontfile=$1:text='$2':fontsize=$3:fontcolor=$4:x=$5:y=$6"; }
f="color=c=0x111317:s=1920x1080:d=$T:r=15[bg];"
for i in 0 1 2; do f+="[$i:v]scale=624:351,setsar=1[v$i];"; done
f+="[bg][v0]overlay=8:250[a];[a][v1]overlay=648:250[b];[b][v2]overlay=1288:250[c];[c]"
f+="$(txt $FB 'Does saying what you want change the game?' 46 white '(w-tw)/2' 70),"
f+="$(txt $FR 'Frostslide, then two follow-up passes from the same first build, one Qwen4-35B-A3B run each (Radiance, high)' 24 0xb8bec9 '(w-tw)/2' 140),"
f+="$(txt $FB 'First build' 30 white 8+20 625),$(txt $FR '216 s' 22 0xb8bec9 8+20 668),"
f+="$(txt $FB '“Make it nicer”' 30 white 648+20 625),$(txt $FR 'it works, make it nicer and bring it to life' 22 0xb8bec9 648+20 668),$(txt $FR '173 s more' 22 0xb8bec9 648+20 698),"
f+="$(txt $FB '“A story with characters”' 30 white 1288+20 625),$(txt $FR 'same mechanics, a visual narrative with characters' 22 0xb8bec9 1288+20 668),$(txt $FR '232 s more' 22 0xb8bec9 1288+20 698),"
f+="$(txt $FB 'Which one would you rather play?' 40 0xffb347 '(w-tw)/2' 830),"
f+="$(txt $FR 'Same six levels, same moves, same scripted player. The story scenes between levels are in its own video.' 26 white '(w-tw)/2' 895),"
f+="$(txt $FR 'All three passed the same hidden playtester 14 of 14, so neither pass broke the game.' 22 0xb8bec9 '(w-tw)/2' 955)[o]"
ffmpeg -v error -y -i $V0 -i $V1 -i $V2 -filter_complex "$f" -map "[o]" -t "$T" -an -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -movflags +faststart $E/game-ladder.mp4
mkdir -p docs/assets/game; cp $E/game-ladder.mp4 docs/assets/game/ladder.mp4
ffmpeg -v error -y -ss 9 -i $E/game-ladder.mp4 -frames:v 1 -q:v 2 docs/assets/game/ladder-poster.jpg
echo "wrote docs/assets/game/ladder.mp4 (${T}s)"
