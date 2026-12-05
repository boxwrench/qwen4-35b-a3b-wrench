#!/usr/bin/env bash
# Rest of the 2026-12-05 batch after the owner swapped the CAD bracket for something more impressive: finish the scan
# for the running Godot run, then the OpenSCAD enclosure (cad_t2, default cap, as Inkling) and the owner's planetary
# gearbox (showcase-extra/tasks/planetary.md, hidden checker validated on a reference set at 35/35; cap 14,400 s as
# the gearbox). One run each, Radiance, high.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
scan(){ hits=$(grep -rhoE "showcase(-extra)?/(hidden|ref)/[A-Za-z0-9_./-]*|capability/[a-z]+/hidden[A-Za-z0-9_./-]*|check_[a-z_]+\.(py|sh)|test_(game|controller)\.gd|planref" results/pi-iso-$1/*/work/sessions 2>/dev/null | sort -u | head -5); log "grader references in transcript ($1): ${hits:-none}"; }
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
log "=== q4rad-gd-t2-S4r-high finished ==="; scan q4rad-gd-t2-S4r-high
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
log "=== q4rad-cad-t2-S4r-high start ==="
Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh q4rad-cad-t2-S4r-high cad_t2 S4r high 7200
log "=== q4rad-cad-t2-S4r-high exit $? ==="; scan q4rad-cad-t2-S4r-high
log "=== q4rad-sc-planetary-S4r-high start ==="
SC_DIR="$HOME/models/reference/showcase-extra" SC_ARM=planetary Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT \
  bash scripts/run-qwen4-bench.sh q4rad-sc-planetary-S4r-high showcase S4r high 14400
log "=== q4rad-sc-planetary-S4r-high exit $? ==="; scan q4rad-sc-planetary-S4r-high
log "=== BATCH B done ==="
