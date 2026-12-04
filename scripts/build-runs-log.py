#!/usr/bin/env python3
"""Build docs/runs.html: automatic Runs log from results/evidence/<label>/.

Inputs (all relative to this repo, resolved from this file's parent):
  results/evidence/<label>/run.json        wall_s, effort, timed_out, exit, start, end, arm
  results/evidence/<label>/meta.json       prompt, model, engine, gpus, decode_tok_s,
                                           wall_s, model_s, tool_s, tokens, turns, render
  results/evidence/<label>/*.log           checker lines (scene/lighthouse/pymovie3d/unity)
  results/evidence/<label>/budget.log      last percent_used (shown as budget at end)
  results/evidence/<label>/index.html      live page (link if present)
  docs/assets/qwen4/meta-film3d.json       meta fallback for q4-film3d-S4r-high only
  results/byeye.md                         by-eye note lookup by label in backticks
  docs/assets/runs/<label>/poster.jpg      poster image (if exists)
  docs/assets/runs/<label>/video.mp4       video link (if exists)
  docs/assets/qwen4/*.jpg|*.mp4            poster/video for known labels (see ASSET_MAP)
  docs/assets/live/<slug>/index.html       deployed live page link (if exists)

Output: docs/runs.html only (self-contained, inline CSS/JS, no external requests
for resources; the only absolute URLs are hyperlink targets to the repo).
Missing values are shown as "n/a"; nothing is invented.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "results" / "evidence"
BYEYE = ROOT / "results" / "byeye.md"
OUT = ROOT / "docs" / "runs.html"
ASSETS_RUNS = ROOT / "docs" / "assets" / "runs"
ASSETS_QWEN4 = ROOT / "docs" / "assets" / "qwen4"
ASSETS_LIVE = ROOT / "docs" / "assets" / "live"
META_FILM3D = ASSETS_QWEN4 / "meta-film3d.json"

REPO_URL = "https://github.com/boxwrench/qwen4-35b-a3b-wrench"

# Known mapping of label -> (poster basename, [video basenames], live slug).
# Basenames observed in docs/index.html (relative to docs/assets/qwen4).
# Every entry is verified with os.path.exists before a link/img is emitted.
ASSET_MAP = {
    "q4-lighthouse-S4r-low": ("lighthouse-day.jpg", ["lighthouse.mp4"], "qwen4-lighthouse"),
    "q4-lighthouse-S4r-high": ("lighthouse-high-day.jpg", ["lighthouse-high.mp4"], "qwen4-lighthouse-high"),
    "q4-shader-cottage-S4r-low": ("cottage.jpg", ["cottage.mp4"], "qwen4-cottage"),
    "q4-shader-cottage-S4r-high": ("cottage-high.jpg", ["cottage-high.mp4"], "qwen4-cottage-high"),
    "q4-shader-space-S4r-low": ("space.jpg", ["space.mp4"], "qwen4-space"),
    "q4-shader-space-S4r-high": ("space-high.jpg", ["space-high.mp4"], "qwen4-space-high"),
    "q4-showpiece-S4r-low": ("showpiece-low.jpg", ["showpiece-low.mp4"], "qwen4-showpiece-low"),
    "q4-showpiece-S4r-high": ("showpiece-high.jpg", ["showpiece-high.mp4"], "qwen4-showpiece-high"),
    "q4-voxel-vision-S4r-low": ("voxel.jpg", [], "qwen4-voxel"),
    "q4-voxel-vision-S4r-high": ("voxel-high.jpg", ["voxel-high.mp4"], "qwen4-voxel-high"),
    "q4-film3d-S4r-high": ("film3d.jpg", ["film3d.mp4"], None),
    "q4-pymovie-S4r-high": ("pymovie-high.jpg", ["pymovie-high.mp4"], None),
    "q4-bl-t3-S4r-high": ("blender-tour.jpg", ["blender-tour.mp4", "blender-high.mp4"], None),
    "q4-gd-t3-S4r-high": ("godot-tour.jpg", ["godot-tour.mp4", "godot-high.mp4"], None),
    "q4-unity-pagoda-S4r-high": ("unity-turntable.jpg", [], None),
}

TASK_LABELS = {
    "bl_t3": "Blender tour",
    "gd_t3": "Godot pagoda",
    "pymovie3d": "3D film (Blender/Cycles)",
    "lighthouse": "Lighthouse",
    "pymovie": "PyMovie (2D film)",
    "shader_cottage": "Shader cottage",
    "shader_space": "Shader space",
    "pagoda_showpiece": "Dusk showpiece",
    "unity_pagoda": "Unity pagoda",
    "voxel_vision": "Voxel pagoda",
}


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None
    except Exception:
        return None


def meta_for(label, ev_dir):
    """Evidence meta first; qwen4 film3d meta fallback by label match."""
    m = read_json(ev_dir / "meta.json")
    if m is not None:
        return m
    if label == "q4-film3d-S4r-high":
        m2 = read_json(META_FILM3D)
        if isinstance(m2, dict) and m2.get("label") == label:
            return m2
    return {}


def clean(v):
    if v is None or v == "n/a" or v == "" or (isinstance(v, str) and v.strip() == ""):
        return "n/a"
    return v


def fmt_num(v, suffix=""):
    if v is None or (isinstance(v, str) and (v.strip() in ("", "n/a"))):
        return "n/a"
    if isinstance(v, (int, float)):
        return f"{v}{suffix}"
    return f"{v}{suffix}"


def fmt_wall(meta_wall, run):
    for v in (meta_wall, run.get("wall_s"), run.get("wall")):
        if v is not None and not (isinstance(v, str) and v.strip() in ("", "n/a")):
            try:
                secs = float(v)
                mins = secs / 60.0
                return f"{secs:.0f} s ({mins:.1f} min)"
            except (TypeError, ValueError):
                return str(v)
    return "n/a"


def checker_result(ev_dir):
    """Parse checker log lines; returns joined string or n/a."""
    texts = []
    try:
        for p in sorted(ev_dir.glob("*.log")):
            try:
                texts.append(p.read_text(encoding="utf-8", errors="replace"))
            except Exception:
                continue
    except Exception:
        pass
    blob = "\n".join(texts)
    hits = []
    patterns = [
        r"scene-check:\s*(?:PASS|FAIL)\s*\d+/\d+",
        r"lighthouse-check:\s*(?:PASS|FAIL)\s*\d+/\d+",
        r"pymovie3d-check:\s*(?:PASS|FAIL)\s*\d+/\d+",
        r"unity-check:\s*[^\n]*",
        r"\b\d+/\d+\s+passed\b",
    ]
    for pat in patterns:
        for m in re.finditer(pat, blob):
            s = m.group(0).strip()
            if s and s not in hits:
                hits.append(s)
    # Drop bare "7/7 passed" if a more specific check already names the count.
    if len(hits) > 1:
        specific = [h for h in hits if not re.fullmatch(r"\d+/\d+\s+passed", h)]
        if specific:
            hits = specific
    return "; ".join(hits) if hits else "n/a"


def budget_at_end(ev_dir):
    p = ev_dir / "budget.log"
    if not p.is_file():
        return "n/a"
    try:
        last = None
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if isinstance(obj, dict) and "percent_used" in obj:
                last = obj["percent_used"]
        return f"{last}%" if last is not None else "n/a"
    except Exception:
        return "n/a"


def outcome(run):
    timed = run.get("timed_out")
    exit_code = run.get("exit")
    if timed is True:
        return "hit the cap (timed_out)", "cap"
    if exit_code is not None:
        try:
            if int(exit_code) != 0:
                return f"failed (exit {int(exit_code)})", "failed"
        except (TypeError, ValueError):
            return f"failed (exit {exit_code})", "failed"
        return "finished by itself", "finished"
    if timed is False:
        return "finished by itself", "finished"
    return "n/a", "unknown"


def task_of(run):
    arm = run.get("arm")
    if arm and arm in TASK_LABELS:
        return TASK_LABELS[arm]
    if arm:
        return str(arm)
    return "n/a"


def byeye_notes():
    notes = {}
    if not BYEYE.is_file():
        return notes
    try:
        text = BYEYE.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return notes
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|") or "---" in line:
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 3:
            continue
        labels = re.findall(r"`([^`]+)`", line)
        if not labels:
            continue
        picture = parts[1] if len(parts) > 1 else ""
        weak = parts[2] if len(parts) > 2 else ""
        note = picture
        if weak:
            note = f"{picture} | Weak/missing: {weak}" if picture else weak
        for lab in labels:
            if lab not in notes:
                notes[lab] = note
    return notes


def esc(s):
    return html.escape(str(s), quote=True)


def end_sort(run):
    v = run.get("end")
    if v is None:
        v = run.get("end_time", -1)
    try:
        return float(v)
    except (TypeError, ValueError):
        return -1.0


def fmt_end(run):
    v = run.get("end")
    if v is None:
        return "n/a"
    try:
        import datetime

        return datetime.datetime.fromtimestamp(float(v), datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return str(v)


CSS = """\
:root{--bg:#f4f1ea;--panel:#fffdf7;--ink:#16181d;--muted:#5c6470;--line:#ded6c6;--accent:#c2410c;--good:#1f7a45;--warn:#9a5b12;--bad:#a8342a;--font:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--mono:ui-monospace,Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#0a0d12;--panel:#141922;--ink:#eef1f6;--muted:#98a2b0;--line:#262d3a;--accent:#ff9d5c;--good:#5fcb82;--warn:#e0a45a;--bad:#ff8a80;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--font)}
.wrap{max-width:1140px;margin:0 auto;padding:0 16px 4rem}header{padding:2rem 0 1rem}
a{color:var(--accent)}img{max-width:100%;height:auto}code{font-family:var(--mono);font-size:.85em}
.filters{display:flex;flex-wrap:wrap;gap:.6rem;align-items:end;margin:1rem 0 1.4rem}
.filters label{display:flex;flex-direction:column;gap:.25rem;font-size:.8rem;color:var(--muted)}
.filters select{font:inherit;padding:.4rem .5rem;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink)}
.run{border:1px solid var(--line);border-radius:12px;background:var(--panel);padding:1rem;margin:0 0 1rem}
.run h3{margin:0 0 .3rem;font-size:1.1rem}.run .sub{color:var(--muted);font-size:.9rem;margin:0 0 .8rem}
.badge{display:inline-block;font-size:.78rem;padding:.1rem .5rem;border-radius:999px;border:1px solid var(--line);margin-right:.3rem}
.badge.finished{color:var(--good);border-color:var(--good)}.badge.cap{color:var(--warn);border-color:var(--warn)}.badge.failed{color:var(--bad);border-color:var(--bad)}
table.nums{width:100%;border-collapse:collapse;font-size:.9rem}table.nums th{text-align:left;color:var(--muted);font-weight:600;padding:.35rem .5rem;border-bottom:1px solid var(--line);vertical-align:top;width:11rem}table.nums td{padding:.35rem .5rem;border-bottom:1px solid var(--line)}
details.prompt{margin:.8rem 0 0;border:1px solid var(--line);border-radius:8px}details.prompt summary{cursor:pointer;padding:.5rem .7rem;font-weight:600}details.prompt pre{white-space:pre-wrap;word-wrap:break-word;margin:0;padding:.7rem;font-size:.85rem}
figure.poster{margin:.8rem 0 0}figure.poster img{border-radius:8px;border:1px solid var(--line)}
.links{display:flex;flex-wrap:wrap;gap:.4rem 1rem;margin-top:.8rem;font-size:.9rem}
.note{margin-top:.6rem;font-size:.92rem;color:var(--muted)}
.count{font-size:.9rem;color:var(--muted)}
footer{margin-top:2rem;font-size:.85rem;color:var(--muted)}
@media (max-width:560px){table.nums th{width:7.5rem}.run{padding:.8rem}body{font-size:15px}}
"""


def main():
    notes = byeye_notes()
    labels = []
    if EVIDENCE.is_dir():
        labels = sorted([p.name for p in EVIDENCE.iterdir() if p.is_dir()])
    runs = []
    for label in labels:
        ev_dir = EVIDENCE / label
        run = read_json(ev_dir / "run.json") or {}
        meta = meta_for(label, ev_dir)
        task = task_of(run)
        engine = clean(meta.get("engine")) if isinstance(meta, dict) else "n/a"
        gpus = clean(meta.get("gpus")) if isinstance(meta, dict) else "n/a"
        model = clean(meta.get("model")) if isinstance(meta, dict) else "n/a"
        effort = clean(run.get("effort")) if run.get("effort") not in (None, "n/a") else clean(meta.get("effort"))
        prompt = clean(meta.get("prompt")) if isinstance(meta, dict) else "n/a"
        wall = fmt_wall(meta.get("wall_s") if isinstance(meta, dict) else None, run)
        model_s = fmt_num(meta.get("model_s") if isinstance(meta, dict) else None, " s")
        tool_s = fmt_num(meta.get("tool_s") if isinstance(meta, dict) else None, " s")
        tokens = meta.get("tokens") if isinstance(meta, dict) else None
        tokens_s = "n/a"
        if tokens is not None and str(tokens).strip() not in ("", "n/a"):
            try:
                tokens_s = f"{int(tokens):,}"
            except (TypeError, ValueError):
                tokens_s = str(tokens)
        turns = meta.get("turns") if isinstance(meta, dict) else None
        turns_s = "n/a" if turns is None or str(turns).strip() in ("", "n/a") else str(turns)
        decode = meta.get("decode_tok_s") if isinstance(meta, dict) else None
        decode_s = "n/a" if decode is None or str(decode).strip() in ("", "n/a") else f"{decode} tok/s"
        checker = checker_result(ev_dir)
        outcome_text, outcome_key = outcome(run)
        budget = budget_at_end(ev_dir)
        note = notes.get(label, "by-eye note pending")
        runs.append(
            {
                "label": label,
                "ev_dir": ev_dir,
                "run": run,
                "meta": meta,
                "task": task,
                "engine": engine,
                "gpus": gpus,
                "model": model,
                "effort": effort,
                "prompt": prompt,
                "wall": wall,
                "model_s": model_s,
                "tool_s": tool_s,
                "tokens": tokens_s,
                "turns": turns_s,
                "decode": decode_s,
                "checker": checker,
                "outcome": outcome_text,
                "outcome_key": outcome_key,
                "budget": budget,
                "note": note,
                "end_sort": end_sort(run),
                "end_str": fmt_end(run),
                "render": clean(meta.get("render")) if isinstance(meta, dict) else "n/a",
            }
        )
    runs.sort(key=lambda r: (r["end_sort"], r["label"]), reverse=True)

    tasks = sorted({r["task"] for r in runs})
    engines = sorted({r["engine"] for r in runs})
    efforts = sorted({r["effort"] for r in runs})
    outcomes = [("finished", "Finished by itself"), ("cap", "Hit the cap"), ("failed", "Failed")]

    def options(values):
        out = []
        for v in values:
            out.append(f'<option value="{esc(v)}">{esc(v)}</option>')
        return "\n".join(out)

    cards = []
    for r in runs:
        label = r["label"]
        # Poster / video / live: runs/<label> first, then qwen4 ASSET_MAP.
        poster_src = None
        poster_alt = f"Poster for {label}"
        videos = []
        live_links = []
        runs_poster = ASSETS_RUNS / label / "poster.jpg"
        runs_video = ASSETS_RUNS / label / "video.mp4"
        if runs_poster.is_file():
            poster_src = f"assets/runs/{label}/poster.jpg"
        if runs_video.is_file():
            videos.append((f"assets/runs/{label}/video.mp4", "Video (mp4)"))
        if label in ASSET_MAP:
            bp, vids, live_slug = ASSET_MAP[label]
            if poster_src is None and (ASSETS_QWEN4 / bp).is_file():
                poster_src = f"assets/qwen4/{bp}"
            for v in vids:
                if (ASSETS_QWEN4 / v).is_file():
                    rel = f"assets/qwen4/{v}"
                    if all(rel != u for u, _ in videos):
                        videos.append((rel, f"Video: {v}"))
            if live_slug and (ASSETS_LIVE / live_slug / "index.html").is_file():
                live_links.append((f"assets/live/{live_slug}/index.html", "Open live"))
        ev_index = r["ev_dir"] / "index.html"
        if ev_index.is_file():
            live_links.append((f"../results/evidence/{label}/index.html", "Live page (evidence index.html)"))

        def row(k, v):
            return f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>"

        rows = "\n".join(
            [
                row("Label", label),
                row("Task", r["task"]),
                row("Engine", r["engine"]),
                row("GPUs", r["gpus"]),
                row("Model", r["model"]),
                row("Reasoning effort", r["effort"]),
                row("Finished", r["end_str"]),
                row("Wall time", r["wall"]),
                row("Model time", r["model_s"]),
                row("Tool time", r["tool_s"]),
                row("Tokens", r["tokens"]),
                row("Turns", r["turns"]),
                row("Decode", r["decode"]),
                row("Render", r["render"]),
                row("Checker", r["checker"]),
                row("How it ended", r["outcome"]),
                row("Budget at end", r["budget"]),
            ]
        )
        poster_html = ""
        if poster_src:
            poster_html = f'<figure class="poster"><img src="{poster_src}" alt="{esc(poster_alt)}" loading="lazy"></figure>'
        links_html = ""
        link_parts = []
        for url, text in videos:
            link_parts.append(f'<a href="{url}">{esc(text)}</a>')
        for url, text in live_links:
            link_parts.append(f'<a href="{url}">{esc(text)}</a>')
        if link_parts:
            links_html = f'<div class="links">{" ".join(link_parts)}</div>'
        cards.append(
            f"""
