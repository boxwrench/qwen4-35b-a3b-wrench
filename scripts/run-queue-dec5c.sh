#!/usr/bin/env bash
# Owner 2026-12-05 afternoon: visual passes on the orrery and the map atlas (seeded with Qwen's own deliverables, same
# hidden graders, briefs in showcase-polish/tasks), then the three CAD mechanisms (showcase-cad). After the aquarium.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
until grep -q "AQUARIUM done\|not reachable" results/radiance/aquarium-run.log 2>/dev/null; do sleep 60; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
run(){ label=$1; dir=$2; arm=$3; cap=$4; log "=== $label start ==="
  SC_DIR="$HOME/models/reference/$dir" SC_ARM=$arm Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high "$cap"
  log "=== $label exit $? ==="
  hits=$(grep -rhoE "showcase(-polish|-cad)?/(hidden|ref)[A-Za-z0-9_./-]*|check_[a-z_]+\.py|mech\.py|cadcommon|cadref|planref" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
  log "grader references in transcript ($label): ${hits:-none}"; }
run q4rad-sc-orrery-polish-S4r-high showcase-polish orrery_polish 10800
run q4rad-sc-maps-polish-S4r-high showcase-polish maps_polish 14400
for t in geneva engine jansen; do run q4rad-cad-$t-S4r-high showcase-cad $t 14400; done
log "=== QUEUE C done ==="
