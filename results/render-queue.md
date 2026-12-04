# Render queue: unload Radiance, render on both GPUs, bring Radiance back

Radiance (Docker container `radiance-tp2`, compose file `radiance-compose/tp2.yaml`,
model id `qwen4-35b-a3b`, port 8000, loads in about 18 s) holds 29 GiB on each of
the two 32 GB GPUs, so Blender cannot use the GPUs while it is up. Blender CPU
renders take most of the wall time of the Blender tasks. The queue batches render
jobs: stop Radiance, render the queued projects on the two free GPUs, then restart
Radiance. Two scripts do this:

- `scripts/render-gpu-test.sh` — test matrix, run when the GPUs are free (see below).
- `scripts/render-queue.sh` — the queue runner (dry-run default, `--go` to execute).

Everything below is a description of the scripts as written. Anything the scripts
need at runtime (Docker, Blender, GPUs, `rocm-smi`, `ffmpeg`) has not been run here
and is marked **unverified**.

## How it works, in plain words

1. Drop job JSON files into `render-queue/jobs/*.json`. One job is one movie.
2. Run `bash scripts/render-queue.sh` first: it prints the plan (jobs, how each frame
   range splits in two halves, what the `--go` steps would do) and changes nothing.
   It never stops Radiance, renders, encodes or writes the log.
3. Run `bash scripts/render-queue.sh --go` when no pi run is active. The script
   refuses (`pgrep -f run_pi.sh`) unless `--force` is given. Then it stops Radiance
   (`docker compose -f radiance-compose/tp2.yaml stop`), waits until both cards show
   under 2 GiB used (`rocm-smi --showmeminfo vram`, bounded wait of 300 s by default),
   and renders each job in parallel across the two cards.
4. For each job the frame range splits into two halves; card 0 renders one half and
   card 1 the other, one Blender process per card. Frames go to the job's `out_dir`.
   The script checks that every frame exists, then encodes the PNG sequence to the
   job's `mp4` with ffmpeg (`-framerate fps`, `libx264` crf 20, `yuv420p`, audio muxed
   if given, 24 fps default, `minterpolate` when `interpolate_to` is set and higher).
5. A result JSON is written beside each job file (`<job>.result.json`) with wall
   seconds, per-card frame counts, missing counts and errors.
6. Radiance is always restarted at the end, even after errors: a `trap EXIT` runs
   `docker compose -f radiance-compose/tp2.yaml up -d` and waits up to 5 minutes for
   `http://127.0.0.1:8000/v1/models` to answer (with the bearer key from
   `radiance-compose/.env`, never echoed). Everything is logged to
   `results/render-queue.log`.

Unverified: stop/wait/render/encode/restart have not been executed; the only
exercised path is the dry-run plan printout.

## Job schema

One JSON per job in `render-queue/jobs/*.json` (`*.result.json` outputs are ignored).
All paths are relative to the repo root; the scripts `cd` there themselves.

| key | meaning | example |
|---|---|---|
| `blend` | blend file to open | `results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend` |
| `out_dir` | PNG frames are written here | `results/render-queue/tour` |
| `frames` | frame range, `start-end` | `1-576` (a single `240` also works) |
| `fps` | sequence framerate (default 24) | `24` |
| `w`, `h` | render resolution | `1920`, `1080` |
| `engine` | `CYCLES` or `BLENDER_EEVEE` | `CYCLES` |
| `samples` | Cycles samples / EEVEE samples | `16` |
| `device` | `CPU`, `HIP` or `VULKAN` | `HIP` |
| `audio` | optional wav to mux into the mp4 | `""` for none |
| `mp4` | output movie path | `results/render-queue/tour/tour.mp4` |
| `camera_script` | optional python file run with `-P`; it owns engine/resolution (see note) | `tools/blender-tour.py` |
| `extra_args` | optional list appended after `--` for `camera_script` | `[]` |
| `interpolate_to` | optional higher fps via ffmpeg `minterpolate` | `48` |

Rules the runner enforces:

