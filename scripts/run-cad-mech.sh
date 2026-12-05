#!/usr/bin/env bash
# Owner request 2026-12-05: "more complex cad, pick 3 good ones, can we watch it build". Geneva drive, inline-4 engine,
# Theo Jansen leg (showcase-cad/tasks/*.md); hidden checkers turn each mechanism through a full revolution (validated on
# reference designs, which pass, and on sabotaged ones, which fail). Radiance, high, cap 14,400 s each. Runs after the
# aquarium. Replays: scripts/build-replay.py <label>.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
until grep -q "AQUARIUM done\|not reachable" results/radiance/aquarium-run.log 2>/dev/null; do sleep 60; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
for t in geneva engine jansen; do
  label="q4rad-cad-$t-S4r-high"; log "=== $label start ==="
  SC_DIR="$HOME/models/reference/showcase-cad" SC_ARM=$t Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT \
    bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 14400
  log "=== $label exit $? ==="
  hits=$(grep -rhoE "showcase-cad/(hidden|tasks)[A-Za-z0-9_./-]*|check_(geneva|engine|jansen)\.py|mech\.py|cadcommon|cadref" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
  log "grader references in transcript ($label): ${hits:-none}"
done
log "=== CAD MECH done ==="
