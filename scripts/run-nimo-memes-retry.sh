#!/usr/bin/env bash
# Classic-meme batch on Nimo (retry version: waits for registration ready, retries a run once if the server faults under it) (2026-12-06, owner: "set it to work through a bunch more classic memes. And make the labeled
# gifs; it will free up radiance"). Model calls go to Qwen4-35B-A3B Ciru Ultra on Nimo via the q4-nimo-tunnel unit; the
# pi harness, briefs and hidden meme checker run here (suite ~/models/reference/memes-nimo, round-4 brief format, face
# paragraph only where a face carries the joke). Two sessions at a time. After each run, scripts/make-meme-gif.py records
# the loop and writes the labelled GIF to ~/Desktop/qwen-x-posts/meme-gifs-nimo/. Launched with systemd-run.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; LOG=results/radiance/nimo-memes.log; SLOTS=${NIMO_SLOTS:-1}
GIFS=$HOME/Desktop/qwen-x-posts/meme-gifs-nimo; mkdir -p "$GIFS"
log(){ echo "[$(date '+%F %T')] $*" >> $LOG; }
running(){ pgrep -fc "[r]un-qwen4-nimo.sh q4nimo"; }
job(){ k=$1; label=q4nimo-meme-$k-S4r-high; try=${2:-1}
  log "START $label (running before start: $(running))"
  SC_DIR=$HOME/models/reference/memes-nimo SC_ARM=meme_$k bash scripts/run-qwen4-nimo.sh "$label" showcase S4r high 3600 > results/radiance/par-$label.log 2>&1
  rc=$?; W=results/runs/$label/showcase
  log "END $label exit $rc; $(tail -1 $W/showcase_checker.log 2>/dev/null); wall $(python3 -c "import json;print(json.load(open('$W/run.json'))['wall_s'])" 2>/dev/null)s"
  if [ $rc -ne 0 ] && grep -qE "503|ECONNRESET|unavailable|Connection error" $W/pi.err 2>/dev/null && [ "$try" = 1 ]; then
    log "RETRY $label: the Nimo server failed under it; superseding and running again once it is ready"
    mv results/runs/$label results/superseded/runs/$label-server-fault-$(date +%H%M); [ -e results/pi-iso-$label ] && mv results/pi-iso-$label results/superseded/runs/pi-iso-$label-server-fault-$(date +%H%M)
    w=0; until up; do w=$((w+1)); [ $w -gt 40 ] && { log "Nimo not ready after 20 min"; return; }; sleep 30; done
    job $k 2; return
  fi
  if [ -f "$W/index.html" ]; then
    timeout 900 python3 scripts/make-meme-gif.py "$W" "$GIFS/$k.gif" >> $LOG 2>&1 && log "GIF $k.gif" || log "GIF $k failed"
  fi; }
log "=== Nimo meme batch: $(ls $HOME/models/reference/memes-nimo/given | tr '\n' ' ')"
# 2026-12-06 09:55: restarted after loom-serve crashed on an amdgpu fault at 08:55 with two sessions; now one at a time,
# the owner's door-peek clip first, and each job waits for the Nimo server instead of failing when it is down.
up(){ curl -s -m10 http://127.0.0.1:18080/v1/status | grep -q '"registration":"ready"'; }   # listed is not enough: after a GPU fault the model stays listed but "failed"
for a in ${NIMO_LIST:-spiderman rollsafe mindblown micdrop leo dealwithit jimstare}; do
  w=0; until up; do [ $w -eq 0 ] && log "Nimo server down; waiting"; w=$((w+1)); [ $w -gt 40 ] && { log "Nimo down 20 min; stopping queue"; exit 1; }; sleep 30; done
  while [ "$(running)" -ge "$SLOTS" ]; do sleep 30; done
  job $a & sleep 45
done
while [ "$(running)" -gt 0 ]; do sleep 60; done; sleep 120
log "=== NIMO MEMES DONE ==="
