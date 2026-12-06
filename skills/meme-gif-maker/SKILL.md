---
name: meme-gif-maker
description: Turn a GIF or video clip into a real-time three.js homage of it (same staging, motion and comic timing, rebuilt with your own 3D characters), with an editable-caption web page and optional MP4/GIF exports with custom top/bottom text. Use whenever someone asks to make a meme, a 3D version, an animated version or a captioned version of a GIF or clip.
---

# Meme GIF maker

The goal is a 3D remake that reads as the same clip at a glance: same framing and camera distance, same composition,
same poses at the same moments, same palette and light, same comic timing. Built with your own geometry: the clip is
reference only. Doing it well takes 15 to 40 minutes of build, compare and fix; do not hand back after a first draft.

`SKILL` is the absolute path of the folder holding this file (set it first: `SKILL=/path/to/meme-gif-maker`). Python 3,
Pillow, ffmpeg and Chrome are installed. Wrap long commands in `timeout`. Do every step; the checks are how you see your work.

1. **Extract and study.** `timeout 120s python3 "$SKILL/scripts/extract.py" <clip> source`, then look at
   `source/contact.png` and several full-size frames (`source/frames/fNNN.png`).
2. **Beat sheet** in `README.md`: loop length (from `source/info.json`), camera framing (how much of the frame the subject
   fills, angle, lens feel), composition (what is where), palette and lighting, and a timestamped list of key poses,
   expressions and movements. Note what actually moves; do not invent motion the clip does not have.
3. **Build the page.** Copy `$SKILL/assets/template.html` to `index.html` and `$SKILL/assets/caption.js` to `caption.js`;
   if there is no `./vendor/three.module.min.js`, copy `$SKILL/assets/vendor/` to `./vendor/`. Rebuild the scene with your
   own three.js geometry, materials, lights and animation. Never show the clip in the page (no image planes, textures or
   flipbooks of its frames) and do not ship `source/` with it. Match the framing first: if the subject fills the frame in
   the clip, it fills the frame in yours.
   - Place the big shapes first: on one source frame, measure where the head outline, eyes, nose, mouth and ears sit
     (as fractions of the frame width and height) and how big they are, write the numbers in README, and put yours
     there. The overlay row of compare.png shows any feature that is off as a double image.
   - When the joke is in a face (blinks, glances, a grin, a squint), measure it quickly from the frames (eye opening,
     brow height, mouth width and corner lift, head turn per frame), build a face rig (upper and lower lids, brows, pupils,
     mouth corners, jaw) and key it to those frames.
   - Contract: `window.__loop = {duration, seek(t)}`, duration within 5% of the clip, `seek(t)` pauses and renders that
     exact moment at once, deterministic; plays in real time otherwise; resizes with the window; CPU-only headless Chrome;
     no network; include `caption.js` and put the requested text in `window.MEME_DEFAULTS = {top, bottom}`.
4. **Self-check:** `timeout 120s python3 "$SKILL/scripts/check.py" .` must pass.
5. **Export early:** render the requested outputs once now (step 8) so they exist even if time runs out.
6. **Compare:** `timeout 200s python3 "$SKILL/scripts/compare.py" . --n 6` (add `--zoom x,y,w,h`, fractions of the
   frame, for a face, e.g. `--zoom 0.15,0.2,0.7,0.45`), then open `compare.png` and look, starting with the overlay row (doubles mean misplaced features). Write down in README
   the three biggest differences, in this order of importance: framing and camera, feature placement and proportions,
   pose and head angle, timing, expression, composition and props, palette and light.
7. **Fix, one issue per pass, up to three passes:** fix the biggest difference, re-run compare.py, look at the new
   compare.png, confirm the difference shrank. Check the loop seam (first and last frames match). Stop after three passes.
8. **Render the outputs requested** (only those), with the requested captions:
   `timeout 400s python3 "$SKILL/scripts/render.py" . --mp4 meme.mp4 --gif meme.gif --top 'TOP TEXT' --bottom 'BOTTOM TEXT'`
   (`--label 'text'` adds a small corner label; the GIF is 600 px on its longer side, 15 fps). Look at one exported frame.
9. **Report honestly:** say what matches and what still differs, based on the final compare.png and an exported frame,
   not on what you intended. Mention that viewers can change the text with the page's Caption button and that the URL keeps
   it (`?top=...&bottom=...`).

Deliver `index.html`, `caption.js`, `vendor/`, `README.md` (beat sheet, differences and fixes, how to change the caption),
`compare.png`, and the requested `meme.mp4` and/or `meme.gif`.
