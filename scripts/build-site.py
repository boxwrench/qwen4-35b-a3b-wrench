#!/usr/bin/env python3
"""build-site.py — generate docs/index.html (the results site) plus derived data
and per-run overlay metadata. Python 3 stdlib only.

Inputs (nothing else):
  results/evidence/*/run.json          every run
  results/evidence/*/meta.json         the 6 Radiance runs (q4rad-*)
  results/evidence/*/*_checks.json     checker results
  results/evidence/*/*_checker.log     checker results (pymovie3d, scene, lighthouse)
  results/evidence/*/grade.log         unity finish check
  results/evidence/*/budget.log        time-budget percentages
  results/evidence/*/scene_frame_*.png etc.   stills for runs with no other media
  docs/data/featured.json              the curated lead list (a human edits this)
  docs/data/hardware.json              the machine list, statuses and chart data
                                       (a human edits this)
  docs/data/nimo-tasks.json            the assisted task group (a human edits this;
                                       every wall/summary/problem string is
                                       checked verbatim against RESULTS.md)
  docs/data/arms.json                  app strips: name, order, summary, source
  docs/data/run-notes.json             per-run by-eye and process notes, sourced
  results/reference/*/                 reference docs, copied unchanged into
                                       docs/assets/reference/ for the site
  docs/assets/                         videos, posters, stills, live pages (verified)

Outputs:
  docs/index.html
  docs/data/apps.json                  derived: arm -> display name/order/summary
  docs/data/site-data.json             derived: one row per run (with media fields,
                                       so older runs can load on demand)
  docs/assets/runs/<label>/meta.json   overlay metadata for every run
  docs/assets/runs/<label>/*.png       stills copied out of evidence for media-less runs
  docs/assets/reference/<name>/*.md    byte-copies of the reference docs
  docs/assets/live-evidence/<label>/   evidence live pages + three.js vendor
  docs/runs.html                       rewritten in place: its dead
                                       ../results/evidence links now point at
                                       docs/assets/live-evidence/

Adding a run = drop results/evidence/<label>/ in place, list its label under
its machine in docs/data/hardware.json, and re-run this script. Adding a
machine = add an entry to docs/data/hardware.json (status "planned" needs no
numbers at all; it renders as a designed empty state). Moving a run between
machines = move its label between evidence lists in hardware.json.
No HTML is hand-edited. Truth rules: every number shown comes from one of the
inputs above; anything unknown renders as "n/a"; nothing is invented — a
planned machine never shows a number it does not have.

Determinism: running twice with the same --today produces byte-identical output.
"""

import shutil
import argparse
import html
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "results" / "evidence"
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
ASSETS_RUNS = ASSETS / "runs"


def _stage_evidence_videos():
    """Copy every run's own MP4 (and its poster jpg) from results/evidence/<label>/ to
    docs/assets/runs/<label>/ so videos work for lazily loaded older runs too."""
    for evd in sorted((ROOT / "results" / "evidence").glob("*")):
        mp4s = sorted(evd.glob("*.mp4"), key=lambda q: (q.name != "video.mp4", q.name))
        if not mp4s:
            continue
        dst = ASSETS_RUNS / evd.name
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mp4s[0], dst / "video.mp4")
        jpgs = sorted(evd.glob("*.jpg"))
        for jp in jpgs:
            shutil.copy2(jp, dst / jp.name)
        med = MEDIA.setdefault(evd.name, {})
        if not med.get("video"):
            med["video"] = f"assets/runs/{evd.name}/video.mp4"
            if not med.get("posters") and jpgs:
                med["posters"] = [f"assets/runs/{evd.name}/{jpgs[0].name}"]



# ---------------------------------------------------------------- helpers

def die(msg: str):
    print(f"build-site: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def e(text) -> str:
    """HTML-escape; None/'' -> ''."""
    return html.escape("" if text is None else str(text), quote=True)


def fmt_wall(sec) -> str:
    try:
        return f"{int(round(float(sec))):,} s"
    except (TypeError, ValueError):
        return "n/a"


def fmt_int(n) -> str:
    try:
        return f"{int(n):,}"
    except (TypeError, ValueError):
        return "n/a"


def read_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


# ---------------------------------------------------------------- sourced constants
# Every value below is copied from a named file in this repo. If a source file
# changes, update here. "n/a" is written for anything not documented.

# The machine list itself is data, not code: docs/data/hardware.json. Every
# machine there carries id, name, short description, status ("populated" or
# "planned"), engines and the evidence labels that belong to it; populated
# machines also carry their sourced facts row and speed-chart series (copied
# from speed.md, NOTES.md, FACTS.md, results/*.md). Planned machines carry no
# numbers at all and render as designed empty states. Adding a machine or
# moving a run is a hardware.json edit plus a rebuild — never an HTML edit.
MACHINES = {}   # id -> machine entry; filled by main() from hardware.json
HARDWARE_PATH = DOCS / "data" / "hardware.json"
Y_FORMATS = {"int": lambda v: f"{v:.0f}"}


def _norm(text):
    """Whitespace-insensitive, markdown-marker-free text for verbatim checks."""
    return re.sub(r"\s+", " ", str(text).replace("*", "")).strip()


def validate_reference(mid, ref):
    """Reference numbers must come from the named source files, verbatim."""
    base = ROOT / ref.get("dir", "")
    if not base.is_dir():
        die(f"hardware.json: machine {mid}: reference dir "
            f"{ref.get('dir')!r} is missing")
    for field in ("badge", "source_note", "differences", "chart_note"):
        if not (ref.get(field) or "").strip():
            die(f"hardware.json: machine {mid}: reference.{field} is required")
    for fname in ref.get("files") or []:
        p = base / fname
        if not p.is_file() or p.stat().st_size == 0:
            die(f"hardware.json: machine {mid}: reference file "
                f"{ref.get('dir')}/{fname} is missing or empty")
    tables = ref.get("tables") or []
    if not tables:
        die(f"hardware.json: machine {mid}: reference.tables must not be empty")
    for t in tables:
        for field in ("name", "source", "columns", "rows"):
            if field not in t:
                die(f"hardware.json: machine {mid}: reference table is "
                    f"missing '{field}'")
        src = base / t["source"]
        if not src.is_file():
            die(f"hardware.json: machine {mid}: table source "
                f"{t['source']!r} not found under {ref.get('dir')}")
        text = _norm(src.read_text(encoding="utf-8"))
        for row in t["rows"]:
            # first cell is the row label; the rest are the columns
            if len(row) != len(t["columns"]) + 1:
                die(f"hardware.json: machine {mid}: table '{t['name']}' row "
                    f"{row!r} does not match its columns")
            for cell in row:
                if _norm(cell) not in text:
                    die(f"hardware.json: machine {mid}: table '{t['name']}' "
                        f"cell {cell!r} does not appear verbatim in "
                        f"{t['source']}")
    if ref.get("cache_note"):
        text = _norm((base / "BENCHMARKS.md").read_text(encoding="utf-8"))
        note = ref["cache_note"].rsplit(" (BENCHMARKS.md)", 1)[0]
        if _norm(note) not in text:
            die(f"hardware.json: machine {mid}: reference.cache_note is not "
                f"verbatim in BENCHMARKS.md")
    quality = ref.get("quality") or []
    if not quality:
        die(f"hardware.json: machine {mid}: reference.quality must not be "
            f"empty")
    qtext = _norm((base / "QUALITY.md").read_text(encoding="utf-8"))
    for bullet in quality:
        b = bullet.rsplit(" (QUALITY.md)", 1)[0]
        if _norm(b) not in qtext:
            die(f"hardware.json: machine {mid}: reference quality bullet is "
                f"not verbatim in QUALITY.md: {b[:60]!r}...")


def validate_assisted(mid, assisted):
    """The assisted task group: every task card needs a prompt, media files
    that exist, and wall/summary/problem strings that appear verbatim in
    RESULTS.md. The group can never be silent about its caveats."""
    base = ROOT / assisted.get("dir", "")
    if not base.is_dir():
        die(f"hardware.json: machine {mid}: assisted dir "
            f"{assisted.get('dir')!r} is missing")
    for field in ("label", "group_note"):
        if not (assisted.get(field) or "").strip():
            die(f"hardware.json: machine {mid}: assisted.{field} is required")
    if not (assisted.get("caveats") or []):
        die(f"hardware.json: machine {mid}: assisted.caveats must list the "
            f"group's caveats (coordinator, clips, empty tasks, kits)")
    tasks_path = ROOT / assisted.get("tasks_file", "")
    if not tasks_path.is_file():
        die(f"hardware.json: machine {mid}: assisted.tasks_file "
            f"{assisted.get('tasks_file')!r} is missing")
    tasks = read_json(tasks_path)
    if not isinstance(tasks, list) or not tasks:
        die(f"{assisted['tasks_file']}: must be a non-empty list")
    results_path = base / "RESULTS.md"
    if not results_path.is_file():
        die(f"{assisted['dir']}: RESULTS.md missing")
    rtext = _norm(results_path.read_text(encoding="utf-8"))
    for t in tasks:
        for field in ("id", "app", "title", "prompt", "prompt_source", "wall",
                      "deliverables", "summary", "problem", "assistance"):
            if not (t.get(field) or "").strip():
                die(f"{assisted['tasks_file']}: task {t.get('id', '?')} is "
                    f"missing '{field}'")
        for k in ("wall", "summary", "problem"):
            if _norm(t[k]) not in rtext:
                die(f"{assisted['tasks_file']}: task {t['id']} {k} is not "
                    f"verbatim in RESULTS.md: {t[k][:60]!r}...")
        for k in ("video", "poster"):
            if t.get(k) and not (DOCS / t[k]).is_file():
                die(f"{assisted['tasks_file']}: task {t['id']} {k} "
                    f"{t[k]!r} does not exist under docs/")
    return tasks


def copy_reference_docs(machines):
    """Copy the reference docs unchanged into docs/assets/reference/ so the
    site can link to them and stay self-contained. Source files must exist."""
    import shutil
    for m in machines:
        for key in ("reference", "assisted"):
            block = m.get(key)
            if not block:
                continue
            src_dir = ROOT / block["dir"]
            if not src_dir.is_dir():
                die(f"hardware.json: machine {m['id']}: {block['dir']} missing")
            out_dir = DOCS / "assets" / "reference" / src_dir.name
            out_dir.mkdir(parents=True, exist_ok=True)
            names = block.get("files") or []
            if key == "assisted":
                names = ["RESULTS.md", "SUMMARY.md", "showcase-README.md"]
            for fname in names:
                src = src_dir / fname
                if not src.is_file():
                    die(f"hardware.json: machine {m['id']}: "
                        f"{block['dir']}/{fname} missing")
                shutil.copyfile(src, out_dir / fname)


def fix_runs_html_links():
    """runs.html links the evidence live pages as ../results/evidence/<label>/
    index.html, but those folders carry no vendor/three.module.min.js, so the
    pages never render. The build copies each linked evidence page (with the
    shared three.js vendor) into docs/assets/live-evidence/<label>/ and
    rewrites the links. Idempotent: after the first build there is nothing
    left to rewrite."""
    import shutil
    runs_html = DOCS / "runs.html"
    text = runs_html.read_text(encoding="utf-8")
    labels = sorted(set(re.findall(
        r"\.\./results/evidence/([\w.-]+)/index\.html", text)))
    vendor_src = None
    live_dir = DOCS / "assets" / "live"
    if live_dir.is_dir():
        for d in sorted(live_dir.iterdir()):
            v = d / "vendor" / "three.module.min.js"
            if d.is_dir() and v.is_file():
                vendor_src = d / "vendor"
                break
    for lab in labels:
        src = EV / lab / "index.html"
        if not src.is_file():
            die(f"runs.html links results/evidence/{lab}/index.html, "
                f"which does not exist")
        dst = DOCS / "assets" / "live-evidence" / lab
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst / "index.html")
        for stl in (EV / lab).glob("*.stl"):   # CAD viewers fetch their parts beside the page
            shutil.copyfile(stl, dst / stl.name)
        for js in (EV / lab).glob("*.js"):     # pages that load their own modules beside them (physics.js, game-logic.js)
            shutil.copyfile(js, dst / js.name)
        for sub in ("src", "data", "vendor"):  # module folders, data files and a run's own vendor builds (three.global.js)
            if (EV / lab / sub).is_dir():
                shutil.copytree(EV / lab / sub, dst / sub, dirs_exist_ok=True)
        if vendor_src:
            vdst = dst / "vendor"
            vdst.mkdir(exist_ok=True)
            shutil.copyfile(vendor_src / "three.module.min.js",
                            vdst / "three.module.min.js")
            lic = vendor_src.parent / "THREE-LICENSE.txt"
            if lic.is_file():
                shutil.copyfile(lic, dst / "THREE-LICENSE.txt")
            # pages from the voxel8 arm may import three.js add-ons, which that arm copied into the work dir
            addons = Path.home() / "models/inkling-2-mini-3d-coder/bench-suite-local/showpiece/vendor/addons"
            if "vendor/addons" in src.read_text(encoding="utf-8", errors="replace") and addons.is_dir():
                shutil.copytree(addons, vdst / "addons", dirs_exist_ok=True)
    new = text.replace("../results/evidence/", "assets/live-evidence/")
    if new != text:
        runs_html.write_text(new, encoding="utf-8")
    return new