<article class="run" data-task="{esc(r['task'])}" data-engine="{esc(r['engine'])}"
 data-effort="{esc(r['effort'])}" data-outcome="{esc(r['outcome_key'])}">
<h3>{esc(label)} <span class="badge {esc(r['outcome_key'])}">{esc(r['outcome'])}</span></h3>
<p class="sub">{esc(r['task'])} &middot; effort {esc(r['effort'])} &middot; {esc(r['end_str'])}</p>
<table class="nums">{rows}</table>
{poster_html}
{links_html}
<details class="prompt"><summary>Prompt (verbatim)</summary><pre>{esc(r['prompt'])}</pre></details>
<p class="note">By-eye: {esc(r['note'])}</p>
</article>"""
        )

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Runs log — every run with its prompt and numbers</title>
<meta name="description" content="Automatic Runs log generated from the evidence folders. Every run with its prompt and numbers, newest first, one run per row, n=1 unless marked.">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header>
<p><a href="index.html">&larr; back to main page</a> &middot; <a href="{REPO_URL}">Repo</a></p>
<h1>Runs log</h1>
<p>Every run we do &mdash; successes and failures &mdash; is public here with its prompt, settings and numbers. No hand-made cards: this page is generated from the evidence folders with <code>scripts/build-runs-log.py</code>. Runs are sorted newest first by finish time (<code>run.json</code> <code>end</code>), <strong>one run per row</strong>, and <strong>n=1 unless marked</strong> (one run per task and wording unless a label says otherwise). Missing values are shown as <code>n/a</code>; nothing is invented. The checker counts and the by-eye notes are kept separate and never merged.</p>
<p class="count" id="count">{len(runs)} runs shown</p>
<form class="filters" onsubmit="return false">
<label>Task<select id="f-task"><option value="">All</option>{options(tasks)}</select></label>
<label>Engine<select id="f-engine"><option value="">All</option>{options(engines)}</select></label>
<label>Reasoning effort<select id="f-effort"><option value="">All</option>{options(efforts)}</select></label>
<label>Outcome<select id="f-outcome"><option value="">All</option>{"".join(f'<option value="{k}">{v}</option>' for k, v in outcomes)}</select></label>
</form>
</header>
<main id="runs">
{chr(10).join(cards)}
</main>
<footer><p>Generated from <code>results/evidence/&lt;label&gt;/</code> plus <code>results/byeye.md</code> and the asset folders. See <code>docs/RUNS-LOG.md</code> for which field comes from which file and how to add a note or a poster. Cross-check numbers against the sources before citing them.</p></footer>
</div>
<script>
(function(){{
var t=document.getElementById('f-task'),e=document.getElementById('f-engine'),
f=document.getElementById('f-effort'),o=document.getElementById('f-outcome'),
c=document.getElementById('count'),runs=document.querySelectorAll('.run');
function apply(){{var n=0;runs.forEach(function(r){{
var ok=(!t.value||r.dataset.task===t.value)&&(!e.value||r.dataset.engine===e.value)&&(!f.value||r.dataset.effort===f.value)&&(!o.value||r.dataset.outcome===o.value);
r.style.display=ok?'':'none';if(ok)n++;}});
c.textContent=n+' run'+(n===1?'':'s')+' shown';}}
[t,e,f,o].forEach(function(x){{x.addEventListener('change',apply);}});
apply();}})();
</script>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT} ({len(runs)} runs)")


if __name__ == "__main__":
    main()
