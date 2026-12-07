#!/usr/bin/env python3
"""Rebuild docs/assets/memes/qwen-meme-pack.zip: the 16 Radiance GIFs already in it keep their numbers (01-16) and the
owner's picks from the second machine (stage-more-memes.py, how != rad) follow as 17+. Neutral names, prompts in
README.txt, originals never included or named."""
import io, json, zipfile
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "docs"; Z = D / "assets/memes/qwen-meme-pack.zip"
old = zipfile.ZipFile(io.BytesIO(Z.read_bytes()))
RAD_N = 16   # the Radiance GIFs; anything after them is rebuilt from the manifest
rad = {n: old.read(n) for n in sorted(old.namelist()) if n.endswith(".gif")}
rad = dict(list(rad.items())[:RAD_N])
# owner 2026-12-06: no meme text on chat GIFs; 06 (fire puppet) had its caption drawn on the page, re-rendered with it hidden
OVERRIDE = {"qwen-meme-06.gif": "results/meme-pack-src/fine-notext.gif", "qwen-meme-12.gif": "results/meme-pack-src/squint.gif"}   # 12: meme-skill redo (2026-12-07)
rad.update({n: (D.parent / f).read_bytes() for n, f in OVERRIDE.items()})
lines = [l for l in old.read("README.txt").decode().splitlines() if l.startswith("qwen-meme-")][:len(rad)]
lines = [l if not l.startswith("qwen-meme-12.gif") or "redone" in l else l + " (redone with the meme skill)" for l in lines]
more = [(k, m) for k, m in json.loads((D / "assets/memes/more/manifest.json").read_text()).items() if m["how"] != "rad"]
total = len(rad) + len(more)
nb = sum(1 for _, m in more if m["how"] == "bench")
head = f"""Qwen meme pack: {total} reaction-GIF homages made by Qwen4-35B-A3B

Each one is a real-time three.js loop that Qwen4-35B-A3B (3B active parameters) built after studying a famous reaction
GIF frame by frame. 01-{len(rad):02d}: unattended on two AMD Radeon R9700s from the frames plus one neutral sentence.
{len(rad) + 1:02d}-{len(rad) + nb:02d}: the same brief on an AMD Strix Halo mini PC. {len(rad) + nb + 1:02d}-{total:02d}: made with the meme-gif-maker skill from a
chat message, two with a follow-up fix (on either machine). The originals are not included. Below is the scene for each.
Loops are about 600 px on the longer side, labelled in the corner. Use them freely in chat.

More, and how to use the skill: https://boxwrench.github.io/qwen4-35b-a3b-wrench/memes.html
"""
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
    for n, b in rad.items(): z.writestr(n, b)
    for i, (k, m) in enumerate(more, len(rad) + 1):
        n = f"qwen-meme-{i:02d}.gif"; z.writestr(n, (D.parent / m["gif"]).read_bytes()); lines.append(f"{n}  {m['scene']}")
    z.writestr("README.txt", head + "\n" + "\n".join(lines) + "\n")
Z.write_bytes(buf.getvalue()); print("wrote", Z.name, total, "GIFs,", round(Z.stat().st_size / 1e6, 1), "MB")
