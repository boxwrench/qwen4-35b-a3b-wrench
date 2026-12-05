#!/usr/bin/env python3
"""Build docs/all.html: every run with its video inline (owner view). Reads docs/data/site-data.json
(written by build-site.py), so run build-site.py first. Nothing is hidden: best-of selection only
applies to the front page."""
import json, html
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"
runs = json.load(open(D / "data" / "site-data.json"))
e = html.escape
arms = {}
for r in runs: arms.setdefault(r["arm_name"], []).append(r)
def card(r):
    v = r.get("video"); p = (r.get("posters") or [""])[0]
    media = (f'<video controls preload="none" playsinline poster="{e(p)}"><source src="{e(v)}" type="video/mp4"></video>'
             if v else '<div class="nov">no video</div>')
    bits = [r["machine_sub"], f'{r["effort"]} effort']
    if r.get("wall_s"): bits.append(f'wall {r["wall_s"]} s')
    if r.get("stopped_at"): bits.append(f'stopped at {r["stopped_at"]}')
    if r.get("checker"): bits.append(f'checker {e(str(r["checker"]))}')
    if r.get("finished_utc"): bits.append(r["finished_utc"])
    return (f'<article class="c">{media}<h3>{e(r["label"])}</h3><p>{e(" · ".join(str(b) for b in bits))}</p>'
            f'<p><a href="../results/evidence/{e(r["label"])}/">evidence</a></p></article>')
body = "".join(f'<section><h2>{e(n)} <small>({len(v)})</small></h2><div class="g">{"".join(card(r) for r in sorted(v, key=lambda x: x.get("finished_utc") or "", reverse=True))}</div></section>'
               for n, v in sorted(arms.items()))
open(D / "all.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All runs, every video</title><style>
:root{{--bg:#0f1115;--fg:#e8eaf0;--mut:#9aa3b2;--card:#171a21}}
@media(prefers-color-scheme:light){{:root{{--bg:#f6f7f9;--fg:#15171c;--mut:#566;--card:#fff}}}}
body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:15px/1.4 system-ui,sans-serif}}
a{{color:#6aa9ff}}h2{{margin:28px 0 8px}}small{{color:var(--mut);font-weight:400}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}
.c{{background:var(--card);border-radius:10px;padding:10px}}video,.nov{{width:100%;aspect-ratio:16/9;background:#000;border-radius:6px}}
.nov{{display:grid;place-items:center;color:var(--mut)}}h3{{font-size:13px;margin:8px 0 2px;word-break:break-all}}p{{margin:2px 0;color:var(--mut);font-size:13px}}
</style></head><body><p><a href="index.html">← Results page</a> · <a href="runs.html">Runs log</a> · <a href="games.html">Games</a> · <a href="aquarium.html">Aquarium</a> · <a href="stories.html">Data stories</a></p>
<h1>All runs, every video</h1><p>{len(runs)} runs. The front page shows only the best of each iteration; this view shows everything that was run.</p>{body}</body></html>''')
print("wrote docs/all.html", len(runs), "runs")
