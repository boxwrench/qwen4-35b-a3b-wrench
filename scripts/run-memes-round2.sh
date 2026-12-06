#!/usr/bin/env bash
set -u
cd /home/boxwrench/models/qwen4-35b-a3b
set -a; . radiance-compose/.env; set +a
K="${RADIANCE_API_KEY:-${API_KEY:-}}"
[ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
log=results/radiance/memes-round2.log
run_one(){ local name="$1" label="q4rad-meme-${1}-round2-S4r-high"; printf '[%s] START %s\n' "$(date '+%F %T')" "$name" >> "$log"; SC_DIR="$HOME/models/reference/memes-round2" SC_ARM="meme_$name" Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=8000 bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 7200 >> "$log" 2>&1; printf '[%s] END %s status=%s\n' "$(date '+%F %T')" "$name" "$?" >> "$log"; }
run_one fine & p1=$!
run_one sideeye & p2=$!
wait "$p1"; run_one kombucha & p1=$!
wait "$p2"; run_one clap & p2=$!
wait "$p1"; run_one popcorn & p1=$!
wait "$p2"; wait "$p1"
printf '[%s] batch finished\n' "$(date '+%F %T')" >> "$log"
