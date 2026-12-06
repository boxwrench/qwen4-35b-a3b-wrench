#!/usr/bin/env python3
"""Turn a GIF or video clip into reference frames for study.
  python3 extract.py <clip.gif|clip.mp4|...> [out_dir=source] [--max-frames 120] [--max-fps 15]
Writes out_dir/frames/f001.png ..., out_dir/contact.png (numbered contact sheet with timestamps) and out_dir/info.json
{frames, duration_s, fps, frame_durations_ms, width, height, source}. GIFs keep their own frame timing; videos are
sampled at up to --max-fps. Long clips are thinned to --max-frames evenly spaced frames (timing kept in info.json)."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("out", nargs="?", default="source")
ap.add_argument("--max-frames", type=int, default=120); ap.add_argument("--max-fps", type=float, default=15)
a = ap.parse_args()
if a.max_frames < 2 or a.max_fps <= 0: ap.error("--max-frames must be at least 2 and --max-fps positive")
clip, out = Path(a.clip), Path(a.out); fdir = out / "frames"
if fdir.exists(): shutil.rmtree(fdir)
fdir.mkdir(parents=True)
frames, durs = [], []
try:
    im = Image.open(clip)
    is_gif = getattr(im, "is_animated", False) and im.format == "GIF"
except Exception:
    is_gif = False
if is_gif:
    for i in range(im.n_frames):
        im.seek(i); durs.append(im.info.get("duration", 100) or 100); frames.append(im.convert("RGB"))
else:   # any video ffmpeg can read
    tmp = Path(tempfile.mkdtemp(prefix="extract-"))
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                            "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip()
    try:
        n, d = probe.split("/"); src_fps = float(n) / float(d)
    except Exception:
        src_fps = 25.0
    fps = min(src_fps, a.max_fps)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", f"fps={fps}", str(tmp / "f%04d.png")], check=True)
    for p in sorted(tmp.glob("f*.png")):
        frames.append(Image.open(p).convert("RGB")); durs.append(round(1000 / fps))
    shutil.rmtree(tmp, ignore_errors=True)
if not frames:
    sys.exit("no frames read from " + str(clip))
if len(frames) > a.max_frames:   # thin evenly, merging the dropped frames' time into the kept ones
    keep = [round(i * (len(frames) - 1) / (a.max_frames - 1)) for i in range(a.max_frames)]
    nd = [sum(durs[keep[i]:(keep[i + 1] if i + 1 < len(keep) else len(durs))]) for i in range(len(keep))]
    frames, durs = [frames[k] for k in keep], nd
for i, f in enumerate(frames):
    f.save(fdir / f"f{i + 1:03d}.png")
w, h = frames[0].size; D = sum(durs) / 1000
cols = 8; tw = 200; th = max(1, int(tw * h / w)); rows = (len(frames) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 16)), (20, 20, 20)); dr = ImageDraw.Draw(sheet); t = 0
for i, f in enumerate(frames):
    x, y = (i % cols) * tw, (i // cols) * (th + 16)
    sheet.paste(f.resize((tw, th)), (x, y)); dr.text((x + 4, y + th + 2), f"f{i + 1:03d} {t / 1000:.2f}s", fill=(230, 230, 230)); t += durs[i]
sheet.save(out / "contact.png")
info = {"frames": len(frames), "duration_s": round(D, 3), "fps": round(len(frames) / D, 2), "frame_durations_ms": durs,
        "width": w, "height": h, "source": clip.name}
(out / "info.json").write_text(json.dumps(info, indent=2))
print(json.dumps({k: v for k, v in info.items() if k != "frame_durations_ms"}))
