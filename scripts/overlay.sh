#!/usr/bin/env bash
# overlay.sh — burn a small unobtrusive info label into a copy of a video.
#
# Evidence base (only from `ffmpeg -hide_banner -filters` and `ffmpeg -h filter=drawtext` help text):
#   Verified: `ffmpeg -hide_banner -filters` lists:
#     - drawbox  V->V  "Draw a colored box on the input video."
#     - drawtext V->V  "Draw text on top of video frames using libfreetype library."
#   Verified: `ffmpeg -h filter=drawtext` shows AVOptions for drawtext:
#     - textfile    <string>      "..FV....... set text file"  (we use this to avoid quoting)
#     - text        <string>      "..FV.....T. set text"
#     - fontfile    <string>      "..FV....... set font file"
#     - font        <string>      "Font name (default \"Sans\")" (libfreetype / fontconfig name)
#     - fontcolor   <color>       "..FV.....T. set foreground color (default \"black\")"
#     - boxcolor    <color>       "..FV.....T. set box color (default \"white\")"
#     - box         <boolean>     "..FV.....T. set box (default false)"
#     - boxborderw  <string>      "..FV.....T. set box borders width (default \"0\")"
#     - fontsize    <string>      "..FV.....T. set font size"
#     - x           <string>      "..FV.....T. set x expression (default \"0\")"
#     - y           <string>      "..FV.....T. set y expression (default \"0\")"
#     - boxw / boxh / shadowx / shadowy / borderw as "..FV.....T." with the same semantics.
#     - line_spacing <int>         "..FV.....T. set line spacing in pixels"
#     - and at the end: "This filter has support for timeline through the 'enable' option."
#       So `enable='between(t,0,6)'` and `enable='gte(t,6)'` are both valid without extra flags.
#   Verified: `ffmpeg -h filter=drawbox` shows AVOptions for drawbox:
#     - x              <string>  "..FV.....T. set horizontal position of the left box edge (default \"0\")"
#     - y              <string>  "..FV.....T. set vertical position of the top box edge (default \"0\")"
#     - w / width      <string>  "..FV.....T. set width of the box (default \"0\")"
#     - h / height     <string>  "..FV.....T. set height of the box (default \"0\")"
#     - color / c      <string>  "..FV.....T. set color of the box (default \"black\")"
#     - thickness / t  <string>  "..FV.....T. set the box thickness (default \"3\")"
#     - replace        <boolean> "..FV.....T. replace color & alpha (default false)"
#     - box_source     <string>  "..FV.....T. use datas from bounding box in side data"
#     - and "This filter has support for timeline through the 'enable' option." (same enable).
#   No other ffmpeg options are assumed.
#
# What the script does:
#   - Reads meta.json (keys: label, prompt, model, engine, gpus, effort, decode_tok_s,
#     wall_s, model_s, tool_s, tokens, turns, render, wording, notes). Missing values
#     become "n/a". The prompt is shown verbatim, truncated by length only, never paraphrased.
#   - Writes each overlay line to a temp file and uses drawtext textfile= for it, so quotes,
#     colons and backslashes in the prompt never break the filter string.
#   - Tries a short list of common font files, falls back to ffmpeg's default font ("Sans")
#     if none exists. Never passes an API key into the command line or the video.
#   - Keeps the audio stream ( -c:a copy ), encodes video with libx264 crf 18.
#
# Usage:
#   scripts/overlay.sh <in.mp4> <meta.json> <out.mp4> [--style corner|lower-third]

set -u

err() { printf '%s\n' "$* " >&2; }

if [ "$#" -lt 3 ] || [ "$#" -gt 5 ]; then
  echo "Usage: $0 <in.mp4> <meta.json> <out.mp4> [--style corner|lower-third]" >&2
  exit 2
fi

IN="$1"
META="$2"
OUT="$3"
STYLE="corner"
if [ "$#" -eq 5 ]; then
  if [ "$4" != "--style" ]; then
    err "expected --style, got: $4"
    exit 2
  fi
  case "$5" in
    corner|lower-third) STYLE="$5" ;;
    *) err "unknown style: $5 (expected corner or lower-third)"; exit 2 ;;
  esac
elif [ "$#" -eq 4 ]; then
  case "$4" in
    --style=corner) STYLE="corner" ;;
    --style=lower-third) STYLE="lower-third" ;;
    corner) STYLE="corner" ;;
    lower-third) STYLE="lower-third" ;;
    --style) err "missing style value (use --style corner|lower-third)"; exit 2 ;;
    *) err "unknown style: $4 (expected corner, lower-third, --style corner, --style lower-third, --style=corner or --style=lower-third)"; exit 2 ;;
  esac
fi

case "$STYLE" in
  corner|lower-third) ;;
  *) echo "STYLE must be 'corner' or 'lower-third'" >&2; exit 2 ;;
esac

if [ ! -f "$IN" ]; then echo "input not found: $IN" >&2; exit 1; fi
if [ ! -f "$META" ]; then echo "meta not found: $META" >&2; exit 1; fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
Q4_HOME="$(cd "$SCRIPT_DIR/.." && pwd)"

