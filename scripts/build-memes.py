#!/usr/bin/env python3
"""Build docs/memes.html: Qwen's meme homages. Homage only: the originals are never shown or named. Each card shows
Qwen's looping 3D recreation, the neutral scene text it was given, its checker score and a live page.
Run after build-site.py (videos and live pages are staged from results/evidence/q4rad-meme-*)."""
import glob, html, json, os, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"; e = html.escape
runs = {r["label"]: r for r in json.load(open(D / "data" / "site-data.json"))}
REELS = [(f"assets/memes/{p.stem}.mp4", f"assets/memes/{p.stem}-poster.jpg") for p in sorted((D / "assets" / "memes").glob("reel*.mp4"))]
ORDER = ["bushes", "confused", "tea", "toast", "blink"]   # the reel's numbering; later rounds follow in label order
key = lambda l: (0 if "take2" in l else 1, ORDER.index(l.split("q4rad-meme-")[1].split("-")[0]) if l.split("q4rad-meme-")[1].split("-")[0] in ORDER else 99, l)
# owner's pick where a meme has several runs (2026-12-06: the first bushes run, the yellow figure, reads better than take 2)
PREFER = {"bushes": "q4rad-meme-bushes-S4r-high"}
meme = lambda l: l.split("q4rad-meme-")[1].split("-")[0]
key = lambda l: (0 if ("take2" in l or PREFER.get(meme(l)) == l) else 1, ORDER.index(meme(l)) if meme(l) in ORDER else 99, l)
labs = sorted([l for l in (os.path.basename(p) for p in glob.glob(str(R / "results" / "evidence" / "q4rad-meme-*")))
               if meme(l) not in PREFER or PREFER[meme(l)] == l], key=key)
PK = D / "assets" / "memes" / "packs.json"   # written by build-meme-pack.py (pack split into zips, 2026-12-07)
_pk = json.loads(PK.read_text()) if PK.is_file() else None

# Later homages the owner picked (2026-12-06), made on a second machine; staged by stage-more-memes.py
MAN = D / "assets" / "memes" / "more" / "manifest.json"
more = json.loads(MAN.read_text()) if MAN.is_file() else {}
MINUTES = {"leo": 54, "spiderman": 50, "mindblown": 45, "dealwithit": 53, "micdrop": 100, "rollsafe": 100, "ohhh": 22, "peek-kit": 25, "peek-7c": 25, "shaq": 60, "pizzafire": 47, "pikachu": 58, "cinema": 35, "facepalm": 85, "squint": 17, "rubbing": 78, "cat": 56, "whiplash": 29, "giggle": 78, "jonah": 18, "khaby": 46, "hamm": 19, "math": 20, "nicholson": 41, "chappelle": 58, "science": 27, "jawline": 60, "smug": 21, "unsure": 37, "wave": 26, "glare": 45, "giveaway": 19, "dumpster": 54, "slowclap": 53, "chili": 32, "impatient": 72, "nervous": 44}
ON = {"halo": "the Strix Halo", "rad": "two R9700s", "both": "the Strix Halo, then two R9700s", "radhalo": "two R9700s, then the Strix Halo", "halorad": "the Strix Halo, then two R9700s", "radhalorad": "two R9700s, the Strix Halo, then two R9700s again"}
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
def followups(note):
    m = re.search(r"\b(one|two|three|four|five|six)\s+follow-ups?\b", note or "")
    return WORDS[m.group(1)] if m else 0
items = []   # one entry per meme; numbers match the pack numbers
for n, lab in enumerate(labs, 1):
    r = runs.get(lab)
    if not r or not r.get("video"): continue
    live = D / "assets" / "live-evidence" / lab / "index.html"
    items.append(dict(n=n, poster=(r.get("posters") or [""])[0], video=r["video"], kind="bench",
                      badge=re.sub(r"^(checker|grader)\s+", "", str(r.get("checker") or "")),
                      label="The prompt Qwen got", scene=(R / "results" / "evidence" / lab / "prompt.txt").read_text().strip(),
                      note="", fu=0, min=round((r.get("wall_s") or 0) / 60), on="two R9700s",
                      live=f"assets/live-evidence/{lab}/index.html" if live.is_file() else ""))
