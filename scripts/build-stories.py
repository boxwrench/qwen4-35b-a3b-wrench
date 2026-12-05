#!/usr/bin/env python3
"""Build docs/stories.html: the data stories Qwen wrote, each with its live article, scroll video, share cards,
checker result and our notes, so readers can judge them. Numbers come from results/evidence/<label>/ (run.json,
meta.json, *_checks.json, *_checker.log); only the 'asked' and 'notes' text below is written by hand.
Run after build-site.py (it stages the videos in docs/assets/runs/ and the live pages in docs/assets/live-evidence/)."""
import html, json, re, shutil
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"; EV = R / "results" / "evidence"
e = html.escape

STORIES = [  # newest first
    {"label": "q4rad-btc-S4r-high",
     "failed": "three lagged correlations don't match our recomputation, and only 2 of its 4 share cards check out",
     "asked": "One year of daily Bitcoin prices (CoinGecko, frozen 2026-12-05), 17 questions with exact answers, and a free "
              "hand: tell the year's story, look for correlations with anything you can fetch, make a hot take, argue "
              "against it, and make share cards whose numbers must be right.",
     "notes": ["All 17 answers are exact, and the story's headline numbers match them.",
               "It fetched six outside series itself (S&P 500, VIX, gold, the broad dollar, oil, the 10-year yield) and "
               "listed the sources.",
               "Its headline link, yesterday's S&P 500 against today's Bitcoin (r = +0.43), needs care. CoinGecko stamps "
               "each daily value at 00:00 UTC, which is close to the previous day's close, so part of that one-day lag may "
               "be a timestamp effect rather than a lead. Qwen noticed that the two Bitcoin sources disagree by a day, but "
               "did not connect it to this result.",
               "Three of its lagged correlations differ from our recomputation (+0.43 recomputes as +0.47, -0.39 as -0.41), "
               "because it paired days differently; two share cards carry those figures, so the checker marks them wrong."]},
    {"label": "q4rad-wtf-v3-S4r-high",
     "asked": "The WTF index: daily Bitcoin, daily DDR5 memory prices from two trackers and monthly US real wages, June to "
              "December 2026, combined into one index. The third version of the brief asks for the big picture, borrowing "
              "habits of mind (Munger's incentives and inversion, Cowen's supply-and-demand equilibrium, Yglesias's "
              "practical clarity), hidden signals, a hot take with the strongest case against it, and share cards whose "
              "headlines must be literally true. Data plumbing goes in the README and a short method box.",
     "notes": ["All 47 checks pass, including recomputed correlations and every share card's claims.",
               "It prices things in hours of work: a 32 GB RAM kit went from 10.37 to 16.69 hours of the average wage.",
               "Its hot take, that the memory shock was a transfer from buyers rather than a shortage, is labelled as opinion.",
               "This replaces the first brief's story (27/27), a careful but plain read that is still in all runs. "
               "A second version found a rebasing quirk in one memory tracker on 20 June; this one does not mention it."]},
]


def checks(ev):
    for f in sorted(ev.glob("*_checks.json")):
        d = json.load(open(f))
        if isinstance(d, dict) and d and all(isinstance(v, bool) for v in d.values()):
            return sum(d.values()), len(d), [k for k, v in d.items() if not v]
    for f in sorted(ev.glob("*_checker.log")):
        m = re.search(r"-check:\s*(PASS|FAIL)\s*(\d+)\s*/\s*(\d+)", f.read_text(errors="replace"))
        if m:
            return int(m.group(2)), int(m.group(3)), []
    return None