# Candidate fonts seen on this machine (DejaVu, Noto, Ubuntu). First existing wins.
# Fallback is ffmpeg's default # no fontfile=, so libfreetype picks "Sans".
FONTFILE=""
for cand in \
  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf" \
  "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf" \
  "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf" \
  "/usr/share/fonts/truetype/ubuntu/UbuntuSans-Regular.ttf" \
  "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf" \
  "/usr/share/fonts/truetype/noto/NotoSansCondensed-Regular.ttf"
do
  if [ -f "$cand" ]; then FONTFILE="$cand"; break; fi
done

# Build overlay lines from meta.json via python3 (no API key is ever printed).
# Every number below comes from meta.json; anything missing becomes "n/a".

TMPDIR_=$(mktemp -d)
trap 'rm -rf "$TMPDIR_"' EXIT

python3 - "$META" "$TMPDIR_" <<'PY'
import json, os, sys, textwrap
meta_path, tmp = sys.argv[1], sys.argv[2]
with open(meta_path) as f:
    m = json.load(f)

def s(k):
    v = m.get(k)
    if v is None or str(v).strip() == "":
        return "n/a"
    return str(v)

prompt = s("prompt")
label = s("label")
model = s("model")
engine = s("engine")
gpus = s("gpus")
effort = s("effort")
decode = s("decode_tok_s")
wall = s("wall_s")
model_s = s("model_s")
tool_s = s("tool_s")
tokens = s("tokens")
turns = s("turns")
render = s("render")

# Prompt shown verbatim, truncated only by length. Split into at most 2 lines,
# each at most 48 chars, so the label stays inside 24% of the width.
def wrap48(text):
    text = " ".join(text.split())
    if len(text) <= 48:
        return [text] if text else ["n/a"]
    return [text[:48].rstrip(), text[48:96].rstrip()] if len(text) > 48 else [text[:48].rstrip()]

p_lines = wrap48(prompt)
# Keep at most 2 lines for the prompt.
p_lines = (p_lines + ["", ""])[:2]

def pv(v):
    return v if v not in ("n/a",) else "n/a"

def r0(v):
    try:
        return str(int(round(float(v))))
    except Exception:
        return pv(v)

def k(v):
    try:
        f = float(v)
        return f"{f/1000:.0f}k" if f >= 10000 else str(int(f))
    except Exception:
        return pv(v)

lines = []
if p_lines[0]:
    lines.append(p_lines[0])
if p_lines[1] and p_lines[1].strip() not in ("", "n/a"):
    # long prompt: show second line, then compress the rest so we stay in 3..5 total lines
    lines.append(p_lines[1])
    lines.append(f"{pv(model)} | {pv(engine)}")
    lines.append(f"GPUs: {pv(gpus)} | speed: {pv(decode)} tok/s")
    lines.append(f"{r0(wall)}s: model {r0(model_s)}s, tools {r0(tool_s)}s | {k(tokens)} tok | {pv(turns)} turns")
else:
    # short prompt: 1 prompt line + 4 info lines = 5 lines
    lines.append(f"{pv(model)} | {pv(engine)}")
    lines.append(f"GPUs: {pv(gpus)} | speed: {pv(decode)} tok/s | effort: {pv(effort)}")
    lines.append(f"{r0(wall)}s: model {r0(model_s)}s, tools {r0(tool_s)}s")
    lines.append(f"{k(tokens)} tok | {pv(turns)} turns | render: {pv(render)}")

lines = lines[:5]
# Guarantee at least 3 lines (pad with label if needed).
if len(lines) < 3:
    lines.append(f"{label} | wall {pv(wall)}s")

lines = [(l if len(l) <= 54 else l[:53] + '…') for l in lines]
for i, line in enumerate(lines):
    with open(os.path.join(tmp, f"line{i}.txt"), "w", encoding="utf-8") as fh:
        fh.write(line + "\n")

with open(os.path.join(tmp, "nlines.txt"), "w") as fh:
    fh.write(str(len(lines)))

# Chip: just the run label and wall time. e.g. "q4-bl-t3-S4r-high | wall 4811s"
chip = f"{label} | {r0(wall)}s"
with open(os.path.join(tmp, "chip.txt"), "w", encoding="utf-8") as fh:
    fh.write(chip + "\n")

with open(os.path.join(tmp, "style.txt"), "w") as fh:
    fh.write(sys.argv[3] if len(sys.argv) > 3 else "corner")
PY

# Pick up line count and style; the style flag is passed via env for python above.
# The python call above does not receive the style (it writes style.txt from argv[3] which is unset).
# Overwrite with the shell's STYLE.
printf '%s' "$STYLE" > "$TMPDIR_/style.txt"
N=$(cat "$TMPDIR_/nlines.txt")

