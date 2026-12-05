#!/usr/bin/env bash
# Owner request 2026-12-05: "the fish tank was nice, what if we make several and have an aquarium". Five habitat tanks
# from the fish-tank prompt with only the habitat swapped (prompts/aquarium/*.txt), voxel8 arm (single-file three.js,
# generic 7-point page check), Radiance, high, cap 2700 s each as the fish tank. With the original tank they form the
# aquarium page.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000
log(){ echo "[$(date '+%F %T')] $*"; }
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
curl -s -m 5 -H "Authorization: Bearer $K" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { log "Radiance not reachable"; exit 1; }
for t in reef amazon deepsea jellyfish kelp; do
  label="q4rad-aquarium-$t-S4r-high"; log "=== $label start ==="
  WORLD="aquarium-$t" VOXEL8_PROMPT_FILE="$Q/prompts/aquarium/$t.txt" Q4_EXTERNAL=1 Q4_PORT=$PORT Q4_API_KEY="$K" \
    bash scripts/run-qwen4-bench.sh "$label" voxel8 S4r high 2700
  log "=== $label exit $? ==="
done
log "=== AQUARIUM done ==="