def validate_speed(mid, speed, populated):
    """Speed-chart data must match the machine's status: populated machines
    carry real series, planned machines carry placeholders and nothing else."""
    if not speed:
        die(f"hardware.json: machine {mid} has no speed block")
    depths = speed.get("depths")
    charts = speed.get("charts")
    if not isinstance(depths, list) or not depths:
        die(f"hardware.json: machine {mid}: speed.depths must be a non-empty list")
    if not isinstance(charts, list) or not charts:
        die(f"hardware.json: machine {mid}: speed.charts must be a non-empty list")
    for c in charts:
        for field in ("name", "y_max", "y_format", "caption", "placeholder", "series"):
            if field not in c:
                die(f"hardware.json: machine {mid}: chart is missing '{field}'")
        if c["y_format"] not in Y_FORMATS:
            die(f"hardware.json: machine {mid}: unknown y_format {c['y_format']!r}")
        series = c["series"]
        if not isinstance(series, list):
            die(f"hardware.json: machine {mid}: chart '{c['name']}': series must be a list")
        if c["placeholder"]:
            if series:
                die(f"hardware.json: machine {mid}: chart '{c['name']}' is a "
                    f"placeholder but carries series data")
            if populated:
                die(f"hardware.json: machine {mid}: a populated machine cannot "
                    f"have placeholder charts")
            continue
        if not series:
            die(f"hardware.json: machine {mid}: chart '{c['name']}' has no series "
                f"(give it data, or mark it placeholder for a planned machine)")
        for s in series:
            if s.get("kind") == "line":
                pts = s.get("points")
                if (not isinstance(pts, list) or len(pts) != len(depths)
                        or not all(isinstance(v, (int, float)) for v in pts)):
                    die(f"hardware.json: machine {mid}: chart '{c['name']}' series "
                        f"'{s.get('name')}': points must be one number per depth")
            elif s.get("kind") == "band":
                if not isinstance(s.get("band"), list) or len(s["band"]) != 2:
                    die(f"hardware.json: machine {mid}: chart '{c['name']}' series "
                        f"'{s.get('name')}': band must be [lo, hi]")
            else:
                die(f"hardware.json: machine {mid}: chart '{c['name']}' series "
                    f"'{s.get('name')}': kind must be 'line' or 'band'")


def load_hardware():
    """Read and validate docs/data/hardware.json. Fail loudly on any gap —
    the build never silently drops a machine, a run or a chart series."""
    if not HARDWARE_PATH.is_file():
        die(f"missing {HARDWARE_PATH} — the machine list is curated data, "
            f"not generated")
    hw = read_json(HARDWARE_PATH)
    machines = hw.get("machines") or []
    if not machines:
        die("hardware.json: no machines listed")
    by_id, label_map = {}, {}
    for m in machines:
        mid = m.get("id")
        for field in ("id", "name", "description", "status", "engines", "evidence"):
            if field not in m:
                die(f"hardware.json: machine {mid or '?'} is missing '{field}'")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(mid)):
            die(f"hardware.json: bad machine id {mid!r} "
                f"(lowercase letters, digits and dashes)")
        if mid in by_id:
            die(f"hardware.json: duplicate machine id {mid!r}")
        if m["status"] not in ("populated", "planned", "reference"):
            die(f"hardware.json: machine {mid}: status must be 'populated', "
                f"'planned' or 'reference'")
        if (not isinstance(m["engines"], list)
                or not all(isinstance(x, str) for x in m["engines"])):
            die(f"hardware.json: machine {mid}: engines must be a list of strings")
        if not isinstance(m["evidence"], list):
            die(f"hardware.json: machine {mid}: evidence must be a list")
        if m["status"] == "populated":
            if not m["evidence"]:
                die(f"hardware.json: machine {mid} is populated but lists no "
                    f"evidence labels")
            if not (m.get("facts") or "").strip():
                die(f"hardware.json: machine {mid} (populated) needs a sourced "
                    f"facts row")
            validate_speed(mid, m.get("speed"), populated=True)
        elif m["status"] == "planned":
            if m["evidence"]:
                die(f"hardware.json: machine {mid} is planned but claims "
                    f"evidence {m['evidence']}")
            planned = m.get("planned") or {}
            if not (planned.get("status_line") or "").strip():
                die(f"hardware.json: machine {mid} (planned) needs "
                    f"planned.status_line")
            if not (planned.get("will_measure") or "").strip():
                die(f"hardware.json: machine {mid} (planned) needs "
                    f"planned.will_measure")
            validate_speed(mid, m.get("speed"), populated=False)
        else:  # reference: measured elsewhere, plus an assisted task group
            if m["evidence"]:
                die(f"hardware.json: machine {mid} is a reference machine but "
                    f"claims evidence {m['evidence']}")
            planned = m.get("planned") or {}
            if planned:
                if not (planned.get("status_line") or "").strip():
                    die(f"hardware.json: machine {mid} (reference) needs "
                        f"planned.status_line when a planned block is given")
                if not (planned.get("will_measure") or "").strip():
                    die(f"hardware.json: machine {mid} (reference) needs "
                        f"planned.will_measure when a planned block is given")
            validate_reference(mid, m.get("reference") or
                               die(f"hardware.json: machine {mid}: status "
                                   f"'reference' needs a reference block"))
            validate_assisted(mid, m.get("assisted") or
                              die(f"hardware.json: machine {mid}: status "
                                  f"'reference' needs an assisted block"))
        by_id[mid] = m
        for lab in m["evidence"]:
            if lab in label_map:
                die(f"hardware.json: evidence label {lab!r} is listed for both "
                    f"{label_map[lab]!r} and {mid!r}")
            label_map[lab] = mid
    return hw, by_id, label_map

# Per-run measurements documented in markdown tables. Turns/tokens/screenshots
# for the q4rad runs come from their meta.json instead (see load_runs); the one
# exception is the Radiance Unity rerun, whose numbers are exported with its
# evidence (run-profile.txt — run-profile.py on its session log).
# label -> (turns, tokens, screenshots_viewed, source_file)
PROFILE = {
    # results/runs-low.md
    "q4-lighthouse-S4r-low":      (23, 22575, 10, "runs-low.md"),
    "q4-shader-cottage-S4r-low":  (37, 42773, 12, "runs-low.md"),
    "q4-shader-space-S4r-low":    (34, 26136, 10, "runs-low.md"),
    "q4-voxel-vision-S4r-low":    (59, 39369, 20, "runs-low.md"),
    "q4-showpiece-S4r-low":       (80, 128854, 25, "runs-low.md"),
    # results/runs-high.md
    "q4-lighthouse-S4r-high":     (102, 65243, 28, "runs-high.md"),
    "q4-shader-space-S4r-high":   (39, 39007, 13, "runs-high.md"),
    "q4-shader-cottage-S4r-high": (53, 61608, 17, "runs-high.md"),
    "q4-voxel-vision-S4r-high":   (84, 59640, 27, "runs-high.md"),
    "q4-showpiece-S4r-high":      (73, 113047, 22, "runs-high.md"),
    # results/runs-tools.md (q4-film3d also in docs/assets/qwen4/meta-film3d.json)
    "q4-bl-t3-S4r-high":          (68, 73360, 27, "runs-tools.md"),
    "q4-gd-t3-S4r-high":          (186, 160693, 13, "runs-tools.md"),
    "q4-pymovie-S4r-high":        (29, 20358, 12, "runs-tools.md"),
    "q4-unity-pagoda-S4r-high":   (70, 82576, 33, "runs-tools.md"),
    "q4-film3d-S4r-high":         (50, 35450, 12, "runs-tools.md"),
    # q4rad-unity-v2: turns/tokens are also in the run's evidence meta.json;
    # the screenshots count comes from run-profile.txt in the evidence folder.
    "q4rad-unity-v2-S4r-high":    (212, 357898, 43, "run-profile.txt (evidence)"),
}

# Checker verdicts that exist only in markdown (no log in the evidence export).
# label -> (display, source)
CHECKER_SOURCED = {
    "q4-pymovie-S4r-high":     ("checker 6/6", "runs-tools.md"),
    "q4rad-pymovie-S4r-high":  ("checker 6/6", "NOTES.md"),
    "q4-gd-t3-S4r-high":       ("grader 7/7, 0 script errors", "runs-tools.md"),
    "q4-bl-t3-S4r-high":       ("no automatic grader — judged by eye", "runs-tools.md"),
}

# Time caps per run. label -> (cap_seconds, source). The unity_pagoda arm ran
# under a 5,400 s cap (results/runs-tools.md, the first run's row); the Radiance
# rerun was given the same cap — its budget.log percent_used ticks are
# consistent with it (33.98% at 1,835 s elapsed).
CAPS = {
    "q4rad-unity-v2-S4r-high": (5400, "runs-tools.md"),
}

# App strips and per-run notes are curated data, not code:
#   docs/data/arms.json       arm -> [display name, order, strip summary, source]
#   docs/data/run-notes.json  {"eye": label -> [note, source],
#                              "notes": label -> [[note, source], ...]}
# Adding an app, a by-eye note or a process note is a data edit plus a
# rebuild — never an HTML edit.
ARMS_PATH = DOCS / "data" / "arms.json"
RUN_NOTES_PATH = DOCS / "data" / "run-notes.json"
for _p in (ARMS_PATH, RUN_NOTES_PATH):
    if not _p.is_file():
        die(f"missing {_p} — app and note data are curated, not generated")
