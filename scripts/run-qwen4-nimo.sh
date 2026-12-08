#!/usr/bin/env bash
# Nimo variant (2026-12-06): the same pi harness and hidden graders run here on Nautilus; only the model calls go to
# Qwen4-35B-A3B Ciru Ultra (Q8_0, Strix Halo) on Nimo through the SSH tunnel unit q4-nimo-tunnel (127.0.0.1:18080).
# Identical to run-qwen4-bench.sh except the served model id and that it never starts a local server.
# Run one bench arm on Qwen4-35B-A3B through the pi harness, same setup as the Inkling runs.
# Usage: run-qwen4-bench.sh <label> <arm> <variant> <effort> <cap_s>
#   arm:     lighthouse | shader_cottage | shader_space | voxel_vision | pagoda_showpiece (anything run_pi.sh knows)
#   variant: S0 no clock | S1 status only | S2 floor (old text) | S4r floor2 + v1 text (what the Inkling T47-T49 clock runs
#            effectively got; use this for like-for-like) | S4v2 floor2 + v2 text (the intended new wording)
#   effort:  low | high (default high: the owner made high the default for Qwen on 2026-12-04)
# Env: Q4_PORT (default 18497), Q4_DEVICE (default Vulkan1), Q4_UNIT (default qwen4-bench),
#      Q4_EXTERNAL=1 uses an already running server (e.g. Radiance on port 8000; also set Q4_API_KEY), never starts llama.cpp.
#      INKLING_REPO (checkout of the Inkling repo for the harness, default $HOME/models/inkling-2-mini-3d-coder).
#      The server is started if not up.
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"
HARNESS="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
label=$1; arm=$2; variant=$3; effort=${4:-high}; cap=$5
PORT="${Q4_PORT:-18080}"; MID="${Q4_MODEL_ID:-Qwen4-35B-A3B-Ciru-MASTERCLASS}"; UNIT="${Q4_UNIT:-qwen4-bench}"
A="$Q4_HOME/results/agents/$label"; ISO="$Q4_HOME/results/pi-iso-$label"; OUT="$Q4_HOME/results/runs/$label"
mkdir -p "$A" "$Q4_HOME/results/logs"
be=()
case "$variant" in
  S0) ;;
  S1)   be=( BUDGET_CLOCK=1 BUDGET_MODE=status BUDGET_TEXT=none ) ;;
  S2)   be=( BUDGET_CLOCK=1 BUDGET_MODE=floor BUDGET_TEXT=floor BUDGET_PHASES=30,70,90 BUDGET_FLOOR=40 ) ;;
  S4r)  be=( BUDGET_CLOCK=1 BUDGET_MODE=floor2 BUDGET_TEXT=v1 BUDGET_PHASES=30,70,90 BUDGET_FLOOR=40 ) ;;
  S4v2) be=( BUDGET_CLOCK=1 BUDGET_MODE=floor2 BUDGET_TEXT=floor2 BUDGET_PHASES=30,70,90 BUDGET_FLOOR=40 ) ;;
  *) echo "unknown variant $variant"; exit 2;;
esac
[ "${#be[@]}" -gt 0 ] && be+=( BUDGET_SECONDS=$cap )
kit=(); gd=guidance_3d
case "$arm" in bl_*) kit=( KIT=blender ); gd=guidance_v4;; gd_*) kit=( KIT=godot ); gd=guidance_v4;; esac
echo "=== $label arm=$arm variant=$variant effort=$effort cap=$cap port=$PORT env=${be[*]:-unset}"
[ "${DRY_RUN:-0}" = 1 ] && exit 0
if [ ! -f "$HARNESS/bench-suite-local/run_pi.sh" ]; then
  echo "ERROR: harness not found at $HARNESS/bench-suite-local/run_pi.sh - set INKLING_REPO to a checkout of the Inkling repo (https://github.com/boxwrench/inkling-2-mini-wrench)" >&2
  exit 1
fi
python3 - "$PORT" "$A" "$Q4_HOME" <<'PY'
import json,sys,os
port,A,q4home=sys.argv[1:4]
m=json.load(open(q4home+'/configs/pi-models.json'))
m['providers']['local']['baseUrl']=f'http://127.0.0.1:{port}/v1'
mid=os.environ.get('Q4_MODEL_ID','Qwen4-35B-A3B-Ciru-MASTERCLASS')
for x in m['providers']['local']['models']: x['id']=mid; x['name']='Qwen4-35B-A3B Ciru Ultra (Q8_0, Strix Halo, Nimo)'
import os
if os.environ.get('Q4_API_KEY'): m['providers']['local']['apiKey']=os.environ['Q4_API_KEY']
json.dump(m,open(A+'/models.json','w'),indent=2)
json.dump({"compaction":{"reserveTokens":32768}},open(A+'/settings.json','w'),indent=2)
PY
curl -s -m5 "http://127.0.0.1:$PORT/v1/models" | grep -q "$MID" || { echo "Nimo model $MID not reachable on port $PORT (is q4-nimo-tunnel up?)" >&2; exit 1; }
env MODEL_API_KEY="${Q4_API_KEY:-}" MODEL_ID=$MID PROVIDER=local LABEL=$label ARMS=$arm THINKING=$effort "${kit[@]}" \
  GUIDE=1 GUIDE_DIR=$gd CAP=$cap MODEL_URL=http://127.0.0.1:$PORT/v1 "${be[@]}" \
  PI_BIN="$HARNESS/tools/pi-1.7.0/node_modules/.bin/pi" PI_AGENT_DIR="$A" PI_EXT="$HARNESS/bench-suite-local/pi/ext/keep-last-images.ts" \
  ISO_BASE="$ISO" OUT="$OUT" bash "$HARNESS/bench-suite-local/run_pi.sh" > "$Q4_HOME/results/logs/$label.log" 2>&1
echo done > "$Q4_HOME/results/logs/$label.done"