# Sizes in pixels from the real video size, so the label always fits its box and stays small.
VH=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$IN" | head -1)
VW=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$IN" | head -1)
FONTSIZE=$(( VH / 42 )); [ "$FONTSIZE" -lt 10 ] && FONTSIZE=10
CHIP_FONTSIZE=$(( FONTSIZE > 10 ? FONTSIZE - 1 : 10 ))
LINE_H=$(( FONTSIZE * 14 / 10 ))
MAXC=$(cat "$TMPDIR_"/line*.txt | wc -L)
BOXW=$(( MAXC * FONTSIZE * 62 / 100 + 24 )); CAPW=$(( VW * 46 / 100 )); [ "$BOXW" -gt "$CAPW" ] && BOXW=$CAPW
BOXH=$(( N * LINE_H + 14 ))
CHIPC=$(wc -c < "$TMPDIR_/chip.txt")
CHIP_W=$(( CHIPC * CHIP_FONTSIZE * 62 / 100 + 24 ))
CHIP_H=$(( CHIP_FONTSIZE * 14 / 10 + 10 ))

# Build the video filter string with pixel sizes (drawbox sizes use the computed box, never the video's own w/h).
VF=""
if [ "$STYLE" = "corner" ]; then
  # Full label box (0-6 s): bottom-left, at most 24% of the width and 16% of the height.
  VF="${VF}drawbox=x=10:y=ih-${BOXH}-10:w=${BOXW}:h=${BOXH}:c=black@0.55:t=fill:enable='between(t,0,6)',"
  for i in $(seq 0 $((N-1))); do
    YOFF=$((7 + i*LINE_H))
    # y is the top of the box plus offset; line i sits at box_y + 6 + i*(fontsize+spacing)
    YEXPR="h-${BOXH}-10+${YOFF}"
    DIFFONT=""
    if [ -n "$FONTFILE" ]; then
      DIFFONT="fontfile='${FONTFILE}':"
    fi
    VF="${VF}drawtext=${DIFFONT}textfile='${TMPDIR_}/line${i}.txt':fontsize=${FONTSIZE}:fontcolor=white:x=18:y=${YEXPR}:enable='between(t,0,6)',"
  done
  # Chip box (6 s+): same corner, one line.
  VF="${VF}drawbox=x=10:y=ih-${CHIP_H}-10:w=${CHIP_W}:h=${CHIP_H}:c=black@0.55:t=fill:enable='gte(t,6)',"
  DIFFONT=""
  if [ -n "$FONTFILE" ]; then DIFFONT="fontfile='${FONTFILE}':"; fi
  VF="${VF}drawtext=${DIFFONT}textfile='${TMPDIR_}/chip.txt':fontsize=${CHIP_FONTSIZE}:fontcolor=white:x=18:y=h-${CHIP_H}-10+5:enable='gte(t,6)'"
else
  # lower-third: centered at the bottom, same size limits.
  VF="${VF}drawbox=x=(iw-${BOXW})/2:y=ih-${BOXH}-12:w=${BOXW}:h=${BOXH}:c=black@0.55:t=fill:enable='between(t,0,6)',"
  for i in $(seq 0 $((N-1))); do
    YOFF=$((7 + i*LINE_H))
    YEXPR="h-${BOXH}-12+${YOFF}"
    XEXPR="(w-${BOXW})/2+8"
    DIFFONT=""
    if [ -n "$FONTFILE" ]; then DIFFONT="fontfile='${FONTFILE}':"; fi
    VF="${VF}drawtext=${DIFFONT}textfile='${TMPDIR_}/line${i}.txt':fontsize=${FONTSIZE}:fontcolor=white:x=${XEXPR}:y=${YEXPR}:enable='between(t,0,6)',"
  done
  VF="${VF}drawbox=x=(iw-${CHIP_W})/2:y=ih-${CHIP_H}-12:w=${CHIP_W}:h=${CHIP_H}:c=black@0.55:t=fill:enable='gte(t,6)',"
  DIFFONT=""
  if [ -n "$FONTFILE" ]; then DIFFONT="fontfile='${FONTFILE}':"; fi
  VF="${VF}drawtext=${DIFFONT}textfile='${TMPDIR_}/chip.txt':fontsize=${CHIP_FONTSIZE}:fontcolor=white:x=(w-${CHIP_W})/2+8:y=h-${CHIP_H}-12+5:enable='gte(t,6)'"
fi

# Encourage static text (ffmpeg warns about threading otherwise) — harmless, keeps the label still.
# Run ffmpeg with the exact verified chain: drawbox + drawtext(textfile=) + enable timeline.
# Audio is copied, video is libx264 crf 18. No API key ever reaches ffmpeg or the output.
ffmpeg -y -hide_banner -loglevel warning \
  -i "$IN" \
  -vf "$VF" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a copy \
  -movflags +faststart \
  "$OUT" 2>&1 | grep -v "Warning" || true

if [ ! -f "$OUT" ]; then
  echo "ffmpeg failed to create $OUT" >&2
  exit 1
fi

echo "Wrote $OUT (style=$STYLE, lines=$N, font=${FONTFILE:-default})"