- Engine x device must make sense: `CYCLES/CPU`, `CYCLES/HIP`, `BLENDER_EEVEE/VULKAN`
  and `BLENDER_EEVEE/CPU` (OpenGL default) are allowed. `CYCLES/VULKAN` and
  `BLENDER_EEVEE/HIP` are recorded as job errors and skipped, because Cycles has no
  Vulkan device and EEVEE has no HIP backend.
- `HIP` jobs set `HIP_VISIBLE_DEVICES` to the card index and enable HIP devices in
  Blender preferences (`compute_device_type = 'HIP'`). `VULKAN` jobs pass
  `--gpu-backend vulkan` and export `MESA_VK_DEVICE_SELECT` (`radv:0` / `radv:1`)
  plus `DRI_PRIME` (`0` / `1`); the Vulkan variable is primary because EEVEE's
  Vulkan backend goes through radv, not DRI render nodes (this selection is
  **unverified** — if it has no effect, both EEVEE chunks land on one device).
- `camera_script` jobs (e.g. the tour) are run as
  `blender -b <blend> --factory-startup -P <script> -- <out_dir> --w W --h H
  --samples S --fps FPS --start <chunk> --end <chunk> <extra_args...>`.
  `extra_args` must not repeat `--w/--h/--samples/--fps/--start/--end` or the
  outdir (the queue owns those); the device is conveyed via environment variables
  only because the script sets its own engine. Frame checks accept any PNG name
  ending in the frame number, so `frame_%04d.png` (tour) and queue prefixes both work.
- Per-chunk Blender processes are bounded by `CHUNK_TIMEOUT` (default 7200 s);
  the VRAM wait by `WAIT_VRAM_S` (default 300 s), the restart wait by
  `RESTART_WAIT_S` (default 300 s).

## Example job: tour scene (not started)

`render-queue/jobs/example-tour.json` queues the dawn pagoda scene
(`results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend`, Cycles, animated) through the
tour camera script (`tools/blender-tour.py`, 24 s tour = 576 frames at 24 fps):

```json
{
  "blend": "results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend",
  "out_dir": "results/render-queue/tour",
  "frames": "1-576",
  "fps": 24,
  "w": 1920,
  "h": 1080,
  "engine": "CYCLES",
  "samples": 16,
  "device": "HIP",
  "mp4": "results/render-queue/tour/tour.mp4",
  "camera_script": "tools/blender-tour.py",
  "extra_args": [],
  "audio": "",
  "interpolate_to": 48
}
```

It has not been started: it is a ready-to-read example. The queue would split it
1–288 on card 0 and 289–576 on card 1, run the tour script twice (each chunk
re-renders its own `--start/--end`), verify 576 frames, and encode
`results/render-queue/tour/tour.mp4` at 24 fps interpolated to 48. The tour
timeline is fixed at 576 frames (`--start/--end` only select the chunk), so the
two chunks join. **Unverified**: the tour script has not been run in Blender and
HIP rendering has not been tested here.

## How it combines with the pi tasks

The pi capability runs (`ember/ref/run_pi.sh` and its deferred-render patch,
`ember/run_pi.defer-render.patch`) drive the models. Today's flow is: the model
renders the final animation itself (on CPU, the slow path). The deferred flow is:

1. `BL_DEFER=1` tells the `bl_t3` and `pymovie3d` arms to deliver their scene
   (a saved `.blend`) plus a `render.json` with frames, fps, resolution, engine and
   samples, and to render only preview stills (at most 8 frames at 640x360 or
   smaller). They must not start a full render. All other arms are unchanged.
2. The studio (owner, between pi batches) copies the delivered `.blend` and a job
   JSON derived from its `render.json` into `render-queue/jobs/`.
3. The queue renders the finals on the free GPUs and brings Radiance back.
4. The finish check for those arms accepts `render.json` plus the `.blend` instead
   of the mp4 while `BL_DEFER=1`, so a deferred arm passes without having rendered.

The mapping is manual for now: `render.json` -> job JSON (blend path, out_dir,
frames, fps, w/h, engine, samples, device choice by engine: Cycles -> `HIP`,
EEVEE -> `VULKAN`). A converter script is a follow-up, not part of this change.

## The GPU test matrix

