#!/usr/bin/env bash
# Let Qwen4 redesign its own results page. Copies docs/ into results/redesign/work/, runs pi once (high effort, no clock),
# leaves the result in results/redesign/work/docs/index.html for the owner to review. Nothing is published by this script.
# Env: Q4_PORT (default 18497), INKLING_REPO (harness), CAP (seconds, default 2400).
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; HARNESS="${INKLING_REPO:-$HOME/models/inkling-2-mini-3d-coder}"
PORT="${Q4_PORT:-18497}"; CAP="${CAP:-2400}"
W="$Q4_HOME/results/redesign/work"; A="$Q4_HOME/results/redesign/agent"
curl -s -m3 "http://127.0.0.1:$PORT/v1/models" | grep -q qwen || { echo "no Qwen server on $PORT"; exit 1; }
rm -rf "$W" "$A"; mkdir -p "$W" "$A/sessions"
cp -r "$Q4_HOME/docs" "$W/docs"; mkdir -p "$W/results"; cp "$Q4_HOME"/results/*.md "$W/" 2>/dev/null; cp "$Q4_HOME"/results/*.md "$W/results/"; cp "$Q4_HOME/FACTS.md" "$W/"
cp "$Q4_HOME/results/redesign/prompt.md" "$W/TASK.md"
sed -i "s#INKLING_HARNESS#$HARNESS#g" "$W/TASK.md"
python3 - "$PORT" "$A" "$Q4_HOME" <<'PY'
import json,sys
port,A,h=sys.argv[1:4]
m=json.load(open(h+'/configs/pi-models.json')); m['providers']['local']['baseUrl']=f'http://127.0.0.1:{port}/v1'
json.dump(m,open(A+'/models.json','w'),indent=2); json.dump({"compaction":{"reserveTokens":32768}},open(A+'/settings.json','w'),indent=2)
PY
echo "start $(date +%T)"
( cd "$W" && timeout "$CAP" "$HARNESS/tools/pi-1.7.0/node_modules/.bin/pi" --provider local --model qwen4-35b-a3b --thinking high \
   --agent-dir "$A" -e "$HARNESS/bench-suite-local/pi/ext/keep-last-images.ts" --session-dir "$W/sessions" --session-id pi-redesign \
   --print "$(cat TASK.md)" > "$Q4_HOME/results/redesign/pi.out" 2>> "$Q4_HOME/results/redesign/pi.err" ); echo "exit $? $(date +%T)"
