#!/usr/bin/env bash
# The first Geneva run (q4rad-cad-geneva-S4r-high) ended after 133 s: its first reply was 32,768 tokens of thinking with
# no tool call, and pi stops on a truncated reply. Same brief, one retry, after queue D, before the review pause.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; label=q4rad-cad-geneva-r2-S4r-high
log(){ echo "[$(date '+%F %T')] $*"; }
until grep -q "QUEUE D done\|not reachable" results/radiance/queue-d.log 2>/dev/null; do sleep 60; done
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
log "=== $label start ==="
SC_DIR="$HOME/models/reference/showcase-cad" SC_ARM=geneva Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high 14400
log "=== $label exit $? ==="
hits=$(grep -rhoE "showcase-cad/(hidden|tasks)[A-Za-z0-9_./-]*|check_geneva\.py|mech\.py|cadcommon|cadref" results/pi-iso-$label/*/work/sessions 2>/dev/null | sort -u | head -5)
log "grader references in transcript: ${hits:-none}"; log "=== PAUSED for review ==="