ARMS = {k: tuple(v) for k, v in read_json(ARMS_PATH).items()}
_rn = read_json(RUN_NOTES_PATH)
EYEBYE = {k: tuple(v) for k, v in (_rn.get("eye") or {}).items()}
RUN_NOTES = {k: [tuple(t) for t in v] for k, v in (_rn.get("notes") or {}).items()}

# Documented comparison pairs. Effort pairs: results/runs-high.md, verbatim
# verdict lines. Engine pairs: results/optimizations/NOTES.md quality batch.
EFFORT_PAIRS = {
    "pagoda_showpiece": "High is clearly better (glowing perforated bands, bells on the eaves, hazy layered ridges, pond and bridge read well), at the same wall time.",
    "voxel_vision": "High is better (a richer black-and-red pagoda with a gold finial, voxel cherry trees and petals, an orange sunset sky), at 1.4 times the wall time.",
    "shader_cottage": "High is somewhat better (sun glints on the water, foam round the rocks, streaky clouds), at 1.6 times the wall time.",
    "shader_space": "About even (a bold veined ringed planet with crystal rocks, no nebula or ship in the frame checked), at 1.6 times the wall time.",
    "lighthouse": "Low is better (the high version has a flat dark sea and a very dark night), at 2.4 times the wall time.",
}
ENGINE_PAIRS = {
    "lighthouse": ("By eye (NOTES.md), n=1: the lighthouse is clearly richer (a glinting sun path on the water, a foam ring round the island, a lit lamp) than the llama.cpp high lighthouse (flat dark sea). One regression against the brief: the Radiance lighthouse's sky is still sunset at 120 s (the llama.cpp one had reached night with stars), so it passed the checker but shows less of \"sunset into night\" in the window we capture. A prettier picture is not always a more faithful one.",
                   "q4-lighthouse-S4r-high", "q4rad-lighthouse-S4r-high"),
    "pagoda_showpiece": ("By eye (NOTES.md), n=1: the int8 build looks at least as good; the showpiece now shows koi in the pond.",
                         "q4-showpiece-S4r-high", "q4rad-showpiece-S4r-high"),
    "shader_cottage": ("By eye (NOTES.md), n=1: the cottage is good.",
                       "q4-shader-cottage-S4r-high", "q4rad-shader-cottage-S4r-high"),
}

# Stills copied out of evidence for runs that have no video or live page.
EVIDENCE_STILLS = {
    "q4rad-lighthouse-S4r-high": ["lighthouse_frame_5s.png", "lighthouse_frame_120s.png"],
    "q4rad-shader-cottage-S4r-high": ["scene_frame_5s.png", "scene_frame_30s.png"],
    "q4rad-shader-space-S4r-high": [],          # run does not exist; key kept out
    "q4rad-showpiece-S4r-high": ["scene_frame_5s.png", "scene_frame_30s.png"],
    "q4rad-voxel-vision-S4r-high": ["scene_frame_5s.png", "scene_frame_30s.png"],
}
del EVIDENCE_STILLS["q4rad-shader-space-S4r-high"]

# Media map for the runs with curated media in docs/assets (the 15 llama.cpp
# runs plus the Radiance Unity rerun). Verified against docs/assets at build
# time: a missing file is a build error, never a broken link.
MEDIA = {
    "q4-lighthouse-S4r-low": {
        "video": "assets/qwen4/lighthouse.mp4",
        "posters": ["assets/qwen4/lighthouse-day.jpg", "assets/qwen4/lighthouse-night.jpg"],
        "live": "assets/live/qwen4-lighthouse/index.html"},
    "q4-lighthouse-S4r-high": {
        "video": "assets/qwen4/lighthouse-high.mp4",
        "posters": ["assets/qwen4/lighthouse-high-day.jpg", "assets/qwen4/lighthouse-high-night.jpg"],
        "live": "assets/live/qwen4-lighthouse-high/index.html"},
    "q4-shader-cottage-S4r-low": {
        "video": "assets/qwen4/cottage.mp4",
        "posters": ["assets/qwen4/cottage.jpg"],
        "live": "assets/live/qwen4-cottage/index.html"},
    "q4-shader-cottage-S4r-high": {
        "video": "assets/qwen4/cottage-high.mp4",
        "posters": ["assets/qwen4/cottage-high.jpg"],
        "live": "assets/live/qwen4-cottage-high/index.html"},
    "q4-shader-space-S4r-low": {
        "video": "assets/qwen4/space.mp4",
        "posters": ["assets/qwen4/space.jpg"],
        "live": "assets/live/qwen4-space/index.html"},
    "q4-shader-space-S4r-high": {
        "video": "assets/qwen4/space-high.mp4",
        "posters": ["assets/qwen4/space-high.jpg"],
        "live": "assets/live/qwen4-space-high/index.html"},
    "q4-voxel-vision-S4r-low": {
        "video": None,   # no video recording exists for this run; poster only
        "posters": ["assets/qwen4/voxel.jpg"],
        "live": "assets/live/qwen4-voxel/index.html"},
    "q4-voxel-vision-S4r-high": {
        "video": "assets/qwen4/voxel-high.mp4",
        "posters": ["assets/qwen4/voxel-high.jpg"],
        "live": "assets/live/qwen4-voxel-high/index.html"},
    "q4-showpiece-S4r-low": {
        "video": "assets/qwen4/showpiece-low.mp4",
        "posters": ["assets/qwen4/showpiece-low.jpg"],
        "live": "assets/live/qwen4-showpiece-low/index.html"},
    "q4-showpiece-S4r-high": {
        "video": "assets/qwen4/showpiece-high.mp4",
        "posters": ["assets/qwen4/showpiece-high.jpg"],
        "live": "assets/live/qwen4-showpiece-high/index.html"},
    "q4-pymovie-S4r-high": {
        "video": "assets/qwen4/pymovie-high.mp4",
        "posters": ["assets/qwen4/pymovie-high.jpg"],
        "live": None},
    "q4-film3d-S4r-high": {
        "video": "assets/qwen4/film3d.mp4",
        "posters": ["assets/qwen4/film3d.jpg"],
        "live": None},
    "q4-bl-t3-S4r-high": {
        "video": "assets/qwen4/blender-high.mp4",
        "posters": ["assets/qwen4/blender-high.jpg"],
        "live": None},
    "q4-gd-t3-S4r-high": {
        "video": "assets/qwen4/godot-high.mp4",
        "posters": ["assets/qwen4/godot-high.jpg"],
        "live": None},
    # The Radiance Unity rerun: stills only (no video recording), 1280x720.
    "q4rad-unity-v2-S4r-high": {
        "video": None,
        "posters": ["assets/qwen4/unity-turntable.jpg", "assets/qwen4/unity-torii.jpg",
                    "assets/qwen4/unity-pond.jpg", "assets/qwen4/unity-steps.jpg"],
        "live": None},
    # The first Unity run, now an earlier iteration: its 960x540 stills moved
    # to the unity-v1-* files when the rerun took over the unity-* names.
    "q4-unity-pagoda-S4r-high": {
        "video": None,
        "posters": ["assets/qwen4/unity-v1-pond.jpg", "assets/qwen4/unity-v1-steps.jpg",
                    "assets/qwen4/unity-v1-torii.jpg", "assets/qwen4/unity-v1-turntable.jpg"],
        "live": None},
}

# Tour films: re-renders of the model's own scene with a camera script written
# by another agent (runs-tools.md). Not runs: no run.json, no checker. They do
# get an overlay meta, synthesized with "n/a" for everything a run would have
# and the true re-render facts in render/notes.
TOURS = {
    "bl_t3": {"video": "assets/qwen4/blender-tour.mp4",
              "poster": "assets/qwen4/blender-tour.jpg",
              "meta_file": "assets/qwen4/meta-blender-tour.json",
              "meta": {
                  "label": "blender-tour (re-render, not a run)",
                  "prompt": "camera-script tour of the model's own Blender scene; script by another agent (Ember)",
                  "model": "n/a", "engine": "Blender Cycles CPU", "gpus": "n/a",
                  "effort": "n/a", "decode_tok_s": "n/a", "wall_s": "n/a",
                  "model_s": "n/a", "tool_s": "n/a", "tokens": "n/a", "turns": "n/a",
                  "render": "24 s, 576 frames, 960x540, Cycles CPU, 8 samples with OIDN, about 4 s per frame (about 40 minutes of render); nine shots",
                  "wording": "n/a",
                  "notes": "Re-render of the model's own scene with a camera script written by another agent; not a model run, so there is no model, token or checker data (runs-tools.md).",
              },
              "note": ("Tour film — a re-render, not a run. The model's scene and lighting "
                       "unchanged; camera script written by another agent (Ember). "
                       "24 s, 576 frames, 960x540, Cycles CPU, 8 samples with OIDN, "
                       "about 4 s per frame (about 40 minutes of render) (runs-tools.md).")},
    "gd_t3": {"video": "assets/qwen4/godot-tour.mp4",
              "poster": "assets/qwen4/godot-tour.jpg",
              "meta_file": "assets/qwen4/meta-godot-tour.json",
              "meta": {
                  "label": "godot-tour (re-render, not a run)",
                  "prompt": "camera-script tour film of the model's own Godot scene; script by another agent (Ember)",
                  "model": "n/a", "engine": "Godot, software GL", "gpus": "n/a",
                  "effort": "n/a", "decode_tok_s": "n/a", "wall_s": "n/a",
                  "model_s": "n/a", "tool_s": "n/a", "tokens": "n/a", "turns": "n/a",
                  "render": "60 s film recorded at 1280x720, 24 fps (software GL); the web version is a 28 s highlights cut",
                  "wording": "n/a",
                  "notes": "Re-render of the model's own scene with a camera script written by another agent; not a model run. The interior stair climb is too dark to read; fixing it is open work (runs-tools.md).",
              },
              "note": ("Tour film — a re-render, not a run. The model's scene and game "
                       "unchanged; camera script written by another agent (Ember). "
                       "60 s film recorded at 1280x720, 24 fps (software GL); the web "
                       "version is a 28 s highlights cut — the interior stair climb is "
                       "too dark to read, and fixing it is open work (runs-tools.md).")},
}

# Speed-chart data (depths, series, captions) lives in docs/data/hardware.json,
# one block per machine — a new machine or series is a data edit, not a code
# change. Planned machines carry placeholder charts with no series.

