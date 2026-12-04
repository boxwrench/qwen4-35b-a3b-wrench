# Unobtrusive information overlay for videos and the page

Plain language for followers: every prompt and every variant shown is verbatim, nothing hidden. The overlay shows what was asked, what made it, and how long it took, without blocking the picture.

Two forms share the same fields: burnt into a video file, or as a small chip and panel on the page. Both never block the picture.

## What the overlay shows

- The prompt, verbatim, truncated to two lines in the video label (the panel shows it in full if it fits; the chip truncates with the line break).
- The model and engine (e.g. `Qwen4-35B-A3B-Q4_K_M.gguf` and `llama.cpp Vulkan`).
- The GPUs (e.g. `1x Radeon AI PRO R9700`).
- The generation speed: decode tok/s from the speed file (see below).
- The task times: wall time, model time, tool time, output tokens, and turn count.

Fields in `meta.json` (all are strings; missing becomes `"n/a"`, never invented):

| Key | Source | Meaning |
|-----|--------|---------|
| `label` | the run label you pass in | Run id, e.g. `q4-bl-t3-S4r-high` |
| `prompt` | `results/briefs/<label>.txt` if present, else the first paragraph of the run's `AGENTS.md`, else the first user message of the pi session | The brief text, verbatim |
| `model` | `--model` flag | Model file / id |
| `engine` | `--engine` flag | Runtime |
| `gpus` | `--gpus` flag | Which GPUs were used |
| `effort` | `results/runs/<label>/*/run.json` `effort` | Reasoning effort |
| `decode_tok_s` | `results/speed-*.json` or `results/depth-curve*.jsonl` | Decode speed; most relevant line (see Speed file) |
| `wall_s` | `run.json` `wall_s` | Wall time in seconds |
| `model_s` | sum of `assistant durationMs` / 1000 from `sessions/*.jsonl` | Model time |
| `tool_s` | sum of `toolResult durationMs` / 1000 from `sessions/*.jsonl` | Tool time |
| `tokens` | sum of `assistant usage.output` | Output tokens |
| `turns` | count of `assistant` messages | Turn count |
| `render` | `--render` flag | Renderer line, e.g. `Cycles CPU 1920x1080 16 samples` |
| `wording` | `--wording` flag or derived from the label (e.g. `S4r`) | The ladder id |
| `notes` | `--notes` flag | Free text |

`model_s`, `tool_s`, `tokens` and `turns` use the same definitions as the profile tool (`bench-suite-local/tools/run-profile.py`): model time is the sum of `assistant durationMs`, tool time is the sum of `toolResult durationMs`, output tokens is the sum of `usage.output`, and turns is the count of assistant messages.

### Speed file

`scripts/overlay-meta.py` looks for an optional `results/speed-*.json`; if none is found it falls back to the depth-curve jsonl (`results/depth-curve-qwen4.jsonl`, `results/depth-curve-radiance.jsonl`, `results/depth-curve-inkling.jsonl`). It takes the decode tok/s from the most relevant line: the middle-depth line of the curve (files are ordered by depth), so the speed reflects the working context around 32–64K rather than the near-zero depth. You can point at a specific file with `--speed <file>`.

## Form 1 — burned into a copy of the video

Use this for clips shared elsewhere (no page needed).

```bash
scripts/overlay.sh <in.mp4> <meta.json> <out.mp4> [--style corner|lower-third]
# Example (style as a single flag; the two-word form is also accepted):
scripts/overlay.sh shot.mp4 results/runs/q4-bl-t3-S4r-high/meta.json shot-overlay.mp4 --style corner
scripts/overlay.sh shot.mp4 results/runs/q4-bl-t3-S4r-high/meta.json shot-overlay.mp4 --style=lower-third
```

What it does:

- Draws a small semi-transparent label with `ffmpeg` `drawbox` and `drawtext`.
- Default style `corner`: bottom-left. `lower-third`: centred at the bottom. In both cases the full label is at most 24% of the width and 16% of the height, a 55% opaque dark box with small light text (14 px, 12 px for the chip), 3 to 5 short lines:
  1. The prompt, shown verbatim, truncated to two lines of 48 characters.
  2. The model and engine (`model | engine`).
  3. GPUs and speed (`GPUs: ... | speed: ... tok/s`).
  4. Times (`wall ...s | model ...s | tool ...s | tokens ... | turns ...`).
  5. (Only when the prompt needs two lines) the secondary prompt line is shown first, then the three info lines above. Every line is written to a temp file and passed as `textfile=` so quotes and colons in the prompt never break the filter. When the prompt is short the overlay is 4 lines; when it is long it is 5 lines.
- Fully visible for the first 6 seconds, then it shrinks to a one-line chip (just the run label and wall time, e.g. `q4-bl-t3-S4r-high | wall 4811s`) in the same corner for the rest of the video. The chip is enabled with `enable='gte(t,6)'` and the full label with `enable='between(t,0,6)'`.
- Keeps the audio stream (`-c:a copy`), encodes video with `libx264` `crf 18` and `yuv420p`. No audio change.
- Fonts: tries a short list of common font files (`DejaVuSans.ttf`, `LiberationSans-Regular.ttf`, `NotoSans-Regular.ttf`, `UbuntuSans-Regular.ttf`, `DejaVuSansCondensed.ttf`, `NotoSansCondensed-Regular.ttf`) and uses the first that exists; if none exists it falls back to ffmpeg's default font (`Sans`). The first file deletes its temp files on exit. No API key is ever printed or passed into ffmpeg.

