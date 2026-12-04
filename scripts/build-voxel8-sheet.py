#!/usr/bin/env python3
"""Build the 8-World Voxel 4x2 contact sheet (Pillow only).

Reads each world's label q4rad-voxel8-<world>-S4r-high from
results/evidence/<label>/run.json and meta.json (wall time, tokens),
plus lighthouse_checks.json / voxel8_checker.log for the checker
result, and a checker frame or video poster image. A world with no
run is drawn as an honest empty tile. The header shows the model and
engine from the first available meta.json.

Usage: python3 scripts/build-voxel8-sheet.py [--out <path>]
Default out: results/evidence/voxel8-contact-sheet.png (relative to
the repo root). All paths are relative; nothing is invented: missing
values render as n/a and missing images as empty tiles.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "results" / "evidence"
RUNS = ROOT / "results" / "runs"

WORLDS = [
    "medieval-castle",
    "mediterranean-harbor",
    "floating-sky-island",
    "pirate-cove",
    "jungle-temple",
    "treehouse-village",
    "cyberpunk-alley",
    "alpine-village",
]

SHEET_W = 1920
SHEET_H = 1080
MARGIN = 24
GAP = 12
HEADER_H = 110
LABEL_H = 52
COLS = 4
ROWS = 2

BG = (11, 11, 15)
HEADER_BG = (22, 22, 28)
TILE_BG = (18, 18, 24)
EMPTY_BG = (32, 32, 40)
FG = (235, 235, 235)
DIM = (170, 170, 180)
ACCENT = (120, 200, 255)


def get_font(size):
    try:
        return ImageFont.load_default(size=size)
    except (TypeError, AttributeError):
        return ImageFont.load_default()


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError, OSError):
        return None


def fmt_num(value, na):
    if value is None or value == "n/a" or value == "":
        return na
    if isinstance(value, (int, float)):
        return f"{int(value):,}"
    txt = str(value).strip()
    return txt if txt and txt != "n/a" else na


def fmt_wall(run, meta):
    for src in (run or {}, meta or {}):
        for key in ("wall_s", "wall"):
            v = src.get(key)
            if v is not None and v != "n/a" and v != "":
                try:
                    return f"{int(round(float(v))):,} s"
                except (TypeError, ValueError):
                    return str(v)
    return "n/a"


def checker_result(ev_dir, run_dir):
    for base in (ev_dir, run_dir):
        if base is None:
            continue
        checks = read_json(base / "lighthouse_checks.json")
        if checks and "passed" in checks and "total" in checks:
            return f"{checks['passed']}/{checks['total']}"
    for base in (ev_dir, run_dir):
        if base is None:
            continue
        for name in ("voxel8_checker.log", "scene_checker.log", "lighthouse_checker.log"):
            p = base / name
            if p.is_file():
                try:
                    text = p.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                last = None
                for line in text.splitlines():
                    m = re.search(r"(scene-check|lighthouse-check):\s+(PASS|FAIL)\s+(\d+)/(\d+)", line)
                    if m:
                        last = f"{m.group(3)}/{m.group(4)}"
                if last:
                    return last
    return "n/a"


def find_image(ev_dir, run_dir):
    names = [
        "scene_frame_5s.png",
        "scene_frame_30s.png",
        "video-poster.jpg",
        "scene_frame_60s.png",
        "scene_frame_6s.png",
        "scene_before_drag.png",
        "scene_after_drag.png",
    ]
    for base in (ev_dir, run_dir):
        if base is None:
            continue
        for name in names:
            p = base / name
            if p.is_file():
                return p
    return None


def draw_centered(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    except Exception:
        try:
            w, h = draw.textsize(text, font=font)
        except Exception:
            w, h = (len(text) * 8, 12)
    x = x0 + max(0, (x1 - x0 - w) // 2)
    y = y0 + max(0, (y1 - y0 - h) // 2)
    draw.text((x, y), text, font=font, fill=fill)


def main():
    ap = argparse.ArgumentParser(description="Build the voxel8 4x2 contact sheet.")
    ap.add_argument("--out", default="results/evidence/voxel8-contact-sheet.png",
                    help="Output PNG path (relative to the repo root, or absolute).")
    args = ap.parse_args()
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path

    font_header = get_font(26)
    font_tile = get_font(18)
    font_label = get_font(16)
    font_empty = get_font(20)

    sheet = Image.new("RGB", (SHEET_W, SHEET_H), BG)
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, SHEET_W, HEADER_H], fill=HEADER_BG)

    tile_w = (SHEET_W - 2 * MARGIN - (COLS - 1) * GAP) // COLS
    tile_h = (SHEET_H - HEADER_H - MARGIN - (ROWS - 1) * GAP - 8) // ROWS
    img_h = tile_h - LABEL_H

    worlds_info = []
    model = None
    engine = None
    for idx, world in enumerate(WORLDS):
        label = f"q4rad-voxel8-{world}-S4r-high"
        ev_dir = EVIDENCE / label
        run_arm = None
        runs_label = RUNS / label
        if runs_label.is_dir():
            subs = sorted([p for p in runs_label.iterdir() if p.is_dir()])
            if subs:
                run_arm = subs[0]
        ev_dir = ev_dir if ev_dir.is_dir() else None
        run_json = read_json(ev_dir / "run.json") if ev_dir else None
        if run_json is None and run_arm is not None:
            run_json = read_json(run_arm / "run.json")
        meta = read_json(ev_dir / "meta.json") if ev_dir else None
        if meta is None and run_arm is not None:
            meta = read_json(run_arm / "meta.json")
        if meta:
            if model is None and meta.get("model") not in (None, "n/a", ""):
                model = meta["model"]
            if engine is None and meta.get("engine") not in (None, "n/a", ""):
                engine = meta["engine"]
        wall = fmt_wall(run_json, meta)
        tokens_src = None
        if meta and meta.get("tokens") not in (None, "n/a", ""):
            tokens_src = meta["tokens"]
        elif run_json:
            stats = run_json.get("stats") or {}
            tokens_src = stats.get("out") or run_json.get("tokens")
        tokens = fmt_num(tokens_src, "n/a")
        checker = checker_result(ev_dir, run_arm)
        img_path = find_image(ev_dir, run_arm)
        worlds_info.append({
            "idx": idx,
            "world": world,
            "label": label,
            "wall": wall,
            "tokens": tokens,
            "checker": checker,
            "img": img_path,
            "has_run": run_json is not None,
        })

    if model is None:
        model = "n/a"
    if engine is None:
        engine = "n/a"
    header = f"8-World Voxel — {model} — {engine} — n=1 per world, S4r high"
    draw_centered(draw, (MARGIN, 0, SHEET_W - MARGIN, HEADER_H), header, font_header, FG)

    for info in worlds_info:
        idx = info["idx"]
        col = idx % COLS
        row = idx // COLS
        x = MARGIN + col * (tile_w + GAP)
        y = HEADER_H + row * (tile_h + GAP)
        draw.rectangle([x, y, x + tile_w, y + tile_h], fill=TILE_BG)
        img_path = info["img"]
        placed = False
        if img_path is not None:
            try:
                img = Image.open(img_path).convert("RGB")
                ratio = min(tile_w / img.width, img_h / img.height)
                nw = max(1, int(img.width * ratio))
                nh = max(1, int(img.height * ratio))
                img = img.resize((nw, nh), Image.BICUBIC if hasattr(Image, "BICUBIC") else Image.BILINEAR)
                px = x + (tile_w - nw) // 2
                py = y + (img_h - nh) // 2
                sheet.paste(img, (px, py))
                placed = True
            except Exception as e:
                print(f"warn: cannot open {img_path}: {e}", file=sys.stderr)
        if not placed:
            draw.rectangle([x, y, x + tile_w, y + img_h], fill=EMPTY_BG)
            empty_text = "no run" if not info["has_run"] else "no frame"
            draw_centered(draw, (x, y, x + tile_w, y + img_h), empty_text, font_empty, DIM)
        label1 = f"{idx + 1:02d} {info['world']}"
        label2 = f"{info['wall']} | {info['tokens']} tok | {info['checker']}"
        draw_centered(draw, (x, y + img_h, x + tile_w, y + img_h + 26), label1, font_tile, ACCENT if info["has_run"] else DIM)
        draw_centered(draw, (x, y + img_h + 26, x + tile_w, y + tile_h), label2, font_label, FG)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")
    for info in worlds_info:
        print(f"{info['world']}: wall={info['wall']} tokens={info['tokens']} checker={info['checker']} frame={info['img'] or 'none'}")
    print(f"wrote {out_path.relative_to(ROOT) if str(out_path).startswith(str(ROOT)) else out_path} {SHEET_W}x{SHEET_H}")


if __name__ == "__main__":
    main()