# Method & limits drawer. Every line is sourced.
METHOD_ITEMS = [
    ("One run per cell.", "Treat differences of a few percent as noise (speed.md). n=1 everywhere on this page."),
    ("The checker cannot see content.", "Checker counts and by-eye notes are kept in separate columns and never merged (RESULTS.md). A passing checker does not mean a pretty scene."),
    ("Speed differences mix runtime and model.", "llama.cpp Vulkan runs Q4_K_M on one R9700; Radiance runs iq8r int8 with DFlash2 on two. Quality differences mix model and quantisation the same way (FACTS.md, speed.md)."),
    ("Speed charts are one pass per depth.", "Cross-checked by llama-bench on the other R9700: decode 78.9 → 66.0 tok/s, prompt processing 2,336 → 1,313 tok/s (llama-bench-vulkan0.md)."),
    ("Radiance decode speed.", "≈200–245 tok/s on real generated code at high reasoning (NOTES.md). Two earlier figures were too high: 745 tok/s (a counting prompt the drafter could simply guess) and ≈380 tok/s (reasoning off)."),
    ("The decode_tok_s field in the q4rad meta.json files is wrong for Radiance.", "It is the llama.cpp depth-curve fallback, not a Radiance measurement; the build drops it and writes n/a (PAGE-PLAN.md, NOTES.md)."),
    ("Heavy scenes are slow in software-rendered Chrome.", "The shaders and the voxel pagoda render at about 1–4 s per frame headless; fine on a real GPU (byeye.md, runs-high.md). Videos on this page are re-encoded recordings; the live pages are the model's own output."),
    ("Qwen is not on Loom.", "No Loom program exists for this architecture, so these are llama.cpp/Radiance numbers, not Loom numbers (FACTS.md)."),
    ("Strix Halo numbers are reference measurements, not this repo's.", "Other engine (gufo), other quantisation (UD-Q4_K_XL with a Q8_0 MTP sidecar), greedy 700-token decode, prefill via the engine's own bench. They sit in their own table, labelled “measured elsewhere”, and stay off the speed chart because the method differs (SOURCE.md)."),
    ("The Strix Halo task group is assisted.", "A human coordinator intervened on several tasks (redirects, code fixes, finishing renders) and made the showcase clips; Unity and OpenSCAD produced nothing. The group is labelled “assisted runs, other setup”, is never merged into the autonomous rankings, and its kits/Unity version differ from the R9700 runs (RESULTS.md, SUMMARY.md, showcase-README.md)."),
]


# ---------------------------------------------------------------- loading runs

def load_runs(label_to_machine):
    """Read every evidence folder; return a list of run dicts, newest first.
    Which machine a run belongs to is decided only by docs/data/hardware.json
    (via label_to_machine) — never by the label's name."""
    if not EV.is_dir():
        die(f"missing {EV}")
    runs = []
    for evdir in sorted(EV.iterdir()):
        if not evdir.is_dir():
            continue
        rj = evdir / "run.json"
        if not rj.is_file():
            print(f"build-site: note: {evdir.name} has no run.json — skipped", file=sys.stderr)
            continue
        run = read_json(rj)
        label = run.get("label") or evdir.name
        if label != evdir.name:
            print(f"build-site: note: label {label!r} != folder {evdir.name}", file=sys.stderr)

        effort = run.get("effort", "n/a")
        machine = label_to_machine.get(label)
        if machine is None:
            die(f"run {label!r} is not listed for any machine in "
                f"docs/data/hardware.json — add its label to the machine's "
                f"evidence list (or remove the evidence folder)")

        # tokens / turns / screenshots: meta.json first, then PROFILE tables.
        meta_evidence = evdir / "meta.json"
        meta = read_json(meta_evidence) if meta_evidence.is_file() else None
        tokens = turns = None
        screenshots = None
        if meta:
            tokens, turns = meta.get("tokens"), meta.get("turns")
        if label in PROFILE:
            t, k, s, src = PROFILE[label]
            turns = t if turns is None else turns
            tokens = k if tokens is None else tokens
            screenshots = s
        if label == "q4rad-showpiece-S4r-high":
            screenshots = 78   # NOTES.md item 2
        if label == "q4rad-shader-cottage-S4r-high":
            screenshots = 40   # NOTES.md item 2

        # checker verdict
        checker = None
        checker_src = None
        checks = sorted(evdir.glob("*_checks.json"))
        if checks:
            d = read_json(checks[0])
            if "passed" in d and "total" in d:
                checker = f"checker {d['passed']}/{d['total']}"
                checker_src = checks[0].name
        if checker is None:
            for lg in sorted(evdir.glob("*_checker.log")):
                text = lg.read_text(encoding="utf-8", errors="replace")
                mm = re.search(r"([\w.-]+)-check:\s*(PASS|FAIL)\s*(\d+)\s*/\s*(\d+)", text)
                if mm:
                    verdict = f"checker {mm.group(3)}/{mm.group(4)}"
                    if mm.group(2) == "FAIL":
                        verdict += " (FAIL)"
                    checker = verdict
                    checker_src = lg.name
                    break
        if checker is None and (evdir / "grade.log").is_file():
            gtext = (evdir / "grade.log").read_text(encoding="utf-8", errors="replace")
            if "all checks passed" in gtext:
                checker = "finish check passed"
                checker_src = "grade.log"
        if checker is None and label in CHECKER_SOURCED:
            checker, checker_src = CHECKER_SOURCED[label]

        # time budget: last budget.log line
        stopped = None
        blog = evdir / "budget.log"
        if blog.is_file():
            last = None
            for line in blog.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if line.startswith("{"):
                    try:
                        last = json.loads(line)
                    except json.JSONDecodeError:
                        pass
            if last and "percent_used" in last:
                stopped = f"{round(float(last['percent_used']))}%"

        end = run.get("end")
        end_date = None
        if isinstance(end, (int, float)):
            end_date = datetime.fromtimestamp(end, tz=timezone.utc).date()

        runs.append({
            "label": label,
            "arm": (("voxel8-" + label.split("voxel8-", 1)[1].rsplit("-S", 1)[0])
                    if run.get("arm") == "voxel8" and "voxel8-" in label
                    else "fishtank_iso" if "fishtank-iso" in label
                    else ("aquarium_" + label.split("q4rad-aquarium-")[1].split("-S4r")[0]) if "q4rad-aquarium-" in label
                    else ("cad_" + label.split("q4rad-cad-")[1].split("-S4r")[0]) if "q4rad-cad-" in label and run.get("arm") == "showcase"
                    else ("meme_" + label.split("q4rad-meme-")[1].split("-")[0]) if "q4rad-meme-" in label
                    else ("showcase_" + label.split("q4rad-sc-")[1].split("-S4r")[0]) if "q4rad-sc-" in label
                    else ("desert_" + label.split("-F3D-")[1][:2]) if "iter5-desert-F3D-" in label
                    else run.get("arm", label)),
            "effort": effort,
            "machine": machine,
            "wall_s": run.get("wall_s"),
            "exit": run.get("exit"),
            "timed_out": run.get("timed_out"),
            "end": end if isinstance(end, (int, float)) else None,
            "end_date": end_date,
            "stopped": stopped,
            "checker": checker,
            "checker_src": checker_src,
            "tokens": tokens,
            "turns": turns,
            "screenshots": screenshots,
            "meta_evidence": meta,
            "evdir": evdir,
        })
    if not runs:
        die("no runs found")
    # newest first, by the exact end timestamp (dates alone tie on the same day)
    runs.sort(key=lambda r: (-(r["end"] or 0), r["label"]))
    return runs


def copy_evidence_stills(runs):
    """Copy checker frames for runs with no video/live page into docs/assets/runs/."""
    copied = {}
    for r in runs:
        names = EVIDENCE_STILLS.get(r["label"])
        if not names:
            continue
        dest = ASSETS_RUNS / r["label"]
        dest.mkdir(parents=True, exist_ok=True)
        out = []
        for name in names:
            src = r["evdir"] / name
            if not src.is_file():
                die(f"expected still {src} missing")
            dst = dest / name
            if not dst.is_file() or dst.read_bytes() != src.read_bytes():
                dst.write_bytes(src.read_bytes())
            out.append(f"assets/runs/{r['label']}/{name}")
        copied[r["label"]] = out
    return copied


def build_meta(runs):
    """Write docs/assets/runs/<label>/meta.json for every run (overlay contract)."""
    for r in runs:
        label = r["label"]
        dest = ASSETS_RUNS / label
        dest.mkdir(parents=True, exist_ok=True)
        if r["meta_evidence"]:
            meta = dict(r["meta_evidence"])  # the 5 q4rad runs: real measured meta
            # Reject the wrong decode figure: 73.4 is the llama.cpp depth-curve
            # fallback, not a Radiance measurement (PAGE-PLAN.md, NOTES.md).
            if meta.get("decode_tok_s") == "73.4":
                meta["decode_tok_s"] = "n/a"
                note = ("decode_tok_s in the run's meta.json was a llama.cpp depth-curve "
                        "fallback, not a Radiance measurement; real decode at high reasoning "
                        "on generated code is about 200-245 tok/s (NOTES.md).")
                meta["notes"] = note if meta.get("notes") in (None, "", "n/a") \
                    else f"{meta['notes']} {note}"
        elif label == "q4-film3d-S4r-high":
            src = ASSETS / "qwen4" / "meta-film3d.json"
            if not src.is_file():
                die(f"missing {src}")
            meta = read_json(src)
        else:
            # Derived from run.json plus documented setup lines (see SOURCED
            # comments at the top of this file). Unknown -> "n/a".
            prof = PROFILE.get(label)
            meta = {
                "label": label,
                "prompt": "n/a",
                "model": "Qwen4-35B-A3B",
                "engine": "llama.cpp Vulkan, Q4_K_M",
                "gpus": "1x R9700 (of 2)",
                "effort": r["effort"],
                "decode_tok_s": "n/a",
                "wall_s": r["wall_s"] if r["wall_s"] is not None else "n/a",
                "model_s": "n/a",
                "tool_s": "n/a",
                "tokens": prof[1] if prof else "n/a",
                "turns": prof[0] if prof else "n/a",
                "render": "n/a",
                "wording": "S4r" if "-S4r-" in label else "n/a",
                "notes": "n/a",
            }
        write_json(dest / "meta.json", meta)
    for t in TOURS.values():
        write_json(DOCS / t["meta_file"], t["meta"])


def verify_assets(runs):
    """Every referenced file must exist. A missing file is a build error."""
    problems = []
    for r in runs:
        med = MEDIA.get(r["label"], {})
        for key in ("video",):
            p = med.get(key)
            if p and not (DOCS / p).is_file():
                problems.append(f"{r['label']}: missing {p}")
        for p in med.get("posters") or []:
            if not (DOCS / p).is_file():
                problems.append(f"{r['label']}: missing poster {p}")
        live = med.get("live")
        if live and not (DOCS / live).is_file():
            problems.append(f"{r['label']}: missing live page {live}")
    for arm, tour in TOURS.items():
        for key in ("video", "poster"):
            if not (DOCS / tour[key]).is_file():
                problems.append(f"tour {arm}: missing {tour[key]}")
    if problems:
        die("asset check failed:\n  " + "\n  ".join(problems))


# ---------------------------------------------------------------- svg charts

