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
PK = D / "assets" / "memes" / "packs.json"   # written by build-meme-pack.py (pack split into zips, 2026-12-07)
_pk = json.loads(PK.read_text()) if PK.is_file() else None
pack = (f'<div class="dl">' + " ".join(f'<a class="btn" href="assets/memes/{p["file"]}" download>Part {i}: Nos. {int(p["range"][:2])}-{int(p["range"][3:])}</a>' for i, p in enumerate(_pk["parts"], 1))
        + f'<span>The meme pack: {_pk["total"]} labelled GIFs for chat in {len(_pk["parts"])} zips ({", ".join(str(round(p["mb"])) + " MB" for p in _pk["parts"])}), 600 px loops, with the prompt for each in README.txt</span></div>') if _pk else ""

# Later homages the owner picked (2026-12-06), made on a second machine; staged by stage-more-memes.py
MAN = D / "assets" / "memes" / "more" / "manifest.json"
more = json.loads(MAN.read_text()) if MAN.is_file() else {}
MINUTES = {"leo": 54, "spiderman": 50, "mindblown": 45, "dealwithit": 53, "micdrop": 100, "rollsafe": 100, "ohhh": 22, "peek-kit": 25, "peek-7c": 25, "shaq": 60, "pizzafire": 47, "pikachu": 58, "cinema": 35, "facepalm": 85, "squint": 17, "rubbing": 78, "cat": 56, "whiplash": 29, "giggle": 78, "jonah": 18, "khaby": 46, "hamm": 19, "math": 20, "nicholson": 41, "chappelle": 58, "science": 27, "jawline": 60, "smug": 21, "unsure": 37, "wave": 26, "glare": 45, "giveaway": 19, "dumpster": 54, "slowclap": 53, "chili": 32, "impatient": 72, "nervous": 44}
ON = {"halo": "the Strix Halo", "rad": "two R9700s", "both": "the Strix Halo, then two R9700s", "radhalo": "two R9700s, then the Strix Halo", "halorad": "the Strix Halo, then two R9700s", "radhalorad": "two R9700s, the Strix Halo, then two R9700s again"}
HOW = {"bench": ("same brief as above", "7/7"), "skill": ("meme skill, one message", "skill")}
RADMIN = {}
for slug, m in more.items():   # Radiance runs that were only in the pack: same card as the first five
    if m["how"] != "rad": continue
    cards.append(f'''<article class="m"><video autoplay muted loop playsinline preload="metadata" poster="{e(m["poster"])}"><source src="{e(m["video"])}" type="video/mp4"></video>
<div class="mb"><div class="mh"><span class="no">No. {len(cards) + 1}</span><span class="sc">7/7</span></div>
<p class="lbl">The prompt Qwen got</p><p class="pr">“{e(m["scene"])}”</p>
<p class="ft">{m.get("wall_s", "n/a")} s of work · <a href="{e(m["live"])}">open the live 3D loop</a></p></div></article>''' if "wall_s" in m else
                 f'''<article class="m"><video autoplay muted loop playsinline preload="metadata" poster="{e(m["poster"])}"><source src="{e(m["video"])}" type="video/mp4"></video>
<div class="mb"><div class="mh"><span class="no">No. {len(cards) + 1}</span><span class="sc">skill</span></div>
<p class="lbl">The scene</p><p class="pr">“{e(m["scene"])}”</p>
<p class="ft"><b>{e(m.get("note", ""))}</b><br>about {MINUTES.get(slug, "?")} min on two R9700s · <a href="{e(m["live"])}">open the live 3D loop</a></p></div></article>''')
def mcard(n, slug, m, lbl):
    badge = "7/7" if m["how"] == "bench" else "skill"
    return f'''<article class="m"><video autoplay muted loop playsinline preload="metadata" poster="{e(m["poster"])}"><source src="{e(m["video"])}" type="video/mp4"></video>
<div class="mb"><div class="mh"><span class="no">No. {n}</span><span class="sc">{badge}</span></div>
<p class="lbl">{lbl}</p><p class="pr">“{e(m["scene"])}”</p>
<p class="ft">{("<b>" + e(m["note"]) + "</b><br>") if m.get("note") else ""}about {MINUTES.get(slug, "?")} min on {ON.get(m.get("machine", "halo"), "two R9700s")} · <a href="{e(m["live"])}">open the live 3D loop</a></p></div></article>'''
later = [(k, v) for k, v in more.items() if v["how"] != "rad"]   # pack numbers 17+ in manifest order
num = {k: i for i, (k, _) in enumerate(later, len(cards) + 1)}
bcards = [mcard(num[k], k, m, "The prompt Qwen got (on the Strix Halo mini PC)") for k, m in later if m["how"] == "bench"]
scards = [mcard(num[k], k, m, "What the clip shows") for k, m in later if m["how"] == "skill"]
mcards = bcards + scards
SKILL = "https://github.com/boxwrench/qwen4-35b-a3b-wrench/tree/main/skills/meme-gif-maker"
skill_html = f'''<h1>Qwen 4 makes memes</h1>
<p class="lede"><a href="{SKILL}">meme-gif-maker</a> is an agent skill for Qwen4-35B-A3B. Hand it any GIF or short clip and it rebuilds the moment as a real-time 3D scene, then exports a GIF or MP4 with your own caption, plus a web page where anyone can change the text. Qwen describes the clip in words first, builds its own characters from a small kit of smooth parts, then checks its render against the clip in about ten close-up rounds before exporting. Most of these came from one chat message with no corrections; where we asked for a fix, the card says so. Made on an AMD Strix Halo mini PC or on two Radeon R9700s.</p>
<p class="follow">New memes and experiments land on X first: follow <a href="https://x.com/boxwrenchx">@boxwrenchx</a> for the latest.</p>
<div class="steps"><h3>How to make your own</h3><ol>
<li><b>You need</b> Qwen4-35B-A3B served locally (any OpenAI-compatible endpoint, thinking on high), an agent harness that loads skills (<a href="https://github.com/earendil-works/pi">pi</a> or DeepSeek's dsh), and Python 3 with Pillow, ffmpeg and Chrome on the same machine.</li>
<li><b>Get the skill:</b> clone the repo or download the <a href="{SKILL}">skills/meme-gif-maker</a> folder.</li>
<li><b>Make a folder with your clip in it</b> (a GIF or a few seconds of MP4), and start the harness there with the skill loaded:<pre class="how">cd ~/memes/fry
pi --skill /path/to/meme-gif-maker --thinking high</pre></li>
<li><b>Ask in plain words:</b> name the file and the text you want.<pre class="how">make a meme gif from clip.gif, top text SHIPPED ON A FRIDAY, bottom text GOODNIGHT</pre></li>
<li><b>Wait 20 to 100 minutes.</b> You get <code>meme.gif</code> (or an MP4) plus <code>index.html</code>, a page where anyone can change the caption. Serve the folder (<code>python3 -m http.server</code>) to open it.</li>
</ol><p>Full guide, dsh setup and re-exporting with new text: <a href="{SKILL}#readme">the skill's README</a>.</p></div>
<div class="grid">{"".join(scards)}</div>'''
reels = "".join(f'<video class="reel" controls playsinline preload="none" poster="{e(p)}"><source src="{e(v)}" type="video/mp4"></video>' for v, p in REELS)
(D / "memes.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen 4 makes memes</title><meta name="description" content="A meme skill for Qwen4-35B-A3B: give it a GIF, get a 3D remake with your own caption. Plus famous reaction GIFs rebuilt from the frames alone. Can you name them?">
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
.follow{{color:#dfe3e8;font-size:16px;margin:8px 0 0}}.follow.end{{margin-top:40px;text-align:center;font-size:17px}}
.steps{{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:6px 20px 14px;margin:18px 0}}.steps h3{{font:700 20px "Space Grotesk",sans-serif;margin:12px 0 6px}}.steps li{{margin:8px 0;color:#dfe3e8}}.steps code{{background:#0f1218;padding:1px 6px;border-radius:6px;font-size:14px}}.steps p{{color:var(--mut)}}
.how{{background:#0f1218;border:1px solid var(--line);border-radius:12px;padding:12px 14px;color:#cfd5dd;font:13.5px/1.6 ui-monospace,Menlo,monospace;overflow-x:auto;margin:8px 0 4px}}
h2{{font:700 clamp(26px,3.6vw,40px)/1.1 "Space Grotesk",sans-serif;margin:1.6em 0 .2em}}
.dl{{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:18px 0 6px}}
.dl a.btn{{background:var(--acc);color:#14110d;font:700 16px "Space Grotesk",sans-serif;border-radius:999px;padding:10px 18px;text-decoration:none}}
.dl span{{color:var(--mut);font-size:14.5px}}
</style></head><body><main>
<p class="top"><a href="index.html">← Results</a> · <a href="games.html">Games</a> · <a href="aquarium.html">Aquarium</a> · <a href="stories.html">Data stories</a></p>
{skill_html}
{pack}
<h2>Can you name them?</h2>
<p class="lede">Qwen4-35B-A3B was given a famous reaction GIF as a folder of frames, plus one neutral sentence describing the scene, and asked to rebuild the motion and comic timing in three.js with characters of its own. We never show or name the originals: below each homage is the exact prompt text it got. One unattended run each on two Radeon R9700s; every loop passed a 7-point check (loads, loop length, deterministic, moves, no errors).</p>
<div class="reels">{reels}</div>
<div class="grid">{"".join(cards + bcards)}</div>
<p class="follow end">For the latest, follow <a href="https://x.com/boxwrenchx">@boxwrenchx</a> on X.</p>
</main></body></html>
''', encoding="utf-8")
print("wrote docs/memes.html:", len(cards), "homages +", len(mcards), "more,", len(REELS), "reels")
