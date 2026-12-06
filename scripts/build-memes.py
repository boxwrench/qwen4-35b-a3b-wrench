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
cards = []
for n, lab in enumerate(labs, 1):
    r = runs.get(lab)
    if not r or not r.get("video"):
        continue
    prompt = (R / "results" / "evidence" / lab / "prompt.txt").read_text().strip()
    sc = re.sub(r"^(checker|grader)\s+", "", str(r.get("checker") or ""))
    live = (D / "assets" / "live-evidence" / lab / "index.html").is_file()
    cards.append(f'''<article class="m"><video autoplay muted loop playsinline preload="metadata" poster="{e((r.get("posters") or [""])[0])}"><source src="{e(r["video"])}" type="video/mp4"></video>
<div class="mb"><div class="mh"><span class="no">No. {n}</span><span class="sc">{e(sc)}</span></div>
<p class="lbl">The prompt Qwen got</p><p class="pr">“{e(prompt)}”</p>
<p class="ft">{r.get("wall_s", "n/a")} s of work{' · <a href="assets/live-evidence/' + lab + '/index.html">open the live 3D loop</a>' if live else ""}</p></div></article>''')
PACK = D / "assets" / "memes" / "qwen-meme-pack.zip"
pack = (f'<div class="dl"><a class="btn" href="assets/memes/qwen-meme-pack.zip" download>Download the meme pack</a>'
        f'<span>{len(__import__("zipfile").ZipFile(PACK).namelist()) - 1} labelled GIFs for chat, 600 px loops, with the prompt for each in README.txt ({PACK.stat().st_size / 1e6:.0f} MB zip)</span></div>') if PACK.is_file() else ""
reels = "".join(f'<video class="reel" controls playsinline preload="none" poster="{e(p)}"><source src="{e(v)}" type="video/mp4"></video>' for v, p in REELS)
(D / "memes.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen's meme homages</title><meta name="description" content="Famous reaction GIFs recreated in 3D by Qwen4-35B-A3B from the frames alone. Can you name them?">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{--bg:#0b0d11;--panel:#13171f;--ink:#eef0f3;--mut:#9aa3af;--line:#232a35;--acc:#ff9d3c}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
a{{color:var(--acc)}}main{{max-width:1240px;margin:0 auto;padding:18px max(4vw,16px) 60px}}
h1{{font:700 clamp(36px,5.5vw,64px)/1 "Space Grotesk",sans-serif;letter-spacing:-.025em;margin:.4em 0 .2em}}
.lede{{color:#c3c9d2;max-width:66ch;font-size:18px}}.reels{{display:grid;gap:16px;margin:22px 0 34px}}
.reel{{width:100%;aspect-ratio:16/9;border-radius:16px;background:#000}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px}}
.m{{background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden}}.m video{{width:100%;aspect-ratio:16/9;display:block;background:#000;object-fit:cover}}
.mb{{padding:14px 16px 16px}}.mh{{display:flex;justify-content:space-between;align-items:center}}
.no{{font:700 22px "Space Grotesk",sans-serif}}.sc{{background:var(--acc);color:#14110d;font:700 13px "Space Grotesk",sans-serif;border-radius:999px;padding:4px 10px}}
.lbl{{margin:10px 0 2px;color:var(--mut);font-size:12.5px;font-weight:600}}.pr{{margin:0;color:#dfe3e8;font-size:15px}}.ft{{margin:10px 0 0;color:var(--mut);font-size:13.5px}}
.top a{{color:#dfe3e8}}
.dl{{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:18px 0 6px}}
.dl a.btn{{background:var(--acc);color:#14110d;font:700 16px "Space Grotesk",sans-serif;border-radius:999px;padding:10px 18px;text-decoration:none}}
.dl span{{color:var(--mut);font-size:14.5px}}
</style></head><body><main>
<p class="top"><a href="index.html">← Results</a> · <a href="games.html">Games</a> · <a href="aquarium.html">Aquarium</a> · <a href="stories.html">Data stories</a></p>
<h1>Can you name them?</h1>
<p class="lede">Qwen4-35B-A3B was given a famous reaction GIF as a folder of frames, plus one neutral sentence describing the scene, and asked to rebuild the motion and comic timing in three.js with characters of its own. We never show or name the originals: below each homage is the exact prompt text it got. One unattended run each on two Radeon R9700s; every loop passed a 7-point check (loads, loop length, deterministic, moves, no errors).</p>
{pack}<div class="reels">{reels}</div>
<div class="grid">{"".join(cards)}</div>
</main></body></html>
''', encoding="utf-8")
print("wrote docs/memes.html:", len(cards), "homages,", len(REELS), "reels")
