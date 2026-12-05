#!/usr/bin/env python3
"""Build docs/games.html: the games Qwen made, playable in the browser where possible, with video, grader result and
our notes. Numbers (checker, wall time, machine, video) come from docs/data/site-data.json, written by build-site.py;
only the 'name', 'asked' and 'notes' text below is written by hand. Run after build-site.py."""
import html, json
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"
e = html.escape
runs = {r["label"]: r for r in json.load(open(D / "data" / "site-data.json"))}

GAMES = [
    {"label": "q4rad-sc-game-story-S4r-high", "name": "Frostslide: Ember's Crossing",
     "asked": "The first build handed back: keep the mechanics exactly, but turn it into a visual narrative with "
              "characters (a hero, someone else on screen, a story across the 10 levels, a world that matches it).",
     "notes": ["Ember, a flame-fox cub, carries her village's last spark across the frozen sea to free Lumi, an "
               "aurora-wisp trapped in the Beacon. Opening scene, a scene after levels 1, 3, 5, 7 and 9, and an ending.",
               "The board changes through five stretches of the journey; Ember faces the way she last slid.",
               "Each between-level scene is one panel, so the story is light, and Ember is small on the board."],
     "video_note": "A full playthrough with every cut-scene, between a title card and an end card."},
    {"label": "q4rad-sc-game-S4r-high", "name": "Frostslide (first build)",
     "asked": "A showcase brief, verbatim: an original sliding puzzle with 10 levels of rising difficulty, a level "
              "editor with a solver, title, win and final screens, keyboard and touch, and a test hook for the playtester.",
     "notes": ["Qwen chose the ice theme and the name. Levels were generated and kept only when a search proved the "
               "best move count matched the target (2 moves for level 1 up to 13 for level 10).",
               "Shows the proven best after each win, e.g. “4 moves, best is 4 — perfect”."],
     "video_note": "Our scripted player solves levels 1 to 6 in the proven minimum."},
    {"label": "q4rad-sc-game-polish-S4r-high", "name": "Frostslide (“make it nicer” pass)",
     "asked": "The first build handed back with one instruction: it works, now make it visually nicer and more "
              "attractive, bring it to life.",
     "notes": ["It read “nicer” as surface effects: stars and an aurora, bevelled ice, a rotating beacon, a "
               "sliding trail with squash and stretch, snow puffs and a win burst.",
               "That's why we redid it with the story brief above."],
     "video_note": "Same six levels and moves as the first build."},
    {"section": "lantern"},
    {"label": "q4rad-sc-lantern-polish-S4r-high", "name": "Lantern Keeper, visual pass (Godot)",
     "asked": "Its own Lantern Keeper handed back: keep every rule, level, spirit state and test hook, but make it look and "
              "feel like a real game (2D lights with wall shadows, drawn animated characters, a stone temple, life).",
     "notes": ["Walls cast real shadows; the keeper carries a flickering lamp and each lantern opens a warm pool with a "
               "flare and embers.",
               "Spirits are ghostly shrouds: a calm blue drift on patrol, a yellow flash and \u201c!\u201d on notice, red with "
               "angry brows and an ember trail on chase.",
               "At full-board view the characters are small, so much of their animation reads only up close."],
     "video_note": "Our demo script: menu, a spirit noticing the keeper, every lantern lit, each exit."},
    {"label": "q4rad-gd-t2-S4r-high", "name": "Lantern Keeper (graded build)",
     "asked": "The harness's graded Godot brief: relight temple lanterns while spirits patrol, notice, chase and lose track; "
              "three levels, a menu, save and continue, and a Linux export.",
     "notes": ["22/22 hidden Godot tests, re-graded after a grader fix: the first grading crashed Godot because the test read "
               "a spirit after a touch-restart had freed it. The game itself was unchanged.",
               "Works, but looks like a prototype: flat blocks, colour-coded spirits."],
     "video_note": "The same demo script as the visual pass."},
    {"label": "q4-gd-t3-S4r-high", "name": "Godot pagoda world",
     "asked": "The Inkling suite's Godot task (same brief Inkling got): build the voxel pagoda as a Godot world.",
     "notes": ["Built in Godot, so it runs as a desktop project, not in the browser: video only.",
               "By eye: a five-tier pagoda in red and dark blue with a gold finial, a pond and trees; a walker climbs it to a title-card ending. The grader saw no script errors."],
     "video_note": "Recorded from the Godot project."},
]


LANTERN = ""
if (D / "assets" / "game" / "lantern.mp4").is_file():
    LANTERN = '''<section class="story"><h2>Lantern Keeper, before and after</h2>
<p class="facts">The graded Godot build and Qwen's visual pass, driven by the same demo script. Both pass the same 22 hidden Godot tests.</p>
<video controls preload="none" playsinline poster="assets/game/lantern-poster.jpg"><source src="assets/game/lantern.mp4" type="video/mp4"></video></section>'''


