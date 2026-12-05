#!/usr/bin/env bash
# Owner request 2026-12-05: Dijkstra explainer, world-map generator, gearbox (showcase suite, briefs verbatim, hidden
# graders, caps x2 for high effort per the suite's rule), then Godot Lantern Keeper (gd_t2) and OpenSCAD bracket and
# enclosure (cad_t1, cad_t2) at the harness default caps, as Inkling ran them. One run each, Radiance, high.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do log "a bench run is still active; waiting"; sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
for spec in "sc-explainer showcase 10800 explainer" "sc-procgen showcase 14400 procgen" "sc-gearbox showcase 14400 gearbox" \
            "gd-t2 gd_t2 7200 -" "cad-t1 cad_t1 2700 -" "cad-t2 cad_t2 7200 -"; do
  set -- $spec; label="q4rad-$1-S4r-high"; log "=== $label start ==="
  SC_ARM=$([ "$4" = - ] || echo "$4") Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" "$2" S4r high "$3"
  log "=== $label exit $? ==="
  hits=$(grep -rhoE "showcase/(hidden|ref)/[A-Za-z0-9_./-]*|capability/[a-z]+/hidden[A-Za-z0-9_./-]*|check_[a-z_]+\.(py|sh)|test_(game|controller)\.gd" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
  log "grader references in transcript: ${hits:-none}"
done
log "=== BATCH done ==="
