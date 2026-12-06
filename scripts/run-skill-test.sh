#!/usr/bin/env bash
# meme-gif-maker skill, end to end (2026-12-06, owner: "formalize a dsh/pi skill for Qwen 4, meme gif maker. See if it can do
# it end to end"). Same short request and the same clip.mp4 for both harnesses; the skill sits in the work folder under
# .agents/skills/meme-gif-maker (pi needs --approve for project skills in print mode: PI_MCP=1 makes run_pi.sh pass it;
# DSH work folders live outside the git repo so DSH's project root is the work folder). Hidden checker: check_skill_mindblown.py.
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; LOG=results/radiance/skill-test.log; SC=$HOME/models/reference/meme-skill
log(){ echo "[$(date '+%F %T')] $*" >> $LOG; }
set -a; . radiance-compose/.env; set +a; K="${RADIANCE_API_KEY:-${API_KEY:-}}"; [ -z "$K" ] && K=$(grep -E '^[A-Z_]*API_KEY=' radiance-compose/.env | head -1 | cut -d= -f2-)
( l=q4rad-skill-mindblown-pi-S4r-high; log "START $l (pi)"
  PI_MCP=1 SC_DIR=$SC SC_ARM=skill_mindblown Q4_API_KEY="$K" Q4_EXTERNAL=1 Q4_PORT=8000 bash scripts/run-qwen4-bench.sh $l showcase S4r high 2700 > results/radiance/par-$l.log 2>&1
  log "END $l exit $?; $(tail -1 results/runs/$l/showcase/showcase_checker.log 2>/dev/null)" ) &
( l=q4rad-skill-mindblown-dsh-high; log "START $l (dsh)"
  SC_DIR=$SC bash scripts/run-dsh-showcase.sh $l skill_mindblown 2700 > results/radiance/par-$l.log 2>&1
  log "END $l exit $?; $(tail -1 results/runs/$l/showcase/showcase_checker.log 2>/dev/null)" ) &
wait; log "=== SKILL TEST DONE ==="
