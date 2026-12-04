#!/usr/bin/env bash
# GPU render test matrix: runs WHEN THE GPUs ARE FREE (Radiance stopped).
# Times a single frame (240) of the example scene on both resolutions with:
#  _cycles CPU 8 samples (baseline), Cycles on GPU via HIP (both cards),
#   EEVEE with --gpu-backend vulkan (both cards). Each case is its own
#   `timeout`-bounded Blender process; PNGs and a summary table are saved.
#
#   bash scripts/render-gpu-test.sh          # dry refusal checks first
#   bash scripts/render-gpu-test.sh --force  # run anyway (GPUs may be busy)
#
# Refuses to run while the container radiance-tp2 is up (`docker ps`) or a pi
# run is active (`pgrep -f run_pi.sh`) unless --force. This script never
# starts, stops or touches Radiance; stopping it is the owner's decision.
# Run it only after Radiance has been stopped and both cards are idle.
#
# Style: like scripts/run-qwen4-radiance-batch.sh (cd to repo root, relative
# paths). Relative paths only; logs and outputs under results/render-speed/.
set -u
cd "$(dirname "$0")/.."

BLEND="results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend"
OUTDIR="results/render-speed"
SUMMARY="$OUTDIR/gpu-test.md"
FRAME=240

# Per-case wall limit in seconds (overridable). Single-frame renders take
# seconds to minutes here; 1200 s leaves headroom for a slow HIP init.
CASE_TIMEOUT="${CASE_TIMEOUT:-1200}"

FORCE=0
for a in "$@"; do [ "$a" = "--force" ] && FORCE=1; done

if [ "$FORCE" != 1 ]; then
  if docker ps --format '{{.Names}}' 2>/dev/null | grep -qx 'radiance-tp2'; then
    echo "refusing: container radiance-tp2 is up. Stop Radiance first (docker compose -f radiance-compose/tp2.yaml stop) or re-run with --force."
    exit 1
  fi
  if pgrep -f run_pi.sh >/dev/null 2>&1; then
    echo "refusing: a pi run is active (pgrep -f run_pi.sh). Wait for it or re-run with --force."
    exit 1
  fi
else
  echo "warning: --force given: radiance / pi guards skipped; GPUs may be busy and timings invalid."
fi

[ -f "$BLEND" ] || { echo "example scene not found: $BLEND (this is a workspace-relative path)"; exit 1; }
mkdir -p "$OUTDIR"

# --------------------------------------------------------------------------
# Vulkan card selection for EEVEE: MESA_VK_DEVICE_SELECT (primary) + DRI_PRIME.
#   Why: EEVEE's Vulkan backend goes through the Mesa radv Vulkan driver, not
#     through DRI render nodes, so the Vulkan physical device is chosen with
#     MESA_VK_DEVICE_SELECT. DRI_PRIME is exported alongside so the OpenGL
#     fallback (if Vulkan init fails) lands on the same card. Both take the
#     card index (0 or 1). UNVERIFIED until this script has been run: if the
#     env vars have no effect on this Mesa build, the two EEVEE cases will
#     land on the same device and show identical timings (see the summary).
# --------------------------------------------------------------------------
vk_env() {  # $1=card index; prints "VAR=value" pairs for this card
  if [ "$1" = 0 ]; then
    echo "MESA_VK_DEVICE_SELECT=radv:0 DRI_PRIME=0"
  else
    echo "MESA_VK_DEVICE_SELECT=radv:1 DRI_PRIME=1"
  fi
}

# Blender setup expressions (run via --python-expr before rendering).
# Cycles: engine + samples + resolution + device prefs. The HIP variants
# enable every HIP device; HIP_VISIBLE_DEVICES then restricts to one card.
# $1=engine $2=samples $3=w $4=h $5=device (CPU|HIP)
cycles_expr() {
  cat <<PYEOF
import bpy
sc = bpy.context.scene
sc.render.engine = '$1'
sc.render.resolution_x = $3
sc.render.resolution_y = $4
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.frame_set($FRAME)
sc.cycles.samples = $2
prefs = bpy.context.preferences.addons['cycles'].preferences
if '$5' == 'HIP':
    prefs.compute_device_type = 'HIP'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'HIP')
    print('cycles devices:', [(d.name, d.type, d.use) for d in prefs.devices])
    sc.cycles.device = 'GPU'
else:
    prefs.compute_device_type = 'NONE'
    sc.cycles.device = 'CPU'
PYEOF
}
# EEVEE: engine + resolution + samples. GPU backend comes from the CLI flag.
# $1=samples $2=w $3=h
eevee_expr() {
  cat <<PYEOF
import bpy
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = $2
sc.render.resolution_y = $3
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.frame_set($FRAME)
try:
    sc.eevee.taa_render_samples = $1
except Exception:
    pass
PYEOF
}

# run_case <case-name> <log-name> <png-prefix> <env-assignments...> -- <blender-args...>
# Times the single Blender process (wall). The "seconds per frame" in the
# summary is this wall value (one frame rendered per process; it includes
# Blender startup about 1 s, which is noted in the summary header).
run_case() {
  local case="$1" log="$2" prefix="$3"; shift 3
  # env assignments up to the literal -- separator
  local envs=()
  while [ "$1" != "--" ]; do envs+=("$1"); shift; done
  shift  # drop --
  local t0 t1 wall
  t0=$(date +%s%N)
  # $PREBLEND holds blend-level blender args that must precede -b
  # (e.g. --gpu-backend vulkan); empty for Cycles cases (word-split on purpose).
  # shellcheck disable=SC2086
  env "${envs[@]}" timeout "$CASE_TIMEOUT" blender $PREBLEND -b "$BLEND" --factory-startup "$@" >"$OUTDIR/$log" 2>&1
  local rc=$?
  t1=$(date +%s%N)
  wall=$(awk -v a="$t0" -v b="$t1" 'BEGIN{printf "%.2f", (b-a)/1000000000}')
  local png=""
  # Blender appends the frame number to the -o prefix (240 -> 0240).
  for f in "$OUTDIR/$prefix"*"$FRAME"*.png "$OUTDIR/$prefix"*.png; do
    [ -f "$f" ] && png="$f" && break
  done
  echo "$case|$wall|$rc|$png" >>"$OUTDIR/.gpu-test-rows"
}