def svg_chart(xlabels, lines, y_max, y_fmt, width=360, height=232,
              placeholder=False):
    """Simple deterministic line chart. lines: list of dicts with keys
    name, color, points (list of floats) or band (lo, hi).
    placeholder=True draws the frame with a muted dashed line where a series
    will go — used for planned machines, which have no numbers at all."""
    L, R, T, B = 44, 12, 14, 40
    W, H = width, height
    n = len(xlabels)
    pw, ph = W - L - R, H - T - B
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" '
             f'aria-label="chart" preserveAspectRatio="xMidYMid meet">']

    def X(i):
        return L + (pw * i / max(1, n - 1))

    def Y(v):
        return T + ph * (1 - v / y_max)

    # grid + y labels (a placeholder chart carries no numbers, so no y labels)
    steps = 4
    for s in range(steps + 1):
        v = y_max * s / steps
        y = Y(v)
        parts.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W - R}" y2="{y:.1f}" '
                     f'class="chart-grid"/>')
        if not placeholder:
            parts.append(f'<text x="{L - 6}" y="{y + 3:.1f}" text-anchor="end" '
                         f'class="chart-y">{e(y_fmt(v))}</text>')
    # x labels
    for i, xl in enumerate(xlabels):
        parts.append(f'<text x="{X(i):.1f}" y="{H - B + 16}" text-anchor="middle" '
                     f'class="chart-x">{e(xl)}</text>')
    # placeholder: the muted line where a measured line will go
    if placeholder:
        ymid = T + ph / 2
        parts.append(f'<line x1="{L}" y1="{ymid:.1f}" x2="{W - R}" '
                     f'y2="{ymid:.1f}" class="chart-placeholder"/>')
        parts.append(f'<text x="{L + pw / 2:.1f}" y="{ymid - 7:.1f}" '
                     f'text-anchor="middle" class="chart-placeholder-text">'
                     f'no data yet</text>')
    # band (decode band for Radiance)
    for ln in lines:
        if ln.get("band"):
            lo, hi = ln["band"]
            y1, y2 = Y(hi), Y(lo)
            parts.append(f'<rect x="{L}" y="{y1:.1f}" width="{pw}" '
                         f'height="{max(1.0, y2 - y1):.1f}" class="chart-band"/>')
            parts.append(f'<line x1="{L}" y1="{y1:.1f}" x2="{W - R}" y2="{y1:.1f}" '
                         f'class="chart-bandline"/>')
            parts.append(f'<line x1="{L}" y1="{y2:.1f}" x2="{W - R}" y2="{y2:.1f}" '
                         f'class="chart-bandline"/>')
            parts.append(f'<text x="{L + pw / 2:.1f}" y="{(y1 + y2) / 2 + 3:.1f}" '
                         f'text-anchor="middle" class="chart-bandtext">'
                         f'{e(ln.get("band_label", ""))}</text>')
    # lines
    for ln in lines:
        pts = ln.get("points")
        if not pts:
            continue
        poly = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(pts))
        parts.append(f'<polyline points="{poly}" fill="none" class="chart-line" '
                     f'style="stroke:{ln["color"]}"/>')
        for i, v in enumerate(pts):
            parts.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="2.6" '
                         f'style="fill:{ln["color"]}"/>')
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------- HTML pieces

def run_title(r):
    arm = ARMS.get(r["arm"])
    name = arm[0] if arm else r["arm"]
    return f"{name} · {r['effort']} effort"


def stills_grid(paths, alt_base, note):
    """Render a grid of still images (1 = full width, 2 = side by side, 4 = 2x2)."""
    if not paths:
        return ""
    if len(paths) == 1:
        cls = " stills one"
    elif len(paths) == 2:
        cls = " stills two"
    else:
        cls = " stills grid4"
    imgs = "".join(f'<img src="{e(p)}" alt="{e(alt_base)}" loading="lazy">'
                   for p in paths)
    return f'<div class="card-stills{cls}">{imgs}</div>' + (
        f'<p class="media-note">{e(note)}</p>' if note else "")


def media_html(r, mini=False):
    """Return the media block for a run card: video with overlay, stills, or
    an honest empty slot."""
    label = r["label"]
    med = MEDIA.get(label, {})
    name = ARMS.get(r["arm"], (label,))[0]
    aria = f"{name}, {r['effort']} effort, {MACHINES[r['machine']]['sub']} run"
    out = []
    video = med.get("video")
    posters = list(med.get("posters") or [])
    # Auto media: a run's own MP4 in its evidence folder (for example the Unity
    # walkthrough) is copied to docs/assets/runs/<label>/ and used when the
    # media map names no video, so adding a video is a file drop plus a rebuild.
    if not video:
        evmp4 = sorted((ROOT / "results" / "evidence" / label).glob("*.mp4"), key=lambda q: (q.name != "video.mp4", q.name))
        if evmp4:
            dst = ASSETS_RUNS / label
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(evmp4[0], dst / "video.mp4")
            video = f"assets/runs/{label}/video.mp4"
            for jp in sorted((ROOT / "results" / "evidence" / label).glob("*.jpg")):
                shutil.copy2(jp, dst / jp.name)
                if not posters:
                    posters = [f"assets/runs/{label}/{jp.name}"]
    ev_stills = [f"assets/runs/{label}/{n}" for n in EVIDENCE_STILLS.get(label, [])]

    if video:
        poster = posters[0] if posters else ""
        out.append(
            f'<div class="ov" data-meta="assets/runs/{label}/meta.json">'
            f'<video controls preload="none" playsinline poster="{e(poster)}" '
            f'aria-label="{e(aria)}">'
            f'<source src="{e(video)}" type="video/mp4"></video></div>')
        # any extra posters beyond the first are additional stills
        if posters[1:]:
            out.append(stills_grid(posters[1:], f"{name} — still from the run", ""))
    elif ev_stills:
        out.append(stills_grid(
            ev_stills, f"{name} — checker frame, {r['effort']} effort run",
            "Still frames from the checker run; no video recording for this run yet."))
    elif posters:
        out.append(stills_grid(posters, f"{name} — still from the run", ""))
    if not out:
        out.append('<div class="media-empty">No video or still recorded for this run — '
                   'numbers only.</div>')
    return "".join(out)


def badges_html(r):
    tags = []
    if r["checker"]:
        good = ("FAIL" not in r["checker"]
                and ("passed" in r["checker"] or "judged by eye" in r["checker"]
                     or re.search(r"\d+/\d+", r["checker"])))
        cls = "tag good" if good else "tag warn"
        tags.append(f'<span class="{cls}">{e(r["checker"])}</span>')
    tags.append(f'<span class="tag">{e(r["effort"])}</span>')
    tags.append(f'<span class="tag">{e(MACHINES[r["machine"]]["sub"])}</span>')
    tags.append(f'<span class="tag">wall {e(fmt_wall(r["wall_s"]))}</span>')
    if r["stopped"]:
        tags.append(f'<span class="tag">stopped at {e(r["stopped"])} of budget</span>')
    return "".join(tags)


def facts_html(r):
    bits = []
    if r["end_date"]:
        bits.append(f"finished {r['end_date'].isoformat()} (UTC)")
    cap = CAPS.get(r["label"])
    if cap and r["wall_s"] is not None:
        bits.append(f"{fmt_wall(r['wall_s'])} of a {fmt_int(cap[0])} s cap")
    if r["turns"] is not None:
        bits.append(f"{fmt_int(r['turns'])} turns")
    if r["tokens"] is not None:
        bits.append(f"{fmt_int(r['tokens'])} tokens")
    if r["screenshots"] is not None:
        bits.append(f"{r['screenshots']} screenshots viewed")
    if r["checker_src"]:
        bits.append(f"verdict source: {r['checker_src']}")
    return e(" · ".join(bits)) if bits else ""


def live_html(r):
    live = MEDIA.get(r["label"], {}).get("live")
    if live and (DOCS / live).is_file():
        return (f'<p class="live-row"><a class="btn" href="{e(live)}" '
                f'target="_blank" rel="noopener">Open it live — orbit and walk '
                f'(new tab)</a></p>')
    return ""


def run_card_html(r, mini=False):
    arm = ARMS.get(r["arm"])
    name = arm[0] if arm else r["arm"]
    cls = "card mini" if mini else "card run-card"
    eye = EYEBYE.get(r["label"])
    eye_html = ""
    if eye:
        eye_html = (f'<p class="eyeball"><b>By eye</b> ({e(eye[1])}): {e(eye[0])}</p>')
    else:
        # a machine may declare that its runs without a by-eye note get a
        # visible "note pending" line (hardware.json: byeye_pending_note)
        pend = MACHINES.get(r["machine"], {}).get("byeye_pending_note")
        if pend:
            eye_html = f'<p class="eyeball pending">{e(pend)}</p>'
    notes_html = "".join(
        f'<p class="eyeball"><b>Note</b> ({e(src)}): {e(note)}</p>'
        for note, src in RUN_NOTES.get(r["label"]) or [])
    title = e(name) if mini else f'<a class="run-title" href="#run-{e(r["label"])}">{e(name)}</a>'
    return f'''<article class="{cls}" id="run-{e(r["label"])}">
  <div class="card-media">{media_html(r, mini)}</div>
  <div class="card-body">
    <h4 class="card-title">{title} <span class="effort-tag">{e(r["effort"])}</span></h4>
    <div class="badges">{badges_html(r)}</div>
    {eye_html}
    {notes_html}
    <p class="facts">{facts_html(r)}</p>
    {live_html(r)}
  </div>
</article>'''


def pair_block_html(arm_runs, runs_by_label, arm):
    """Documented comparison pairs with verbatim verdicts. low/high are picked
    from this arm's runs only — never from the global set."""
    out = []
    eng = ENGINE_PAIRS.get(arm)
    if eng:
        verdict, left_label, right_label = eng
        left, right = runs_by_label.get(left_label), runs_by_label.get(right_label)
        if left and right:
            lm = MEDIA.get(left_label, {})
            rm_stills = [f"assets/runs/{right_label}/{n}" for n in EVIDENCE_STILLS.get(right_label, [])]
            lp = (lm.get("posters") or [None])[0]
            rp = rm_stills[-1] if rm_stills else None
            if lp and rp:
                out.append(f'''<div class="pair panel">
  <p class="pair-k">Documented pair · llama.cpp high vs Radiance high (one run each; stills — the Radiance runs have no video recording)</p>
  <div class="pair-grid">
    <figure><img src="{e(lp)}" alt="llama.cpp high poster" loading="lazy"><figcaption>llama.cpp high · {e(fmt_wall(left["wall_s"]))} · {e(left["checker"] or "n/a")}</figcaption></figure>
    <figure><img src="{e(rp)}" alt="Radiance high checker frame" loading="lazy"><figcaption>Radiance high · {e(fmt_wall(right["wall_s"]))} · {e(right["checker"] or "n/a")}</figcaption></figure>
  </div>
  <p class="pair-verdict">{e(verdict)}</p>
</div>''')
    eff = EFFORT_PAIRS.get(arm)
    # the effort verdicts (runs-high.md) are llama.cpp-specific: the "high"
    # side only renders while the high run sits on machine-llamacpp. Moving a
    # run there or renaming that id drops the pair — loudly noted, never
    # silently shown against the wrong machine.
    high = next((r for r in arm_runs
                 if r["label"].endswith("-high")
                 and r["machine"] == "machine-llamacpp"), None)
    low = next((r for r in arm_runs if r["label"].endswith("-low")), None)
    if eff and (low is None or high is None):
        print(f"build-site: note: effort pair for {arm!r} not rendered "
              f"(low={low is not None}, high-on-llamacpp={high is not None})",
              file=sys.stderr)
    if eff and low and high:
        lp = (MEDIA.get(low["label"], {}).get("posters") or [None])[0]
        hp = (MEDIA.get(high["label"], {}).get("posters") or [None])[0]
        if lp and hp:
            out.append(f'''<div class="pair panel">
  <p class="pair-k">Documented pair · low vs high effort (llama.cpp, one run each)</p>
  <div class="pair-grid">
    <figure><img src="{e(lp)}" alt="low effort poster" loading="lazy"><figcaption>low · {e(fmt_wall(low["wall_s"]))} · {e(low["checker"] or "n/a")}</figcaption></figure>
    <figure><img src="{e(hp)}" alt="high effort poster" loading="lazy"><figcaption>high · {e(fmt_wall(high["wall_s"]))} · {e(high["checker"] or "n/a")}</figcaption></figure>
  </div>
  <p class="pair-verdict">By eye (runs-high.md): {e(eff)}</p>
</div>''')
    return "".join(out)


