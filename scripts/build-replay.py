#!/usr/bin/env python3
"""Build a "watch it build" replay page for one run from its pi session log alone:
left, the commands and code Qwen wrote, typed out over the time it was generating them, with short command output;
right, the image Qwen was looking at (its own renders, embedded in the session log at the moment it read them).

  scripts/build-replay.py <label> [--title "..."]
Writes docs/build/<label>/index.html and docs/build/<label>/img/*.jpg. Thinking is not shown; everything else is the
session log verbatim (long outputs trimmed)."""
import argparse, base64, glob, html, json, os, re, subprocess, sys, tempfile
from datetime import datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser(); ap.add_argument("label"); ap.add_argument("--title", default="")
a = ap.parse_args()
sess = sorted(glob.glob(f"{R}/results/runs/{a.label}/*/sessions/*.jsonl"))
if not sess:
    sys.exit(f"no session log for {a.label}")
out = f"{R}/docs/build/{a.label}"; os.makedirs(f"{out}/img", exist_ok=True)
rows = [json.loads(l) for f in sess for l in open(f)]
ts = lambda r: datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).timestamp()
t0 = min(ts(r) for r in rows if r.get("type") == "message")
ev, nimg, prev_end = [], 0, 0.0


def trim(s, n=14, w=160):
    lines = s.splitlines(); more = len(lines) - n
    lines = [l if len(l) <= w else l[:w] + " …" for l in lines[:n]]
    return "\n".join(lines) + (f"\n… ({more} more lines)" if more > 0 else "")


def save_img(b64):
    global nimg
    nimg += 1; name = f"{nimg:04d}.jpg"
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(base64.b64decode(b64)); p = f.name
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", "scale='min(1100,iw)':-2", "-q:v", "4", f"{out}/img/{name}"], check=True)
    os.unlink(p); return name


for r in rows:
    if r.get("type") != "message":
        continue
    m = r["message"]; t = ts(r) - t0; c = m.get("content") or []
    if m.get("role") == "assistant":
        dur = (m.get("durationMs") or 0) / 1000; start = max(prev_end, t - dur)
        for x in c:
            if x.get("type") == "text" and x["text"].strip():
                ev.append({"s": start, "e": t, "k": "say", "x": x["text"].strip()})
            elif x.get("type") == "toolCall":
                g = x.get("arguments") or {}; n = x.get("name")
                if n == "bash":
                    ev.append({"s": start, "e": t, "k": "cmd", "x": g.get("command", "")})
                elif n == "write":
                    ev.append({"s": start, "e": t, "k": "write", "p": g.get("path", ""), "x": g.get("content", "")})
                elif n == "edit":
                    eds = g.get("edits") or []
                    if isinstance(eds, str):
                        try: eds = json.loads(eds)
                        except Exception: eds = [{"newText": eds}]
                    ev.append({"s": start, "e": t, "k": "edit", "p": g.get("path", ""), "x": "\n···\n".join(e.get("newText", "") for e in eds if isinstance(e, dict))})
                elif n == "read":
                    ev.append({"s": t, "e": t, "k": "read", "p": g.get("path", "")})
                else:
                    ev.append({"s": t, "e": t, "k": "cmd", "x": f"{n} {json.dumps(g)[:200]}"})
        prev_end = t
    elif m.get("role") == "toolResult":
        texts = [x.get("text", "") for x in c if x.get("type") == "text"]
        for x in c:
            if x.get("type") == "image":
                ev.append({"s": t, "e": t, "k": "img", "i": save_img(x["data"])})
        if texts and m.get("toolName") in ("bash",):
            o = "\n".join(texts).strip()
            if o: ev.append({"s": t, "e": t, "k": "out", "x": trim(o), "err": bool(m.get("isError"))})
        prev_end = max(prev_end, t)

WORK = re.compile(r"/home/[^/\s]+/models/qwen4-35b-a3b/results/pi-iso-[^/\s]+/[0-9a-f]+/work")
for e in ev:
    for k in ("x", "p"):
        if isinstance(e.get(k), str):
            e[k] = re.sub(r"/home/[^/\s]+", "~", WORK.sub("~/work", e[k]))
