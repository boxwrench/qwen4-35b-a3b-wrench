#!/usr/bin/env bash
# 3x3 grid video of the 8 voxel8 worlds playing at once, title card in the centre (1920x1080, 16 s).
set -eu
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"
FB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; FR=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
W=(medieval-castle mediterranean-harbor floating-sky-island pirate-cove jungle-temple treehouse-village cyberpunk-alley alpine-village)
in=(); f=""; tot=0
for i in "${!W[@]}"; do
  w=${W[$i]}; l=q4rad-voxel8-$w-S4r-high
  in+=(-i "results/evidence/$l/video.mp4")
  s=$(python3 -c "import json;print(int(json.load(open('results/evidence/$l/run.json'))['wall_s']))"); tot=$((tot+s))
  name=$(echo "$w" | sed 's/-/ /g; s/\b\(.\)/\u\1/g')
  lab=$(printf "%02d  %s   %dm %02ds" $((i+1)) "$name" $((s/60)) $((s%60)))
  f+="[$i:v]scale=640:360,setsar=1,drawbox=y=ih-40:w=iw:h=40:color=black@0.55:t=fill,drawtext=fontfile=$FB:text='$lab':x=14:y=h-30:fontsize=19:fontcolor=white[v$i];"
done
T="$((tot/3600))h $(((tot%3600)/60))m"
f+="color=c=0x101318:s=640x360:d=16,drawtext=fontfile=$FB:text='8-World Voxel Art Benchmark':x=(w-tw)/2:y=62:fontsize=30:fontcolor=white,"
f+="drawtext=fontfile=$FB:text='Qwen4-35B-A3B':x=(w-tw)/2:y=122:fontsize=34:fontcolor=0xffb347,"
f+="drawtext=fontfile=$FR:text='high reasoning, one run per world':x=(w-tw)/2:y=180:fontsize=19:fontcolor=0xd0d4dc,"
f+="drawtext=fontfile=$FR:text='Radiance on 2x Radeon AI PRO R9700':x=(w-tw)/2:y=210:fontsize=19:fontcolor=0xd0d4dc,"
f+="drawtext=fontfile=$FR:text='all 8 load with zero console errors':x=(w-tw)/2:y=240:fontsize=19:fontcolor=0xd0d4dc,"
f+="drawtext=fontfile=$FR:text='$T total build time':x=(w-tw)/2:y=270:fontsize=19:fontcolor=0xd0d4dc,"
f+="drawtext=fontfile=$FR:text='prompts verbatim from the benchmark':x=(w-tw)/2:y=316:fontsize=15:fontcolor=0x8a93a3[t];"
f+="[v0][v1][v2][v3][t][v4][v5][v6][v7]xstack=inputs=9:layout=0_0|640_0|1280_0|0_360|640_360|1280_360|0_720|640_720|1280_720[o]"
ffmpeg -v error -y "${in[@]}" -filter_complex "$f" -map "[o]" -t 16 -r 30 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart results/evidence/voxel8-grid.mp4
mkdir -p docs/assets/voxel8; cp results/evidence/voxel8-grid.mp4 docs/assets/voxel8/grid.mp4
ffmpeg -v error -y -ss 10 -i results/evidence/voxel8-grid.mp4 -frames:v 1 -q:v 2 docs/assets/voxel8/grid-poster.jpg
echo "wrote results/evidence/voxel8-grid.mp4 ($T total)"
