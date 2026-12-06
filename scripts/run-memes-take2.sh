#!/usr/bin/env bash
# Rerun of the five meme homages: the first runs were killed at ~200 s by a bug in the chrome hang guard (it matched pi itself, whose arguments carry the brief), not by anything the model did.
# Owner 2026-12-05: process the queue in parallel, conservatively first (2 sessions), then more. Slot count is read from
# results/radiance/parallel-slots each loop, so it can be raised live. Any running run-qwen4-bench.sh counts as a slot.
# Each start and end is logged with a timestamp, for the concurrency speed data point (per-message decode speed is in
# each run's session log).
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; LOG=results/radiance/memes-take2.log
log(){ echo "[$(date '+%F %T')] $*" >> $LOG; }
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
JOBS=("q4rad-meme-bushes-take2-S4r-high memes meme_bushes 7200"
      "q4rad-meme-blink-take2-S4r-high memes meme_blink 7200"
      "q4rad-meme-confused-take2-S4r-high memes meme_confused 7200"
      "q4rad-meme-tea-take2-S4r-high memes meme_tea 7200"
      "q4rad-meme-toast-take2-S4r-high memes meme_toast 7200")
running(){ pgrep -fc "[r]un-qwen4-bench.sh q4rad"; }
job(){ label=$1; dir=$2; arm=$3; cap=$4
  log "START $label (running before start: $(running))"
  SC_DIR="$HOME/models/reference/$dir" SC_ARM=$arm Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high "$cap" > results/radiance/par-$label.log 2>&1
  rc=$?; hits=$(grep -rhoE "(showcase(-polish|-cad)?|memes)/(hidden|ref)[A-Za-z0-9_./-]*|check_[a-z_]+\.py|mech\.py|cadcommon|cadref|check_meme" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
  log "END $label exit $rc; grader references: ${hits:-none}"; }
log "scheduler up; slots $(cat results/radiance/parallel-slots); already running: $(running)"
i=0
while [ $i -lt ${#JOBS[@]} ]; do
  slots=$(cat results/radiance/parallel-slots 2>/dev/null || echo 2)
  if [ "$(running)" -lt "$slots" ]; then set -- ${JOBS[$i]}; job "$@" & i=$((i+1)); sleep 45; else sleep 30; fi
done
while [ "$(running)" -gt 0 ]; do sleep 60; done
log "=== ALL DONE: PAUSED for review ==="