def card(s):
    lab = s["label"]; ev = EV / lab
    run = json.load(open(ev / "run.json")); meta = json.load(open(ev / "meta.json")) if (ev / "meta.json").is_file() else {}
    page = (ev / "index.html").read_text(errors="replace")
    title = html.unescape(re.sub(r"<[^>]+>", "", (re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S) or re.search(r"<title>(.*?)</title>", page, re.S)).group(1))).strip()
    c = checks(ev); score = f"{c[0]}/{c[1]}" if c else "n/a"
    failed = s.get("failed") or (", ".join(x.replace("_", " ") for x in c[2]) if c and c[2] else "")
    live = D / "assets" / "live-evidence" / lab / "index.html"
    if not live.is_file():
        raise SystemExit(f"stories: {live} missing; run build-site.py first")
    vid = D / "assets" / "runs" / lab / "video.mp4"
    media = (f'<video controls preload="none" playsinline poster="assets/runs/{lab}/video-poster.jpg" aria-label="Scrolling through the story">'
             f'<source src="assets/runs/{lab}/video.mp4" type="video/mp4"></video>') if vid.is_file() else ""
    cards = sorted((ev / "cards").glob("*.png")) if (ev / "cards").is_dir() else []
    cards_html = ""
    if cards:
        out = D / "assets" / "stories" / lab; out.mkdir(parents=True, exist_ok=True)
        for p in cards: shutil.copy2(p, out / p.name)
        cards_html = ('<h3>Share cards it made</h3><div class="cards">' +
                      "".join(f'<a href="assets/stories/{lab}/{p.name}"><img loading="lazy" src="assets/stories/{lab}/{p.name}" alt="Share card {i}"></a>' for i, p in enumerate(cards, 1)) +
                      "</div>")
        xs = sorted((out / "x").glob("*-x.png")) if (out / "x").is_dir() else []
        if xs:
            cards_html += ('<p class="facts">Ready to post on X (the same cards with a credit strip): ' +
                           " · ".join(f'<a download href="assets/stories/{lab}/x/{p.name}">card {i}</a>' for i, p in enumerate(xs, 1)) + "</p>")
    facts = [f"checker {score}", f"{run.get('wall_s', 'n/a')} s of work"]
    if meta.get("tokens") not in (None, "n/a"): facts.append(f"{int(meta['tokens']):,} tokens written")
    facts += ["Radiance, 2x R9700, high reasoning", "one run"]
    return f'''<article class="story">
  <p class="kick">{e(lab)}</p>
  <h2>{e(title)}</h2>
  <p class="facts">{e(" · ".join(facts))}</p>
  <p><a class="btn" href="assets/live-evidence/{lab}/index.html">Read the story →</a>
     <a class="btn ghost" href="https://github.com/boxwrench/qwen4-35b-a3b-wrench/tree/main/results/evidence/{lab}">Evidence (README, answers, checker)</a></p>
  <div class="two">{f'<div class="media">{media}</div>' if media else ''}
  <div><h3>What we asked</h3><p>{e(s["asked"])}</p>
  <h3>Checker</h3><p>{e(score)} on our checker{e("; failed: " + failed) if failed else ", nothing failed"}.</p>
  <h3>Our notes</h3><ul>{"".join(f"<li>{e(n)}</li>" for n in s["notes"])}</ul></div></div>
  {cards_html}
</article>'''


body = "\n".join(card(s) for s in STORIES)
(D / "stories.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen's data stories</title>
<meta name="description" content="Data stories written by Qwen4-35B-A3B from frozen public data, with the checker result and our notes, for readers to judge.">
<style>
:root{{--bg:#0f1115;--fg:#e8eaf0;--mut:#9aa3b2;--card:#171a21;--line:#2a2f3a;--acc:#ff9d3c;--link:#6aa9ff}}
@media(prefers-color-scheme:light){{:root{{--bg:#f6f7f9;--fg:#15171c;--mut:#566070;--card:#fff;--line:#dde1e8;--acc:#c2410c;--link:#1d5fd1}}}}
*{{box-sizing:border-box}}body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1100px;margin:0 auto}}a{{color:var(--link)}}h1{{margin:.4em 0 .2em;font-size:clamp(1.6rem,4vw,2.3rem)}}
.lede{{color:var(--mut);max-width:70ch}}.story{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin:24px 0}}
.kick{{margin:0;color:var(--mut);font:12px/1.4 ui-monospace,monospace;word-break:break-all}}.story h2{{margin:.2em 0;font-size:clamp(1.3rem,3vw,1.7rem)}}
.facts{{color:var(--mut);margin:.2em 0 1em}}h3{{font-size:.95rem;margin:1em 0 .3em;color:var(--acc)}}ul{{padding-left:1.2em;margin:.3em 0}}li{{margin:.3em 0}}
.two{{display:grid;grid-template-columns:1fr;gap:20px}}@media(min-width:860px){{.two{{grid-template-columns:1.1fr 1fr}}}}
video{{width:100%;aspect-ratio:16/9;background:#000;border-radius:8px}}
.btn{{display:inline-block;margin:4px 8px 4px 0;padding:8px 14px;border-radius:8px;background:var(--acc);color:#111;text-decoration:none;font-weight:600}}
.btn.ghost{{background:transparent;color:var(--link);border:1px solid var(--line);font-weight:500}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}}.cards img{{width:100%;border-radius:6px;border:1px solid var(--line);display:block}}
</style></head><body><main>
<p><a href="index.html">← Results page</a> · <a href="games.html">Games</a> · <a href="aquarium.html">Aquarium</a> · <a href="runs.html">Runs log</a> · <a href="all.html">All runs (videos)</a></p>
<h1>Qwen's data stories</h1>
<p class="lede">Qwen4-35B-A3B was given frozen public data and asked to write an explorable article, with exact answers our checker can verify. It works offline and draws every chart with its own code. These are published as they came out of one run each, with the checker result and our notes. Read them and judge for yourself.</p>
{body}
</main></body></html>
''', encoding="utf-8")
print("wrote docs/stories.html", len(STORIES), "stories")
