#!/usr/bin/env bash
# Hourly check for meaningful Radiance updates. Read-only: queries Codeberg's public API and Docker Hub, diffs against the
# previous snapshot, and (only if something changed) asks an Ember to judge what matters for OUR setup and append a short entry to
# results/radiance/UPDATES.md. It never upgrades, restarts or posts anything. Usage: bash scripts/radiance-watch.sh [--no-ember]
set -u
Q4_HOME="$(cd "$(dirname "$0")/.." && pwd)"; cd "$Q4_HOME"
W=results/radiance/watch; mkdir -p "$W"; STAMP=$(date +%Y%m%d-%H%M)
python3 - "$W" "$STAMP" <<'PY'
import json,sys,os,glob,time,datetime,subprocess,urllib.request
W,STAMP=sys.argv[1:3]
def get(u):
    last=None
    for i in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'bench-readonly'}),timeout=100))
        except Exception as e:
            last=e; time.sleep(5*(i+1))
    raise last
B='https://codeberg.org/api/v1/repos/StillDeadcode/radiance'
KEY=('qwen4','qwen 4','dflash','dflash2','r9700','gfx1201','rdna4','tp2','tp 2','reasoning','i8','kv-cache','kv cache','iq8r','tool call','tool_call','hadamard','mtp','openai','chat/completions','/v1/','crash','hang','regress','memory','swap')
now=datetime.datetime.now(datetime.timezone.utc)
snaps=sorted(glob.glob(os.path.join(W,'snap-*.json')))
good=[x for x in snaps if 'error' not in json.load(open(x))]
prev=json.load(open(good[-1])) if good else None
since=datetime.datetime.fromisoformat(prev['taken_at']) if prev else now-datetime.timedelta(hours=12)
snap={'taken_at':now.isoformat(),'since':since.isoformat(),'baseline':prev is None}
errs=[]
try:
    snap['tags']=[(t['name'],t['commit']['created'][:16]) for t in get(B+'/tags?limit=6')]
except Exception as e: errs.append('tags: '+str(e)[:60])
try:
    snap['commits']=[{'sha':c['sha'][:8],'date':c['commit']['author']['date'][:16],'msg':c['commit']['message'].split('\n')[0][:120]} for c in get(B+'/commits?limit=12&stat=false&files=false&verification=false')]
except Exception as e: errs.append('commits: '+str(e)[:60])
items=[]
for kind,path in (('issue','/issues?type=issues&state=all&sort=recentupdate&limit=15'),('pr','/pulls?state=all&sort=recentupdate&limit=15')):
    try:
        for x in get(B+path):
            upd=datetime.datetime.fromisoformat(x['updated_at'].replace('Z','+00:00'))
            if upd>since:
                body=(x.get('body') or '')[:600].replace('\r','')
                text=(x['title']+' '+body).lower()
                items.append({'kind':kind,'number':x['number'],'state':x['state'],'updated':x['updated_at'][:16],'title':x['title'][:140],'keywords':[k for k in KEY if k in text][:6],'body':body})
    except Exception as e: errs.append(kind+'s: '+str(e)[:60])
snap['changed_items']=items
if errs: snap['partial_errors']=errs
if len(errs)>=4: snap['error']='codeberg unreachable: '+'; '.join(errs)
try:
    snap['docker_tags']=[(t['name'],t['last_updated'][:16]) for t in get('https://hub.docker.com/v2/repositories/stilldeadcode/radiance/tags?page_size=6')['results']]
except Exception as e:
    snap['docker_error']=str(e)
try:
    snap['local_image']=subprocess.run(['docker','images','stilldeadcode/radiance','--format','{{.Tag}} {{.ID}} {{.CreatedSince}}'],capture_output=True,text=True,timeout=30).stdout.strip()
except Exception as e:
    snap['local_image']='?'
snap['new_tags']=[t for t in snap.get('tags',[]) if not prev or t not in prev.get('tags',[])]
snap['new_commits']=[c for c in snap.get('commits',[]) if not prev or c['sha'] not in {x['sha'] for x in prev.get('commits',[])}]
json.dump(snap,open(os.path.join(W,f'snap-{STAMP}.json'),'w'),indent=1)
changed=bool(snap['new_tags'] or snap['new_commits'] or snap.get('changed_items'))
open(os.path.join(W,'last-changed.txt'),'w').write('yes' if changed else 'no')
print('new tags',len(snap['new_tags']),'| new commits',len(snap['new_commits']),'| changed issues/PRs',len(snap.get('changed_items',[])),'| error',snap.get('error'))
PY
CH=$(cat "$W/last-changed.txt"); SNAP="$W/snap-$STAMP.json"
if [ "$CH" != yes ]; then echo "- $(date '+%Y-%m-%d %H:%M'): no new tags, commits, issues or PRs since the last check." >> results/radiance/UPDATES.md; exit 0; fi
[ "${1:-}" = "--no-ember" ] && { echo "changes found; skipped Ember (--no-ember)"; exit 0; }
cat > "$W/prompt-$STAMP.md" <<EOP
# Task W: judge Radiance updates for our setup (read the snapshot; write ONE entry; change nothing else)

HARD RULES: your workspace is THIS folder. Relative paths only. Never use /tmp, /proc, ~ or an absolute path; do not run docker, git, curl or any model call; do not inspect other processes; never read radiance-compose/.env, *.rad or *.gguf. Edit ONLY results/radiance/UPDATES.md (append one entry at the end). Do not claim anything you cannot see in the snapshot; mark guesses as guesses.

Our setup: Radiance Docker image stilldeadcode/radiance:latest (2.5.0 when installed), model qwen4-35b-a3b-iq8r-df2.rad (int8 weights, DFlash2 drafter, tp 2 on two Radeon AI PRO R9700, kv-cache i8, max-model-len 200000), OpenAI-compatible API used by the pi coding agent with high reasoning; we found that reasoning_effort "off" is rejected (needs "none"). Context: results/radiance/ACTIVITY.md. The new snapshot is $SNAP (keys: new_tags, new_commits, changed_items with keywords, docker_tags, local_image, since). The previous entries are at the end of results/radiance/UPDATES.md.
Write one entry headed "### <date and time>" with: (1) a one-line verdict: UPGRADE NOW / WAIT / NOTHING MEANINGFUL; (2) up to 5 bullets of what matters to us and why (new release or Docker tag newer than our local image, fixes or features touching Qwen4, DFlash2, int8/i8 KV, tp 2, RDNA4/gfx1201, the OpenAI endpoint, tool calls, reasoning effort, memory or swap, crashes; breaking changes or regressions that would hurt us); (3) one line "ignore:" for the rest in a few words. Be brief and concrete; cite issue/PR numbers and tag names.
EOP
timeout 900 muse exec --model muse-ember-1.0 --reasoning-effort xhigh --trust-workspace --disable-approval --prompt-file "$W/prompt-$STAMP.md" > "$W/ember-$STAMP.out" 2>&1
echo "ember done: $(tail -c 200 "$W/ember-$STAMP.out" | tr '\n' ' ')"
