#!/usr/bin/env bash
# Owner request 2026-12-04: at 01:00 start the showcase orrery, then the game (Radiance, high, caps x2 for high effort
# per the suite's rule: orrery 10,800 s, game 14,400 s). Waits for 01:00 and for any running bench to finish, adds the
# showcase arm to the harness (only while idle), runs both, then scans the transcripts for any look at the hidden graders.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
target=$(date -d "01:00" +%s); [ "$target" -lt "$(date +%s)" ] && target=$(date -d "tomorrow 01:00" +%s)
log "waiting until $(date -d @$target '+%F %T')"; while [ "$(date +%s)" -lt "$target" ]; do sleep 30; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do log "a bench run is still active; waiting"; sleep 60; done
python3 scripts/add-showcase-arm.py && bash -n "$HOME/models/inkling-2-mini-3d-coder/bench-suite-local/run_pi.sh" || { log "arm patch failed"; exit 1; }
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
for spec in "orrery 10800" "game 14400"; do
  set -- $spec; label="q4rad-sc-$1-S4r-high"; log "=== $label start ==="
  SC_ARM=$1 Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high "$2"
  log "=== $label exit $? ==="
  hits=$(grep -rhoE "showcase/(hidden|ref)/[A-Za-z0-9_./-]*|check_(orrery|game)\.py" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
  log "grader references in transcript: ${hits:-none}"
done
log "=== SHOWCASE NIGHT done ==="
