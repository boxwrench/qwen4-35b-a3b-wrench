#!/usr/bin/env bash
# Meme homages (owner request 2026-12-05): five famous reaction GIFs given to Qwen as private reference frames
# (~/models/reference/memes/given, never published); it recreates the motion and timing in three.js with its own
# stylised characters. Checker: page loads in headless CPU Chrome, loop length, seek determinism, motion, no errors.
# Fidelity is judged by eye. Cap 7,200 s each. Start after the review: bash scripts/run-memes.sh
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
for m in bushes blink confused tea toast; do
  label="q4rad-meme-$m-S4r-high"; log "=== $label start ==="
  SC_DIR="$HOME/models/reference/memes" SC_ARM=meme_$m Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT \
    bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 7200
  log "=== $label exit $? ==="
done
log "=== MEMES done ==="
