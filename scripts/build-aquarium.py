#!/usr/bin/env python3
"""Build docs/aquarium.html: the six tanks (the original fish tank and five habitats from the same prompt) with the
wall video, each tank's video, score and a viewer that opens its live three.js page. Run after build-site.py."""
import html, json
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"; e = html.escape
runs = {r["label"]: r for r in json.load(open(D / "data" / "site-data.json"))}
TANKS = [("q4rad-fishtank-iso-S4r-high", "Community tank", "Schools of orange, yellow and blue fish over sand with rippling light, plants and a sunken column. The tank that started it."),
         ("q4rad-aquarium-reef-S4r-high", "Coral reef", "Corals and anemones with a pair of clownfish, blue and yellow tangs and a sea turtle. The lid frame is drawn as a heavy black outline."),
         ("q4rad-aquarium-amazon-S4r-high", "Amazon", "Driftwood roots, dense plants and floating leaves, a school of neon tetras and a pair of angelfish. Same heavy lid edge."),
         ("q4rad-aquarium-deepsea-S4r-high", "Deep sea", "Dark rock and silt, a glowing anglerfish lure, bioluminescent jellyfish and drifting marine snow."),
         ("q4rad-aquarium-jellyfish-S4r-high", "Jellyfish", "Moon jellyfish pulsing at different depths, lit from below. Seen front-on rather than isometric."),
         ("q4rad-aquarium-kelp-S4r-high", "Kelp forest", "Tall swaying kelp under slanting sunbeams, a sardine school, garibaldi, urchins and sea stars, and a leopard shark.")]
cards = []
for lab, name, note in [t for t in TANKS if t[0] in runs]:
    r = runs[lab]; live = D / "assets" / "live-evidence" / lab / "index.html"
    poster = (r.get("posters") or [""])[0]
    btn = f'<button class="btn" data-src="assets/live-evidence/{lab}/index.html" data-name="{e(name)}">Visit this tank</button>' if live.is_file() else ""
    cards.append(f'''<article class="tank"><video muted loop playsinline preload="none" poster="{e(poster)}"><source src="{e(r["video"])}" type="video/mp4"></video>
  <div class="tb"><h2>{e(name)}</h2><p class="f">{e(str(r.get("checker") or ""))} · {r.get("wall_s", "n/a")} s of work · one run</p><p>{e(note)}</p>
  <p>{btn} <a class="lk" href="https://github.com/boxwrench/qwen4-35b-a3b-wrench/blob/main/results/briefs/{lab}.txt">Prompt</a></p></div></article>''')
wall = '<video class="wall" controls playsinline preload="none" poster="assets/aquarium/wall-poster.jpg"><source src="assets/aquarium/wall.mp4" type="video/mp4"></video>' if (D / "assets/aquarium/wall.mp4").is_file() else ""
(D / "aquarium.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen's aquarium</title><meta name="description" content="Six live three.js aquarium tanks made by Qwen4-35B-A3B from one prompt with only the habitat swapped.">
<style>
:root{{--bg:#0b0d11;--card:#141821;--fg:#eceef2;--mut:#9aa3b0;--line:#252b36;--acc:#ff9d3c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;padding:16px max(5vw,16px)}}
main{{max-width:1240px;margin:0 auto}}a{{color:#79b8ff}}h1{{font-size:clamp(1.8rem,4.5vw,2.8rem);line-height:1.05;letter-spacing:-.02em;margin:.5em 0 .2em}}
.lede{{color:var(--mut);max-width:70ch}}.wall{{width:100%;aspect-ratio:16/9;background:#000;border-radius:12px;margin:18px 0 8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px;margin-top:18px}}
.tank{{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}}.tank video{{width:100%;aspect-ratio:16/9;display:block;background:#000}}
.tb{{padding:12px 16px 16px}}.tb h2{{margin:0;font-size:1.25rem}}.f{{color:var(--mut);font-size:14px;margin:.2em 0 .5em}}.tb p{{margin:.4em 0}}
.btn{{background:var(--acc);color:#111;border:0;border-radius:8px;padding:8px 14px;font-weight:600;cursor:pointer;font-size:15px}}.lk{{margin-left:10px}}
dialog{{width:min(1200px,96vw);height:min(760px,88vh);padding:0;border:1px solid var(--line);border-radius:12px;background:#000;color:var(--fg)}}
dialog::backdrop{{background:rgba(0,0,0,.75)}}dialog iframe{{width:100%;height:calc(100% - 44px);border:0;display:block}}
.bar{{display:flex;justify-content:space-between;align-items:center;height:44px;padding:0 12px;background:var(--card)}}.bar button{{background:none;border:1px solid var(--line);color:var(--fg);border-radius:6px;padding:4px 12px;cursor:pointer}}
</style></head><body><main>
<p><a href="index.html">← Results page</a> · <a href="games.html">Games</a> · <a href="stories.html">Data stories</a> · <a href="all.html">All runs (videos)</a></p>
<h1>Qwen's aquarium</h1>
<p class="lede">Six tanks from one prompt. Qwen4-35B-A3B made the first fish tank, then five more where only the habitat words changed: coral reef, Amazon, deep sea, jellyfish and kelp forest. One unattended run each; every tank passes the same 7-point page check. Each is a live three.js page: visit one and drag to spin it, scroll to zoom.</p>
{wall}
<div class="grid">{"".join(cards)}</div>
</main>
<dialog id="dlg"><div class="bar"><b id="dn"></b><button id="dc" type="button">Close</button></div><iframe id="fr" title="Live tank"></iframe></dialog>
<script>
{{const d=document.getElementById('dlg'),f=document.getElementById('fr');
document.querySelectorAll('button[data-src]').forEach(b=>b.addEventListener('click',()=>{{document.getElementById('dn').textContent=b.dataset.name;f.src=b.dataset.src;d.showModal();}}));
document.getElementById('dc').addEventListener('click',()=>d.close());d.addEventListener('close',()=>{{f.src='about:blank';}});
const io=new IntersectionObserver(es=>es.forEach(x=>{{const v=x.target;if(x.isIntersecting){{v.play().catch(()=>{{}})}}else v.pause();}}),{{threshold:.4}});
document.querySelectorAll('.tank video').forEach(v=>io.observe(v));}}
</script></body></html>''', encoding="utf-8")
print("wrote docs/aquarium.html")
