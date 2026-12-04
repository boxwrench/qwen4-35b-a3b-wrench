# Blender tour camera for the pagoda dawn scene

Second, longer film for the SAME scene as `results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend` (built by `build_shot.py`). The original 10 s shot keeps the camera 45–58 m away (30 mm), so bracket sets, railings, lanterns, curved eaves, reflections, petals and birds read tiny. The tour keeps that scene untouched and adds close-ups: nine shots, about 24 s total at 24 fps (576 frames). There is no interior; all shots are exterior.

All paths below are relative to the workspace root. Blender 5.x, Cycles on CPU.

## Run

From the workspace root:

```bash
blender -b results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend -P tools/blender-tour.py -- tour_frames --w 960 --h 540 --samples 16 --fps 24 --start 1 --end 576
```

- `tour_frames` is the output directory (created if missing). It receives `frame_%04d.png` plus `shots.json`.
- Defaults are `--w 960 --h 540 --samples 16 --fps 24`, full tour `--start 1 --end 576` (576 = 24 s × 24 fps). `--end` may be omitted for the full tour; `--start`/`--end` select the render chunk (see below).
- Do not use `--factory-startup` here: the script needs the opened `shot.blend` (it does not rebuild geometry).
- Single-frame smoke test before a long render, e.g. `--start 300 --end 300 --w 854 --h 480`. Or render one wide (frame `1`) and one close-up (e.g. frame `300`, lantern shot) and check framing and glow.

What it does per run: disables the original `Cam`/`CamTarget` animation (objects kept, hidden from render), stretches the original 1–240 lighting animation (sun lamp, HDRI rotation, sun disc, mist density/noise, lantern/window glow, water ripple, petals, birds) onto the canonical tour 1–576, builds `TourCam` (Track-To `TourTarget`) with nine keyframed shots, then renders the requested frame range with Cycles CPU, adaptive sampling (threshold 0.05) and OIDN.

## Shot list (canonical tour, 24 fps)

Nine equal shots of 64 frames (2.67 s) = 576 frames / 24 s. `shots.json` lists the same nine with `name`, `start_frame`, `end_frame`. Lens and DOF are per shot; close shots (05–07) use DOF focused on the `TourTarget` empty.

| # | Frames | Shot | Lens / DOF |
|---|---|---|---|
| 01 | 1–64 | Establishing far wide over the water | 24 mm, off |
| 02 | 65–128 | Slow push toward the base with the reflection | 35 mm, off |
| 03 | 129–192 | Low angle up the full height | 24 mm, off |
| 04 | 193–256 | Tracking along the facade at balcony height | 40 mm, off |
| 05 | 257–320 | Close-up on a lit lantern, soft background | 60 mm, on f/3.5 |
| 06 | 321–384 | Close on eaves and bracket sets sweeping past | 50 mm, on f/4.5 |
| 07 | 385–448 | Close on a railing/balcony corner with petals | 50 mm, on f/4.5 |
| 08 | 449–512 | Crane up past the roofs to the finial | 50 mm, off |
| 09 | 513–576 | Final wide pull-back (3/4) | 30 mm, off |

Moves are Bezier ease-in-out inside a shot with hard cuts between shots (the cut key is CONSTANT). Camera positions are computed at runtime from the pagoda bounding box (centre, tier deck/roof heights, eave radii) and lantern centres, anchored to the real `build_shot.py` layout (five tiers, `W0=3.1`, deck/roof stack, lanterns at `(-6.5,-9.5)` and `(6.0,-11.0)`), not hard-coded guesses.

### Close-up reframing (V1b)

Shots 01–04, 08, 09 are unchanged from the test render (frames 20/100/200/540 judged good). Motion blur is disabled globally (`render.use_motion_blur` off in `setup_render`); it smeared frame 420. All close shots keep ≥2 m clearance to any surface and moderate DOF with no fixed focus distance — focus follows the `TourTarget` empty, so the focus distance is the measured camera-to-target distance each frame. Total length (24 s / 576 frames), lighting remap, output names, CLI, and `shots.json` names/frames are unchanged.

