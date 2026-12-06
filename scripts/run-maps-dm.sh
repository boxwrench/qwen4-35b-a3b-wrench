#!/usr/bin/env bash
# Owner 2026-12-05: "have qwen tweak [the atlas] for gamers with more input options for a dungeon master". Seeded with
# the visual-pass atlas; brief showcase-polish/tasks/maps_dm.md; same hidden grader (defaults must still pass).
# Runs after the Geneva retry. Cap 14,400 s.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; label=q4rad-sc-maps-dm-S4r-high
log(){ echo "[$(date '+%F %T')] $*"; }
until grep -q "PAUSED for review" results/radiance/geneva-retry.log 2>/dev/null; do sleep 60; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
log "=== $label start ==="
SC_DIR="$HOME/models/reference/showcase-polish" SC_ARM=maps_dm Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 14400
log "=== $label exit $? ==="
hits=$(grep -rhoE "showcase(-polish)?/(hidden|ref)[A-Za-z0-9_./-]*|check_[a-z_]+\.py" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
log "grader references in transcript: ${hits:-none}"; log "=== PAUSED for review ==="
