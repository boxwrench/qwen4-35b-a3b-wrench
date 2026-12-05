#!/usr/bin/env python3
"""Comparison video ("which would you pick?") with a designed presentation.
Titles, labels and frames are laid out as HTML (Space Grotesk + Inter) and rendered to transparent PNGs in headless
Chrome; the clips are composited underneath with ffmpeg. Sequence: title card, clips side by side with lettered labels,
then the clips dim under the question.
  scripts/build-compare-video.py <config.json> <out.mp4>
config: {"kicker", "title", "sub", "question", "note", "panels": [{"video", "label", "sub"}], "trim": seconds?}"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time
CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
spec = importlib.util.spec_from_file_location("chk", os.path.expanduser("~/models/inkling-2-mini-3d-coder/bench-suite-local/lighthouse/check_lighthouse.py"))
chk = importlib.util.module_from_spec(spec); spec.loader.exec_module(chk)
W, H, FPS, INTRO, OUTRO = 1920, 1080, 30, 2.4, 4.0
P = CFG["panels"]; n = len(P); M, G = 72, 36
COLS = CFG.get("cols", n); ROWS = -(-n // COLS); GRID = ROWS > 1
if GRID: G = 24
pw = (W - 2 * M - (COLS - 1) * G) // COLS; ph = pw * 9 // 16
TB = 64 + 30 + 74 + 46 + 40   # kicker, title, sub line, gap
body_h = ROWS * ph + (ROWS - 1) * G + (0 if GRID else 120)
top = max(TB, (H - (TB + body_h)) // 2 + TB)
rects = [(M + (i % COLS) * (pw + G), top + (i // COLS) * (ph + G), pw, ph) for i in range(n)]
LET = "ABCDEF"
dur = min(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p["video"]]).decode()) for p in P)
dur = min(dur, CFG.get("trim", dur))
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">'
BASE = f"""<style>*{{margin:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
body{{font-family:Inter,sans-serif;color:#eef0f3;position:relative}}
.k{{position:absolute;left:{M}px;top:{top - TB + 24}px;font:500 22px Inter;color:#9aa3af}}
.t{{position:absolute;left:{M}px;top:{top - TB + 58}px;font:700 58px/1.05 'Space Grotesk';letter-spacing:-.02em}}
.s{{position:absolute;left:{M}px;top:{top - TB + 134}px;font:400 25px/1.35 Inter;color:#a7afba;max-width:1500px}}
.lab{{position:absolute;display:flex;gap:16px;align-items:flex-start}}
.b{{flex:none;width:44px;height:44px;border-radius:50%;background:#ff9d3c;color:#14110d;font:700 24px/44px 'Space Grotesk';text-align:center}}
.l1{{font:600 30px/1.15 Inter}}.l2{{font:400 21px/1.35 Inter;color:#a7afba;margin-top:6px;max-width:{pw - 70}px}}
.u{{position:absolute;right:{M}px;bottom:44px;font:500 20px Inter;color:#7d8693}}
</style>"""


def page_html(kind):
    if kind == "bg":
        return f"<body style='background:#0b0d11'></body>"
    if kind == "frame":
        rr = lambda x, y, w, h, r=18: f"M{x + r},{y}H{x + w - r}A{r},{r} 0 0 1 {x + w},{y + r}V{y + h - r}A{r},{r} 0 0 1 {x + w - r},{y + h}H{x + r}A{r},{r} 0 0 1 {x},{y + h - r}V{y + r}A{r},{r} 0 0 1 {x + r},{y}Z"
        d = f"M0,0H{W}V{H}H0Z" + "".join(rr(*r) for r in rects)
        edges = "".join(f"<path d='{rr(*r)}' fill='none' stroke='rgba(255,255,255,.10)' stroke-width='1.5'/>" for r in rects)
        holes = f"<svg width='{W}' height='{H}' style='position:absolute;inset:0'><path d='{d}' fill='#0b0d11' fill-rule='evenodd'/>{edges}</svg>"
        if GRID:
            labs = "".join(f"<div class='lab' style='left:{x + 14}px;top:{y + h - 60}px;align-items:center;gap:12px;background:rgba(8,10,13,.72);border-radius:999px;padding:6px 18px 6px 6px'><div class='b' style='width:36px;height:36px;font-size:20px;line-height:36px'>{LET[i]}</div><div class='l1' style='font-size:24px'>{esc(P[i]['label'])}</div></div>" for i, (x, y, w, h) in enumerate(rects))
        else:
            labs = "".join(f"<div class='lab' style='left:{x}px;top:{y + h + 28}px;width:{w}px'><div class='b'>{LET[i]}</div><div><div class='l1'>{esc(P[i]['label'])}</div><div class='l2'>{esc(P[i].get('sub', ''))}</div></div></div>" for i, (x, y, w, h) in enumerate(rects))
        return f"<body>{holes}<div class='k'>{esc(CFG['kicker'])}</div><div class='t'>{esc(CFG['title'])}</div><div class='s'>{esc(CFG.get('line', CFG['sub']))}</div>{labs}<div class='u'>boxwrench.github.io/qwen4-35b-a3b-wrench</div></body>"
    if kind == "intro":
        top_ = bool(CFG.get("hero", {}).get("text") == "top"); snow = CFG.get("hero", {}).get("text") == "snow"
        grad = ("none" if snow else "linear-gradient(180deg,rgba(8,10,13,.9) 0%,rgba(8,10,13,.6) 38%,rgba(8,10,13,0) 66%)" if top_
                else "linear-gradient(90deg,rgba(8,10,13,.92) 0%,rgba(8,10,13,.72) 38%,rgba(8,10,13,.15) 75%,rgba(8,10,13,0) 100%)")
        hero = f"<img src='file://{HERO}' style='position:absolute;inset:0;width:100%;height:100%;object-fit:cover'><div style='position:absolute;inset:0;background:{grad}'></div>" if HERO else ""
        just = "justify-content:flex-start;padding-top:96px" if top_ else "justify-content:center"
        if snow: hero += '<style>.snow-w{justify-content:flex-end!important;padding-bottom:64px;left:560px!important;right:80px!important;gap:10px!important}.snow-w .k{color:#b4460c!important}.snow-w .t, .snow-w div[style*="Space Grotesk"]{color:#14213d!important;text-shadow:none!important;font-size:84px!important}.snow-w .s, .snow-w div[style*="color:#c3c9d2"]{display:none!important}</style>'
        return f"""<body style='background:#0b0d11'>{hero}<div style='position:absolute;left:{M + 40}px;right:{M + 40}px;top:0;bottom:0;display:flex;flex-direction:column;{just};gap:26px' class='{"snow-w" if snow else ""}'>
          <div style='font:500 26px Inter;color:#ff9d3c'>{esc(CFG['kicker'])}</div>
          <div style="font:700 96px/1.02 'Space Grotesk';letter-spacing:-.025em;max-width:1100px;text-shadow:0 2px 24px rgba(0,0,0,.5)">{esc(CFG['title'])}</div>
          <div style='font:400 32px/1.4 Inter;color:#c3c9d2;max-width:900px'>{esc(CFG['sub'])}</div></div></body>"""
    if kind == "outro":
        badges = "".join(f"<div class='b' style='width:84px;height:84px;font-size:44px;line-height:84px'>{LET[i]}</div>" for i in range(n))
        return f"""<body style='background:rgba(8,10,13,.94)'><div style='position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px;text-align:center'>
          <div style="font:700 92px/1.05 'Space Grotesk';letter-spacing:-.025em">{esc(CFG['question'])}</div>
          <div style='display:flex;gap:28px'>{badges}</div>
          <div style='font:400 28px/1.4 Inter;color:#b3bac4;max-width:1300px'>{esc(CFG['note'])}</div></div>
          <div class='u'>boxwrench.github.io/qwen4-35b-a3b-wrench</div></body>"""


tmp = tempfile.mkdtemp()
HERO = None
if CFG.get("hero"):
    HERO = os.path.join(tmp, "hero.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(CFG["hero"]["t"]), "-i", CFG["hero"]["video"], "-frames:v", "1", "-vf", ("crop=" + CFG["hero"]["crop"] + "," if CFG["hero"].get("crop") else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", HERO], check=True)
chrome, ws = chk.launch_chrome(chk.find_chrome(), os.path.join(tmp, "p")); cdp = chk.CDP(ws)
try:
    t = cdp.send("Target.createTarget", {"url": "about:blank"}); s = cdp.send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
    for d in ("Page", "Runtime"): cdp.send(d + ".enable", {}, s)
    cdp.send("Emulation.setDeviceMetricsOverride", {"width": W, "height": H, "deviceScaleFactor": 1, "mobile": False}, s)
    cdp.send("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}}, s)
    for k in ("bg", "frame", "intro", "outro"):
        f = os.path.join(tmp, k + ".html"); open(f, "w").write("<!doctype html><html><head><meta charset=utf-8>" + FONTS + BASE + "</head>" + page_html(k) + "</html>")
        cdp.send("Page.navigate", {"url": "file://" + f}, s, 30000); time.sleep(1.8)
        chk.evaluate(cdp, s, "document.fonts.ready.then(()=>1)"); time.sleep(0.4)
        open(os.path.join(tmp, k + ".png"), "wb").write(chk.screenshot(cdp, s))
finally:
    chk.kill_chrome(chrome)
# main: background, clips into the rects, frame/labels on top; question fades in over the last OUTRO seconds
ins = ["-loop", "1", "-t", f"{dur}", "-i", f"{tmp}/bg.png"]
for p in P: ins += ["-t", f"{dur}", "-i", p["video"]]
ins += ["-loop", "1", "-t", f"{dur}", "-i", f"{tmp}/frame.png", "-loop", "1", "-t", f"{dur}", "-i", f"{tmp}/outro.png"]
f = f"[0:v]fps={FPS},format=rgba[b0];"
for i, (x, y, w, h) in enumerate(rects):
    f += f"[{i + 1}:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[c{i}];[b{i}][c{i}]overlay={x}:{y}[b{i + 1}];"
f += f"[{n + 1}:v]fps={FPS},format=rgba[fr];[b{n}][fr]overlay=0:0[m];"
f += f"[{n + 2}:v]fps={FPS},format=rgba,fade=t=in:st={max(0, dur - OUTRO)}:d=0.7:alpha=1[q];[m][q]overlay=0:0,format=yuv420p[main]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f, "-map", "[main]", "-t", f"{dur}", "-c:v", "libx264", "-crf", "19", "-preset", "medium", f"{tmp}/main.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{INTRO + 0.6}", "-i", f"{tmp}/intro.png", "-i", f"{tmp}/main.mp4", "-filter_complex",
                f"[0:v]fps={FPS},format=yuv420p,setsar=1[a];[1:v]fps={FPS},format=yuv420p,setsar=1[b];[a][b]xfade=transition=fade:duration=0.6:offset={INTRO}[o]",
                "-map", "[o]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-movflags", "+faststart", "-an", OUT], check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(f"wrote {OUT} ({INTRO + dur:.1f} s)")