T = max(e["e"] for e in ev) if ev else 1
title = a.title or a.label
meta = {"label": a.label, "title": title, "T": T, "images": nimg}
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Watch it build</title><meta name="description" content="Replay of {html.escape(title)}: Qwen's commands and code beside what it was looking at.">
<style>
:root{{--bg:#0d1016;--panel:#121722;--fg:#d8dee9;--mut:#7f8a9c;--acc:#ff9d3c;--cmd:#8fd18f;--path:#79b8ff;--err:#ff7b72;--line:#242c3a}}
*{{box-sizing:border-box}}html,body{{height:100%}}body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,sans-serif;display:flex;flex-direction:column}}
header{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line)}}
header h1{{font-size:16px;margin:0}}header .m{{color:var(--mut);font-size:13px}}a{{color:var(--path)}}
main{{flex:1;display:grid;grid-template-columns:1fr 1fr;min-height:0}}@media(max-width:820px){{main{{grid-template-columns:1fr;grid-template-rows:1fr 1fr}}}}
#term{{overflow:hidden;padding:12px 16px;font:12.5px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;word-break:break-word;border-right:1px solid var(--line);display:flex;flex-direction:column;justify-content:flex-end}}
#view{{display:flex;flex-direction:column;align-items:center;justify-content:center;background:#0a0c10;padding:10px;min-height:0}}
#view img{{max-width:100%;max-height:calc(100% - 28px);object-fit:contain;border-radius:6px}}#cap{{color:var(--mut);font:12px ui-monospace,monospace;margin-top:6px}}
.cmd{{color:var(--cmd)}}.cmd::before{{content:"$ ";color:var(--mut)}}.say{{color:#e8d8b8;font-family:system-ui,sans-serif}}.out{{color:var(--mut)}}.err{{color:var(--err)}}
.file{{color:var(--path)}}.code{{color:#c9d1d9;border-left:2px solid var(--line);padding-left:8px;display:block}}.ev{{margin:0 0 6px}}
footer{{display:flex;gap:10px;align-items:center;padding:8px 16px;border-top:1px solid var(--line)}}#scrub{{flex:1}}button,select{{background:var(--panel);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:4px 10px}}
#clock{{font:13px ui-monospace,monospace;color:var(--acc);min-width:110px}}
</style></head><body>
<header><h1>Watch it build: {html.escape(title)}</h1><span class="m">Qwen4-35B-A3B, unattended · left: the commands and code it wrote, typed over the time it spent generating them · right: the image it was looking at</span>
<span class="m"><a href="../../games.html">Games</a> · <a href="../../index.html">Results</a></span></header>
<main><div id="term"></div><div id="view"><img id="img" alt="What Qwen was looking at"><div id="cap">no image yet</div></div></main>
<footer><button id="play">Pause</button><select id="speed"><option value="0">fit to 2 min</option><option value="10">10×</option><option value="30">30×</option><option value="1">1×</option></select>
<input id="scrub" type="range" min="0" max="1000" value="0"><span id="clock"></span></footer>
<script>
const META={json.dumps(meta).replace("</", "<\\/")}; const EV={json.dumps(ev).replace("</", "<\\/")};
const term=document.getElementById('term'), img=document.getElementById('img'), cap=document.getElementById('cap'), clock=document.getElementById('clock'), scrub=document.getElementById('scrub');
const esc=s=>s.replace(/[&<>]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;'}})[c]);
const fmt=t=>{{t=Math.max(0,t);return 't+'+String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0')}};
function block(e,f){{ const x=e.x||''; const part=f>=1?x:x.slice(0,Math.floor(x.length*f));
  if(e.k==='cmd') return '<div class="ev cmd">'+esc(part)+'</div>';
  if(e.k==='say') return '<div class="ev say">'+esc(part)+'</div>';
  if(e.k==='out') return '<div class="ev '+(e.err?'err':'out')+'">'+esc(x)+'</div>';
  if(e.k==='write'||e.k==='edit') return '<div class="ev"><span class="file">'+(e.k==='write'?'write ':'edit ')+esc(e.p)+'</span><span class="code">'+esc(part)+'</span></div>';
  if(e.k==='read') return '<div class="ev out">read '+esc(e.p)+'</div>';
  return ''; }}
let lastImg=null;
window.__render=function(t){{
  let h=[], im=null, imt=0, imp='';
  for(let i=0;i<EV.length;i++){{ const e=EV[i]; if(e.s>t) break;
    if(e.k==='img'){{ im=e.i; imt=e.s; continue; }}
    if(e.k==='read'&&/\\.(png|jpe?g)$/i.test(e.p)) imp=e.p;
    const f=e.e>e.s? Math.min(1,(t-e.s)/(e.e-e.s)) : 1; h.push(block(e,f)); }}
  term.innerHTML=h.slice(-60).join('');
  if(im!==lastImg){{ lastImg=im; if(im){{ img.src='img/'+im; }} }}
  cap.textContent= im? (imp||'image')+' · seen at '+fmt(imt) : 'no image yet';
  clock.textContent=fmt(t)+' / '+fmt(META.T); scrub.value=Math.round(1000*t/META.T); }};
let t=0, playing=true, last=performance.now();
function rate(){{ const v=+document.getElementById('speed').value; return v===0? META.T/120 : v; }}
function tick(now){{ if(playing){{ t+=(now-last)/1000*rate(); if(t>=META.T){{t=META.T;playing=false;document.getElementById('play').textContent='Replay';}} __render(t); }} last=now; requestAnimationFrame(tick); }}
document.getElementById('play').onclick=()=>{{ if(!playing&&t>=META.T) t=0; playing=!playing; document.getElementById('play').textContent=playing?'Pause':'Play'; }};
scrub.oninput=()=>{{ t=META.T*scrub.value/1000; __render(t); }};
if(!/[?&]still/.test(location.search)) requestAnimationFrame(tick); else {{ playing=false; __render(0); }}
</script></body></html>"""
open(f"{out}/index.html", "w").write(page)
print(f"wrote docs/build/{a.label}/index.html: {len(ev)} events, {nimg} images, {T:.0f} s")