def tour_html(arm):
    t = TOURS.get(arm)
    if not t:
        return ""
    return f'''<article class="card mini tour">
  <div class="card-media"><div class="ov" data-meta="{e(t["meta_file"])}"><video controls preload="none" playsinline poster="{e(t["poster"])}" aria-label="Tour film re-render"><source src="{e(t["video"])}" type="video/mp4"></video></div></div>
  <div class="card-body">
    <h4 class="card-title">Tour film <span class="effort-tag">re-render</span></h4>
    <p class="eyeball">{e(t["note"])}</p>
  </div>
</article>'''


def strip_html(arm, runs_in_arm, runs_by_label):
    runs = sorted(runs_in_arm, key=lambda r: -(r["end"] or 0))
    newest, older = runs[0], runs[1:]
    info = ARMS.get(arm)
    name = info[0] if info else arm
    summary = info[2] if info else ""
    source = info[3] if info else ""
    parts = [f'''<section class="strip" id="app-{e(arm)}" aria-label="{e(name)} runs">
  <header class="strip-head">
    <h3>{e(name)} <span class="count">{len(runs)} run{"s" if len(runs) != 1 else ""}</span></h3>
    {f'<p class="strip-summary">{e(summary)} <span class="src">({e(source)})</span></p>' if summary else ""}
  </header>
  {run_card_html(newest)}
  {pair_block_html(runs, runs_by_label, arm)}''']
    if older:
        # Older runs are NOT inlined: they load from data/site-data.json the
        # first time the section is opened, so the page stays fast at 500
        # runs. The newest iteration above is always in the page source.
        parts.append(f'''<details class="older" data-app="{e(arm)}" data-count="{len(older)}">
  <summary>Earlier iterations ({len(older)}) — one click, nothing removed</summary>
  <p class="older-note">Older runs are not in the page source. They load from <code>data/site-data.json</code> the first time this is opened, so the page stays fast at 500 runs; nothing is removed, only loaded on demand.</p>
  <div class="mini-grid" data-older-grid="{e(arm)}"></div>
</details>''')
    parts.append(tour_html(arm))
    parts.append("</section>")
    return "".join(parts)


def legend_html(chart):
    """Legend row for one chart, read from the chart's series data. A
    placeholder chart (planned machine) gets one muted 'no data yet' entry —
    an empty legend entry, never a number."""
    series = chart.get("series") or []
    if chart.get("placeholder") or not series:
        return ('<p class="chart-legend"><span class="legend-item">'
                '<span class="legend-swatch empty"></span>no data yet</span></p>')
    items = []
    for s in series:
        if s.get("kind") == "band":
            swatch = '<span class="legend-swatch band"></span>'
        else:
            swatch = (f'<span class="legend-swatch" '
                      f'style="background:{e(s.get("color", "var(--accent)"))}">'
                      f'</span>')
        items.append(f'<span class="legend-item">{swatch}{e(s["name"])}</span>')
    return '<p class="chart-legend">' + "".join(items) + '</p>'


def charts_html(machine):
    """Chart figures for one machine, built entirely from the machine's speed
    data in hardware.json. A new machine or series needs no code change here.
    Placeholder charts (planned machines) render the frame with a muted
    dashed line — never a number."""
    speed = machine.get("speed") or {}
    depths = speed.get("depths") or []
    figs = []
    for c in speed.get("charts") or []:
        y_fmt = Y_FORMATS[c["y_format"]]
        if c.get("placeholder"):
            svg = svg_chart(depths, [], c["y_max"], y_fmt, placeholder=True)
        else:
            lines = []
            for s in c["series"]:
                if s["kind"] == "band":
                    lines.append({"band": s["band"],
                                  "band_label": s.get("band_label", "")})
                else:
                    lines.append({"color": s.get("color", "var(--accent)"),
                                  "points": s["points"]})
            svg = svg_chart(depths, lines, c["y_max"], y_fmt)
        figs.append(f'''<figure class="chartbox">{svg}
  {legend_html(c)}
  <figcaption>{e(c["caption"])}</figcaption>
</figure>''')
    return f'<div class="charts">{"".join(figs)}</div>'


def planned_machine_html(machine):
    """A planned machine: designed, honest empty state. Name, what it is,
    'not run yet', what will be measured when populated, muted placeholder
    charts, and an optional extra note. Never a number."""
    p = machine.get("planned") or {}
    extra = p.get("extra_note")
    return f'''<article class="machine panel machine-planned" id="{e(machine["id"])}">
  <header class="machine-head">
    <h3>{e(machine["name"])}</h3>
    <p class="machine-sub">{e(machine.get("sub") or "planned")}</p>
  </header>
  <p class="machine-desc">{e(machine["description"])}</p>
  <p class="planned-status"><span class="tag warn">{e(p["status_line"])}</span></p>
  <p class="planned-measure">{e(p["will_measure"])}</p>
  {charts_html(machine)}
  {f'<p class="planned-extra">{e(extra)}</p>' if extra else ""}
</article>'''


def ref_table_html(t, copy_base):
    """One small reference table. Row labels first, then one column per header.
    Every cell was already checked verbatim against the source file."""
    head = "".join(f"<th>{e(c)}</th>" for c in t["columns"])
    rows = "".join(
        "<tr>" + "".join(f"<td>{e(c)}</td>" for c in row) + "</tr>"
        for row in t["rows"])
    return f'''<figure class="reftable">
  <table>
    <caption>{e(t["name"])} <span class="src">({e(t["source"])}, copied unchanged)</span></caption>
    <thead><tr><th class="rowhead"></th>{head}</tr></thead>
    <tbody>{rows}</tbody>
  </table>
</figure>'''


def reference_machine_html(machine):
    """A reference machine: numbers measured elsewhere (own table, own label,
    never on the shared speed chart) plus a separately labelled assisted task
    group. Never merged into the autonomous comparisons."""
    ref = machine["reference"]
    ass = machine["assisted"]
    p = machine.get("planned") or {}
    ref_base = f"assets/reference/{Path(ref['dir']).name}"
    ass_base = f"assets/reference/{Path(ass['dir']).name}"
    links = " · ".join(
        f'<a href="{e(ref_base)}/{e(f)}">{e(f)}</a>' for f in ref["files"])
    ass_links = " · ".join(
        f'<a href="{e(ass_base)}/{e(f)}">{e(f)}</a>'
        for f in ("RESULTS.md", "SUMMARY.md", "showcase-README.md"))
    tables = "".join(ref_table_html(t, ref_base) for t in ref["tables"])
    quality = "".join(f"<li>{e(b)}</li>" for b in ref["quality"])
    caveats = "".join(f"<li>{e(c)}</li>" for c in ass["caveats"])
    extra_notes = "".join(f"<li>{e(n)}</li>"
                          for n in ass.get("extra_notes") or [])
    # task cards grouped by app, in task order
    tasks = read_json(ROOT / ass["tasks_file"])
    by_app = {}
    for t in tasks:
        by_app.setdefault(t["app"], []).append(t)
    groups = []
    for app, ts in by_app.items():
        cards = []
        for t in ts:
            deliv = (t["deliverables"] or "").strip().lower()
            dcls = "tag good" if deliv == "yes" else "tag warn"
            cards.append(f'''<article class="card mini nimo-card" id="nimo-{e(t["id"])}">
  <div class="card-media">
    {(f'<video controls preload="none" playsinline poster="{e(t["poster"] or "")}" aria-label="Video for assisted task {e(t["id"])}, {e(t["title"])}"><source src="{e(t["video"])}" type="video/mp4"></video>') if t.get("video") else '<div class="nov" style="aspect-ratio:16/9;display:grid;place-items:center;opacity:.7">No scene produced</div>'}
    <p class="media-note">{e(t.get("media_note") or "")}</p>
  </div>
  <div class="card-body">
    <h4 class="card-title">{e(t["title"])} <span class="effort-tag">{e(t["id"])}</span></h4>
    <div class="badges">
      <span class="tag">{e(app)}</span>
      <span class="tag">wall {e(t["wall"])}</span>
      <span class="{dcls}">deliverables: {e(t["deliverables"])}</span>
    </div>
    <p class="facts">{e(t["summary"])}</p>
    <p class="eyeball"><b>Biggest problem</b> (RESULTS.md): {e(t["problem"])}</p>
    <p class="eyeball"><b>Coordinator</b>: {e(t["assistance"])}</p>
    <details class="prompt-details">
      <summary>The prompt</summary>
      <p class="prompt-text">{e(t["prompt"])}</p>
      <p class="prompt-source">{e(t["prompt_source"])}</p>
    </details>
  </div>
</article>''')
        groups.append(f'''<div class="nimo-group">
  <h5>{e(app)} <span class="count">{len(ts)} task{"s" if len(ts) != 1 else ""}</span></h5>
  {"".join(cards)}
</div>''')
    return f'''<article class="machine panel machine-reference" id="{e(machine["id"])}">
  <header class="machine-head">
    <h3>{e(machine["name"])}</h3>
    <p class="machine-sub">{e(machine.get("sub", ""))}</p>
  </header>
  <p class="machine-desc">{e(machine["description"])}</p>
  {f'<p class="planned-status"><span class="tag warn">{e(p["status_line"])}</span></p><p class="planned-measure">{e(p["will_measure"])}</p>' if p.get("status_line") else ""}
  <section class="ref-group" id="{e(machine["id"])}-ref" aria-label="Reference measurements">
    <h4>Reference measurements <span class="tag warn">{e(ref["badge"])}</span></h4>
    <p class="ref-source">{e(ref["source_note"])}</p>
    <p class="ref-differences">{e(ref["differences"])}</p>
    <div class="reftables">{tables}</div>
    {f'<p class="ref-cache">{e(ref["cache_note"])}</p>' if ref.get("cache_note") else ""}
    <h5>Quality, as measured on that machine</h5>
    <ul class="ref-quality">{quality}</ul>
    <p class="ref-chartnote">{e(ref["chart_note"])}</p>
    <p class="ref-links">Copies on this site: {links}</p>
  </section>
  <section class="assisted-group" id="{e(machine["id"])}-assisted" aria-label="Assisted runs, other setup">
    <h4><span class="tag warn">{e(ass["label"])}</span></h4>
    <p class="assisted-banner">Assisted runs on a different setup. A human coordinator intervened; the clips are the coordinator's. Never part of the autonomous comparisons, never ranked against the R9700 setups.</p>
    <p class="ref-source">{e(ass["group_note"])}</p>
    <ul class="assisted-caveats">{caveats}</ul>
    {f'<ul class="assisted-extra">{extra_notes}</ul>' if extra_notes else ""}
    {"".join(groups)}
    <p class="ref-links">Copies on this site: {ass_links}</p>
  </section>
</article>'''


