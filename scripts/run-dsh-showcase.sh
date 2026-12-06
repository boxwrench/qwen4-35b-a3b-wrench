#!/usr/bin/env bash
# One showcase arm under the DSH harness (DeepSeek Harness, dsh 0.2.0-rc.2), Qwen4 on Radiance, graded by the same hidden
# checker as the pi runs:
#   SC_DIR=<suite> bash scripts/run-dsh-showcase.sh <label> <arm> <cap_seconds>
# Config: configs/qwen4-radiance-high.cordis.yml (context 131072, maxTokens 32768, thinking high, web_fetch on,
# web_search off). The brief is the suite's ENV_NOTE + tasks/<arm>.md, exactly as run_pi.sh composes it.
# Sandbox: dsh's default workspace-write (writes confined to the work folder plus an ephemeral /tmp; network open),
# approvals never asked in headless. A max-tokens stop is resumed with "Continue." while time remains, like run_pi.sh.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"
label=${1:?label}; arm=${2:?arm}; cap=${3:-3600}; SC_DIR=${SC_DIR:?SC_DIR}
PATCH="$Q/configs/qwen4-radiance-high.cordis.yml"; PY="$HOME/.venvs/bench/bin/python"
# dsh is an nvm-installed node package; systemd services do not load nvm, so put its bin dir on PATH
export PATH="$HOME/.nvm/versions/node/v24.19.0/bin:$PATH"; command -v dsh >/dev/null || { echo "dsh not found" >&2; exit 127; }
set -a; . "$Q/radiance-compose/.env"; set +a
export RADIANCE_API_KEY="${RADIANCE_API_KEY:-${API_KEY:-$(grep -E '^[A-Z_]*API_KEY=' "$Q/radiance-compose/.env" | head -1 | cut -d= -f2-)}}"
unset DSH_PERMISSION_MODE
iso="${DSH_ISO_BASE:-$HOME/bench-iso}/dsh-$label/$(head -c 6 /dev/urandom | od -An -tx1 | tr -d ' \n')"; d="$iso/work"; mkdir -p "$d"
out="$Q/results/runs/$label/showcase"; mkdir -p "$out"
log(){ echo "[$(date '+%F %T')] $*" | tee -a "$out/progress.log"; }
bash "$SC_DIR/setup_arm.sh" "$arm" "$d" >/dev/null || { log "setup failed for $arm"; exit 1; }
env_note=$(python3 -c 'import re,sys; t=open(sys.argv[1]).read(); m=re.search(r"ENV_NOTE=\"(.*?)\"\n", t, re.S); print(m.group(1).replace("\\\n","").replace("\\$","$"))' "$SC_DIR/run_showcase.sh")
prompt="$env_note"$'\n\n'"$(cat "$SC_DIR/tasks/$arm.md")"
printf '%s\n' "$prompt" > "$iso/prompt.txt"
log "=== dsh $label arm=$arm cap=${cap}s in $d (MemAvailable $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) MB)"
t0=$(date +%s)
(cd "$d" && timeout "$cap" dsh --profile headless --patch "$PATCH" --json "$prompt" > "$iso/events.jsonl" 2> "$iso/stderr.log")
rc=$?; conts=0
while [ $rc -ne 0 ] && [ $rc -ne 124 ] && [ $conts -lt "${MAX_CONTINUES:-5}" ]; do
  last=$(ls -t "$iso"/events.jsonl "$iso"/events_cont_*.jsonl 2>/dev/null | head -1)
  grep -q -i -E 'max.?tokens|"length"|EMPTY_RESPONSE' <(tail -n 5 "$last") || break
  left=$(( cap - ($(date +%s) - t0) )); [ $left -gt 120 ] || break
  sid=$(grep -o 'session-[0-9a-f-]*' "$iso/events.jsonl" | head -1); conts=$((conts+1))
  log "   max-tokens stop; continuation $conts (${left}s left)"
  (cd "$d" && timeout "$left" dsh --profile headless --patch "$PATCH" --session-id "$sid" --json "Continue." > "$iso/events_cont_$conts.jsonl" 2>> "$iso/stderr.log")
  rc=$?
done
t1=$(date +%s); wall=$((t1 - t0))
log "dsh exit $rc wall ${wall}s continues $conts"
# deliverables + logs into the run folder (no vendor copy, no chrome profile)
rsync -a --exclude vendor --exclude .chrome --exclude data "$d/" "$out/"
cp "$iso"/events*.jsonl "$iso/stderr.log" "$iso/prompt.txt" "$out/" 2>/dev/null
contam=$(cat "$iso"/events*.jsonl 2>/dev/null | grep -c -E 'reference/|/hidden/|check_[a-z_]+\.py|grade\.py|page\.py' || true)
# grade the work folder (graders write grader_view_*.png and showcase_checks.json into it)
"$PY" "$SC_DIR/hidden/check_${arm}.py" "$d" > "$out/showcase_checker.log" 2>&1
cp "$d"/showcase_checks.json "$d"/grader_view_*.png "$out/" 2>/dev/null
score=$(grep -o 'passed [0-9]*/[0-9]*' "$out/showcase_checker.log" | tail -1)
python3 - "$out/run.json" "$arm" "$label" "$rc" "$wall" "$conts" "$t0" "$t1" "$d" "$contam" "$score" "$iso/events.jsonl" <<'PY'
import json,sys
p,arm,label,rc,wall,conts,t0,t1,d,contam,score,ev=sys.argv[1:13]
usage={"inputTokens":0,"outputTokens":0,"steps":0}
try:
    for l in open(ev):
        e=json.loads(l)
        if e.get("type")=="status" and e.get("phase")=="step_end":
            u=e.get("usage") or {}; usage["steps"]+=1
            usage["inputTokens"]+=u.get("inputTokens",0); usage["outputTokens"]+=u.get("outputTokens",0)
except Exception: pass
json.dump({"harness":"dsh","dsh_version":"0.2.0-rc.2","config":"configs/qwen4-radiance-high.cordis.yml","arm":arm,"label":label,
           "exit":int(rc),"timed_out":rc=="124","start":int(t0),"end":int(t1),"wall_s":int(wall),"continues":int(conts),
           "workdir":d,"effort":"high","model_id":"qwen4-35b-a3b","grader_refs_in_transcript":int(contam),"score":score,
           "usage":usage},open(p,"w"),indent=1)
PY
log "   checker ($arm): ${score:-no score}; grader references in transcript: $contam"