def card(g):
    if g.get("section") == "lantern":
        return LANTERN
    lab = g["label"]; r = runs[lab]
    live = D / "assets" / "live-evidence" / lab / "index.html"
    play = (f'<a class="btn" href="assets/live-evidence/{lab}/index.html">Play in your browser →</a>' if live.is_file()
            else '<span class="tag">desktop project · video only</span>')
    poster = (r.get("posters") or [""])[0]
    media = (f'<video controls preload="none" playsinline poster="{e(poster)}"><source src="{e(r["video"])}" type="video/mp4"></video>'
             f'<p class="facts">{e(g["video_note"])}</p>') if r.get("video") else ""
    facts = [str(r.get("checker") or "no grader"), f'{r.get("wall_s", "n/a")} s of work', r["machine_sub"], f'{r["effort"]} reasoning', "one run"]
    return f'''<article class="story">
  <p class="kick">{e(lab)}</p>
  <h2>{e(g["name"])}</h2>
  <p class="facts">{e(" · ".join(facts))}</p>
  <p>{play} <a class="btn ghost" href="https://github.com/boxwrench/qwen4-35b-a3b-wrench/tree/main/results/evidence/{lab}">Evidence</a></p>
  <div class="two"><div class="media">{media}</div>
  <div><h3>What we asked</h3><p>{e(g["asked"])}</p>
  <h3>Our notes</h3><ul>{"".join(f"<li>{e(n)}</li>" for n in g["notes"])}</ul></div></div>
</article>'''


ladder = ""
if (D / "assets" / "game" / "ladder.mp4").is_file():
    ladder = '''<section class="story"><h2>Three versions, one game</h2>
<p class="facts">First build, “make it nicer”, and “a story with characters”: the same six levels and moves, side by side. All three passed the hidden playtester 14/14.</p>
<video controls preload="none" playsinline poster="assets/game/ladder-poster.jpg"><source src="assets/game/ladder.mp4" type="video/mp4"></video></section>'''

body = "\n".join(card(g) for g in GAMES)
(D / "games.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen's games</title>
<meta name="description" content="Games made by Qwen4-35B-A3B in single unattended runs, playable in the browser, with the grader result and our notes.">
<style>
:root{{--bg:#0f1115;--fg:#e8eaf0;--mut:#9aa3b2;--card:#171a21;--line:#2a2f3a;--acc:#ff9d3c;--link:#6aa9ff}}
@media(prefers-color-scheme:light){{:root{{--bg:#f6f7f9;--fg:#15171c;--mut:#566070;--card:#fff;--line:#dde1e8;--acc:#c2410c;--link:#1d5fd1}}}}
*{{box-sizing:border-box}}body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1100px;margin:0 auto}}a{{color:var(--link)}}h1{{margin:.4em 0 .2em;font-size:clamp(1.6rem,4vw,2.3rem)}}
.lede{{color:var(--mut);max-width:70ch}}.story{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin:24px 0}}
.kick{{margin:0;color:var(--mut);font:12px/1.4 ui-monospace,monospace;word-break:break-all}}.story h2{{margin:.2em 0;font-size:clamp(1.3rem,3vw,1.7rem)}}
.facts{{color:var(--mut);margin:.3em 0 1em}}h3{{font-size:.95rem;margin:1em 0 .3em;color:var(--acc)}}ul{{padding-left:1.2em;margin:.3em 0}}li{{margin:.3em 0}}
.two{{display:grid;grid-template-columns:1fr;gap:20px}}@media(min-width:860px){{.two{{grid-template-columns:1.1fr 1fr}}}}
video{{width:100%;aspect-ratio:16/9;background:#000;border-radius:8px}}
.btn{{display:inline-block;margin:4px 8px 4px 0;padding:8px 14px;border-radius:8px;background:var(--acc);color:#111;text-decoration:none;font-weight:600}}
.btn.ghost{{background:transparent;color:var(--link);border:1px solid var(--line);font-weight:500}}
.tag{{display:inline-block;margin:4px 8px 4px 0;padding:8px 14px;border-radius:8px;border:1px dashed var(--line);color:var(--mut)}}
</style></head><body><main>
<p><a href="index.html">← Results page</a> · <a href="aquarium.html">Aquarium</a> · <a href="stories.html">Data stories</a> · <a href="runs.html">Runs log</a> · <a href="all.html">All runs (videos)</a></p>
<h1>Qwen's games</h1>
<p class="lede">Games Qwen4-35B-A3B made in unattended runs, some with a follow-up pass on its own work. Browser games you can play here; Godot games are shown as video. Every version was re-checked by the same hidden tests as its first build.</p>
{ladder}
{body}
</main></body></html>
''', encoding="utf-8")
print("wrote docs/games.html", sum(1 for g in GAMES if "label" in g), "games")