def machine_html(machine, runs):
    """One machine panel, rendered entirely from its hardware.json entry.
    Populated: facts row, data-driven charts, run chips. Planned: empty state.
    Reference: measured-elsewhere numbers plus the assisted task group."""
    if machine["status"] == "planned":
        return planned_machine_html(machine)
    if machine["status"] == "reference":
        return reference_machine_html(machine)
    mid = machine["id"]
    mruns = [r for r in runs if r["machine"] == mid]
    chips = "".join(
        f'''<li><a class="chip" href="#run-{e(r["label"])}">
  <span class="chip-app">{e(ARMS.get(r["arm"], (r["arm"],))[0])}</span>
  <span class="tag">{e(r["effort"])}</span>
  <span class="chip-num">{e(fmt_wall(r["wall_s"]))}</span>
  <span class="chip-num">{e(r["checker"] or "n/a")}</span>
</a></li>''' for r in mruns)
    return f'''<article class="machine panel" id="{e(mid)}">
  <header class="machine-head">
    <h3>{e(machine["name"])}</h3>
    <p class="machine-sub">{e(machine.get("sub", ""))} · {len(mruns)} runs</p>
  </header>
  <p class="machine-desc">{e(machine["description"])}</p>
  <p class="machine-facts">{e(machine["facts"])}</p>
  {charts_html(machine)}
  <ul class="runchips" aria-label="Runs on this machine">
    {chips}
  </ul>
</article>'''


def desert_html():
    """Iteration 5 section: the three desert films side by side with the thesis (docs/assets/desert/ladder.mp4)."""
    if not (DOCS / "assets" / "desert" / "ladder.mp4").is_file():
        return ""
    return '''<section class="lead desert" id="desert-ladder" aria-label="Desert wording ladder">
  <p class="kicker">Iteration 5 · does prompt wording change the film? · Radiance · 2x R9700 · high reasoning</p>
  <figure class="lead-hero panel">
    <div class="lead-media"><video controls preload="none" playsinline poster="assets/desert/ladder-poster.jpg" aria-label="The three desert films side by side"><source src="assets/desert/ladder.mp4" type="video/mp4"></video></div>
    <figcaption class="lead-cap">
      <span class="lead-title">Same brief, three wordings: which would you pick?</span>
      <span class="lead-nums">same desert brief · L0 base, L1 + generic push, L2 + concrete cues · one run each · all three film check 8/8</span>
      <span class="lead-reason">L1 adds a generic push (\u201cstunning, cinematic, award-winning\u201d); L2 names the light, palette, depth and subject details. Same model, same check, one run each, so we leave the verdict to you. Briefs: results/briefs/desert-F3D-*.txt; each film is in <a href="all.html">all runs</a>.</span>
    </figcaption>
  </figure>
</section>'''


def game_polish_html():
    """Frostslide brief ladder: first build, "make it nicer", "a story with characters" (docs/assets/game/ladder.mp4)."""
    if not (DOCS / "assets" / "game" / "ladder.mp4").is_file():
        return ""
    return '''<section class="lead game-polish" id="game-polish" aria-label="Frostslide brief ladder">
  <p class="kicker">Showcase game · does saying what you want change the game? · Radiance · 2x R9700 · high reasoning</p>
  <figure class="lead-hero panel">
    <div class="lead-media"><video controls preload="none" playsinline poster="assets/game/ladder-poster.jpg" aria-label="Frostslide three ways, side by side"><source src="assets/game/ladder.mp4" type="video/mp4"></video></div>
    <figcaption class="lead-cap">
      <span class="lead-title">Frostslide three ways: which would you rather play?</span>
      <span class="lead-nums">first build 216 s · \u201cmake it nicer\u201d +173 s · \u201ca visual narrative with characters\u201d +232 s · hidden playtester 14/14 all three · one run each</span>
      <span class="lead-reason">Both follow-up passes started from the same first build. \u201cMake it nicer and bring it to life\u201d got surface effects (stars, bevels, a trail); naming a story and characters got Ember the flame-fox, Lumi the aurora-wisp, scenes between levels and an ending. All three play the same six levels with the same moves here; the story pass's own card has the full playthrough with every scene. Briefs: results/briefs/q4rad-sc-game-polish-S4r-high.txt and q4rad-sc-game-story-S4r-high.txt.</span>
    </figcaption>
  </figure>
</section>'''


def aquarium_html():
    """The aquarium wall: six tanks from one prompt (docs/assets/aquarium/wall.mp4); links to docs/aquarium.html."""
    if not (DOCS / "assets" / "aquarium" / "wall.mp4").is_file():
        return ""
    return '''<section class="lead aquarium" id="aquarium" aria-label="Aquarium">
  <p class="kicker">Aquarium · one prompt, six habitats · Radiance · 2x R9700 · high reasoning</p>
  <figure class="lead-hero panel">
    <div class="lead-media"><video controls preload="none" playsinline poster="assets/aquarium/wall-poster.jpg" aria-label="Six aquarium tanks playing at once"><source src="assets/aquarium/wall.mp4" type="video/mp4"></video></div>
    <figcaption class="lead-cap">
      <span class="lead-title">One prompt, six aquariums: which tank would you sit in front of?</span>
      <span class="lead-nums">the fish-tank prompt with only the habitat swapped · community, coral reef, Amazon, deep sea, jellyfish, kelp forest · all pass the 7-point page check · one run each</span>
      <span class="lead-reason">Every tank is a live three.js page you can spin and zoom: <a href="aquarium.html">visit the aquarium</a>. Prompts: prompts/aquarium/*.txt.</span>
    </figcaption>
  </figure>
</section>'''


def voxel8_html():
    """Full-width 8-World Voxel section under the lead (grid video of all eight worlds)."""
    grid = DOCS / "assets" / "voxel8" / "grid.mp4"
    labs = sorted((ROOT / "results" / "evidence").glob("q4rad-voxel8-*-S4r-high"))
    if not grid.is_file() or not labs:
        return ""
    walls = [read_json(d / "run.json").get("wall_s") or 0 for d in labs if (d / "run.json").is_file()]
    tot = int(sum(walls))
    return f'''<section class="lead voxel8" id="voxel8" aria-label="8-World Voxel Art Benchmark">
  <p class="kicker">Benchmark · 8-World Voxel Art · Radiance · iq8r int8 · 2x R9700 · high reasoning</p>
  <figure class="lead-hero panel">
    <div class="lead-media"><video controls preload="none" playsinline poster="assets/voxel8/grid-poster.jpg" aria-label="All eight voxel worlds playing at once"><source src="assets/voxel8/grid.mp4" type="video/mp4"></video></div>
    <figcaption class="lead-cap">
      <span class="lead-title">Eight voxel worlds, one run each</span>
      <span class="lead-nums">{len(labs)} worlds · all pass the 7-point browser check · {tot // 3600} h {(tot % 3600) // 60} min total build time</span>
      <span class="lead-reason">Prompts verbatim from the <a href="https://github.com/ivanfioravanti/8-world-voxel-benchmark">8-World Voxel Art Benchmark</a>, one Qwen session per world (n=1). Each world's own video, live page and prompt are in the Apps view under Voxel8; every video is also in <a href="all.html">all runs</a>.</span>
    </figcaption>
  </figure>
</section>'''


def lead_html(featured, runs_by_label):
    entries = sorted(featured["featured"], key=lambda f: f["rank"])
    hero = entries[0]
    r = runs_by_label.get(hero["label"])
    if not r:
        die(f"featured rank 1 label {hero['label']!r} not found in evidence")
    name = ARMS.get(r["arm"], (r["label"],))[0]
    engine = r["meta_evidence"]["engine"] if r["meta_evidence"] else MACHINES[r["machine"]]["sub"]

    # hero media
    med = MEDIA.get(r["label"], {})
    if med.get("video"):
        hero_media = (
            f'<div class="ov" data-meta="assets/runs/{e(r["label"])}/meta.json">'
            f'<video controls preload="none" playsinline '
            f'poster="{e((med["posters"] or [""])[0])}" aria-label="{e(name + " lead run")}">'
            f'<source src="{e(med["video"])}" type="video/mp4"></video></div>')
    else:
        stills = [f"assets/runs/{r['label']}/{n}" for n in EVIDENCE_STILLS.get(r["label"], [])]
        hero_media = (f'<img src="{e(stills[-1])}" alt="{e(name)} — checker frame, '
                      f'lead run (no video recording for this run yet)">'
                      f'<p class="media-note">Checker frame; no video recording for '
                      f'this run yet.</p>')

    nums = []
    if r["checker"]:
        nums.append(r["checker"])
    nums.append(f"wall {fmt_wall(r['wall_s'])}")
    if r["stopped"]:
        nums.append(f"stopped at {r['stopped']} of budget")
    if r["turns"] is not None:
        nums.append(f"{fmt_int(r['turns'])} turns")
    if r["tokens"] is not None:
        nums.append(f"{fmt_int(r['tokens'])} tokens")

    live = live_html(r)

    strip_items = []
    for ftr in entries[1:]:
        fr = runs_by_label.get(ftr["label"])
        if not fr:
            die(f"featured rank {ftr['rank']} label {ftr['label']!r} not found in evidence")
        fname = ARMS.get(fr["arm"], (fr["label"],))[0]
        posters = MEDIA.get(fr["label"], {}).get("posters") or []
        stills = [f"assets/runs/{fr['label']}/{n}" for n in EVIDENCE_STILLS.get(fr["label"], [])]
        thumb = (posters or stills or [""])[0]
        thumb_tag = (f'<img src="{e(thumb)}" alt="" loading="lazy">' if thumb
                     else '<span class="thumb-none"></span>')
        strip_items.append(f'''<li><a class="strip-item" href="#run-{e(fr["label"])}">
  <span class="rank">#{ftr["rank"]}</span>
  {thumb_tag}
  <span class="strip-item-body">
    <span class="strip-item-title">{e(fname)} · {e(fr["effort"])} effort</span>
    <span class="strip-item-nums">{e(fmt_wall(fr["wall_s"]))} · {e(fr["checker"] or "n/a")}</span>
    <span class="strip-item-reason">{e(ftr["reason"])}</span>
  </span>
</a></li>''')

    return f'''<section class="lead" aria-label="Featured work">
  <p class="kicker">Featured · rank 1 · {e(name)} · {e(engine)}</p>
  <div class="lead-grid">
    <figure class="lead-hero panel">
      <div class="lead-media">{hero_media}</div>
      <figcaption class="lead-cap">
        <span class="lead-title">{e(name)} — {e(r["effort"])} effort, {e(engine)}</span>
        <span class="lead-nums">{e(" · ".join(nums))}</span>
        <span class="lead-reason">{e(hero["reason"])}</span>
        {live}
      </figcaption>
    </figure>
    <ol class="filmstrip" aria-label="Ranks 2 to {len(entries)}">
      {"".join(strip_items)}
    </ol>
  </div>
</section>'''


