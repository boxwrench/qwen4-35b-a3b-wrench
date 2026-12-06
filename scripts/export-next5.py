#!/usr/bin/env python3
"""Export the next-5 project runs (2026-12-06) into results/evidence/<label>/ for the site.

For each label: the brief exactly as Qwen got it (first user message of the pi session) to results/briefs/<label>.txt,
run.json, checker log and checks, budget.log, README.md, screenshot.png, grader views, the page as index.html plus the
local files it loads (*.js beside it, the reservoir's data/), and meta.json from overlay-meta.py. Runs that produced no
page (the first fluid try) keep their record without a live page.
"""
import json, shutil, subprocess, sys
from pathlib import Path

Q = Path(__file__).resolve().parent.parent
RUNS, EV, BR = Q / "results/runs", Q / "results/evidence", Q / "results/briefs"
PAGES = {"galaxy": "galaxy.html", "towers": "towers.html", "reservoir": "reservoir.html", "fluid": "fluid.html", "droppie": "droppie.html"}
LABELS = sys.argv[1:] or [
    "q4rad-sc-galaxy-S4r-high", "q4rad-sc-towers-S4r-high", "q4rad-sc-towers-fix-S4r-high",
    "q4rad-sc-reservoir-S4r-high", "q4rad-sc-reservoir-fix-S4r-high", "q4rad-sc-fluid-S4r-high",
    "q4rad-sc-fluid-r2-S4r-high", "q4rad-sc-droppie-S4r-high", "q4rad-sc-droppie-fix-S4r-high"]

for lab in LABELS:
    src = RUNS / lab / "showcase"; out = EV / lab; out.mkdir(parents=True, exist_ok=True)
    sess = sorted((src / "sessions").glob("*.jsonl"))
    if sess:
        for line in open(sess[0]):
            e = json.loads(line); m = e.get("message") or {}
            if e.get("type") == "message" and m.get("role") == "user":
                txt = "".join(c.get("text", "") for c in m.get("content", []) if isinstance(c, dict))
                BR.mkdir(exist_ok=True); (BR / f"{lab}.txt").write_text(txt); break
    for f in ["run.json", "showcase_checker.log", "showcase_checks.json", "budget.log", "README.md", "screenshot.png",
              "storage_curve.csv"] + [p.name for p in src.glob("grader_view_*.png")]:
        if (src / f).is_file():
            shutil.copy2(src / f, out / f)
    kind = lab.split("q4rad-sc-")[1].split("-")[0]
    page = src / PAGES[kind]
    if page.is_file():
        shutil.copy2(page, out / "index.html")
        for js in src.glob("*.js"):
            shutil.copy2(js, out / js.name)
        if kind == "droppie" and (src / "src").is_dir():
            shutil.copytree(src / "src", out / "src", dirs_exist_ok=True)
        for v in ["three.global.js"]:             # pages that converted three.js to a global script for file:// use
            if (src / "vendor" / v).is_file():
                (out / "vendor").mkdir(exist_ok=True); shutil.copy2(src / "vendor" / v, out / "vendor" / v)
        if (src / "data").is_dir():
            shutil.copytree(src / "data", out / "data", dirs_exist_ok=True)
    subprocess.run([sys.executable, str(Q / "scripts/overlay-meta.py"), lab, "--model", "Qwen4-35B-A3B",
                    "--engine", "Radiance 2.6.0, iq8r int8 + DFlash2", "--gpus", "2x R9700 (tp 2)", "--wording", "S4r",
                    "--out", str(out / "meta.json")], check=True, stdout=subprocess.DEVNULL)
    print(lab, sorted(p.name for p in out.iterdir()))
