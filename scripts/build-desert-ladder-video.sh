#!/usr/bin/env bash
# Side-by-side video of the three desert films (Iteration 5 wording ladder) with the thesis on screen.
# 1920x1080, 24 fps, length of the shortest film (L2, 26 s); silent (three soundtracks would clash).
set -eu
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"
FB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; FR=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
E=results/evidence; L=q4rad-iter5-desert-F3D
T=$(for l in L0 L1 L2; do ffprobe -v error -show_entries format=duration -of csv=p=0 $E/$L-$l-S4r-high/video.mp4; done | sort -n | head -1)
txt(){ echo "drawtext=fontfile=$1:text='$2':fontsize=$3:fontcolor=$4:x=$5:y=$6"; }
f="color=c=0x111317:s=1920x1080:d=$T:r=24[bg];"
for i in 0 1 2; do f+="[$i:v]scale=624:351,setsar=1[v$i];"; done
f+="[bg][v0]overlay=8:250[a];[a][v1]overlay=648:250[b];[b][v2]overlay=1288:250[c];[c]"
f+="$(txt $FB 'Does the wording of a prompt change the film?' 46 white '(w-tw)/2' 70),"
f+="$(txt $FR 'Same desert film brief, three wordings, one Qwen4-35B-A3B run each (Radiance, high reasoning)' 24 0xb8bec9 '(w-tw)/2' 140),"
f+="$(txt $FB 'L0  base brief' 30 white 8+20 625),$(txt $FR 'nothing added' 22 0xb8bec9 8+20 668),"
f+="$(txt $FB 'L1  + generic push' 30 white 648+20 625),$(txt $FR 'make it stunning, cinematic,' 22 0xb8bec9 648+20 668),$(txt $FR 'award-winning' 22 0xb8bec9 648+20 698),"
f+="$(txt $FB 'L2  + concrete cues' 30 0xffb347 1288+20 625),$(txt $FR 'one light, three colours, depth layers, lens;' 22 0xb8bec9 1288+20 668),$(txt $FR 'knife-edge ridges, rippled sand, long shadows' 22 0xb8bec9 1288+20 698),"
f+="$(txt $FB 'Concrete craft cues made the clearly better film.' 34 0xffb347 '(w-tw)/2' 830),"
f+="$(txt $FR 'A generic push changed the mood, not the craft.' 30 white '(w-tw)/2' 885),"
f+="$(txt $FR 'All three passed the same automatic film check (8 of 8), so only the picture tells them apart.' 22 0xb8bec9 '(w-tw)/2' 950),"
f+="$(txt $FR 'One run per wording - a hint, not a law.' 20 0x8a93a3 '(w-tw)/2' 1000)[o]"
ffmpeg -v error -y -i $E/$L-L0-S4r-high/video.mp4 -i $E/$L-L1-S4r-high/video.mp4 -i $E/$L-L2-S4r-high/video.mp4 \
  -filter_complex "$f" -map "[o]" -t "$T" -an -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -movflags +faststart results/evidence/desert-ladder.mp4
mkdir -p docs/assets/desert; cp results/evidence/desert-ladder.mp4 docs/assets/desert/ladder.mp4
ffmpeg -v error -y -ss 16 -i results/evidence/desert-ladder.mp4 -frames:v 1 -q:v 2 docs/assets/desert/ladder-poster.jpg
echo "wrote results/evidence/desert-ladder.mp4 (${T}s)"