def method_html():
    items = "".join(f"<li><b>{e(t)}</b> {e(b)}</li>" for t, b in METHOD_ITEMS)
    return f'''<details class="method" id="method">
  <summary>Method &amp; limits</summary>
  <ul class="method-body">{items}</ul>
</details>'''


# ---------------------------------------------------------------- page assembly

def build_page(runs, featured, today, machines):
    window = featured.get("new_window_days", 14)
    runs_by_label = {r["label"]: r for r in runs}
    n_measured = sum(1 for m in machines if m["status"] == "populated")
    n_planned = sum(1 for m in machines if m["status"] == "planned")
    n_reference = sum(1 for m in machines if m["status"] == "reference")

    # derived data files
    write_json(DOCS / "data" / "apps.json", {
        arm: {"name": v[0], "order": v[1], "summary": v[2], "source": v[3]}
        for arm, v in sorted(ARMS.items(), key=lambda kv: kv[1][1])})
    write_json(DOCS / "data" / "site-data.json", [{
        "label": r["label"], "arm": r["arm"], "effort": r["effort"],
        "machine": r["machine"], "wall_s": r["wall_s"],
        "finished_utc": r["end_date"].isoformat() if r["end_date"] else None,
        "stopped_at": r["stopped"], "checker": r["checker"],
        "tokens": r["tokens"], "turns": r["turns"],
        # media + notes fields so older runs can render client-side
        "arm_name": ARMS.get(r["arm"], (r["arm"],))[0],
        "machine_sub": MACHINES[r["machine"]].get("sub", ""),
        "video": MEDIA.get(r["label"], {}).get("video"),
        "posters": MEDIA.get(r["label"], {}).get("posters") or [],
        "stills": [f"assets/runs/{r['label']}/{n}"
                   for n in EVIDENCE_STILLS.get(r["label"], [])],
        "live": MEDIA.get(r["label"], {}).get("live"),
        "eye": EYEBYE.get(r["label"]),
        "notes": RUN_NOTES.get(r["label"]) or [],
        "checker_src": r["checker_src"],
    } for r in runs])

    # archive counts (computed, never hardcoded)
    live_pages = len(list((ASSETS / "live").glob("*/index.html"))) if (ASSETS / "live").is_dir() else 0
    videos = len(list(ASSETS.rglob("*.mp4")))
    stills = len(list(ASSETS.rglob("*.jpg"))) + len(list(ASSETS.rglob("*.png")))

    newest_end = max((r["end_date"] for r in runs if r["end_date"]), default=None)

    # lead
    lead = lead_html(featured, runs_by_label)
    voxel8 = voxel8_html()
    desert = desert_html()
    game_polish = game_polish_html()
    aquarium = aquarium_html()

    # machines view — every panel comes from docs/data/hardware.json, in the
    # order the file lists them; planned machines render as designed empty
    # states (no numbers, placeholder charts)
    machines_html = "".join(machine_html(m, runs) for m in machines)
    machines_view = f'''<section class="view" id="view-machines" aria-label="Runs by machine">
  <p class="kicker">Machines</p>
  <h2>By machine</h2>
  <p class="lede">The {n_measured} measured machines ran the same model unattended; every cell is n=1.
  {n_planned} more {"machine" if n_planned == 1 else "machines"} {"is" if n_planned == 1 else "are"} planned — designed empty states, no numbers until run.
  {f"The {n_reference} reference machine shows measurements taken elsewhere under a different method, plus a separate group of assisted runs; nothing from it enters the comparisons. " if n_reference else ""}
  Speed numbers come from depth-curve runs — one pass per depth, so treat differences of a few percent as noise (speed.md).</p>
  {machines_html}
</section>'''

    # apps view: one strip per arm, curated order, unknown arms appended raw
    by_arm = {}
    for r in runs:
        by_arm.setdefault(r["arm"], []).append(r)
    known = sorted(ARMS, key=lambda a: ARMS[a][1])
    unknown = sorted(a for a in by_arm if a not in ARMS)
    strips = "".join(strip_html(a, by_arm[a], runs_by_label) for a in known + unknown if a in by_arm)
    apps_view = f'''<section class="view" id="view-apps" aria-label="Runs by app" hidden>
  <p class="kicker">Apps</p>
  <h2>By app</h2>
  <p class="lede">One strip per brief. The newest iteration is open; earlier ones sit one click behind.
  Videos are click-to-play; the “i” chip on each video shows the verbatim prompt and the run's own fields.</p>
  {strips}
</section>'''

    method = method_html()

    archive = f'''<section class="archive panel" aria-label="Archive">
  <p class="kicker">Archive</p>
  <p class="archive-counts">{len(runs)} runs · {n_measured} machines measured, {n_planned} planned, {n_reference} reference · {live_pages} live pages · {videos} videos · {stills} stills — every number, every prompt, newest first.</p>
  <p><a class="btn" href="runs.html">Runs log →</a>
  <a class="btn" href="classic.html">Classic page →</a></p>
  <p class="archive-note">The runs log is generated from the same evidence folders; the classic page is the first version of this site, kept verbatim with the Inkling comparison.</p>
</section>'''

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Qwen4-35B-A3B results</title>
<meta name="description" content="Qwen4-35B-A3B on AMD Radeon AI PRO R9700s: unattended 3D-coding runs on llama.cpp Vulkan and Radiance — the numbers, the videos, and the honest limits.">
<link rel="stylesheet" href="site.css">
<link rel="stylesheet" href="overlay.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Ccircle cx='8' cy='8' r='7' fill='%23c2410c'/%3E%3C/svg%3E">
</head>
<body>
<div role="note" id="qwen-authored-note" style="margin:0;padding:.7rem 1rem;background:#1c1b20;color:#f4efe6;border-bottom:2px solid #d9561e;font:500 .92rem/1.45 system-ui,-apple-system,'Segoe UI',sans-serif;text-align:center">
  <strong>Disclaimer:</strong> this page was redesigned by Qwen4-35B-A3B itself, in its own style, to show itself off, so expect a confident voice. The layout and the wording are the model's; the numbers, videos and links are the benchmark owner's measurements, checked against the data files in this repo (one run each, a signal, not a ranking).
</div>
<div id="banner-slot"></div>

<header class="masthead">
  <div class="wrap masthead-row">
    <div class="masthead-title">
      <h1>Qwen4-35B-A3B <span class="middot">·</span> on R9700s <span class="middot">·</span> a results site</h1>
      <p class="masthead-sub">One model, {len(runs)} unattended runs, {n_measured} machines measured, {n_planned} planned{f", {n_reference} reference machine with assisted runs" if n_reference else ""}. One run per cell — a signal, not a ranking.</p>
    </div>
    <nav class="masthead-links" aria-label="Related pages">
      <a href="runs.html">Runs log</a>
      <a href="games.html">Games</a>
      <a href="aquarium.html">Aquarium</a>
      <a href="stories.html">Data stories</a>
      <a href="all.html">All runs (videos)</a>
      <a href="classic.html">Classic page</a>
      <a href="https://github.com/boxwrench/qwen4-35b-a3b-wrench">This repo</a>
      <a href="https://boxwrench.github.io/inkling-2-mini-wrench/">Inkling page</a>
    </nav>
  </div>
</header>

<main class="wrap">
{lead}
{desert}
{game_polish}
{aquarium}
{voxel8}

<div class="switchrow">
  <div class="switch" role="group" aria-label="Choose a view">
    <button type="button" id="btn-machines" data-view="machines" aria-pressed="true">Machines</button>
    <button type="button" id="btn-apps" data-view="apps" aria-pressed="false">Apps</button>
  </div>
  {method}
</div>

{machines_view}
{apps_view}

{archive}
</main>

<footer class="wrap site-foot">
  <p>Code is Apache-2.0; text, notes and results are CC BY 4.0 (see LICENSE and LICENSE-docs). Unofficial project, not affiliated with the Qwen team and not endorsed by them.</p>
  <p class="foot-caveat">One run per cell; model, runtime and quantisation differ between machines; the checker cannot see content; heavy scenes are slow in software-rendered Chrome.</p>
  <p class="foot-gen">Generated by <code>scripts/build-site.py</code> from <code>results/evidence</code>, <code>docs/data/featured.json</code> and <code>docs/data/hardware.json</code> — adding a run or a machine needs no HTML editing. Built {today.isoformat()}.</p>
</footer>

<script src="site.js"></script>
<script src="overlay.js" defer></script>
</body>
</html>
'''
    return page


# ---------------------------------------------------------------- main

def check_links(page_html, name="index.html"):
    """Every local href/src in a generated page must resolve to a file under
    docs/. A broken link is a build error, not a shrug."""
    bad = set()
    for m in re.finditer(r'(?:src|href)="([^"]+)"', page_html):
        u = m.group(1)
        if u.startswith(("http://", "https://", "data:", "mailto:", "#")):
            continue
        u = u.split("#")[0]
        if not u:
            continue
        if not (DOCS / u).is_file():
            bad.add(u)
    if bad:
        die(f"broken local links in {name}:\n  " + "\n  ".join(sorted(bad)))


def main():
    _stage_evidence_videos()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--today", help="override the build date (YYYY-MM-DD); default: system date")
    args = ap.parse_args()
    today = date.fromisoformat(args.today) if args.today else date.today()

    featured_path = DOCS / "data" / "featured.json"
    if not featured_path.is_file():
        die(f"missing {featured_path} — the lead list is curated by a human, not generated")
    featured = read_json(featured_path)
    entries = featured.get("featured") or []
    lead_count = featured.get("lead_count")
    if lead_count is not None and len(entries) != lead_count:
        die(f"featured.json: lead_count={lead_count} but {len(entries)} entries")
    ranks = sorted(f["rank"] for f in entries)
    if ranks != list(range(1, len(entries) + 1)):
        die(f"featured.json: ranks must be 1..{len(entries)}, got {ranks}")
    labels = [f["label"] for f in entries]
    if len(set(labels)) != len(labels):
        die("featured.json: duplicate labels")
    for f in entries:
        if not (f.get("reason") or "").strip():
            die(f"featured.json: rank {f['rank']} has no reason")
        # every path token inside the reason must resolve to a real file
        for tok in re.findall(r"(?:results|docs|experiments)/[\w./-]+",
                              f.get("reason", "")):
            if not (ROOT / tok).is_file():
                die(f"featured.json: rank {f['rank']} reason names {tok!r}, "
                    f"which does not exist")

    hw, machines_by_id, label_map = load_hardware()
    MACHINES.clear()
    MACHINES.update(machines_by_id)

    runs = load_runs(label_map)
    for lab, mid in sorted(label_map.items()):
        if not (EV / lab / "run.json").is_file():
            die(f"hardware.json: machine {mid!r} lists evidence {lab!r}, but "
                f"results/evidence/{lab}/run.json is missing")
    verify_assets(runs)
    copy_evidence_stills(runs)
    build_meta(runs)

    copy_reference_docs(hw["machines"])
    runs_text = fix_runs_html_links()
    check_links(runs_text, "runs.html")
    page = build_page(runs, featured, today, hw["machines"])
    check_links(page)
    out = DOCS / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"build-site: wrote {out} ({len(runs)} runs, "
          f"{len(entries)} featured, {len(set(r['arm'] for r in runs))} apps, "
          f"{len(machines_by_id)} machines)")


if __name__ == "__main__":
    main()