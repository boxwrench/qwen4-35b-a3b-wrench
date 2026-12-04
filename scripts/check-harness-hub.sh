#!/usr/bin/env bash
# Watch harness-hub's Qwen4-35B-A3B harness adapters: live training progress (their public dashboard) and any published model repos.
# Usage: bash scripts/check-harness-hub.sh   (read-only; uses curl and python3)
cd "$(dirname "$0")/.." || exit 1
python3 - <<'PY'
import json,time,urllib.request
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'bench-readonly'}),timeout=40))
try:
    j=get('https://harness-hub-harness-adapters-live.hf.space/api/state')
    c=j['config']; print('base model:',c['model']['id'],'| task pool:',c['task_pool']['name'],c['task_pool']['n'],'| max steps',c['max_steps'])
    now=time.time()
    for k,r in j['runs'].items():
        l=r.get('live') or {}; st=l.get('step',0); mx=l.get('max_steps',c['max_steps']); t0=l.get('started_at',now)
        rate=(now-t0)/st/60 if st else None; eta=((mx-st)*rate/60) if rate else None
        ser=r.get('series') or []; sr=ser[-1].get('solve_rate') if ser else None
        print(f"  {k:9s} {r.get('status'):9s} step {st}/{mx}  solve_rate {sr if sr is None else round(sr,2)}  {('~%.0f min/step, ~%.0f h left'%(rate,eta)) if rate else ''}  checkpoints {len(r.get('checkpoints') or [])}")
except Exception as e: print('dashboard:',e)
try:
    m=get('https://huggingface.co/api/models?author=harness-hub&limit=100&sort=lastModified')
    q=[x['id'] for x in m if 'qwen4' in x['id'].lower()]
    print('published Qwen4 repos in harness-hub:',q or 'none yet')
except Exception as e: print('hub:',e)
PY
