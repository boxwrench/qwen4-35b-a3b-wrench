---
name: meme-gif-maker
description: Turn a GIF or video clip into a real-time three.js homage of it (same staging, motion and comic timing, rebuilt with your own 3D characters), with an editable-caption web page and optional MP4/GIF exports with custom top/bottom text. Use whenever someone asks to make a meme, a 3D version, an animated version or a captioned version of a GIF or clip.
---

# Meme GIF maker

The goal is a 3D remake that reads as the same clip at a glance: same framing and camera distance, same composition,
same poses at the same moments, same palette and light, same comic timing. Built with your own geometry: the clip is
reference only. Doing it well takes 20 to 45 minutes, most of it in the close-up loop (step 6); do not hand back after a first draft.

`SKILL` is the absolute path of the folder holding this file (set it first: `SKILL=/path/to/meme-gif-maker`). Python 3,
Pillow, ffmpeg and Chrome are installed. Wrap long commands in `timeout`. Do every step; the checks are how you see your work.

1. **Extract and study.** `timeout 120s python3 "$SKILL/scripts/extract.py" <clip> source`, then look at
   `source/contact.png` and several full-size frames (`source/frames/fNNN.png`).
2. **Describe it, then beat sheet.** First write, at the top of `README.md`, a short paragraph describing the clip as if
   for someone who cannot see it: who or what the subject is, the distinctive shapes that make it recognisable (head
   shape, ears, hair, brows, eyes, nose, mouth, clothes), the expression in plain words (e.g. "sly, heavy-lidded eyes
   and a slow one-sided grin"), the setting and the light. This paragraph is your design spec: build from it and check
   every render against it. Then the beat sheet: loop length (from `source/info.json`), camera framing (how much of the frame the subject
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
5b. **Measure the framing before anything else** (this is the error that survives everything else):
   `timeout 200s python3 "$SKILL/scripts/compare.py" . --n 3 --grid --out frame.png`, open frame.png and, reading the
   gridlines, write a small table in README for the source and for your page: top of the head (y), chin (y), where the
   body leaves the frame or the lowest visible point (y), the subject's left and right edges (x), and two landmarks of
   the set (for example a door edge or a shelf). Change the camera (distance or field of view first, then where it
   aims) until every number is within 0.05 of the source. Re-measure after any camera change and again before exporting.
6. **Close-up loop (most of the work, about ten rounds):** after every edit render two telling moments large beside the
   source, `timeout 120s python3 "$SKILL/scripts/compare.py" . --times 0,T --height 720 --out look.png` (T = the key
   moment from your beat sheet), open look.png, name the single most visible flaw and fix only that. Typical flaws, in
   the order successful runs fixed them: camera inside or too far from the subject; parts floating or detached (lips,
   ears, brows not attached to the head); eyes sunken, bulging or the wrong size; expression wrong for the beat (say it
   in words, e.g. "sly, narrowed eyes, one-sided smirk", and check the render against the words); exposure and colour.
   Keep going until the close-up reads right, then move on.
7. **Full compare, then up to three framing and timing passes:** `timeout 200s python3 "$SKILL/scripts/compare.py" . --n 6`
   (add `--zoom x,y,w,h` for a face), open compare.png and start with the overlay row: doubles mean misplaced features
   or wrong framing. Write the three biggest differences in README (framing and camera, feature placement, pose and head
   angle, timing, expression, composition, palette), fix one per pass, re-run, confirm it shrank. Check the loop seam
   (first and last frames match).
8. **Render the outputs requested** (only those), with the requested captions:
   `timeout 400s python3 "$SKILL/scripts/render.py" . --mp4 meme.mp4 --gif meme.gif --top 'TOP TEXT' --bottom 'BOTTOM TEXT'`
   (`--label 'text'` adds a small corner label; the GIF is 600 px on its longer side, 15 fps). Look at one exported frame.
9. **Report honestly:** say what matches and what still differs, based on the final compare.png and an exported frame,
   not on what you intended. Mention that viewers can change the text with the page's Caption button and that the URL keeps
   it (`?top=...&bottom=...`).

Deliver `index.html`, `caption.js`, `vendor/`, `README.md` (beat sheet, differences and fixes, how to change the caption),
`compare.png`, and the requested `meme.mp4` and/or `meme.gif`.
