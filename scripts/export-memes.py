#!/usr/bin/env python3
"""Export meme homage runs for the site, homage only: Qwen's page, its score, a frame-accurate 3-loop video and the
neutral scene text it was given. Never exported: the reference frames (source/), compare.png (has reference frames),
README.md (discusses the frames). Usage: export-memes.py <label> <loop.mp4> <brief.md> ..."""
import os, re, shutil, subprocess, sys, json
R = "/home/boxwrench/models/qwen4-35b-a3b/results"
args = sys.argv[1:]
for i in range(0, len(args), 3):
    lab, loop, brief = args[i:i + 3]
    a = next(os.path.join(R, "runs", lab, d) for d in os.listdir(os.path.join(R, "runs", lab)) if os.path.isdir(os.path.join(R, "runs", lab, d)))
    e = os.path.join(R, "evidence", lab); os.makedirs(e, exist_ok=True)
    for f in ("run.json", "budget.log", "showcase_checker.log", "showcase_checks.json", "screenshot.png", "index.html"):
        if os.path.isfile(os.path.join(a, f)): shutil.copy2(os.path.join(a, f), e)
    h = open(os.path.join(e, "index.html")).read()
    assert "source/" not in h and "data:image" not in h, lab
    scene = re.search(r"^The scene: (.+?)\n\n", open(brief).read(), re.S | re.M).group(1).replace("\n", " ")
    open(os.path.join(e, "prompt.txt"), "w").write(scene + "\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "2", "-i", loop, "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(e, "video.mp4")], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "0.6", "-i", loop, "-frames:v", "1", "-q:v", "3", os.path.join(e, "video-poster.jpg")], check=True)
    print("exported", lab)
