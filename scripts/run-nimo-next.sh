#!/usr/bin/env bash
# After the 10:52 fault (2026-12-06): concurrency probe on a freshly restarted server, then the remaining memes with the
# retrying queue (2 slots if 2 streams ran clean, else 1). The watchdog unit q4-nimo-watchdog restarts the server on faults.
set -u
Q="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q"; LOG=results/radiance/nimo-memes.log
log(){ echo "[$(date '+%F %T')] $*" >> $LOG; }
up(){ curl -s -m10 http://127.0.0.1:18080/v1/status | grep -q '"registration":"ready"'; }
until up; do sleep 20; done
log "concurrency probe on the restarted server"
python3 scripts/nimo-concurrency.py results/radiance/nimo-concurrency.json 1,2,4 >> $LOG 2>&1
ok2=$(python3 -c "import json;r=json.load(open('results/radiance/nimo-concurrency.json'));L={l['concurrency']:l for l in r['levels']};l=L.get(2);print(1 if l and l['server_alive_after'] and not any(s['error'] for s in l['streams']) else 0)" 2>/dev/null || echo 0)
slots=$([ "$ok2" = 1 ] && echo 2 || echo 1)
until up; do sleep 20; done
log "concurrency probe done; queue with $slots slot(s)"
NIMO_SLOTS=$slots NIMO_LIST="spiderman rollsafe mindblown micdrop leo dealwithit jimstare" exec bash scripts/run-nimo-memes-retry.sh
