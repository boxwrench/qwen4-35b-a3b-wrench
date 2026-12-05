#!/usr/bin/env bash
# Owner 2026-12-05: brief Radiance 2.6 test, then upgrade; then the atlas pass and the three CAD mechanisms; then
# PAUSE for review. Waits for the running orrery pass (on 2.5) to finish first.
# Speed test: scripts/depth-curve.py, TASK=code, 600 generated tokens, high reasoning, depths 100,100,8000, on 2.5
# then 2.6. Keep 2.6 if it answers correctly and decodes at least 90% as fast; otherwise go back to 2.5.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; PORT=8000; RC=radiance-compose
log(){ echo "[$(date '+%F %T')] $*"; }
scan(){ hits=$(grep -rhoE "showcase(-polish|-cad)?/(hidden|ref)[A-Za-z0-9_./-]*|check_[a-z_]+\.py|mech\.py|cadcommon|cadref|planref" results/pi-iso-$1/*/work/sessions 2>/dev/null | sort -u | head -5); log "grader references in transcript ($1): ${hits:-none}"; }
while pgrep -f "[r]un-qwen4-bench.sh" >/dev/null; do sleep 60; done
log "=== q4rad-sc-orrery-polish-S4r-high finished ==="; scan q4rad-sc-orrery-polish-S4r-high
set -a; . $RC/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' $RC/.env | head -1 | cut -d= -f2-)
MODEL=$(curl -s -m 5 -H "Authorization: Bearer $K" http://127.0.0.1:$PORT/v1/models | python3 -c 'import json,sys; d=json.load(sys.stdin)["data"]; print(next(m["id"] for m in d if "qwen4" in m["id"]))')
ready(){ for i in $(seq 1 90); do curl -s -m 3 -H "Authorization: Bearer $K" http://127.0.0.1:$PORT/v1/models | grep -q qwen4 && return 0; sleep 5; done; return 1; }
sanity(){ curl -s -m 300 -H "Authorization: Bearer $K" -H "Content-Type: application/json" http://127.0.0.1:$PORT/v1/chat/completions \
  -d "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"What is 17 times 23? Reply with the number only.\"}],\"max_tokens\":2000,\"reasoning_effort\":\"low\"}" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["choices"][0]["message"]["content"].strip()[:40])'; }
speed(){ API_KEY="$K" TASK=code MAXTOK=600 EFFORT=high python3 scripts/depth-curve.py $PORT "$MODEL" "$1" 100,100,8000 > results/radiance/ab-$1.jsonl 2>results/radiance/ab-$1.err; }
log "model $MODEL; 2.5 sanity: $(sanity)"; speed r25; log "2.5 done"
docker compose -f $RC/tp2.yaml down >/dev/null 2>&1
RADIANCE_IMAGE=stilldeadcode/radiance:2.6.0 docker compose -f $RC/tp2.yaml up -d >/dev/null 2>&1
if ready; then S26=$(sanity); log "2.6 up; sanity: $S26"; speed r26; else S26="not ready"; log "2.6 did not come up"; fi
DEC=$(python3 - "$S26" <<'PY'
import json,sys
def rows(f):
    try: return [json.loads(l) for l in open(f)]
    except Exception: return []
a,b=rows("results/radiance/ab-r25.jsonl"),rows("results/radiance/ab-r26.jsonl")
key="decode_tps"; a=[r for r in a if r.get(key)]; b=[r for r in b if r.get(key)]
ok = "391" in sys.argv[1] and bool(a) and bool(b)
if not ok: print("revert"); sys.exit()
ra=sum(r[key] for r in a)/len(a); rb=sum(r[key] for r in b)/len(b)
print("keep" if rb >= 0.9*ra else "revert")
PY
)
log "decision: $DEC"
if [ "$DEC" = keep ]; then docker tag stilldeadcode/radiance:2.6.0 stilldeadcode/radiance:latest; docker compose -f $RC/tp2.yaml up -d >/dev/null 2>&1; ENGINE="Radiance 2.6.0"
else docker compose -f $RC/tp2.yaml down >/dev/null 2>&1; docker tag stilldeadcode/radiance:2.5.0-local stilldeadcode/radiance:latest; docker compose -f $RC/tp2.yaml up -d >/dev/null 2>&1; ENGINE="Radiance 2.5.0"; fi
ready || { log "Radiance not reachable after the switch"; exit 1; }
log "engine for the rest of the queue: $ENGINE"; echo "$ENGINE" > results/radiance/engine-now.txt
run(){ label=$1; dir=$2; arm=$3; cap=$4; log "=== $label start ($ENGINE) ==="
  SC_DIR="$HOME/models/reference/$dir" SC_ARM=$arm Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=$PORT bash scripts/run-qwen4-bench.sh "$label" showcase S4r high "$cap"
  log "=== $label exit $? ==="; scan $label; }
run q4rad-sc-maps-polish-S4r-high showcase-polish maps_polish 14400
for t in geneva engine jansen; do run q4rad-cad-$t-S4r-high showcase-cad $t 14400; done
log "=== QUEUE D done: PAUSED for review ==="
