#!/usr/bin/env python3
"""Build docs/index.html: the front page as a gallery of the work, newest and most visual first, with the numbers.
Run after build-site.py (it reads docs/data/site-data.json and the staged assets). build-site.py's own page
(Qwen's redesign) is kept as docs/qwen-design.html. Hand-written: the curated order, categories and one-line
blurbs below; everything else (scores, times, videos, posters, live pages, replays) comes from the data and files."""
import html, json, re, shutil, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"; e = html.escape
runs = {r["label"]: r for r in json.load(open(D / "data" / "site-data.json"))}
if (D / "index.html").is_file() and "build-front" not in (D / "index.html").read_text(errors="replace")[:400]:
    shutil.copyfile(D / "index.html", D / "qwen-design.html")

# newest and most visual first: (label, category, title, blurb)
TILES = [
 ("q4rad-sc-galaxy-S4r-high", "Simulation", "Two galaxies collide", "Two spinning disks of stars fall together and throw out tidal tails; a hidden checker recomputes energy and momentum: under 1% drift."),
 ("q4rad-sc-fluid-r2-S4r-high", "Simulation", "Fluid Lab", "A lid-driven cavity and a vortex street behind a cylinder, both matched to published benchmark results."),
 ("q4rad-sc-reservoir-fix-S4r-high", "Tool", "Fill Calaveras Reservoir", "Real USGS lidar: raise the water to the spill point, with area and storage the checker recomputes from the terrain."),
 ("q4rad-sc-towers-units-S4r-high", "Game", "Crystal Pass tower defense", "Five enemy kinds, from a scuttling swarm to a spiked boss. They always take a shortest path and re-route around every tower; walling them in is refused."),
 ("q4rad-sc-orrery-fix2-S4r-high", "Simulation", "Orrery, improved from a viewer's note", "Every planet where it really was, 1800 to 2050. Size and spread are now sliders, from true scale to 3,000x."),
 ("q4rad-cad-engine-S4r-high", "CAD", "Inline-four engine", "Crankshaft, rods, pistons and a cut-away block. A hidden checker turned it a full revolution: nothing collides."),
 ("q4rad-cad-jansen-S4r-high", "CAD", "Theo Jansen walking leg", "Seven links on one crank, from Jansen's own lengths. The linkage walks without a single collision."),
 ("q4rad-sc-maps-dm-S4r-high", "Tool", "Atlas for dungeon masters", "Climate, kingdoms, adventure sites, a hex grid with travel days, and a player view that hides the secrets."),
 ("q4rad-aquarium-kelp-S4r-high", "3D scene", "Kelp forest tank", "One of six aquariums from a single prompt with only the habitat swapped."),
 ("q4rad-sc-game-story-S4r-high", "Game", "Frostslide: Ember's Crossing", "An ice-slide puzzle turned into a story: a flame-fox cub carries her village's last spark across the frozen sea."),
 ("q4rad-sc-lantern-polish-S4r-high", "Game", "Lantern Keeper", "A Godot game of light and spirits, rebuilt with real 2D shadows and characters. Same 22 hidden tests."),
 ("q4rad-sc-planetary-v2-S4r-high", "CAD", "Planetary gearbox", "Sun, three planets, an internal ring and a carrier at 5:1, then a housing and an exploded view."),
 ("q4rad-sc-maps-polish-S4r-high", "Tool", "Atlas of the Inner Isles", "A seeded world-map generator with a cartographer's look: relief, rivers, named towns, regions and seas."),
 ("q4rad-aquarium-deepsea-S4r-high", "3D scene", "Deep-sea tank", "An anglerfish lure, bioluminescent jellyfish and drifting marine snow."),
 ("q4rad-sc-gearbox-S4r-high", "CAD", "12:1 gearbox", "Two-stage spur reduction. The checker counts every tooth from the mesh and turns the train."),
 ("q4rad-cad-t2-S4r-high", "CAD", "Board enclosure", "Parametric, support-free, and it still fits when the hidden checker resizes the board."),
 ("q4rad-sc-explainer-S4r-high", "Explainer", "Dijkstra, by hand", "Edit the graph, step the algorithm, break it with a negative edge."),
 ("q4rad-wtf-v3-S4r-high", "Data story", "The WTF index", "Memory nearly doubled, Bitcoin crashed, wages shrugged: six months priced in hours of work."),
 ("q4rad-btc-S4r-high", "Data story", "The year Bitcoin stopped being gold", "A year of prices, six outside series, a hot take and the case against it."),
 ("q4rad-fishtank-iso-S4r-high", "3D scene", "Isometric fish tank", "The tank that started the aquarium."),
 ("q4-voxel-vision-S4r-high", "3D scene", "Voxel pagoda", "The classic test that started the bench."),
]
POSTER_CROP = {"q4rad-sc-orrery-fix2-S4r-high": "860:484:500:290"}   # keep side panels out of the big tile
COMPARE = [("assets/memes/reel1.mp4", "assets/memes/reel1-poster.jpg", "Famous GIFs rebuilt in 3D: can you name them?", "memes.html"),
           ("assets/aquarium/wall.mp4", "assets/aquarium/wall-poster.jpg", "One prompt, six aquariums", "aquarium.html"),
           ("assets/game/ladder.mp4", "assets/game/ladder-poster.jpg", "One game, three briefs", "games.html"),
           ("assets/game/lantern.mp4", "assets/game/lantern-poster.jpg", "Same Godot game, one visual pass", "games.html"),
           ("assets/desert/ladder.mp4", "assets/desert/ladder-poster.jpg", "One film, three wordings", None),
           ("assets/voxel8/grid.mp4", "assets/voxel8/grid-poster.jpg", "Eight voxel worlds", None)]
