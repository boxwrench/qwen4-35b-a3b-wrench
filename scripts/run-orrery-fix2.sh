#!/usr/bin/env bash
# Second viewer fix 2026-12-05: size and spread as sliders with sticky stops (actual to large factors; true to spread) and a better space background.
# "actual size" switch would be cool. Seeded with the original orrery (21/21); same hidden grader. Cap 7,200 s.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; label=q4rad-sc-orrery-fix2-S4r-high
log(){ echo "[$(date '+%F %T')] $*"; }
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
log "=== $label start ==="
SC_DIR="$HOME/models/reference/showcase-polish" SC_ARM=orrery_fix2 Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 7200
log "=== $label exit $? ==="
hits=$(grep -rhoE "showcase(-polish)?/(hidden|ref)[A-Za-z0-9_./-]*|check_[a-z_]+\.py" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
log "grader references in transcript: ${hits:-none}"
