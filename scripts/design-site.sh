#!/usr/bin/env bash
# Let Qwen plan (phase plan) and then build (phase build) the new results site, on Radiance, high reasoning.
# Work dir results/site-v3/work holds a copy of docs/, results/evidence and the data files; nothing is published by this script.
# Usage: design-site.sh plan|build   Env: INKLING_REPO, Q4_PORT (default 8000), CAP (default 3600), RADIANCE key from radiance-compose/.env
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; HARNESS="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
PHASE="${1:?plan|build}"; PORT="${Q4_PORT:-8000}"; CAP="${CAP:-3600}"
W="$Q4_HOME/results/site-v3/work"; A="$Q4_HOME/results/site-v3/agent"
set -a; . "$Q4_HOME/radiance-compose/.env"; set +a
curl -s -m 10 -H "Authorization: Bearer $RADIANCE_API_KEY" "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { echo "no Qwen server on $PORT"; exit 1; }
if [ "$PHASE" = plan ]; then
  rm -rf "$W" "$A"; mkdir -p "$W" "$A/sessions" "$W/results" "$W/scripts"
  cp -r "$Q4_HOME/docs" "$W/docs"; mkdir -p "$W/docs/data"
  cp -r "$Q4_HOME/results/evidence" "$W/results/evidence"; cp "$Q4_HOME"/results/*.md "$W/results/"; mkdir -p "$W/results/optimizations"; cp "$Q4_HOME/results/optimizations/NOTES.md" "$W/results/optimizations/"; cp "$Q4_HOME/FACTS.md" "$W/"; mkdir -p "$W/experiments"; cp "$Q4_HOME/experiments/ITERATIONS.md" "$W/experiments/" 2>/dev/null
  PROMPT_FILE="$Q4_HOME/results/site-v3/prompt-plan.md"
elif [ "$PHASE" = review ]; then
  PROMPT_FILE="$Q4_HOME/results/site-v3/prompt-review.md"
elif [ "$PHASE" = unity ]; then
  PROMPT_FILE="$Q4_HOME/results/site-v3/prompt-unity.md"
elif [ "$PHASE" = hw ]; then
  PROMPT_FILE="$Q4_HOME/results/site-v3/prompt-hw.md"
else
  PROMPT_FILE="$Q4_HOME/results/site-v3/prompt-build.md"
fi
python3 - "$PORT" "$A" "$Q4_HOME" "$RADIANCE_API_KEY" <<'PY'
import json,sys
port,A,h,key=sys.argv[1:5]
m=json.load(open(h+'/configs/pi-models.json')); m['providers']['local']['baseUrl']=f'http://127.0.0.1:{port}/v1'; m['providers']['local']['apiKey']=key
json.dump(m,open(A+'/models.json','w'),indent=2); json.dump({"compaction":{"reserveTokens":32768}},open(A+'/settings.json','w'),indent=2)
PY
sed "s#INKLING_HARNESS#$HARNESS#g" "$PROMPT_FILE" > "$W/TASK-$PHASE.md"
echo "start $PHASE $(date +%T)"
( cd "$W" && timeout "$CAP" "$HARNESS/tools/pi-1.7.0/node_modules/.bin/pi" --provider local --model qwen4-35b-a3b --thinking high \
   --agent-dir "$A" -e "$HARNESS/bench-suite-local/pi/ext/keep-last-images.ts" --session-dir "$W/sessions-$PHASE" --session-id "pi-site-$PHASE" \
   --print "$(cat TASK-$PHASE.md)" > "$Q4_HOME/results/site-v3/pi-$PHASE.out" 2>> "$Q4_HOME/results/site-v3/pi-$PHASE.err" ); echo "exit $? $PHASE $(date +%T)"