SCORE = [("Orrery", "21/21"), ("Frostslide game", "14/14"), ("World-map generator", "14/14"), ("12:1 gearbox", "30/30"),
         ("Planetary gearbox (2nd pass)", "35/35"), ("Inline-four engine", "12/12"), ("Jansen walking leg", "11/11"),
         ("Board enclosure", "19/19"), ("Lantern Keeper (Godot)", "22/22"), ("Dijkstra explainer", "10/11"),
         ("Bitcoin data story", "29/31"), ("WTF index story", "47/47"), ("Geneva drive (cut off)", "11/13")]
MISSES = ["The orrery's 3D visual pass would not load in headless Chrome (1/21). We kept the original and fixed it from a viewer's note instead.",
          "The Geneva drive died twice when a single reply spent the 32,768-token output limit thinking, before any tool call.",
          "The Dijkstra explainer lost its one point because the grader photographed 5 pixels above the graph.",
          "Lantern Keeper's first grading crashed Godot: the bug was in our hidden test, not the game.",
          "The planetary gearbox first scored 0/35 on a file-format mistake our brief invited; its geometry was right.",
          "“Make it nicer” got surface polish. Naming a story and characters got Ember's Crossing."]


def tile(lab, cat, title, blurb):
    r = runs.get(lab)
    if not r or not r.get("video"):
        return ""
    poster = (r.get("posters") or [""])[0]
    # a clean frame from the middle of the video (trailer title cards make busy, duplicated posters)
    src = D / r["video"]; out = D / "assets" / "front" / f"{lab}.jpg"
    if src.is_file():
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.is_file() or out.stat().st_mtime < src.stat().st_mtime:
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)]).decode() or 0)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{dur * 0.45:.2f}", "-i", str(src), "-frames:v", "1", "-vf", (f"crop={POSTER_CROP[lab]}," if lab in POSTER_CROP else "") + "scale=960:-2", "-q:v", "4", str(out)], check=True)
        poster = f"assets/front/{lab}.jpg"
    live = (D / "assets" / "live-evidence" / lab / "index.html").is_file()
    replay = (D / "build" / lab / "index.html").is_file()
    sc = re.sub(r"^(checker|grader)\s+", "", str(r.get("checker") or "")).split(",")[0].replace(" (FAIL)", "")
    acts = [f'<a href="{e(r["video"])}" class="act">Watch</a>']
    if live: acts.append(f'<a href="assets/live-evidence/{lab}/index.html" class="act">Try it</a>')
    if replay: acts.append(f'<a href="build/{lab}/" class="act">Watch it build</a>')
    return f'''<article class="tile"><div class="media"><video muted loop playsinline preload="none" poster="{e(poster)}" data-src="{e(r["video"])}"></video>
<span class="cat">{e(cat)}</span>{f'<span class="sc">{e(sc)}</span>' if sc else ""}</div>
<div class="tb"><h3>{e(title)}</h3><p>{e(blurb)}</p><div class="acts">{"".join(acts)}</div></div></article>'''


tiles = "".join(tile(*t) for t in TILES)
comps = "".join(f'''<figure class="cmp"><video controls playsinline preload="none" poster="{e(p)}"><source src="{e(v)}" type="video/mp4"></video>
<figcaption>{e(c)}{f' · <a href="{e(l)}">open</a>' if l else ""}</figcaption></figure>''' for v, p, c, l in COMPARE if (D / v).is_file())
def frac(s):
    a, b = (int(x) for x in s.split("/")); return a / b
