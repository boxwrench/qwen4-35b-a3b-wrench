#!/usr/bin/env python3
"""Add the in-browser "Download GIF" button (docs/assets/live-evidence/gif-export.js) to every meme loop page that has
the caption editor. MEME_GIF carries the shape of the site video, so the GIF keeps the original framing whatever the
window shape. Idempotent; stage-more-memes.py runs it after staging. Usage: add-gif-export.py [slug ...]"""
import json, re, subprocess, sys
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "docs"; LIVE = D / "assets/live-evidence"
only = set(sys.argv[1:]); n = 0
for page in sorted(LIVE.glob("more-*/index.html")):
    slug = page.parent.name[5:]
    if only and slug not in only: continue
    if not (page.parent / "caption.js").is_file(): continue   # pages without caption.js have no caption to put in the GIF
    vid = D / "assets/memes/more" / slug / "video.mp4"
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(vid)],
                        capture_output=True, text=True).stdout.strip().split(",") if vid.is_file() else []
    shape = f'<script>window.MEME_GIF={json.dumps({"w": int(wh[0]), "h": int(wh[1])}, separators=(",", ":"))}</script>' if len(wh) == 2 else ""
    tag = f'<!-- gif-export -->{shape}<script src="../gif-export.js"></script>'
    h = page.read_text(encoding="utf-8")
    h = re.sub(r"<!-- gif-export -->.*?<script src=\"\.\./gif-export\.js\"></script>", "", h, flags=re.S)
    h = h.replace("</body>", tag + "</body>", 1) if "</body>" in h else h + tag
    page.write_text(h, encoding="utf-8"); n += 1
print("gif export on", n, "pages")