- **05 lantern close-up (257–320):** was 85 mm f/2.8 at 3.0 m shrinking to 2.3 m, which cropped to a single paper panel (frame 300). Now 60 mm f/3.5, camera drifts laterally across the lantern front at 2.7–2.9 m (offsets `(-0.90,-2.70)` → `(0.90,-2.55)` from the measured hero lantern centre), height at lantern-roof (`L.z+0.35`), target on the lit panel — the whole head (roof, panels, collar) should fit with pagoda/water softly blurred behind. UNVERIFIED: not re-rendered.
- **06 eaves/brackets sweep (321–384):** was focused inside the roof body (`-eave*0.3`). Now 50 mm f/4.5, 2.5 m in front of the tier-1 eave edge, target on the bracket line (`-eave*0.75`, `roof_min_z+0.25`) sweeping `±3.0` m. UNVERIFIED: not re-rendered.
- **07 railing/balcony corner (385–448):** was 85 mm f/2.8 at ~2.1 m aimed at the deck floor corner, which produced the blurred wood corner (frame 420). Now 50 mm f/4.5, ~3.5 m outside the tier-0 deck corner (eye-level height `deck+0.28*body`, target mid-height between posts and eave), outside the geometry with the pagoda body behind and petals drifting past. UNVERIFIED: not re-rendered.
- **08 crane up (449–512):** re-checked, unchanged — camera path stays ≥5 m from the nearest eave surface, no DOF, readable profile. UNVERIFIED: not re-rendered.

## Rendering in chunks

`--start`/`--end` are the frames to render in this invocation; the camera and lighting timeline are always the canonical 1–576, so chunks join seamlessly. Use the same `outdir` for every chunk (or separate dirs and copy the PNGs together — names are `frame_%04d.png`):

```bash
blender -b results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend -P tools/blender-tour.py -- tour_frames --start 1 --end 192
blender -b results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend -P tools/blender-tour.py -- tour_frames --start 193 --end 384
blender -b results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend -P tools/blender-tour.py -- tour_frames --start 385 --end 576
ffmpeg -y -framerate 24 -i tour_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 tour.mp4
```

Each run re-disables the original camera and re-stretches the lighting, then renders only its chunk. Run chunks sequentially in the foreground (one Blender at a time) — the original run's parallel halves were killed mid-render and foreground single-process was the reliable path. If `--fps` differs, the canonical tour is `24 × fps` frames (e.g. 720 at 30 fps) and `shots.json` covers 1–720; chunk `--end` values beyond the canonical tour are still rendered (the camera holds its last pose), but long tours need the canonical span.

## Expected time per frame

Original measured: 16 samples, adaptive threshold 0.05, OIDN, 1920×1080, Cycles CPU on an 8-core machine: ~12.7 s/frame (240 frames ≈ 51 min single-process). At the tour default 960×540 (¼ the pixels), expect roughly 4–6 s/frame on the same CPU (Cycles scales sub-linearly; first-frame compile adds overhead). That puts 576 frames at roughly 40–60 min single-process; 854×480 will be faster. UNVERIFIED: no tour frame has been rendered here, so the 4–6 s figure is a projection, not a measurement. Always time one frame (`--start 300 --end 300`) before committing to the full range, and prefer `--samples 16` or lower for previews.

## What is unverified

Script only — Blender was never launched for this task, so nothing below was executed:

- Whether `shot.blend` opens cleanly and all expected objects exist (`Tier*`, `Sorin*`, `Plinth`, `Water`, `MistVolume`, `Lant*`, `Cam`/`CamTarget`). The script falls back to `build_shot.py` constants when the bounding-box measure finds nothing, but framing then follows the fallback.
- The lighting remap: linear stretching of every F-curve (including node-socket `default_value` curves for HDRI rotation, mist, and glow) — correct interpolation and Blender 5 action-layer handling are reasoned from `build_shot.py`/`kit.py`, not run.
- Camera framing and lens/DOF choices (24–60 mm, f/3.5–f/8.0), the nine-shot geometry, and whether close-ups actually frame brackets, railings, lanterns, petals, and the finial without clipping or occlusion. The V1b reframing of shots 05–07 is likewise unrendered: confirm at frames 300/420 that the lantern head and the railing posts + eave both read, and check the log line `motion blur disabled`.
- Blender 5.x API details: `dof.use_dof` / `dof.aperture_fstop` / `dof.focus_object` data paths, `cycles.denoiser` naming, and `TRACK_TO` with a keyframed empty — all guarded with `try/except` but not tested.
- Render speed and the chunk-joins-seamlessly claim (canonical-timeline design, not verified by rendering chunks).
- That `Petals`/`Birds`/`SunDisc`/`Sun`/`MistVolume`/`Water` animate correctly across the stretched timeline rather than finishing early or freezing.

Check `.blend` object names first with `blender -b shot.blend -P kit/tools/inspect.py` (or any object lister) if the tour script reports a fallback geometry, then re-run a two-frame smoke test before the full render.
