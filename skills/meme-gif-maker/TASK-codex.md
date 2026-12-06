# Task: finish and prove the `meme-gif-maker` agent skill

You are working in this folder (the skill root). Finish an Agent Skill that a local coding model (Qwen4-35B-A3B, running in the
pi or DSH harness) will load from `.agents/skills/meme-gif-maker/` inside its work folder. Given a GIF or a video clip, the model
uses the skill to rebuild the clip as a real-time three.js page, then exports an optional MP4 and an optional GIF, with optional
custom meme captions (top and bottom text) that viewers can also edit on the live page.

## What already exists (written but untested; fix anything that is wrong)

- `scripts/_chrome.py`: stdlib-only headless-Chrome driver (WebSocket + CDP client, launcher, static file server).
- `scripts/extract.py`: GIF or video to `source/frames/f001.png...`, `source/contact.png`, `source/info.json`.
- `scripts/render.py`: records a page's `window.__loop` frame by frame (exact seeks at 30 fps), writes MP4 and/or GIF; captions go
  to the page as `?top=&bottom=`, `?clean=1` hides the caption editor; `--label` burns a small corner label; auto-sizes the
  recording window to a fixed-size canvas.
- `assets/caption.js`: classic meme captions (white, black outline, upper case, shrink to fit two lines) plus a viewer caption
  editor that keeps the text in the URL; `window.__meme.set/get`.

## What to add

1. `SKILL.md` following the Agent Skills spec (frontmatter `name: meme-gif-maker` and a routing `description` saying what it does
   and when to use it: "turn a GIF or video clip into a three.js meme page, with optional MP4/GIF export and custom caption
   text"). The body is the workflow the model follows, with commands relative to the skill directory:
   extract frames and study `source/contact.png`; write a short beat sheet; build `index.html` from the template; match
   motion, staging and timing first, then faces and props; run the self-check; render the requested outputs with the
   requested captions; deliver `index.html`, `README.md` (beat sheet, how to change the caption), and the requested
   `meme.mp4` / `meme.gif`. State the page contract plainly: `window.__loop = {duration, seek(t)}`, deterministic,
   seek pauses and renders at once, loop length within 5% of the clip, no network, three.js from `./vendor`
   (import map), CPU-only headless rendering, and `caption.js` included so captions work. Keep it concise (under ~120 lines).
2. `assets/template.html`: a minimal, working three.js r160 starter that meets that contract (import map to
   `./vendor/three.module.min.js`, a scene, a deterministic `seek(t)`, an animation loop that plays when not seeking, resize
   handling) and includes `caption.js` with `window.MEME_DEFAULTS`. Bundle three.js so the skill works anywhere: copy
   `/home/boxwrench/models/inkling-2-mini-3d-coder/benchmarks/quality/vendor/three.module.min.js` to
   `assets/vendor/three.module.min.js` with its MIT license note, and have SKILL.md say to copy it into `./vendor/` if the work
   folder has none.
3. `scripts/check.py`: a self-check the model runs on its page: loads in headless Chrome with no console errors;
   `window.__loop` exists; duration within 5% of `source/info.json` if present; seeking the same time twice gives the same
   picture; at least 4 distinct pictures across 6 times in the loop; captions render (a picture with `?top=TEST&bottom=TEXT`
   differs from one with no captions); prints PASS/FAIL lines and exits non-zero on failure.

## Prove it end to end (required)

Use only synthetic test media you generate yourself (do not use any real meme or copyrighted clip, and do not read anything
under `/home/boxwrench/models/reference`):
- a short animated GIF made with PIL (for example a ball that bounces and squashes, 2 to 3 s), and
- a short MP4 made with ffmpeg (`testsrc2` or similar, 2 s).
For the GIF: run `extract.py`, build a small demo page from the template that recreates the bounce, run `check.py`, then
`render.py --mp4 --gif --top "WHEN THE BUILD PASSES" --bottom "ON THE FIRST TRY" --label "Qwen4-35B-A3B"`. Verify the outputs
yourself: MP4 duration matches the loop, the GIF loops and has the label, the captions appear in the frames (look at extracted
frames), and the page's caption editor works. For the MP4 clip, at least run `extract.py` and check `info.json`. Put the demo in
`examples/bounce/` (keep its outputs small) and remove any other scratch.

## Rules

- Stay inside this folder (and the system temp dir for scratch). Do not modify, commit or push anything elsewhere in the repo.
- Headless Chrome on the CPU only (`--disable-gpu`, SwiftShader); wrap every Chrome or long command in a timeout; never kill
  Chrome processes you did not start (other jobs use Chrome on this machine).
- No network access is needed. Python 3 with Pillow, ffmpeg and google-chrome are installed.
- Finish with `REPORT.md`: what you built, what you fixed in the existing scripts, the exact test commands and their results,
  and any limits.
