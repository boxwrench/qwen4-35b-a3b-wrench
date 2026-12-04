#!/usr/bin/env bash
# Render queue: batch-render Blender jobs on the two free GPUs while Radiance
# is stopped, then bring Radiance back. Radiance holds about 29 GiB on each 32 GB
# GPU, so Blender cannot use the GPUs while it is up.
#
#   bash scripts/render-queue.sh          # DRY RUN (default): prints the plan
#   bash scripts/render-queue.sh --go     # stop Radiance, render, restart it
#   bash scripts/render-queue.sh --go --force   # also proceed if a pi run is active
#
# Jobs are JSON files in render-queue/jobs/*.json with keys:
#   blend (path), out_dir, frames ("1-240"), fps, w, h,
#   engine ("CYCLES" or "BLENDER_EEVEE"), samples,
#   device ("CPU", "HIP" or "VULKAN"), audio (optional wav to mux),
#   mp4 (output path), camera_script (optional python file run before render),
#   extra_args (optional free-form list passed to camera_script after --).
# See results/render-queue.md for the schema and an example job.
#
# --go steps (each logged to results/render-queue.log):
#   1. refuse if a pi run is active (pgrep -f run_pi.sh) unless --force;
#   2. `docker compose -f radiance-compose/tp2.yaml stop`;
#   3. wait (bounded) until both cards show under 2 GiB used on
#      `rocm-smi --showmeminfo vram`;
#   4. per job: split the frame range in two halves, render them in parallel
#      (one Blender process per card, per the device choice) into out_dir,
#      verify every frame exists, encode with ffmpeg (-framerate fps,
#      libx264 crf 20, yuv420p, audio muxed if given, 24 fps default,
#      minterpolate to interpolate_to when set and higher);
#   5. write a result JSON beside each job (seconds, per-card frame counts,
#      errors);
#   6. ALWAYS restart Radiance at the end, even after errors (trap EXIT),
#      with a 5-minute health wait on http://127.0.0.1:8000/v1/models.
#
# Dry-run mode makes no changes: it never stops Radiance, renders, encodes
# or writes the log; it only prints the plan.
#
# The API key for the restart health check comes from radiance-compose/.env
# and is never echoed or written to any log: the script sources the file
# with `set -a` (like scripts/run-qwen4-radiance-batch.sh) and passes the
# value only into the curl Authorization header.
set -u
cd "$(dirname "$0")/.."

LOG="results/render-queue.log"
JOBS_DIR="render-queue/jobs"
UP_URL="http://127.0.0.1:8000/v1/models"
WAIT_VRAM_S="${WAIT_VRAM_S:-300}"
CHUNK_TIMEOUT="${CHUNK_TIMEOUT:-7200}"
RESTART_WAIT_S="${RESTART_WAIT_S:-300}"

GO=0; FORCE=0
for a in "$@"; do
  case "$a" in --go) GO=1;; --force) FORCE=1;; esac
done

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
# log <msg...>: timestamped line to stdout and the log file (go mode only).
log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

