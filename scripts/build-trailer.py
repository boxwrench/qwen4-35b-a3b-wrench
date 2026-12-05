#!/usr/bin/env python3
"""Showcase video for one run: a designed title card, the recording full-bleed, and an end card that says where to
play or see it. Cards are HTML (Space Grotesk + Inter) rendered in headless Chrome, joined with ffmpeg crossfades.
  scripts/build-trailer.py <config.json> <out.mp4>
config: {"video", "kicker", "title", "sub", "end_title", "end_sub", "end_url", "accent"?}"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time
C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
spec = importlib.util.spec_from_file_location("chk", os.path.expanduser("~/models/inkling-2-mini-3d-coder/bench-suite-local/lighthouse/check_lighthouse.py"))
chk = importlib.util.module_from_spec(spec); spec.loader.exec_module(chk)
W, H, FPS, CARD, X = 1920, 1080, 30, 3.0, 0.7
acc = C.get("accent", "#ff9d3c"); esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">'
CSS = f"<style>*{{margin:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#0b0d11;color:#eef0f3;font-family:Inter,sans-serif}}.w{{position:absolute;left:150px;right:150px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;gap:28px}}.k{{font:500 28px Inter;color:{acc}}}.t{{font:700 110px/1 'Space Grotesk';letter-spacing:-.03em;max-width:1100px;text-shadow:0 2px 24px rgba(0,0,0,.5)}}.s{{font:400 34px/1.4 Inter;color:#c3c9d2;max-width:900px}}.u{{font:600 34px Inter;color:{acc}}}</style>"
HEROIMG = ""
if C.get("hero"):
    hp = os.path.join(tempfile.gettempdir(), f"hero-{os.getpid()}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(C["hero"]["t"]), "-i", C["hero"].get("video", C["video"]), "-frames:v", "1", "-vf", ("crop=" + C["hero"]["crop"] + "," if C["hero"].get("crop") else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", hp], check=True)
    TOP = C["hero"].get("text") == "top"; SNOW = C["hero"].get("text") == "snow"
    grad = ("none" if SNOW else "linear-gradient(180deg,rgba(8,10,13,.9) 0%,rgba(8,10,13,.6) 38%,rgba(8,10,13,0) 66%)" if TOP
            else "linear-gradient(90deg,rgba(8,10,13,.92) 0%,rgba(8,10,13,.7) 40%,rgba(8,10,13,.1) 78%,rgba(8,10,13,0) 100%)")
    HEROIMG = f"<img src='file://{hp}' style='position:absolute;inset:0;width:100%;height:100%;object-fit:cover'><div style='position:absolute;inset:0;background:{grad}'></div>"
    if TOP: HEROIMG += "<style>.intro-w{justify-content:flex-start!important;padding-top:96px;gap:22px!important}</style>"
    if SNOW: HEROIMG += '<style>.snow-w{justify-content:flex-end!important;padding-bottom:64px;left:560px!important;right:80px!important;gap:10px!important}.snow-w .k{color:#b4460c!important}.snow-w .t, .snow-w div[style*="Space Grotesk"]{color:#14213d!important;text-shadow:none!important;font-size:84px!important}.snow-w .s, .snow-w div[style*="color:#c3c9d2"]{display:none!important}</style>'.replace("snow-w", "intro-w")
cards = {"intro": HEROIMG + f"<div class='w intro-w'><div class='k'>{esc(C['kicker'])}</div><div class='t'>{esc(C['title'])}</div><div class='s'>{esc(C['sub'])}</div></div>",
         "outro": f"<div class='w'><div class='t' style='font-size:92px'>{esc(C['end_title'])}</div><div class='u'>{esc(C['end_url'])}</div><div class='s'>{esc(C['end_sub'])}</div></div>"}
tmp = tempfile.mkdtemp(); chrome, ws = chk.launch_chrome(chk.find_chrome(), os.path.join(tmp, "p")); cdp = chk.CDP(ws)
try:
    t = cdp.send("Target.createTarget", {"url": "about:blank"}); s = cdp.send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
    for d in ("Page", "Runtime"): cdp.send(d + ".enable", {}, s)
    cdp.send("Emulation.setDeviceMetricsOverride", {"width": W, "height": H, "deviceScaleFactor": 1, "mobile": False}, s)
    for k, body in cards.items():
        f = os.path.join(tmp, k + ".html"); open(f, "w").write(f"<!doctype html><html><head><meta charset=utf-8>{FONTS}{CSS}</head><body>{body}</body></html>")
        cdp.send("Page.navigate", {"url": "file://" + f}, s, 30000); time.sleep(1.8)
        open(os.path.join(tmp, k + ".png"), "wb").write(chk.screenshot(cdp, s))
finally:
    chk.kill_chrome(chrome)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", C["video"]]).decode())
norm = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0b0d11,setsar=1,format=yuv420p"
f = (f"[0:v]{norm}[a];[1:v]{norm}[b];[2:v]{norm}[c];"
     f"[a][b]xfade=transition=fade:duration={X}:offset={CARD}[ab];"
     f"[ab][c]xfade=transition=fade:duration={X}:offset={CARD + dur - X}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{CARD + X}", "-i", f"{tmp}/intro.png", "-i", C["video"],
                "-loop", "1", "-t", f"{CARD + 1.5}", "-i", f"{tmp}/outro.png", "-filter_complex", f, "-map", "[o]",
                "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-movflags", "+faststart", "-an", OUT], check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(f"wrote {OUT} ({CARD + dur + CARD + 1.5 - X:.1f} s)")