score_rows = "".join(f'<div class="srow"><span class="sn">{e(n)}</span><span class="sbar"><i style="width:{100 * frac(s):.0f}%"></i></span><span class="sv">{e(s)}</span></div>' for n, s in SCORE)
conc = [(1, 224, 224), (2, 164, 329), (3, 124, 373)]
conc_rows = "".join(f'<div class="crow"><span class="cn">{n} at once</span><span class="cbar"><i style="width:{t / 380 * 100:.0f}%"></i></span><span class="cv"><b>{t}</b> tok/s total · {p} each</span></div>' for n, p, t in conc)
nruns = len(runs)
full = sum(1 for _, s in SCORE if frac(s) == 1)
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<!-- build-front.py -->
<title>Qwen4-35B-A3B, left alone</title>
<meta name="description" content="What a 3B-active open model built unattended on two AMD Radeon R9700s: games, CAD mechanisms, simulations and data stories, graded by checkers it never saw.">
<meta property="og:title" content="Qwen4-35B-A3B, left alone"><meta property="og:image" content="assets/aquarium/wall-poster.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{--bg:#0b0d11;--panel:#13171f;--ink:#eef0f3;--mut:#9aa3af;--line:#232a35;--acc:#ff9d3c;--acc2:#5fd3c6}}
*{{box-sizing:border-box;min-width:0}}html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
a{{color:var(--acc)}}.wrap{{max-width:1280px;margin:0 auto;padding-left:max(4vw,16px);padding-right:max(4vw,16px)}}
h1,h2,h3{{font-family:"Space Grotesk",system-ui,sans-serif;letter-spacing:-.02em;margin:0}}
nav.top{{position:absolute;top:0;left:0;right:0;z-index:3;display:flex;gap:18px;flex-wrap:wrap;justify-content:flex-end;padding:16px max(4vw,16px);font-size:14px}}
nav.top a{{color:#dfe3e8;text-decoration:none;opacity:.85}}nav.top a:hover{{opacity:1;text-decoration:underline}}
.hero{{position:relative;min-height:min(92svh,860px);display:flex;align-items:flex-end;overflow:hidden}}
.hero video{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.hero::after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,13,17,.92) 0%,rgba(11,13,17,.62) 45%,rgba(11,13,17,.05) 80%),linear-gradient(0deg,var(--bg) 0%,rgba(11,13,17,0) 30%)}}
.hero .wrap{{position:relative;z-index:2;padding-bottom:clamp(40px,7vh,90px);width:100%}}
.kick{{color:var(--acc);font-weight:600;font-size:15px;margin-bottom:12px}}
.hero h1{{font-size:clamp(44px,7vw,92px);line-height:.98;max-width:12ch}}
.hero p.lede{{font-size:clamp(17px,1.6vw,20px);color:#cdd3da;max-width:46ch;margin:18px 0 0}}
.nums{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:34px;max-width:880px}}
.num{{background:rgba(19,23,31,.72);border:1px solid var(--line);border-radius:14px;padding:14px 16px;backdrop-filter:blur(4px)}}
.num b{{display:block;font:700 clamp(26px,3vw,36px)/1 "Space Grotesk",sans-serif}}.num span{{color:var(--mut);font-size:13px}}
section{{padding-block:clamp(36px,6vw,72px)}}
.sh{{display:flex;justify-content:space-between;align-items:end;gap:16px;flex-wrap:wrap;margin-bottom:20px}}
.sh h2{{font-size:clamp(28px,3.4vw,40px)}}.sh p{{color:var(--mut);margin:6px 0 0;max-width:62ch}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
.tile{{background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;transition:transform .2s,border-color .2s}}
.tile:hover{{transform:translateY(-3px);border-color:#3a4352}}
.tile:first-child{{grid-column:span 2}}@media(max-width:700px){{.tile:first-child{{grid-column:auto}}}}
.media{{position:relative;aspect-ratio:16/9;background:#000}}.media video{{width:100%;height:100%;object-fit:cover;display:block}}
.cat{{position:absolute;left:10px;top:10px;background:rgba(11,13,17,.78);color:#dfe3e8;font-size:12px;font-weight:600;border-radius:999px;padding:4px 10px}}
.sc{{position:absolute;right:10px;top:10px;background:var(--acc);color:#14110d;font:700 13px "Space Grotesk",sans-serif;border-radius:999px;padding:4px 10px}}
.tb{{padding:14px 16px 16px;display:flex;flex-direction:column;gap:8px;flex:1}}.tb h3{{font-size:20px}}.tb p{{margin:0;color:var(--mut);font-size:14.5px;flex:1}}
.acts{{display:flex;gap:8px;flex-wrap:wrap}}.act{{font-size:13.5px;font-weight:600;text-decoration:none;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:6px 12px}}.act:hover{{border-color:var(--acc);color:var(--acc)}}
.strip{{display:grid;grid-auto-flow:column;grid-auto-columns:min(86%,560px);gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px}}
.cmp{{margin:0;scroll-snap-align:start}}.cmp video{{width:100%;aspect-ratio:16/9;border-radius:14px;background:#000;display:block}}.cmp figcaption{{color:var(--mut);font-size:14px;margin-top:8px}}
.two{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}}@media(max-width:900px){{.two{{grid-template-columns:1fr}}}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:20px}}.card h3{{font-size:20px;margin-bottom:4px}}.card .note{{color:var(--mut);font-size:13.5px;margin:4px 0 14px}}
.srow,.crow{{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr) auto;gap:12px;align-items:center;margin:8px 0;font-size:14px}}
.crow{{grid-template-columns:5.5em minmax(0,1fr) auto}}
.sbar,.cbar{{height:10px;background:#1d232d;border-radius:6px;overflow:hidden}}.sbar i{{display:block;height:100%;background:var(--acc2)}}.cbar i{{display:block;height:100%;background:var(--acc)}}
.sv{{font-variant-numeric:tabular-nums;font-weight:600}}.cv{{font-size:13px;color:var(--mut);white-space:nowrap}}.cv b{{color:var(--ink)}}
.big{{display:flex;gap:28px;flex-wrap:wrap;margin-bottom:14px}}.big div b{{font:700 34px/1 "Space Grotesk",sans-serif;display:block}}.big div span{{color:var(--mut);font-size:13px}}
.misses{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;padding:0;margin:0;list-style:none}}.misses li{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:10px;padding:12px 14px;color:#cdd3da;font-size:14.5px}}
.explore{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}}.explore a{{display:block;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;text-decoration:none;color:var(--ink)}}.explore a b{{display:block;font-family:"Space Grotesk",sans-serif;font-size:18px}}.explore a span{{color:var(--mut);font-size:13px}}.explore a:hover{{border-color:var(--acc)}}
footer{{color:var(--mut);font-size:13px;padding-block:28px 48px;border-top:1px solid var(--line)}}
@media(max-width:700px){{.nums{{grid-template-columns:repeat(2,minmax(0,1fr))}}nav.top{{justify-content:flex-start}}}}
@media(prefers-reduced-motion:reduce){{.tile{{transition:none}}html{{scroll-behavior:auto}}}}
</style></head><body>
<nav class="top" aria-label="Pages"><a href="#latest">Latest</a><a href="#numbers">Numbers</a><a href="games.html">Games</a><a href="aquarium.html">Aquarium</a><a href="memes.html">Memes</a><a href="stories.html">Data stories</a><a href="runs.html">Runs log</a><a href="https://github.com/boxwrench/qwen4-35b-a3b-wrench">Repo</a></nav>
<header class="hero">
  <video autoplay muted loop playsinline poster="assets/runs/q4rad-aquarium-kelp-S4r-high/video-poster.jpg"><source src="assets/runs/q4rad-aquarium-kelp-S4r-high/video.mp4" type="video/mp4"></video>
  <div class="wrap">
    <div class="kick">An open model, two AMD cards, no one watching</div>
    <h1>Qwen4-35B-A3B, left alone</h1>
    <p class="lede">A 35-billion-parameter model with about 3 billion active per token, run unattended on two Radeon AI PRO R9700s. It builds games, CAD mechanisms, simulations and data stories; hidden checkers it never sees grade them.</p>
    <div class="nums">
      <div class="num"><b>{nruns}</b><span>unattended runs</span></div>
      <div class="num"><b>{full}/{len(SCORE)}</b><span>graded builds at full marks</span></div>
      <div class="num"><b>~230</b><span>tok/s, one session</span></div>
      <div class="num"><b>+47%</b><span>throughput, two at once</span></div>
    </div>
  </div>
</header>
<main>
<section id="latest"><div class="wrap">
  <div class="sh"><div><h2>Latest work</h2><p>Newest first. Hover to preview; every piece links to its video, a live page you can try, and for the CAD builds a replay of Qwen working.</p></div><a href="all.html">Every run ({nruns}) →</a></div>
  <div class="grid">{tiles}</div>
</div></section>
<section><div class="wrap">
  <div class="sh"><div><h2>Which would you pick?</h2><p>Same model, one thing changed: the brief, the wording, the habitat or a follow-up pass. Side by side, so you can judge.</p></div></div>
  <div class="strip">{comps}</div>
</div></section>
<section id="numbers"><div class="wrap">
  <div class="sh"><div><h2>The numbers</h2><p>One run per task, graded by checkers written and tested before Qwen saw the brief. Speeds measured from real agent replies, not a synthetic benchmark.</p></div></div>
  <div class="two">
    <div class="card"><h3>Hidden-checker scores</h3><p class="note">Showcase, CAD and data tasks. Each bar is checks passed.</p>{score_rows}</div>
    <div class="card"><h3>Speed on Radiance 2.6</h3><p class="note">Two Radeon AI PRO R9700s, tensor parallel 2, int8 weights with DFlash2 speculative decoding, high reasoning.</p>
      <div class="big"><div><b>~230</b><span>tok/s decode, one session</span></div><div><b>~14k</b><span>tok/s prefill at 8K</span></div><div><b>0.05 s</b><span>to first token, short prompt</span></div></div>
      <h3 style="font-size:16px;margin-top:6px">Agents running in parallel</h3><p class="note">Total throughput when several Qwen sessions generate at once (3-at-once figure from few samples).</p>{conc_rows}</div>
  </div>
</div></section>
<section><div class="wrap">
  <div class="sh"><div><h2>Where it slipped</h2><p>Part of the story, not a footnote.</p></div></div>
  <ul class="misses">{"".join(f"<li>{e(m)}</li>" for m in MISSES)}</ul>
</div></section>
<section><div class="wrap">
  <div class="sh"><div><h2>Explore</h2></div></div>
  <div class="explore">
    <a href="games.html"><b>Games</b><span>Play them in the browser</span></a>
    <a href="aquarium.html"><b>Aquarium</b><span>Six live tanks</span></a>
    <a href="memes.html"><b>Memes</b><span>A meme skill, plus famous GIFs rebuilt in 3D</span></a>
    <a href="stories.html"><b>Data stories</b><span>Bitcoin, the WTF index</span></a>
    <a href="runs.html"><b>Runs log</b><span>Every number, every prompt</span></a>
    <a href="all.html"><b>All runs</b><span>Every video</span></a>
    <a href="qwen-design.html"><b>Qwen's own page</b><span>The site as Qwen redesigned it</span></a>
    <a href="https://boxwrench.dev/posts/qwen4-35b-a3b-bench/"><b>The write-up</b><span>On boxwrench.dev</span></a>
    <a href="https://github.com/boxwrench/qwen4-35b-a3b-wrench"><b>The repo</b><span>Evidence, briefs, scripts</span></a>
    <a href="https://x.com/boxwrenchx"><b>Follow on X</b><span>@boxwrenchx for the latest</span></a>
  </div>
</div></section>
</main>
<footer><div class="wrap">For the latest, follow <a href="https://x.com/boxwrenchx">@boxwrenchx</a> on X. Qwen4-35B-A3B on two AMD Radeon AI PRO R9700s, unattended through an agent harness. Every score comes from a checker in the repo's evidence folders; one run per task unless a follow-up pass is named. Page designed by hand from the site's data; Qwen's own design is <a href="qwen-design.html">here</a>.</div></footer>
<script>
{{
const vids = [...document.querySelectorAll(".tile video")];
const load = v => {{ if (!v.src) {{ v.src = v.dataset.src; v.addEventListener("loadedmetadata", () => {{ if (v.duration > 14) v.currentTime = 4.2; }}, {{once: true}}); }} }};
const fine = matchMedia("(hover:hover)").matches;
vids.forEach(v => {{
  const t = v.closest(".tile");
  if (fine) {{
    t.addEventListener("mouseenter", () => {{ load(v); v.play().catch(() => {{}}); }});
    t.addEventListener("mouseleave", () => {{ v.pause(); }});
  }}
}});
if (!fine) {{
  vids.forEach(v => v.closest(".media").addEventListener("click", () => {{ load(v); if (v.paused) v.play().catch(() => {{}}); else v.pause(); }}));
}}
}}
</script>
</body></html>
'''
(D / "index.html").write_text(page, encoding="utf-8")
print("wrote docs/index.html:", tiles.count('class="tile"'), "tiles,", comps.count("<figure"), "comparisons")