# jget <json-file> <key> [default]: print one scalar job field (python3).
jget() {
  python3 - "$1" "$2" "${3:-}" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(1)
v = d.get(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
print(v)
PY
}

# jargs <json-file>: print the extra_args list, one item per line.
jargs() {
  python3 - "$1" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(1)
for x in (d.get("extra_args", []) or []):
    print(x)
PY
}

# split_frames <frames-spec>: prints "<start1> <end1> <start2> <end2>".
# "1-240" -> "1 120 121 240". "5" -> "5 5 6 5" (second half empty, end<start).
split_frames() {
  python3 - "$1" <<'PY'
import sys
spec = sys.argv[1].strip()
if "-" in spec:
    a, b = spec.split("-", 1)
    start, end = int(a), int(b)
else:
    start = end = int(spec)
assert end >= start, "frame range end before start: " + spec
total = end - start + 1
half = total // 2
mid = start + half - 1
print(f"{start} {mid} {mid + 1} {end}")
PY
}

# --- Blender setup expressions (same patterns as render-gpu-test.sh) ---
# $1=engine $2=samples $3=w $4=h $5=fps $6=device
setup_expr() {
  cat <<PYEOF
import bpy
sc = bpy.context.scene
sc.render.engine = '$1'
sc.render.resolution_x = $3
sc.render.resolution_y = $4
sc.render.resolution_percentage = 100
sc.render.fps = $5
sc.render.fps_base = 1.0
sc.render.image_settings.file_format = 'PNG'
if '$1' == 'CYCLES':
    sc.cycles.samples = $2
    prefs = bpy.context.preferences.addons['cycles'].preferences
    if '$6' == 'HIP':
        prefs.compute_device_type = 'HIP'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == 'HIP')
        print('queue: cycles devices', [(d.name, d.type, d.use) for d in prefs.devices])
        sc.cycles.device = 'GPU'
    else:
        prefs.compute_device_type = 'NONE'
        sc.cycles.device = 'CPU'
else:
    try:
        sc.eevee.taa_render_samples = $2
    except Exception:
        try:
            sc.eevee.taa_render_samples = $2
        except Exception:
            pass
PYEOF
}

# vk_env <card>: Vulkan card selection (see render-gpu-test.sh for rationale).
vk_env() { if [ "$1" = 0 ]; then echo "MESA_VK_DEVICE_SELECT=radv:0 DRI_PRIME=0"; else echo "MESA_VK_DEVICE_SELECT=radv:1 DRI_PRIME=1"; fi; }

