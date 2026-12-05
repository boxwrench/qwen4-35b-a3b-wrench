#!/usr/bin/env bash
# Owner 2026-12-05: "give it a chance to fix and upgrade… we did enough one shots." Second pass on Qwen's own planetary
# gearbox: told the assembly.json format failed (exact format given, key renamed axis -> centre) and asked to add a
# housing plus exploded, cut-away and turning views. Same hidden checker (now reading `centre`). After the Lantern pass.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; label=q4rad-sc-planetary-v2-S4r-high
log(){ echo "[$(date '+%F %T')] $*"; }
until grep -q "lantern-polish-S4r-high exit\|not reachable" results/radiance/lantern-polish-run.log 2>/dev/null; do sleep 60; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
log "=== $label start ==="
SC_DIR="$HOME/models/reference/showcase-extra" SC_ARM=planetary_v2 Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT \
  bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 14400
log "=== $label exit $? ==="
hits=$(grep -rhoE "showcase-extra/(hidden|given)[A-Za-z0-9_./-]*|check_planetary[a-z0-9_]*\.py|planref|plandiag" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
log "grader references in transcript: ${hits:-none}"
