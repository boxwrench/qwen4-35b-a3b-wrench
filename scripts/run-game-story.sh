#!/usr/bin/env bash
# Owner request 2026-12-05 (redo of the polish pass, which read "nicer" as surface effects): same mechanics, but a visual narrative with characters.
# Question: does naming what we want (story, characters, scenes) get a real transformation where "make it nicer" did not? Same playtester.
# Seed and brief: ~/models/reference/showcase-polish (hidden grader kept outside the work folder). Cap 14,400 s as the game.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; label=q4rad-sc-game-story-S4r-high
log(){ echo "[$(date '+%F %T')] $*"; }
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do log "a bench run is still active; waiting"; sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
log "=== $label start ==="
SC_DIR="$HOME/models/reference/showcase-polish" SC_ARM=game_story Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT \
  bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 14400
log "=== $label exit $? ==="
hits=$(grep -rhoE "showcase(-polish)?/(hidden|ref)/[A-Za-z0-9_./-]*|check_game[a-z_]*\.py" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
log "grader references in transcript: ${hits:-none}"