# ---------------------------------------------------------------------------
# dry-run plan (default): print jobs, frame split, steps. No side effects.
# ---------------------------------------------------------------------------
print_plan() {
  echo "render-queue DRY RUN - no changes made (no Radiance stop, no render, no encode, no log write)."
  echo "Run with --go to execute. Queue folder: $JOBS_DIR (run from the repo root; relative paths)."
  echo "Timings expected: unknown (no whole-sequence timing exists yet; run scripts/render-gpu-test.sh"
  echo "  with the GPUs free for single-frame numbers, then expect seconds-per-frame x frame count)."
  echo "Steps for --go:"
  echo "  1. refuse if a pi run is active (pgrep -f run_pi.sh) unless --force"
  echo "  2. docker compose -f radiance-compose/tp2.yaml stop"
  echo "  3. wait (up to ${WAIT_VRAM_S}s) until both cards show under 2 GiB used (rocm-smi --showmeminfo vram)"
  echo "  4. per job: split frames in two halves, render in parallel (one process per card), check frames"
  echo "  5. encode with ffmpeg (libx264 crf 20, yuv420p; minterpolate when interpolate_to is set)"
  echo "  6. write a result JSON beside each job; ALWAYS restart Radiance (trap EXIT, 5 min health wait)"
  echo "  7. log everything to $LOG"
  echo
  shopt -s nullglob
  local jobs=( "$JOBS_DIR"/*.json )
  # Exclude result JSONs from the job list (they are outputs, not inputs).
  local real_jobs=()
  for j in "${jobs[@]:-}"; do
    [ -z "$j" ] && continue
    case "$j" in *.result.json) continue;; *.json) [ -f "$j" ] && real_jobs+=( "$j" );; esac
  done
  if [ ${#real_jobs[@]} -eq 0 ]; then
    echo "No jobs found in $JOBS_DIR/*.json (drop job files there to queue renders)."
    return 0
  fi
  echo "Jobs (${#real_jobs[@]}):"
  for job in "${real_jobs[@]}"; do
    echo "--- $job"
    local blend out frames fps w h engine samples device audio mp4 cam
    blend=$(jget "$job" blend); out=$(jget "$job" out_dir); frames=$(jget "$job" frames)
    fps=$(jget "$job" fps 24); w=$(jget "$job" w); h=$(jget "$job" h)
    engine=$(jget "$job" engine); samples=$(jget "$job" samples)
    device=$(jget "$job" device); audio=$(jget "$job" audio); mp4=$(jget "$job" mp4)
    cam=$(jget "$job" camera_script)
    local s1 e1 s2 e2
    read -r s1 e1 s2 e2 <<EOF
$(split_frames "$frames")
EOF
    echo "  blend: $blend (exists: $([ -f "$blend" ] && echo yes || echo NO))"
    echo "  out_dir: $out  mp4: $mp4  audio: ${audio:-none}"
    echo "  frames: $frames at ${fps} fps, ${w}x${h}, $engine, samples $samples, device $device"
    echo "  split: card 0 gets $s1-$e1, card 1 gets $s2-$e2 (parallel renders)"
    echo "  camera_script: ${cam:-none}"
    local interp; interp=$(jget "$job" interpolate_to)
    echo "  interpolate_to: ${interp:-none}"
    echo "  expected timings: unknown (see header note)"
  done
  echo
  echo "Dry run complete. Nothing was stopped, rendered or written except this stdout."
  return 0
}
if [ "$GO" != 1 ]; then
  print_plan
  exit 0
fi

# ---------------------------------------------------------------------------
# --go: guarded execution. Radiance restart via trap EXIT (always).
# ---------------------------------------------------------------------------
mkdir -p "$(dirname "$LOG")" "$JOBS_DIR"
: >"$LOG"
log "=== render-queue --go start ($(date '+%F %T')) jobs in $JOBS_DIR"

if [ "$FORCE" != 1 ]; then
  if pgrep -f run_pi.sh >/dev/null 2>&1; then
    log "refusing: a pi run is active (pgrep -f run_pi.sh). Wait for it or re-run with --force."
    exit 1
  fi
fi

# Restart Radiance no matter how the script exits (errors included). The key
# is read from the .env but never printed; the wait reports only up/down.
# shellcheck disable=SC2317 # invoked indirectly via the EXIT trap
restart_radiance() {
  local rc=$?
  log "restarting Radiance (docker compose -f radiance-compose/tp2.yaml up -d)"
  set -a
  # shellcheck disable=SC1091
  . radiance-compose/.env 2>/dev/null || true
  set +a
  docker compose -f radiance-compose/tp2.yaml up -d >>"$LOG" 2>&1
  local t0 t1
  t0=$(date +%s)
  log "waiting for $UP_URL (up to ${RESTART_WAIT_S}s)"
  while [ $(( $(date +%s) - t0 )) -lt "$RESTART_WAIT_S" ]; do
    if curl -sf -m 5 -H "Authorization: Bearer ${RADIANCE_API_KEY:-}" "$UP_URL" >>"$LOG" 2>&1; then
      t1=$(( $(date +%s) - t0 ))
      log "Radiance back up after ${t1}s (models endpoint answers)"
      exit "$rc"
    fi
    sleep 5
  done
  t1=$(( $(date +%s) - t0 ))
  log "Radiance did NOT come back within ${RESTART_WAIT_S}s (waited ${t1}s); container may still be loading - check radiance-compose/tp2.yaml logs. Check the model id qwen4-35b-a3b on port 8000."
  exit "$rc"
}
trap restart_radiance EXIT

log "stopping Radiance"
docker compose -f radiance-compose/tp2.yaml stop >>"$LOG" 2>&1
log "Radiance stop issued (exit $?)"

# Wait (bounded) until both cards show under 2 GiB used.
wait_vram() {
  local t0 used
  t0=$(date +%s)
  while [ $(( $(date +%s) - t0 )) -lt "$WAIT_VRAM_S" ]; do
    used=$(rocm-smi --showmeminfo vram 2>>"$LOG" | awk '/Total Used/{print $NF}')
    log "VRAM used per card (kB, 2 GiB = 2097152): $used"
    local ok=1
    for u in $used; do
      case "$u" in ''|*[!0-9]*) ok=0;; *) [ "$u" -lt 2097152 ] || ok=0;; esac
    done
    [ "$ok" = 1 ] && [ -n "$used" ] && { log "VRAM clear (both cards under 2 GiB)"; return 0; }
    sleep 5
  done
  log "VRAM still busy after ${WAIT_VRAM_S}s; aborting render (Radiance will still be restarted by the trap)"
  return 1
}
wait_vram || exit 1

# ---------------------------------------------------------------------------
# per-job render + encode + result JSON
# ---------------------------------------------------------------------------
# render_chunk <job> <blend> <out> <s> <e> <fps> <w> <h> <engine> <samples>
#   <device> <card> <cam> <interp>: one Blender chunk process (bounded).
#   Returns the Blender exit code; logs to $LOG and a per-chunk file.
render_chunk() {
  local job="$1" blend="$2" out="$3" s="$4" e="$5" fps="$6" w="$7" h="$8" engine="$9" samples="${10}" device="${11}" card="${12}" cam="${13}" interp="${14}"
  local name; name=$(basename "$job" .json)
  local L="$out/chunk-${name}-card${card}.log"
  mkdir -p "$out"
  if [ "$e" -lt "$s" ]; then
    log "  $name card $card: empty half ($s..$e), skipping render"
    return 0
  fi
  local pre="" extra=()
  if [ -n "$cam" ]; then
    # camera_script owns engine/resolution; queue conveys device via env vars
    # only. extra_args must not repeat the fields the queue supplies below.
    mapfile -t extra < <(jargs "$job")
    if [ "$device" = "HIP" ]; then
      log "  $name card $card: camera_script job, device $device conveyed via HIP_VISIBLE_DEVICES=$card (script sets its own engine)"
      env HIP_VISIBLE_DEVICES="$card" timeout "$CHUNK_TIMEOUT" blender -b "$blend" --factory-startup -P "$cam" -- "$out" --w "$w" --h "$h" --samples "$samples" --fps "$fps" --start "$s" --end "$e" "${extra[@]}" >"$L" 2>&1
    elif [ "$device" = "VULKAN" ]; then
      local va; read -ra va <<<"$(vk_env "$card")"
      env "${va[@]}" timeout "$CHUNK_TIMEOUT" blender -b "$blend" --factory-startup -P "$cam" -- "$out" --w "$w" --h "$h" --samples "$samples" --fps "$fps" --start "$s" --end "$e" "${extra[@]}" >"$L" 2>&1
    else
      timeout "$CHUNK_TIMEOUT" blender -b "$blend" --factory-startup -P "$cam" -- "$out" --w "$w" --h "$h" --samples "$samples" --fps "$fps" --start "$s" --end "$e" "${extra[@]}" >"$L" 2>&1
    fi
  else
    local args=() envs=()
    if [ "$engine" = "BLENDER_EEVEE" ] && [ "$device" = "VULKAN" ]; then
      pre="--gpu-backend vulkan"
      mapfile -t envs < <(vk_env "$card")
    fi
    if [ "$engine" = "CYCLES" ] && [ "$device" = "HIP" ]; then
      envs+=( "HIP_VISIBLE_DEVICES=$card" )
    fi
    # shellcheck disable=SC2086
    env "${envs[@]}" timeout "$CHUNK_TIMEOUT" blender $pre -b "$blend" --factory-startup \
      --python-expr "$(setup_expr "$engine" "$samples" "$w" "$h" "$fps" "$device")" \
      -s "$s" -e "$e" -a -o "$out/$name-card$card-" >>"$L" 2>&1
  fi
  local rc=$?
  log "  $name card $card: render $s-$e exit $rc (log $L)"
  return $rc
}

# check_frames <out> <s> <e>: succeeds if every frame in s..e has a PNG whose
# name ends with the frame number. Prints found vs missing counts to stdout.
check_frames() {
  python3 - "$1" "$2" "$3" <<'PY'
import os, re, sys
out, s, e = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
found = set()
if e >= s and os.path.isdir(out):
    for f in os.listdir(out):
        m = re.search(r"(\d+)\.png$", f)
        if m:
            found.add(int(m.group(1)))
missing = [f for f in range(s, e + 1) if f not in found]
print(f"found={len([f for f in found if s <= f <= e])} missing={len(missing)}")
if missing:
    print("missing frames: " + ",".join(str(f) for f in missing[:20]))
    sys.exit(1)
PY
}

# detect_pattern <out>: echoes "<prefix> <%04d digits>" for ffmpeg -i.
detect_pattern() {
  python3 - "$1" <<'PY'
import os, re, sys
out = sys.argv[1]
best = None
for f in sorted(os.listdir(out)):
    m = re.match(r"^(.*?)(\d+)\.png$", f)
    if m:
        best = (os.path.join(out, m.group(1)), len(m.group(2)))
        break
if not best:
    sys.exit(1)
prefix, digits = best
print(f"{prefix}%{digits}d.png")
PY
}

# encode_job <out> <fps> <mp4> <audio> <interp>: ffmpeg assembly for one job.
encode_job() {
  local out="$1" fps="$2" mp4="$3" audio="$4" interp="$5"
  mkdir -p "$(dirname "$mp4")"
  local pat; pat=$(detect_pattern "$out") || { log "encode: no PNG pattern found in $out"; return 1; }
  local outfps="$fps"
  local -a vf=()
  if [ -n "$interp" ] && [ "$interp" -gt "$fps" ] 2>/dev/null; then
    vf=( -vf "minterpolate=fps=$interp" -r "$interp" )
    outfps="$interp"
    log "encode: interpolating $fps -> $interp fps with minterpolate"
  fi
  local -a args=( -y -framerate "$fps" -i "$pat" )
  if [ -n "$audio" ] && [ -f "$audio" ]; then
    args+=( -i "$audio" -c:a aac -shortest )
  elif [ -n "$audio" ]; then
    log "encode: audio not found ($audio), encoding video only"
  fi
  args+=( "${vf[@]}" -c:v libx264 -crf 20 -pix_fmt yuv420p -r "$outfps" "$mp4" )
  log "encode: ffmpeg ${args[*]}"
  ffmpeg "${args[@]}" >>"$LOG" 2>&1
  local rc=$?
  [ $rc -eq 0 ] && [ -f "$mp4" ] && { log "encode: wrote $mp4"; return 0; }
  log "encode FAILED (exit $rc)"
  return 1
}

# write_result <job> <seconds> <c0> <c1> <missing> <errors>: JSON beside the job.
write_result() {
  python3 - "$1" "$2" "$3" "$4" "$5" "$6" <<'PY'
import json, sys, datetime
job, secs, c0, c1, missing, errors = sys.argv[1:7]
res = {
    "job": job,
    "finished_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "wall_s": float(secs),
    "frames_card0": int(c0),
    "frames_card1": int(c1),
    "missing_frames": int(missing),
    "errors": [e for e in errors.split("\n") if e.strip()],
    "note": "Unverified: written by render-queue.sh; not exercised until a --go run completes.",
}
open(job.replace(".json", ".result.json"), "w").write(json.dumps(res, indent=2) + "\n")
PY
}

shopt -s nullglob
any_fail=0
for job in "$JOBS_DIR"/*.json; do
  case "$job" in *.result.json) continue;; esac
  [ -f "$job" ] || continue
  name=$(basename "$job" .json)
  blend=$(jget "$job" blend); out=$(jget "$job" out_dir); frames=$(jget "$job" frames)
  fps=$(jget "$job" fps 24); w=$(jget "$job" w); h=$(jget "$job" h)
  engine=$(jget "$job" engine); samples=$(jget "$job" samples); device=$(jget "$job" device)
  audio=$(jget "$job" audio); mp4=$(jget "$job" mp4); cam=$(jget "$job" camera_script)
  interp=$(jget "$job" interpolate_to)
  log "--- job $name: $engine/$device ${w}x${h} $frames @ $fps fps samples $samples"
  errors=""
  # Validate the engine x device combination (Cycles has no Vulkan, EEVEE no HIP).
  case "$engine/$device" in
    CYCLES/CPU|CYCLES/HIP|BLENDER_EEVEE/VULKAN|BLENDER_EEVEE/CPU) ;;
    CYCLES/VULKAN) errors="unsupported combo CYCLES+VULKAN (Cycles has no Vulkan device; use HIP or CPU)";;
    BLENDER_EEVEE/HIP) errors="unsupported combo BLENDER_EEVEE+HIP (EEVEE has no HIP backend; use VULKAN or CPU)";;
    *) errors="unknown engine/device combo $engine/$device";;
  esac
  if [ "$engine" = "BLENDER_EEVEE" ] && [ "$device" = "CPU" ]; then
    # Valid combo, but renders via OpenGL by default (no --gpu-backend flag).
    log "note: BLENDER_EEVEE+CPU has no --gpu-backend flag (OpenGL default, untested here)"
  fi
  if [ -n "$engine" ] && [ -z "$blend" ]; then errors="${errors}missing blend; "; fi
  read -r s1 e1 s2 e2 <<EOF
$(split_frames "$frames")
EOF
  t0=$(date +%s%N)
  if [ -z "$errors" ]; then
    # Two Blender processes in parallel, one per card.
    render_chunk "$job" "$blend" "$out" "$s1" "$e1" "$fps" "$w" "$h" "$engine" "$samples" "$device" 0 "$cam" "$interp" &
    p0=$!
    render_chunk "$job" "$blend" "$out" "$s2" "$e2" "$fps" "$w" "$h" "$engine" "$samples" "$device" 1 "$cam" "$interp" &
    p1=$!
    wait "$p0"; rc0=$?
    wait "$p1"; rc1=$?
    [ $rc0 -ne 0 ] && errors="${errors}card0 render exit $rc0; "
    [ $rc1 -ne 0 ] && errors="${errors}card1 render exit $rc1; "
    chk=$(check_frames "$out" "$s1" "$e1" 2>&1)
    log "$chk"
    occ0=$(printf '%s' "$chk" | sed -n 's/.*found=\([0-9]*\).*/\1/p')
    case "$chk" in *missing=0*) ;; *) errors="${errors}card0 frames missing; ";; esac
    chk=$(check_frames "$out" "$s2" "$e2" 2>&1)
    log "$chk"
    occ1=$(printf '%s' "$chk" | sed -n 's/.*found=\([0-9]*\).*/\1/p')
    case "$chk" in *missing=0*) ;; *) [ -n "$s2" ] && [ "$e2" -ge "$s2" ] && errors="${errors}card1 frames missing; ";; esac
    [ -z "$occ0" ] && occ0=0; [ -z "$occ1" ] && occ1=0
    if [ -z "$errors" ]; then
      encode_job "$out" "$fps" "$mp4" "$audio" "$interp" || errors="${errors}encode failed; "
    fi
  else
    occ0=0; occ1=0
  fi
  t1=$(date +%s%N)
  wall=$(awk -v a="$t0" -v b="$t1" 'BEGIN{printf "%.2f", (b-a)/1000000000}')
  total=$(( e2 - s1 + 1 )); [ "$total" -lt 0 ] && total=0
  missing=$(( total - ${occ0:-0} - ${occ1:-0} )); [ "$missing" -lt 0 ] && missing=0
  write_result "$job" "$wall" "${occ0:-0}" "${occ1:-0}" "$missing" "$errors"
  if [ -n "$errors" ]; then
    any_fail=1
    log "job $name finished with errors in ${wall}s: $errors (result: ${job%.json}.result.json)"
  else
    log "job $name done in ${wall}s, frames card0=${occ0} card1=${occ1}, mp4=$mp4"
  fi
done

log "=== render-queue --go done (failures: $any_fail; Radiance restart in progress via trap)"
exit "$any_fail"