Checked (only from help text, as required):

- `ffmpeg -hide_banner -filters` lists both `drawbox V->V "Draw a colored box on the input video."` and `drawtext V->V "Draw text on top of video frames using libfreetype library."`
- `ffmpeg -h filter=drawtext` lists `textfile`, `text`, `fontfile`, `font` (default `"Sans"`), `fontcolor`, `boxcolor`, `box`, `boxborderw`, `fontsize`, `x`, `y`, `boxw`, `boxh`, `line_spacing`, and ends with `This filter has support for timeline through the 'enable' option.` — so `enable='between(t,0,6)'` and `enable='gte(t,6)'` are the verified way to time the label.
- `ffmpeg -h filter=drawbox` lists `x`, `y`, `w`/`width`, `h`/`height`, `color`/`c`, `thickness`/`t`, `replace`, `box_source`, and the same `enable` timeline line.

## Form 2 — page overlay (chip and panel)

`docs/overlay.css` and `docs/overlay.js`. Self-contained, no external requests (the only fetch is the local `meta.json` named by `data-meta`).

For a `<video>` inside an element with class `ov` and a `data-meta` attribute pointing at a JSON file, `overlay.js` adds a small round **i** chip in the top-right corner of the video (not covering the native control bar at the bottom) which on hover, focus or click opens a translucent panel (at most 40% of the width, at most 40% of the height) with the same fields above. Escape or click outside closes it. The wrapper has `pointer-events: none` and only the chip and panel have `pointer-events: auto`, so the video stays playable and the picture is never blocked. The chip is a `<button>` with `aria-expanded` and `aria-label`, the panel has `role="region"` and `aria-label`, and the panel has its own close button. Light and dark mode are handled via the page's CSS variables plus `prefers-color-scheme`, and a phone-width media query (max 480px) makes the panel full-width-ish and readable.

### What to add to a card (do not edit `docs/index.html` by hand; the owner adds this)

Near the top of the page:

```html
<link rel="stylesheet" href="overlay.css">
```

Wrap each video that should carry the overlay:

```html
<div class="ov" data-meta="assets/qwen4/meta-bl.json">
  <video controls preload="metadata" poster="assets/qwen4/blender-high.jpg" playsinline
         aria-label="Blender dawn shot, high-effort run">
    <source src="assets/qwen4/blender-high.mp4" type="video/mp4">
  </video>
</div>
```

Add the script at the end of the body (or `defer` in the head):

```html
<script src="overlay.js" defer></script>
```

`data-meta` is the path to the `meta.json` built by `scripts/overlay-meta.py` (relative to the page). Copy or generate one `meta.json` per card and point each wrapper at its own file. The chip is added automatically; no other HTML is needed. If a card has two videos (e.g. a tour and a delivered shot) wrap each in its own `.ov` or share one `meta.json` if they came from the same run.

## Not-blocking rules

- Video label: at most 24% of the width and 16% of the height, bottom-left (corner) or bottom-centre (lower-third), dark and 55% opaque so the picture shows through. After 6 seconds only a one-line chip remains in the same corner.
- Page overlay: panel at most 40% of the width and 40% of the height, translucent with a backdrop blur, top-right (away from the control bar). The chip is 30 px, the panel scrolls if the fields overflow.
- No audio change, no video cropping, no blocking of controls or clicks anywhere except the chip and panel themselves.

## How to build meta.json

```bash
scripts/overlay-meta.py <run-label> --model "Qwen4-35B-A3B-Q4_K_M.gguf" \
  --engine "llama.cpp Vulkan" --gpus "1x R9700" \
  --render "Cycles CPU 1920x1080 16 samples" --wording S4r
# Writes results/runs/<label>/meta.json by default.
# Use --out <path> to write elsewhere, e.g. docs/assets/qwen4/meta-bl.json,
# and --speed <file> to name the speed file explicitly.
```

`overlay-meta.py` derives `wall_s`, `effort` from `run.json`, `model_s`/`tool_s`/`tokens`/`turns` from `sessions/*.jsonl`, `prompt` from `results/briefs/<label>.txt` or the run's `AGENTS.md`, and `decode_tok_s` from the speed file. Anything not present becomes `"n/a"`.

Example file: `results/overlay-example/meta.example.json` (label `example`, all values clearly marked `[sample]`; not a real run).

## What is unverified

- The exact pixel position and the most readable font size for `lower-third` at very small resolutions (e.g. 480p) will be tested by eye once videos are burnt. The script keeps the same 24%/16% box and the same font sizes for both styles; a narrower font may be needed at 480p.
- `decode_tok_s` picks the middle-depth line of the depth curve as the most representative speed for a run that mostly sits between 50K and 100K context. If you measured the server at a specific prompt length for this run, pass `--speed` with your own `speed-*.json` carrying `{"decode_tok_s": ...}`.
- `overlay.sh` was syntax-checked with `bash -n` and `overlay-meta.py` with `python3 -m py_compile`. No video was encoded and no `meta.json` was executed against a real run in this change; run `scripts/overlay-meta.py` once against a finished run and `scripts/overlay.sh` once against a short test clip to confirm the overlay is legible and does not block the picture.

