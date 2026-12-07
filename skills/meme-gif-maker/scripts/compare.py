#!/usr/bin/env python3
"""Side-by-side check of the page against the source clip at matched moments.
  python3 compare.py [page_dir=.] [--source source] [--n 6 | --times 0,4] [--height 360] [--out compare.jpg] [--zoom x,y,w,h]
Picks n evenly spaced source frames, renders the page (window.__loop.seek, captions off) at the same times, and writes
compare.jpg: source on the top row, your render below, then the two blended 50/50 (a feature in the wrong place shows as a
double image), each labelled with frame number and time. --zoom adds a third
and fourth row with the same crop of both (fractions of the frame, e.g. 0.25,0.2,0.5,0.35 for a face), for checking small
facial movements. Read compare.jpg after every change: it is how you see what the viewer will see."""
import argparse, json, sys, time
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); import _chrome as C

ap = argparse.ArgumentParser(); ap.add_argument("dir", nargs="?", default="."); ap.add_argument("--source", default="source")
ap.add_argument("--n", type=int, default=6); ap.add_argument("--out", default="compare.jpg"); ap.add_argument("--zoom", default=None)
ap.add_argument("--page", default="index.html")
ap.add_argument("--times", default=None, help="comma-separated seconds to compare instead of --n evenly spaced frames, e.g. 0,4")
ap.add_argument("--height", type=int, default=360, help="cell height in pixels; use 720 for a close look at faces")
ap.add_argument("--grid", action="store_true", help="draw 10%% gridlines with labels on every cell, to measure positions as fractions")
a = ap.parse_args()
root = Path(a.dir).resolve(); src = root / a.source
info = json.loads((src / "info.json").read_text()); durs = info["frame_durations_ms"]; nf = info["frames"]
if a.times:   # nearest source frame to each requested time
    starts = [sum(durs[:i]) / 1000 for i in range(nf)]
    idx = [min(range(nf), key=lambda i: abs(starts[i] - float(t))) for t in a.times.split(",")]
else:
    idx = [round(k * (nf - 1) / (a.n - 1)) for k in range(a.n)] if a.n > 1 else [0]
times = [sum(durs[:i]) / 1000 for i in idx]
srcs = [Image.open(src / "frames" / f"f{i + 1:03d}.png").convert("RGB") for i in idx]
sw, sh = srcs[0].size; cell_h = a.height; cell_w = round(cell_h * sw / sh)
server = C.start_server(root); tmp = Path(__import__("tempfile").mkdtemp(prefix="compare-"))
chrome, ws = C.launch_chrome(C.find_chrome(), str(tmp / "profile")); cdp = C.CDP(ws); shots = []
try:
    t = cdp.send("Target.createTarget", {"url": "about:blank"}); s = cdp.send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
    for d in ("Page", "Runtime"): cdp.send(d + ".enable", {}, s)
    base = max(720, cell_h); vw = base if sw >= sh else round(base * sw / sh); vh = round(vw * sh / sw)
    cdp.send("Emulation.setDeviceMetricsOverride", {"width": vw, "height": vh, "deviceScaleFactor": 1, "mobile": False}, s)
    cdp.send("Page.navigate", {"url": f"http://127.0.0.1:{server.server_address[1]}/{a.page}?clean=1&top=&bottom="}, s, C.NAV_TIMEOUT_MS)
    for _ in range(120):
        time.sleep(0.5)
        try:
            if C.evaluate(cdp, s, "!!(window.__loop && window.__loop.seek)"): break
        except Exception: pass
    else:
        sys.exit("window.__loop never appeared")
    D = float(C.evaluate(cdp, s, "Number(window.__loop.duration)"))
    for tt in times:
        C.evaluate(cdp, s, f"(window.__loop.seek({min(tt, D - 1e-3):.4f}), true)")
        p = tmp / "s.png"; p.write_bytes(C.screenshot(cdp, s)); shots.append(Image.open(p).convert("RGB").copy())
finally:
    C.kill_chrome(chrome); server.shutdown()
def fit(im):   # scale and centre-crop to the source cell aspect
    w, h = im.size; k = max(cell_w / w, cell_h / h); im = im.resize((round(w * k), round(h * k)))
    x, y = (im.width - cell_w) // 2, (im.height - cell_h) // 2; return im.crop((x, y, x + cell_w, y + cell_h))
rows = [[fit(i) for i in srcs], [fit(i) for i in shots]]
rows.append([Image.blend(a_, b_, 0.5) for a_, b_ in zip(rows[0], rows[1])])   # overlay: misplaced features show as doubles
if a.zoom:
    zx, zy, zw, zh = map(float, a.zoom.split(","))
    crop = lambda im: im.crop((round(zx * cell_w), round(zy * cell_h), round((zx + zw) * cell_w), round((zy + zh) * cell_h))).resize((cell_w, round(cell_w * zh * cell_h / (zw * cell_w))))
    rows += [[crop(c) for c in rows[0]], [crop(c) for c in rows[1]]]
if a.grid:   # 10% gridlines, labelled, so positions can be read off as fractions of the frame
    def gridify(im):
        im = im.copy(); d = ImageDraw.Draw(im); w, h = im.size
        for k in range(1, 10):
            x, y = round(w * k / 10), round(h * k / 10); col = (255, 60, 200) if k == 5 else (0, 230, 255)
            d.line([(x, 0), (x, h)], fill=col, width=1); d.line([(0, y), (w, y)], fill=col, width=1)
            d.text((x + 2, 2), f".{k}", fill=col); d.text((2, y + 1), f".{k}", fill=col)
        return im
    rows = [[gridify(c) for c in r] for r in rows]
pad = 22; H = sum(r[0].height + pad for r in rows); sheet = Image.new("RGB", (cell_w * len(idx), H), (18, 18, 18)); dr = ImageDraw.Draw(sheet); y = 0
names = ["source", "your page", "overlay", "source (zoom)", "your page (zoom)"]
for ri, r in enumerate(rows):
    for ci, im in enumerate(r):
        sheet.paste(im, (ci * cell_w, y + pad)); dr.text((ci * cell_w + 4, y + 4), f"{names[ri]}  f{idx[ci] + 1:03d}  {times[ci]:.2f}s", fill=(235, 235, 235))
    y += r[0].height + pad
# keep it small: every image Qwen opens stays in the conversation, and some servers drop requests over ~8 MB
if sheet.width > 1500: sheet = sheet.resize((1500, round(sheet.height * 1500 / sheet.width)), Image.LANCZOS)
out = root / a.out
if out.suffix.lower() == ".png": out = out.with_suffix(".jpg")
sheet.save(out, quality=72); print("wrote", out.name, f"{out.stat().st_size // 1000} kB", "times", [round(t, 2) for t in times])