rm -f "$OUTDIR/.gpu-test-rows"; touch "$OUTDIR/.gpu-test-rows"
PREBLEND=""

# --- Cycles CPU 8 samples (baseline), both resolutions ---
for size in "960 540" "1920 1080"; do
  # shellcheck disable=SC2086
  set -- $size
  run_case "cycles-cpu-$1x$2" "gpu-test-cycles-cpu-$1x$2.log" "gpu-test-cycles-cpu-$1x$2" \
    -- --python-expr "$(cycles_expr CYCLES 8 "$1" "$2" CPU)" -f "$FRAME" -o "$OUTDIR/gpu-test-cycles-cpu-$1x$2"
done

# --- Cycles on GPU via HIP, cards 0 and 1, both resolutions ---
for card in 0 1; do
  for size in "960 540" "1920 1080"; do
    # shellcheck disable=SC2086
    # shellcheck disable=SC2086
  set -- $size
    run_case "cycles-hip$card-$1x$2" "gpu-test-cycles-hip$card-$1x$2.log" "gpu-test-cycles-hip$card-$1x$2" \
      "HIP_VISIBLE_DEVICES=$card" -- --python-expr "$(cycles_expr CYCLES 8 "$1" "$2" HIP)" -f "$FRAME" -o "$OUTDIR/gpu-test-cycles-hip$card-$1x$2"
  done
done

# --- EEVEE Vulkan, cards 0 and 1, both resolutions ---
# --gpu-backend vulkan is a blender-level arg placed BEFORE -b (Blender CLI order).
for card in 0 1; do
  for size in "960 540" "1920 1080"; do
    # shellcheck disable=SC2086
    # shellcheck disable=SC2086
  set -- $size
    read -ra VKA <<<"$(vk_env "$card")"
    PREBLEND="--gpu-backend vulkan"
    run_case "eevee-vk$card-$1x$2" "gpu-test-eevee-vk$card-$1x$2.log" "gpu-test-eevee-vk$card-$1x$2" \
      "${VKA[@]}" -- --python-expr "$(eevee_expr 64 "$1" "$2")" -f "$FRAME" -o "$OUTDIR/gpu-test-eevee-vk$card-$1x$2"
    PREBLEND=""
  done
done

# --- Summary table ---
{
  echo "# GPU render test (frame $FRAME, single frame per process)"
  echo
  echo "Scene: $BLEND (workspace-relative; UNVERIFIED copy until run)."
  echo "Machine: two AMD Radeon AI PRO R9700; Blender 5.3 snap. Cycles CPU works here;"
  echo "EEVEE and Cycles-HIP on the GPU are UNTESTED on this machine (Cycles-HIP crashed"
  echo "once for a model earlier), so any failure below is expected to be possible."
  echo
  echo "Notes: wall seconds below are the whole Blender process (includes about 1 s startup"
  echo "seen in earlier logs in this folder). EEVEE samples are 64 (taa_render_samples);"
  echo "Cycles samples are 8. Case logs are beside this file. Card selection: EEVEE uses"
  echo "MESA_VK_DEVICE_SELECT (radv:0 / radv:1) plus DRI_PRIME (see script header);"
  echo "Cycles-HIP uses HIP_VISIBLE_DEVICES (0 / 1) plus device enablement in preferences."
  echo
  echo "| case | resolution | engine | card | wall s | png | exit | error / note |"
  echo "|---|---|---|---|---|---|---|---|"
  while IFS='|' read -r case wall rc png; do
    res="${case##*-}"  # e.g. cycles-cpu-960x540 -> 960x540
    eng="cycles"; card="cpu"
    case "$case" in
      cycles-hip0*) eng="cycles-hip"; card="0";;
      cycles-hip1*) eng="cycles-hip"; card="1";;
      eevee-vk0*) eng="eevee-vulkan"; card="0";;
      eevee-vk1*) eng="eevee-vulkan"; card="1";;
      cycles-cpu*) eng="cycles-cpu"; card="cpu";;
    esac
    log="$OUTDIR/gpu-test-${case}.log"
    err=""
    [ -f "$png" ] || err="no png written; "
    # Last error-ish lines from the case log (no full log dump here).
    err="${err}$(grep -i -E 'error|failed|exception|cannot|fatal|crashed|assert' "$log" 2>/dev/null | tail -3 | tr -d '\n' | cut -c1-300)"
    [ -z "$err" ] && err="ok"
    echo "| $case | $res | $eng | $card | $wall | ${png:-missing} | $rc | $err |"
  done <"$OUTDIR/.gpu-test-rows"
  echo
  echo "Unverified: this table is written after a run; the PNGs and timings above are"
  echo "unverified until the script is executed with the GPUs free."
} >"$SUMMARY"
rm -f "$OUTDIR/.gpu-test-rows"

echo "done: summary at $SUMMARY"
cat "$SUMMARY"
