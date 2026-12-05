#!/usr/bin/env bash
# Owner request 2026-12-05: give Qwen a chance to improve Lantern Keeper's look. Brief names what "a real game" means
# (2D lights and shadows, animated characters, a temple, life), as the Frostslide story pass did; mechanics and hooks
# unchanged and re-checked by the same (order-fixed) 22-check Godot test. Runs after batch B. Cap 7,200 s as gd_t2.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; label=q4rad-sc-lantern-polish-S4r-high
log(){ echo "[$(date '+%F %T')] $*"; }
until grep -q "BATCH B done" results/radiance/batch-dec5b.log 2>/dev/null; do sleep 60; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
log "=== $label start ==="
SC_DIR="$HOME/models/reference/showcase-godot" SC_ARM=lantern_polish Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT \
  bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 7200
log "=== $label exit $? ==="
hits=$(grep -rhoE "showcase-godot/(hidden|given)[A-Za-z0-9_./-]*|capability/[a-z]+/hidden[A-Za-z0-9_./-]*|check_[a-z_]+\.(py|sh)|test_game\.gd" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
log "grader references in transcript: ${hits:-none}"
