---
name: meme-gif-maker
description: Turn a GIF or video clip into a three.js meme page, with optional MP4/GIF export and custom caption text. Use when asked to recreate a clip as a real-time editable meme.
---

# Meme GIF maker

Work in the requested output folder. Commands below use `$SKILL` for the absolute path of the directory that holds this SKILL.md (set it first, e.g. `SKILL=/path/to/meme-gif-maker`). Python 3, Pillow, ffmpeg, ffprobe and Chrome are required. Run long commands under a timeout.

1. Extract the supplied clip and inspect the numbered `source/contact.png` and `source/info.json` (and individual frames as needed):
   ```sh
   timeout 120s python3 "$SKILL/scripts/extract.py" INPUT source
   ```
2. Write a short beat sheet in `README.md`: loop duration, framing, subjects, key poses and times, and how motion loops. Match motion, staging and timing first; then refine faces and props.
   The source frames are reference only. Never show them, the GIF or the video in the page (no image planes, textures or flipbooks of the clip) and do not ship them with the page: rebuild the scene with your own three.js geometry, materials and animation, a stylised homage that reproduces the motion and timing. Keep `source/` out of the deliverables.
3. Copy `$SKILL/assets/template.html` to `index.html`, `$SKILL/assets/caption.js` to `caption.js`, and, if absent, `$SKILL/assets/vendor/three.module.min.js` to `vendor/three.module.min.js`, along with `$SKILL/assets/vendor/LICENSE.txt`. Build the scene locally from the reference. Keep all assets local; use the import map to load three.js from `./vendor/`, with no network access. Include `caption.js` and set `window.MEME_DEFAULTS` for any default captions.
4. The page must expose `window.__loop = {duration, seek(t)}`. Duration is in seconds and within 5% of the source clip. `seek(t)` deterministically pauses playback and renders that exact time immediately. The normal page animates in real time until seeking. Support viewport resizing and CPU-only headless Chrome (SwiftShader).
   When the joke is in a face (blinks, glances, a smirk), give the face its own rig (upper and lower eyelids, brows, pupils, mouth corners, jaw) and key it to the frames where each small movement happens.
5. Render your page at six matched moments beside the source frames (`source/frames/fNNN.png`) and do up to three targeted passes, one issue at a time (timing first, then pose and expression, then props and colour). Run the self-check, inspect the page and fix discrepancies:
   ```sh
   timeout 120s python3 "$SKILL/scripts/check.py" .
   ```
6. Export early: as soon as the self-check passes, render the requested outputs once, so they exist even if time runs out; then refine and re-render. Render only the requested outputs. Pass requested captions with `--top` and `--bottom`; omit them to use defaults. `--label` adds an optional corner label. For example:
   ```sh
   timeout 300s python3 "$SKILL/scripts/render.py" . --mp4 meme.mp4 --gif meme.gif --top 'TOP TEXT' --bottom 'BOTTOM TEXT'
   ```
   Remove an output flag when that format is not requested. Inspect exported frames and timing. The viewer can edit captions with the page's Caption button; the URL preserves the text. Document this in `README.md`.

Deliver `index.html`, `README.md`, local dependencies, and the requested `meme.mp4` and/or `meme.gif`.
