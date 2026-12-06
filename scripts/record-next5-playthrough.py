"""Scripted real-time playthroughs of the next-5 project pages (2026-12-06), for the site videos.
usage: python3 next5rec.py <mode> <run_showcase_dir> <out.mp4>   modes: galaxy towers reservoir fluid
Serves the folder from an in-process HTTP server thread (no background shell job), replaces the page clock before any
page script runs (as page-video.py does: each captured frame advances page time by exactly 1/24 s, so motion plays at
true speed however slow CPU rendering is), drives the page through its own buttons and slow mouse-drag orbits,
screenshots each frame at 1280x720 and encodes at 24 fps."""
import sys, time, importlib.util, tempfile, os, subprocess, shutil, threading, functools, http.server, socketserver
from pathlib import Path
spec = importlib.util.spec_from_file_location("chk", "/home/boxwrench/models/inkling-2-mini-3d-coder/bench-suite-local/lighthouse/check_lighthouse.py")
chk = importlib.util.module_from_spec(spec); spec.loader.exec_module(chk)
mode, root, out = sys.argv[1:4]
PAGE = {"galaxy": "galaxy.html", "towers": "towers.html", "reservoir": "reservoir.html", "fluid": "fluid.html"}[mode]

INJECT = """
(() => {
  let now = 1000, q = [], id = 0; const dt = 1000 / 24;
  performance.now = () => now;
  const D = Date, base = D.now();
  Date.now = () => base + (now - 1000);
  window.requestAnimationFrame = cb => { q.push([++id, cb]); return id; };
  window.cancelAnimationFrame = i => { q = q.filter(e => e[0] !== i); };
  window.__step = (n = 1) => { for (let k = 0; k < n; k++) { now += dt; const run = q; q = []; for (const [, cb] of run) { try { cb(now); } catch (e) { console.error(e); } } } return q.length; };
})();
"""
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=root)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = tempfile.mkdtemp(); fr = Path(tmp) / "f"; fr.mkdir(); n = 0
chrome, ws = chk.launch_chrome(chk.find_chrome(), os.path.join(tmp, "p")); cdp = chk.CDP(ws)
try:
    t = cdp.send("Target.createTarget", {"url": "about:blank"}); s = cdp.send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
    for d in ("Page", "Runtime"): cdp.send(d + ".enable", {}, s)
    cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 720, "deviceScaleFactor": 1, "mobile": False}, s)
    cdp.send("Page.addScriptToEvaluateOnNewDocument", {"source": INJECT}, s)
    cdp.send("Page.navigate", {"url": f"http://127.0.0.1:{port}/{PAGE}"}, s, 30000); time.sleep(4)
    ev = lambda e: chk.evaluate(cdp, s, e)
    adv = lambda k: ev(f"window.__step({k})")   # advance page time without capturing
    click = lambda i: ev(f"(()=>{{const e=document.getElementById('{i}'); if(e) e.click(); return !!e;}})()")
    def mouse(kind, x, y, buttons=1):
        cdp.send("Input.dispatchMouseEvent", {"type": kind, "x": x, "y": y, "button": "left", "buttons": buttons, "clickCount": 1}, s)
    def orbit(dx, x0=760, y0=380):   # one small left-drag on the canvas: OrbitControls turns the camera a little
        mouse("mousePressed", x0, y0); mouse("mouseMoved", x0 + dx, y0); mouse("mouseReleased", x0 + dx, y0, 0)
    def shot(k=1, spin=0.0):
        global n
        for _ in range(k):
            if spin: orbit(spin)
            ev("window.__step(1)")
            (fr / f"f{n:05d}.png").write_bytes(chk.screenshot(cdp, s)); n += 1
    if mode == "galaxy":
        ev("(()=>{const e=document.getElementById('speed'); if(e){e.value=e.max||e.value; e.dispatchEvent(new Event('input',{bubbles:true}));}})()")
        adv(24); shot(20)
        shot(460, spin=2)
    elif mode == "towers":
        click("s2"); adv(48); shot(20)
        shot(460, spin=1.5)
    elif mode == "reservoir":
        for _ in range(60):
            if ev("(()=>{const l=document.getElementById('loading'); return !l || l.style.display==='none' || l.hidden || getComputedStyle(l).display==='none' || getComputedStyle(l).opacity==='0';})()"): break
            time.sleep(1); adv(2)
        click("btnSurvey"); adv(24); shot(40, spin=1.5)
        click("btnFill"); shot(330, spin=1.5)
        shot(40)
    elif mode == "fluid":
        click("btnCavity"); time.sleep(0.5)
        ev("(()=>{const b=document.getElementById('btnPlay'); if(b && /play/i.test(b.textContent)) b.click();})()")
        adv(72); shot(150)
        click("btnCyl"); time.sleep(0.5)
        ev("(()=>{const b=document.getElementById('btnPlay'); if(b && /play/i.test(b.textContent)) b.click();})()")
        for _ in range(20): adv(24)
        shot(300)
    print("frames", n)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(fr / "f%05d.png"), "-vf", "scale=1920:-2",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
finally:
    chk.kill_chrome(chrome); shutil.rmtree(tmp, ignore_errors=True); srv.shutdown()