for slug, m in more.items():   # Radiance runs that were only in the pack: numbered with the first homages
    if m["how"] != "rad": continue
    bench = "wall_s" in m
    items.append(dict(n=len(items) + 1, poster=m["poster"], video=m["video"], kind="bench" if bench else "skill", badge="7/7" if bench else "skill",
                      label="The prompt Qwen got" if bench else "The scene", scene=m["scene"], note="" if bench else m.get("note", ""),
                      fu=0 if bench else followups(m.get("note")), min=round(m["wall_s"] / 60) if bench else MINUTES.get(slug, 0),
                      on="two R9700s", live=m["live"]))
later = [(k, v) for k, v in more.items() if v["how"] != "rad"]   # pack numbers 17+ in manifest order
for i, (slug, m) in enumerate(later, len(items) + 1):
    bench = m["how"] == "bench"
    items.append(dict(n=i, poster=m["poster"], video=m["video"], kind="bench" if bench else "skill", badge="7/7" if bench else "skill",
                      label="The prompt Qwen got" if bench else "What the clip shows", scene=m["scene"], note=m.get("note", ""),
                      fu=followups(m.get("note")), min=MINUTES.get(slug, 0), on=ON.get(m.get("machine", "halo"), "two R9700s"), live=m["live"]))
items.sort(key=lambda x: x["n"])
total, hours = len(items), round(sum(x["min"] for x in items) / 60)
one_msg = sum(1 for x in items if x["fu"] == 0)
SKILL = "https://github.com/boxwrench/qwen4-35b-a3b-wrench/tree/main/skills/meme-gif-maker"

def card(x):
    tags = f'<span class="b">{e(x["badge"])}</span>' + (f'<span class="b f">+{x["fu"]} fix{"es" if x["fu"] > 1 else ""}</span>' if x["fu"] else '<span class="b o">one message</span>')
    return (f'<a class="card" href="{e(x["video"])}" data-n="{x["n"]}" id="m{x["n"]}"><span class="media"><img src="{e(x["poster"])}" alt="" loading="lazy" decoding="async" width="640" height="360"></span>'
            f'<span class="cap"><span class="row"><span class="no">No. {x["n"]}</span><span class="tags">{tags}</span></span><span class="sn">{e(x["scene"])}</span></span></a>')
newest = sorted(items, key=lambda x: -x["n"])
grid = "".join(card(x) for x in newest)
hero = "".join(f'<a class="tile" href="#m{x["n"]}" data-n="{x["n"]}"><img src="{e(x["poster"])}" alt="" width="640" height="360"><span>No. {x["n"]}</span></a>' for x in newest[:4])
packs = ""
if _pk:
    packs = "".join(f'<a class="pk" href="assets/memes/{e(p["file"])}" download><b>Part {i}</b><span>Nos. {int(p["range"][:2])}–{int(p["range"][3:])}</span><span>{p.get("count", "")}{" GIFs · " if p.get("count") else ""}{round(p["mb"])} MB</span></a>' for i, p in enumerate(_pk["parts"], 1))