`bash scripts/render-gpu-test.sh` times frame 240 of the example scene at 960x540 and
1920x1080: Cycles CPU 8 samples (baseline), Cycles-HIP on each card
(`HIP_VISIBLE_DEVICES=0` then 1, device enabled in preferences), and EEVEE
`--gpu-backend vulkan` on each card (`MESA_VK_DEVICE_SELECT` + `DRI_PRIME`;
choice and rationale in the script header). It refuses while container
`radiance-tp2` is up or a pi run is active unless `--force`, then runs each case in
its own `timeout`-bounded process, saving PNGs and a summary table
`results/render-speed/gpu-test.md` (seconds per frame, exit code, error text of
anything that fails). It never touches Radiance. Prior runs in the same folder
show single-frame Cycles CPU about 6.5 s wall and EEVEE about 11-13 s wall at the scene's
saved resolution; Cycles-HIP has crashed once for a model earlier, so failures in
the test are expected to be possible. Everything here is **unverified until run**.

## What is unverified

- `scripts/render-gpu-test.sh`: never executed (GPUs busy). Blender CLI details
  (`-s/-e/-a/-o` animation args, `compute_device_type = 'HIP'`, `get_devices()`,
  device `use` flags, EEVEE `taa_render_samples`, `--gpu-backend` placement) and
  both GPU selectors are reasoned, not observed.
- `scripts/render-queue.sh` `--go`: never executed. Stop, VRAM parsing from
  `rocm-smi --showmeminfo vram`, parallel chunks, frame discovery, ffmpeg assembly
  (including `minterpolate`) and the restart health wait are all reasoned. Only the
  dry-run plan path was exercised.
- `tools/blender-tour.py` and the example tour job: script-only, never run in Blender.
- Patch `ember/run_pi.defer-render.patch`: syntax-checked (`bash -n`) but the
  patched runner has not been run; preview-frame caps and the swapped finish check
  are reasoned from `ember/ref/run_pi.sh`.

## Risks

- The models cannot see final renders until the queue runs. Deferred arms see only
  low-resolution preview stills (8 frames at 640x360 or smaller), so material and
  framing defects that only show at full resolution ship unseen to the queue.
- Preview frames are low resolution by design; judgements made on them (contrast,
  bloom, volume density) may not transfer to full resolution.
- Radiance restart time: loading takes about 18 s plus container start; the queue
  waits up to 5 minutes and reports if it does not come back, but pi batches are
  still dark for that window. The `stop` -> `up -d` cycle also drops any in-flight
  Radiance request.
- GPU memory left behind: if the VRAM wait times out (300 s), the queue aborts
  rendering but still restarts Radiance; a wedged Blender holder or a slow driver
  unload can leave the cards busy and the next run to time out the same way.
- Multi-GPU selection may silently fail: if `HIP_VISIBLE_DEVICES` or
  `MESA_VK_DEVICE_SELECT` has no effect, both chunks contend on one device (slow,
  not wrong). The logs record Blender's device printout (Cycles) but Vulkan does
  not print the device; identical EEVEE timings on both chunks would reveal it.
- `ffmpeg` interpolation (`minterpolate`) can smear fast motion; interpolated
  output is not identical to a true higher-fps render.

## Checklist for the first real run

- [ ] No pi run active (`pgrep -f run_pi.sh` empty) and no one needs Radiance
      right now; note that `--go` will stop it.
- [ ] `bash scripts/render-queue.sh` dry run shows the expected jobs and splits.
- [ ] Queued jobs use relative paths; `blend` files exist; `out_dir`/`mp4` parent
      dirs are writable; any wav audio is present.
- [ ] Prefer one short job first (e.g. a tall 1–16 frame range) to exercise the
      whole stop -> render -> encode -> restart cycle before a 240-frame batch.
- [ ] After the run: `results/render-queue.log` shows VRAM clear, chunks finished,
      frames verified, encode wrote the mp4, and Radiance back up (models endpoint
      answers). Each job has a `.result.json` beside it with zero `errors`.
- [ ] `curl -s http://127.0.0.1:8000/v1/models` answers before resuming pi batches.
- [ ] If timings matter: run `bash scripts/render-gpu-test.sh` while the GPUs are
      free and record the table; do not run it while Radiance is up.
