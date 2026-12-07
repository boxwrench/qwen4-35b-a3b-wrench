#!/usr/bin/env python3
"""Rebuild the meme pack as several zips (owner 2026-12-07: split it up), each under GitHub's 50 MB warning:
docs/assets/memes/qwen-meme-pack-1.zip holds the 16 Radiance GIFs (01-16); the owner's later picks (stage-more-memes.py,
how != rad) follow as 17+, packed in order into parts of at most CAP bytes. Every zip carries the full README.txt.
Neutral names, prompts in README.txt, originals never included or named. Sources: results/meme-pack-src/ (gitignored)."""
import io, json, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"; M = D / "assets/memes"; RAD = R / "results/meme-pack-src/rad"
CAP = 40_000_000
rad = {p.name: p.read_bytes() for p in sorted(RAD.glob("qwen-meme-*.gif"))}
assert len(rad) == 16, len(rad)
# owner 2026-12-06: no meme text on chat GIFs; 06 (fire puppet) re-rendered with its caption hidden; 12 redone with the skill
OVERRIDE = {"qwen-meme-06.gif": "results/meme-pack-src/fine-notext.gif", "qwen-meme-12.gif": "results/meme-pack-src/squint.gif"}
rad.update({n: (R / f).read_bytes() for n, f in OVERRIDE.items()})
lines = (RAD / "lines.txt").read_text().splitlines()
lines = [l + " (redone with the meme skill)" if l.startswith("qwen-meme-12.gif") and "redone" not in l else l for l in lines]
more = [(k, m) for k, m in json.loads((M / "more/manifest.json").read_text()).items() if m["how"] != "rad"]
later = {}
for i, (k, m) in enumerate(more, len(rad) + 1):
    n = f"qwen-meme-{i:02d}.gif"; later[n] = (R / m["gif"]).read_bytes(); lines.append(f"{n}  {m['scene']}")
parts = [rad]; cur = {}
for n, b in later.items():
    if cur and sum(map(len, cur.values())) + len(b) > CAP: parts.append(cur); cur = {}
    cur[n] = b
if cur: parts.append(cur)
total = len(rad) + len(later); nb = sum(1 for _, m in more if m["how"] == "bench")
rng = lambda p: f"{min(p)[10:12]}-{max(p)[10:12]}"
head = f"""Qwen meme pack: {total} reaction-GIF homages made by Qwen4-35B-A3B, in {len(parts)} zips
({", ".join(f"part {i}: {rng(p)}" for i, p in enumerate(parts, 1))})

Each one is a real-time three.js loop that Qwen4-35B-A3B (3B active parameters) built after studying a famous reaction
GIF frame by frame. 01-{len(rad):02d}: unattended on two AMD Radeon R9700s from the frames plus one neutral sentence.
{len(rad) + 1:02d}-{len(rad) + nb:02d}: the same brief on an AMD Strix Halo mini PC. {len(rad) + nb + 1:02d}-{total:02d}: made with the meme-gif-maker skill from a
chat message, some with a follow-up fix (on either machine). The originals are not included. Below is the scene for each.
Loops are about 600 px on the longer side, labelled in the corner. Use them freely in chat.

More, and how to use the skill: https://boxwrench.github.io/qwen4-35b-a3b-wrench/memes.html
"""
readme = head + "\n" + "\n".join(lines) + "\n"
for old in M.glob("qwen-meme-pack*.zip"): old.unlink()
info = []
for i, p in enumerate(parts, 1):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for n, b in p.items(): z.writestr(n, b)
        z.writestr("README.txt", readme)
    Z = M / f"qwen-meme-pack-{i}.zip"; Z.write_bytes(buf.getvalue())
    info.append({"file": Z.name, "range": rng(p), "count": len(p), "mb": round(Z.stat().st_size / 1e6, 1)})
    print("wrote", Z.name, rng(p), len(p), "GIFs,", info[-1]["mb"], "MB")
(M / "packs.json").write_text(json.dumps({"total": total, "parts": info}, indent=1))