reels = "".join(f'<video class="reel" controls playsinline preload="none" poster="{e(p)}"><source src="{e(v)}" type="video/mp4"></video>' for v, p in REELS)
data = json.dumps([{k: x[k] for k in ("n", "video", "poster", "kind", "badge", "label", "scene", "note", "fu", "min", "on", "live")} for x in items], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

CSS = r"""
:root{--bg:#0a0d12;--bg2:#11151d;--panel:#141922;--ink:#eef1f6;--mut:#98a2b0;--line:#262d3a;--acc:#ff9d5c;--on:#1a0d05;--media:#04060a;
--disp:ui-serif,"Iowan Old Style","Palatino Linotype",Palatino,Georgia,"DejaVu Serif",serif;--body:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color-scheme:dark}
@media(prefers-color-scheme:light){:root{--bg:#f4f1ea;--bg2:#e9e3d6;--panel:#fffdf7;--ink:#16181d;--mut:#5c6470;--line:#ded6c6;--acc:#c2410c;--on:#fff8f2;color-scheme:light}}
*{box-sizing:border-box;min-width:0}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 var(--body)}
a{color:var(--acc)}.wrap{max-width:1280px;margin:0 auto;padding:0 max(4vw,16px)}
nav.top{display:flex;flex-wrap:wrap;gap:4px 18px;padding:14px 0;font-size:14.5px;border-bottom:1px solid var(--line)}nav.top a{color:var(--mut);text-decoration:none}nav.top a:hover,nav.top a[aria-current]{color:var(--ink)}
.hero{display:grid;gap:28px;align-items:center;padding:36px 0 26px}@media(min-width:900px){.hero{grid-template-columns:1.05fr 1fr}}
h1{font:600 clamp(40px,5vw,68px)/1.02 var(--disp);letter-spacing:-.02em;margin:0 0 .25em}
.lede{color:var(--mut);font-size:18px;max-width:58ch;margin:0}.lede b{color:var(--ink);font-weight:600}
.stats{display:flex;flex-wrap:wrap;gap:10px 28px;margin:22px 0}.stats div{display:flex;flex-direction:column}.stats b{font:600 34px/1 var(--disp)}.stats span{color:var(--mut);font-size:13.5px}
.cta{display:flex;flex-wrap:wrap;gap:10px}.btn{display:inline-block;padding:10px 18px;border-radius:999px;background:var(--acc);color:var(--on);font-weight:650;text-decoration:none}.btn.g{background:transparent;color:var(--ink);border:1px solid var(--line)}
.mosaic{display:grid;grid-template-columns:1fr 1fr;gap:10px}.tile{position:relative;border-radius:14px;overflow:hidden;background:var(--media);aspect-ratio:16/9;display:block}
.tile img,.tile video,.media img,.media video{width:100%;height:100%;object-fit:cover;display:block}.tile span{position:absolute;left:8px;bottom:8px;background:#000a;color:#fff;font:600 12px var(--body);padding:2px 8px;border-radius:999px}
section{padding:30px 0}h2{font:600 clamp(28px,3.6vw,42px)/1.1 var(--disp);margin:0 0 .3em}.sub{color:var(--mut);max-width:72ch;margin:0 0 18px}
.bar{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(8px);display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;padding:10px 0;margin-bottom:14px;border-bottom:1px solid var(--line)}
.chip{font:inherit;font-size:14px;padding:6px 13px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}.chip[aria-pressed=true]{background:var(--acc);color:var(--on);border-color:var(--acc)}
.bar input{font:inherit;font-size:14px;padding:6px 12px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink);flex:1 1 180px;max-width:300px}
.bar select{font:inherit;font-size:14px;padding:6px 10px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink)}.count{color:var(--mut);font-size:13.5px;margin-left:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.card{display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;transition:transform .15s,border-color .15s}
.card:hover,.card:focus-visible{transform:translateY(-2px);border-color:var(--acc);outline:none}.card[hidden]{display:none}
.media{aspect-ratio:16/9;background:var(--media);display:block;position:relative;overflow:hidden}.media video,.tile video{position:absolute;inset:0}.cap{padding:10px 12px 12px;display:flex;flex-direction:column;gap:6px}
.row{display:flex;justify-content:space-between;align-items:center;gap:8px}.no{font:600 18px var(--disp)}.tags{display:flex;gap:5px}
.b{font-size:11.5px;font-weight:650;padding:2px 8px;border-radius:999px;background:var(--bg2);color:var(--mut);white-space:nowrap}.b.o{color:var(--acc)}.b.f{color:var(--ink)}
.sn{color:var(--mut);font-size:14px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.empty{color:var(--mut);padding:30px 0;text-align:center}
.packs{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}.pk{display:flex;flex-direction:column;gap:2px;padding:16px 18px;border-radius:14px;background:var(--panel);border:1px solid var(--line);text-decoration:none;color:var(--ink)}
.pk:hover{border-color:var(--acc)}.pk b{font:600 22px var(--disp);color:var(--acc)}.pk span{color:var(--mut);font-size:14px}
.steps{counter-reset:s;list-style:none;padding:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}
.steps li{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px;counter-increment:s}.steps li::before{content:counter(s);font:600 26px var(--disp);color:var(--acc);display:block}
.steps code,.how{font-family:var(--mono);font-size:13px}.steps code{background:var(--bg2);padding:1px 6px;border-radius:6px}
.how{display:block;background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin:8px 0 0;white-space:pre-wrap;overflow-wrap:anywhere}
.reel{width:100%;aspect-ratio:16/9;border-radius:14px;background:#000;margin-top:14px}
footer{border-top:1px solid var(--line);padding:24px 0 50px;color:var(--mut);text-align:center}
dialog{width:min(1100px,94vw);max-height:94vh;padding:0;border:1px solid var(--line);border-radius:16px;background:var(--panel);color:var(--ink);overflow:auto}dialog::backdrop{background:#000c}
.dv{width:100%;height:min(62vh,56vw);background:#000;display:block;object-fit:contain}.db{padding:16px 20px 20px;display:grid;gap:10px}
.dh{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.dh .no{font-size:26px}.dh .sp{flex:1}
.nb{font:inherit;font-size:20px;line-height:1;width:38px;height:38px;border-radius:999px;border:1px solid var(--line);background:var(--bg2);color:var(--ink);cursor:pointer}
.k{margin:0;color:var(--mut);font-size:12.5px;font-weight:650;text-transform:uppercase;letter-spacing:.05em}.ds{margin:0;font-size:17px}.dn{margin:0}.dm{margin:0;color:var(--mut);font-size:14px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.card{transition:none}}
"""
JS = r"""
const D=JSON.parse(document.getElementById('memes').textContent),by={};D.forEach(x=>by[x.n]=x);
const grid=document.getElementById('grid'),cards=[...grid.children],still=matchMedia('(prefers-reduced-motion: reduce)').matches;
// loops play only while on screen; off-screen cards go back to their poster so 50+ videos never decode at once
const vid=(src,poster)=>{const v=document.createElement('video');Object.assign(v,{muted:true,loop:true,playsInline:true,autoplay:true,poster,src});v.setAttribute('muted','');return v};
const io=new IntersectionObserver(es=>es.forEach(en=>{const m=en.target,img=m.querySelector('img'),v=m.querySelector('video'),x=by[m.dataset.n];
  if(en.isIntersecting&&!v&&!still){const nv=vid(x.video,x.poster);nv.addEventListener('playing',()=>img.hidden=true,{once:true});m.appendChild(nv);nv.style.display='none';nv.addEventListener('playing',()=>nv.style.display='',{once:true})}
  else if(!en.isIntersecting&&v){v.remove();img.hidden=false}}),{rootMargin:'120px'});
const media=el=>{el.dataset.n=el.closest('[data-n]').dataset.n;io.observe(el)};
cards.forEach(c=>media(c.querySelector('.media')));document.querySelectorAll('.tile').forEach(t=>{t.dataset.n=t.dataset.n;io.observe(t)});
// filters
let f='all',q='',order='new';const cnt=document.getElementById('count'),empty=document.getElementById('empty');
const test={all:()=>1,one:x=>x.fu===0,fixed:x=>x.fu>0,skill:x=>x.kind==='skill',bench:x=>x.kind==='bench'};
function apply(){let shown=0;const sorted=cards.slice().sort((a,b)=>order==='new'?b.dataset.n-a.dataset.n:a.dataset.n-b.dataset.n);
  sorted.forEach(c=>{const x=by[c.dataset.n],ok=test[f](x)&&(!q||(x.scene+' '+x.note+' no. '+x.n).toLowerCase().includes(q));c.hidden=!ok;shown+=ok;grid.appendChild(c)});
  cnt.textContent=shown+' of '+D.length;empty.hidden=shown>0}
document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{document.querySelectorAll('.chip').forEach(o=>o.setAttribute('aria-pressed',o===b));f=b.dataset.f;apply()});
document.getElementById('q').oninput=e=>{q=e.target.value.trim().toLowerCase();apply()};
document.getElementById('order').onchange=e=>{order=e.target.value;apply()};
// viewer
const dlg=document.getElementById('view'),dv=dlg.querySelector('.dv');let cur=null;
const visible=()=>[...grid.children].filter(c=>!c.hidden).map(c=>+c.dataset.n);
function open(n){const x=by[n];if(!x)return;cur=n;dv.poster=x.poster;dv.src=x.video;dv.play().catch(()=>{});
  dlg.querySelector('.no').textContent='No. '+n;
  dlg.querySelector('.tags').innerHTML='<span class="b">'+x.badge+'</span>'+(x.fu?'<span class="b f">+'+x.fu+(x.fu>1?' fixes':' fix')+'</span>':'<span class="b o">one message</span>');
  dlg.querySelector('.k').textContent=x.label;dlg.querySelector('.ds').textContent='“'+x.scene+'”';
  const dn=dlg.querySelector('.dn');dn.hidden=!x.note;dn.innerHTML=x.note?'<b>After the first pass:</b> ':'';dn.append(x.note);
  dlg.querySelector('.dm').textContent=(x.min?'about '+x.min+' min of Qwen time on '+x.on:'on '+x.on);
  const a=dlg.querySelector('.live');a.hidden=!x.live;a.href=x.live||'#';
  if(!dlg.open)dlg.showModal();history.replaceState(null,'','#m'+n)}
function step(d){const v=visible(),i=v.indexOf(cur);if(i<0)return;open(v[(i+d+v.length)%v.length])}
document.addEventListener('click',e=>{const c=e.target.closest('[data-n].card,.tile');if(!c)return;e.preventDefault();open(+c.dataset.n)});
dlg.querySelector('.prev').onclick=()=>step(-1);dlg.querySelector('.next').onclick=()=>step(1);dlg.querySelector('.x').onclick=()=>dlg.close();
dlg.addEventListener('click',e=>{if(e.target===dlg)dlg.close()});
dlg.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')step(-1);if(e.key==='ArrowRight')step(1)});
dlg.addEventListener('close',()=>{dv.pause();dv.removeAttribute('src');dv.load();history.replaceState(null,'',location.pathname)});
const h=location.hash.match(/^#m(\d+)$/);if(h)open(+h[1]);
apply();
"""
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen 4 makes memes</title><meta name="description" content="{total} meme loops rebuilt in 3D by Qwen4-35B-A3B, a free meme skill to make your own, and GIF packs for chat. The originals are never shown or named: can you name them?">
<style>{CSS}</style></head><body>
<div class="wrap"><nav class="top" aria-label="Pages"><a href="index.html">Results</a><a href="games.html">Games</a><a href="aquarium.html">Aquarium</a><a href="memes.html" aria-current="page">Memes</a><a href="stories.html">Data stories</a><a href="runs.html">Runs log</a><a href="https://github.com/boxwrench/qwen4-35b-a3b-wrench">Repo</a></nav>
<header class="hero"><div>
<h1>Qwen 4 makes memes</h1>
<p class="lede">Give <b>Qwen4-35B-A3B</b> a reaction GIF and it rebuilds the moment as a real-time 3D scene, with characters it builds from a small kit of parts, then exports a GIF with your caption. It runs on local hardware: an AMD Strix Halo mini PC or two Radeon R9700s. We never show or name the originals. <b>Can you name them?</b></p>
<div class="stats"><div><b>{total}</b><span>memes</span></div><div><b>{one_msg}</b><span>from one message</span></div><div><b>~{hours} h</b><span>of Qwen time</span></div><div><b>{len(_pk["parts"]) if _pk else 0}</b><span>GIF packs to download</span></div></div>
<div class="cta"><a class="btn" href="#gallery">Browse all {total}</a><a class="btn g" href="#packs">Download the GIFs</a><a class="btn g" href="#make">Make your own</a></div>
</div><div class="mosaic" aria-label="Newest memes">{hero}</div></header>

<section id="gallery"><h2>The gallery</h2>
<p class="sub">Click a loop to open it full size, with the scene Qwen was given, any fixes we asked for, and a live 3D page where you can type your own caption and download the GIF. A <b>skill</b> badge means the meme skill made it; <b>7/7</b> means a benchmark run that passed all 7 checks (loads, loop length, deterministic, moves, no errors).</p>
<div class="bar" role="toolbar" aria-label="Filter memes">
<button class="chip" data-f="all" aria-pressed="true">All</button><button class="chip" data-f="one" aria-pressed="false">One message</button><button class="chip" data-f="fixed" aria-pressed="false">With fixes</button><button class="chip" data-f="skill" aria-pressed="false">Meme skill</button><button class="chip" data-f="bench" aria-pressed="false">Benchmark 7/7</button>
<input id="q" type="search" placeholder="Search scenes: suit, crowd, cat…" aria-label="Search scenes">
<select id="order" aria-label="Order"><option value="new">Newest first</option><option value="old">Oldest first</option></select><span class="count" id="count" aria-live="polite"></span></div>
<div class="grid" id="grid">{grid}</div><p class="empty" id="empty" hidden>No memes match that.</p></section>

<section id="packs"><h2>Download the GIFs</h2>
<p class="sub">Every meme as a 600 px looping GIF for chat, labelled Qwen4-35B-A3B, with the prompt for each in README.txt. The numbers match the gallery.</p>
<div class="packs">{packs}</div></section>

<section id="make"><h2>Make your own</h2>
<p class="sub"><a href="{SKILL}">meme-gif-maker</a> is an agent skill for Qwen4-35B-A3B. Qwen describes the clip in words first, builds the characters, then compares its render with the clip in about ten close-up rounds before exporting. Full guide, dsh setup and re-exporting with new text: <a href="{SKILL}#readme">the skill's README</a>.</p>
<ol class="steps">
<li><b>You need</b> Qwen4-35B-A3B served locally (any OpenAI-compatible endpoint, thinking on high), an agent harness that loads skills (<a href="https://github.com/earendil-works/pi">pi</a> or DeepSeek's dsh), and Python 3 with Pillow, ffmpeg and Chrome.</li>
<li><b>Get the skill:</b> clone the repo or download the <a href="{SKILL}">skills/meme-gif-maker</a> folder.</li>
<li><b>Put your clip in a folder</b> (a GIF or a few seconds of MP4) and start the harness there:<code class="how">cd ~/memes/fry
pi --skill /path/to/meme-gif-maker --thinking high</code></li>
<li><b>Ask in plain words</b>, naming the file and the text:<code class="how">make a meme gif from clip.gif, top text SHIPPED ON A FRIDAY, bottom text GOODNIGHT</code></li>
<li><b>Wait 20 to 100 minutes.</b> You get <code>meme.gif</code> plus <code>index.html</code>, a page where anyone can change the caption. Serve the folder (<code>python3 -m http.server</code>) to open it.</li>
</ol></section>

<section id="first"><h2>Where it started</h2>
<p class="sub">The first homages (Nos. 1–16) were a benchmark: Qwen got a famous reaction GIF as a folder of frames plus one neutral sentence, and rebuilt the motion and comic timing in three.js in one unattended run on two Radeon R9700s. The meme skill grew out of what those runs taught us.</p>
{reels}</section>
</div>
<footer><p>New memes land on X first: follow <a href="https://x.com/boxwrenchx">@boxwrenchx</a>.</p></footer>
<dialog id="view" aria-label="Meme viewer"><video class="dv" controls muted loop playsinline></video>
<div class="db"><div class="dh"><span class="no"></span><span class="tags"></span><span class="sp"></span><button class="nb prev" aria-label="Previous">‹</button><button class="nb next" aria-label="Next">›</button><button class="nb x" aria-label="Close">×</button></div>
<p class="k"></p><p class="ds"></p><p class="dn"></p><p class="dm"></p><p><a class="btn live" href="#">Add your own caption and download it as a GIF →</a></p></div></dialog>
<script type="application/json" id="memes">{data}</script>
<script>{JS}</script>
</body></html>
'''
(D / "memes.html").write_text(page, encoding="utf-8")
print("wrote docs/memes.html:", total, "memes,", one_msg, "from one message,", f"~{hours} h,", len(REELS), "reels")
