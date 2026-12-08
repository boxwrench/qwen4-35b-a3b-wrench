#!/usr/bin/env python3
"""Side-by-side comparison video: two or more looping GIFs with labels and a results table under them.

usage: compare-video.py spec.json out.mp4

spec.json:
{
  "title": "...", "subtitle": "...",
  "panels": [{"label": "...", "gif": "a.gif"}, {"label": "...", "gif": "b.gif"}, ...],
      # (older specs may use "left"/"right" instead of "panels")
  "rows": [["Wall time", "48.8 min", "23.1 min", ...], ...],   # first cell is the row name, then one cell per panel
  "highlight": [[0, 2], ...] or [0, 4],   # [row, panel] cells in the accent colour; a bare row index means the last panel
  "cols": [30, 500, 880],     # optional x positions of the table columns (row name first)
  "table_font": 26, "width": 1280, "footnote": "...", "seconds": 8
}
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageSequence

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG, FG, DIM, ACC, LINE = (16, 20, 28), (236, 239, 244), (150, 160, 175), (120, 220, 160), (48, 56, 70)
FPS, M = 25, 30

def frames(path):
    return [(f.convert("RGB"), (f.info.get("duration") or 100) / 1000) for f in ImageSequence.Iterator(Image.open(path))]

def at(seq, t):
    total = sum(d for _, d in seq); t %= total
    for f, d in seq:
        if t < d: return f
        t -= d
    return seq[-1][0]

def main(spec_path, out):
    s = json.loads(Path(spec_path).read_text()); base = Path(spec_path).parent
    panels = s.get("panels") or [s["left"], s["right"]]; n = len(panels)
    W = s.get("width", 1280 if n == 2 else 1680)
    seqs = [frames(base / p["gif"]) for p in panels]
    gw = (W - (n + 1) * M) // n; gh = max(round(q[0][0].height * gw / q[0][0].width) for q in seqs)
    f = lambda k, b=False: ImageFont.truetype(BOLD if b else FONT, k)
    rows = s["rows"]; top = 130; table_y = top + 50 + gh + 30; row_h = 44
    H = table_y + row_h * (len(rows) + 1) + 70; H += H % 2
    bg = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(bg)
    fit = lambda text, k, b=False, room=W - 2 * M: next(f(j, b) for j in range(k, 9, -1) if d.textlength(text, font=f(j, b)) <= room)
    d.text((M, 28), s["title"], font=fit(s["title"], 38, True), fill=FG)
    d.text((M, 80), s.get("subtitle", ""), font=fit(s.get("subtitle", ""), 22), fill=DIM)
    hl = set()
    for h in s.get("highlight", []):
        hl.add(tuple(h) if isinstance(h, list) else (h, n - 1))
    for i, p in enumerate(panels):
        x = M + i * (gw + M)
        d.text((x, top + 8), p["label"], font=fit(p["label"], 26, True, gw), fill=ACC if any(c == i for _, c in hl) else FG)
    cols = s.get("cols") or [M] + [M + 470 + k * ((W - 470 - 2 * M) // n) for k in range(n)]
    fs = s.get("table_font", 26)
    for i, p in enumerate(panels):
        room = (cols[i + 2] if i + 2 < len(cols) else W - M) - cols[i + 1] - 10
        d.text((cols[i + 1], table_y), p["label"], font=fit(p["label"], 22, True, room), fill=DIM)
    for j, row in enumerate(rows):
        y = table_y + row_h * (j + 1)
        d.line((M, y - 8, W - M, y - 8), fill=LINE, width=1)
        d.text((cols[0], y), row[0], font=f(fs), fill=FG)
        for i, cell in enumerate(row[1:]):
            on = (j, i) in hl
            d.text((cols[i + 1], y), cell, font=f(fs, on), fill=ACC if on else FG)
    d.text((M, H - 50), s.get("footnote", ""), font=fit(s.get("footnote", ""), 18), fill=DIM)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for k in range(int(s.get("seconds", 8) * FPS)):
        t = k / FPS; fr = bg.copy()
        for i, seq in enumerate(seqs):
            im = at(seq, t); sc = min(gw / im.width, gh / im.height); w, h = round(im.width * sc), round(im.height * sc)
            fr.paste(im.resize((w, h), Image.LANCZOS), (M + i * (gw + M) + (gw - w) // 2, top + 50 + (gh - h) // 2))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); sys.exit(p.wait())

if __name__ == "__main__":
    main(*sys.argv[1:3])
