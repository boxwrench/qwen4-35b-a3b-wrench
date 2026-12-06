#!/usr/bin/env python3
"""Record one meme loop frame-accurately and make the labelled chat GIF (2026-12-06).
  make-meme-gif.py <run_showcase_dir> <out.gif> [label text]  (also writes <out>.loop.mp4 beside it)
Serves the folder from an in-process HTTP server (no background shell job). Opens index.html at 1280x720; if the page
draws a fixed-size canvas smaller than the window (the squint page used 640x480), the viewport is set to that canvas
size and the page reloaded, so the scene fills the frame. Seeks window.__loop at 30 fps, encodes a 1920-wide loop mp4,
then a 600 px, 15 fps GIF with the label in the bottom-right corner."""
import functools, http.server, importlib.util, os, shutil, socketserver, subprocess, sys, tempfile, threading, time
from pathlib import Path
spec = importlib.util.spec_from_file_location("chk", os.path.expanduser("~/models/inkling-2-mini-3d-coder/bench-suite-local/lighthouse/check_lighthouse.py"))
chk = importlib.util.module_from_spec(spec); spec.loader.exec_module(chk)
folder, out = sys.argv[1], Path(sys.argv[2]); label = sys.argv[3] if len(sys.argv) > 3 else "Qwen4-35B-A3B"
FPS, FONT = 30, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=folder))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
tmp = tempfile.mkdtemp(prefix="memegif-"); fr = Path(tmp) / "f"; fr.mkdir()
chrome, ws = chk.launch_chrome(chk.find_chrome(), os.path.join(tmp, "p")); cdp = chk.CDP(ws)
try:
    t = cdp.send("Target.createTarget", {"url": "about:blank"}); s = cdp.send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
    for d in ("Page", "Runtime"): cdp.send(d + ".enable", {}, s)
    ev = lambda e: chk.evaluate(cdp, s, e)
    def load(w, h):
        cdp.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1920 / w, "mobile": False}, s)
        cdp.send("Page.navigate", {"url": url}, s, 30000)
        for _ in range(120):
            time.sleep(0.5)
            try:
                if ev("!!(window.__loop && window.__loop.seek)"): return
            except Exception: pass
        raise SystemExit("window.__loop never appeared")
    load(1280, 720)
    cw, ch = ev("(()=>{let b=null,a=0;for(const c of document.querySelectorAll('canvas')){const r=c.getBoundingClientRect();if(r.width*r.height>a){a=r.width*r.height;b=r;}}return b?[Math.round(b.width),Math.round(b.height)]:[1280,720];})()")
    if cw < 1200 or ch < 650:
        cw, ch = cw - cw % 2, ch - ch % 2; print("fixed canvas", cw, ch, "-> viewport resized"); load(cw, ch)
    D = float(ev("Number(window.__loop.duration)")); n = int(round(D * FPS))
    for i in range(n):
        ev(f"(window.__loop.seek({i / FPS:.5f}), true)")
        (fr / f"f{i:05d}.png").write_bytes(chk.screenshot(cdp, s))
    mp4 = out.with_suffix(".loop.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(fr / "f%05d.png"), "-vf", "scale=1920:-2",
                    "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", str(mp4)], check=True)
    vf = (f"fps=15,scale='if(gt(iw,ih),600,-2)':'if(gt(iw,ih),-2,600)':flags=lanczos,drawtext=fontfile={FONT}:text='{label}':x=w-tw-10:y=h-th-9:fontsize=15:"
          "fontcolor=white@0.92:box=1:boxcolor=black@0.45:boxborderw=5,split[a][b];[a]palettegen=stats_mode=diff:max_colors=192[p];"
          "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp4), "-filter_complex", vf, "-loop", "0", str(out)], check=True)
    print("duration", D, "frames", n, "gif", out, out.stat().st_size)
finally:
    chk.kill_chrome(chrome); shutil.rmtree(tmp, ignore_errors=True); srv.shutdown()
