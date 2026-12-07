#!/usr/bin/env python3
"""Render a meme page's loop to MP4 and/or GIF, with optional caption text and a corner label.
  python3 render.py [page_dir=.] [--mp4 meme.mp4] [--gif meme.gif] [--top TEXT] [--bottom TEXT] [--label TEXT] [--label-corner br|bl|tr|tl]
                    [--loops 1] [--gif-width 600] [--gif-fps 15]
The page must define window.__loop = {duration, seek(t)} (seek pauses and renders that moment at once). Captions are
passed to the page as ?top=&bottom= (caption.js draws them), so the MP4, the GIF and the live page all match; ?clean=1
hides the caption editor while recording. If the page draws a fixed-size canvas smaller than 1280x720, the recording
window takes that size so the scene fills the frame. With source/info.json present the window takes the clip's aspect ratio
(long side 1280), the same shape compare.py uses, so the export matches what you checked. Every frame is seeked exactly (30 fps), so motion is smooth however
slowly the CPU renders. Headless Chrome only, no GPU."""
import argparse, os, shutil, subprocess, sys, tempfile, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import _chrome as C

ap = argparse.ArgumentParser(); ap.add_argument("dir", nargs="?", default=".")
ap.add_argument("--mp4", nargs="?", const="meme.mp4"); ap.add_argument("--gif", nargs="?", const="meme.gif"); ap.add_argument("--top", default=None); ap.add_argument("--bottom", default=None)
ap.add_argument("--label", default=None); ap.add_argument("--label-corner", default="br", choices=["br", "bl", "tr", "tl"]); ap.add_argument("--loops", type=int, default=1)
ap.add_argument("--gif-width", type=int, default=600)  # longer side of the GIF
ap.add_argument("--gif-fps", type=int, default=15); ap.add_argument("--page", default="index.html")
a = ap.parse_args()
if not (a.mp4 or a.gif): sys.exit("give --mp4 and/or --gif")
if a.loops < 1 or a.gif_width < 2 or a.gif_fps < 1: ap.error("loops, GIF width and GIF fps must be positive")
root = Path(a.dir).resolve(); FPS = 30
params = {"clean": "1"}
if a.top is not None: params["top"] = a.top
if a.bottom is not None: params["bottom"] = a.bottom
server = C.start_server(root)
url = f"http://127.0.0.1:{server.server_address[1]}/{a.page}?" + urllib.parse.urlencode(params)
tmp = Path(tempfile.mkdtemp(prefix="memerender-")); fr = tmp / "f"; fr.mkdir()
chrome, ws = C.launch_chrome(C.find_chrome(), str(tmp / "profile")); cdp = C.CDP(ws)
try:
    t = cdp.send("Target.createTarget", {"url": "about:blank"}); s = cdp.send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
    for d in ("Page", "Runtime"): cdp.send(d + ".enable", {}, s)
    ev = lambda e: C.evaluate(cdp, s, e)
    def load(w, h):
        cdp.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": False}, s)
        cdp.send("Page.navigate", {"url": url}, s, C.NAV_TIMEOUT_MS)
        for _ in range(120):
            time.sleep(0.5)
            try:
                if ev("!!(window.__loop && window.__loop.seek)"): return
            except Exception: pass
        sys.exit("window.__loop = {duration, seek(t)} never appeared on " + a.page)
    W0, H0 = 1280, 720
    info = root / "source" / "info.json"   # record at the clip's own shape so the export matches what compare.py showed
    if info.is_file():
        import json as _j; _i = _j.loads(info.read_text()); sw_, sh_ = _i.get("width"), _i.get("height")
        if sw_ and sh_:
            W0, H0 = (1280, round(1280 * sh_ / sw_)) if sw_ >= sh_ else (round(1280 * sw_ / sh_), 1280)
            W0, H0 = W0 - W0 % 2, H0 - H0 % 2
    load(W0, H0)
    cw, ch = ev("(()=>{let b=null,a=0;for(const c of document.querySelectorAll('canvas')){const r=c.getBoundingClientRect();if(r.width*r.height>a){a=r.width*r.height;b=r;}}return b?[Math.round(b.width),Math.round(b.height)]:[1280,720];})()")
    if cw < 0.9 * W0 or ch < 0.9 * H0:
        cw, ch = cw - cw % 2, ch - ch % 2; print(f"fixed {cw}x{ch} canvas: recording at that size"); load(cw, ch)
    time.sleep(0.5)   # let caption fonts settle
    D = float(ev("Number(window.__loop.duration)")); n = max(1, int(round(D * FPS)))
    for i in range(n):
        ev(f"(window.__loop.seek({i / FPS:.5f}), true)")
        (fr / f"f{i:05d}.png").write_bytes(C.screenshot(cdp, s))
    print(f"loop {D:.3f} s, {n} frames")
finally:
    cdp.close(); C.kill_chrome(chrome); server.shutdown(); server.server_close()
loop = tmp / "loop.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(fr / "f%05d.png"), "-vf", "scale=1280:-2:flags=lanczos",
                "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", str(loop)], check=True)
font = subprocess.run(["fc-match", "-f", "%{file}", "DejaVu Sans:bold"], capture_output=True, text=True).stdout.strip()
lab = ""
if a.label and font:
    safe = a.label.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
    lx = "w-tw-10" if a.label_corner[1] == "r" else "10"; ly = "h-th-9" if a.label_corner[0] == "b" else "9"   # move it off a bottom caption with --label-corner tr
    lab = (f",drawtext=fontfile={font}:text='{safe}':x={lx}:y={ly}:fontsize=h*0.032:fontcolor=white@0.92:"
           "box=1:boxcolor=black@0.45:boxborderw=5")
if a.mp4:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", str(max(0, a.loops - 1)), "-i", str(loop), "-vf", "null" + lab,
                    "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.mp4], check=True)
    print("mp4", a.mp4, os.path.getsize(a.mp4))
if a.gif:
    vf = (f"fps={a.gif_fps},scale='if(gt(iw,ih),{a.gif_width},-2)':'if(gt(iw,ih),-2,{a.gif_width})':flags=lanczos{lab.replace('h*0.032', '15')},split[a][b];"
          "[a]palettegen=stats_mode=diff:max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(loop), "-filter_complex", vf, "-loop", "0", a.gif], check=True)
    print("gif", a.gif, os.path.getsize(a.gif))
shutil.rmtree(tmp, ignore_errors=True)
