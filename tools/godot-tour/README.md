# Godot tour film (script only — no Godot run was made to verify this)

A scripted ~60 s camera path through Qwen's explorable pagoda: far views,
close details, a pause at the doorway looking in, in through the door,
through the lit hall, up the real stair runs tier by tier (with a pause at
the first landing looking up the next flight), out through the top window
to the balcony for a slow 180° pan, a slow pan up the finial, and back out
to a far wide. A warm travelling interior light (plus a small ambient bump
and the lanterns forced on) keeps the interior readable while the exterior
keeps the dusk look. It exists so the ending-orbit clip we already have can
be replaced by a complete tour.

## Files

- `tour.gd` — the autoload script. Copy it into a **copy** of the project
  (never edit the original run folder) and register it as `Tour`.
- `run-tour.sh` — copies the project to `results/godot-tour/game`, registers
  `Tour` in the copy, sets the copy to 1280×720, and records
  `results/godot-tour/tour.avi` (absolute path).
- `README.md` — this file.

## How it works

`tour.gd` only acts when env `PGTOUR=1`. When active it:

1. Finds the `Player` node in the current scene (it polls in `_process`
   until the scene is ready, since autoloads start before the main scene).
2. Disables the walker (`set_physics_process(false)` /
   `set_process(false)` / `set_process_unhandled_input(false)` /
   `set_process_input(false)`, velocity zeroed, player `Cam` un-current) so it
   cannot walk or fire the `reached_top` ending, releases the captured
   mouse, and adds its own `Camera3D` (`fov 55`, `near 0.05`, `far 600`,
   matching the ending camera in `game/main.gd`) and makes it current.
3. Adds a warm `OmniLight3D` (`(1.0, 0.62, 0.25)`, range 10 m, shadow off)
   as a child of the camera so it travels with it, plus a small ambient
   bump (`+0.35` while inside) and a forced pagoda lantern level while
   inside. Its energy is `3.0 × inside` (`inside` from `_inside_factor`):
   0 outside (dusk look kept), ramping up during the doorway pause so the
   hall reads through the door, 1 through the climb, fading during the
   balcony exit. Whether the ambient bump and the lantern force survive
   `main._process` (which also writes both every frame) depends on
   autoload `_process` order and is **unverified** — the travelling Omni
   is the order-independent fill.
4. Steps the camera once per rendered frame in `_process` (frame counts,
   not wall time, for `--fixed-fps 24`). Frames 0–1439 = 10 shots:

   | Shot | Frames | What it shows |
   |---|---|---|
   | 1 | 0–107 (108) | Far wide approach from the grounds: (8, 5, −32) → (−4, 3.5, −24), look (0, 6, 0) |
   | 2 | 108–215 (108) | Slow orbit, radius 20 m at height 11, −55°→+55° about −Z |
   | 3 | 216–287 (72) | Close push-in on +X eave/brackets/lantern: (11, 3.2, 4.5) → (8.2, 2.4, 1.8) |
   | 4 | 288–383 (96) | Walk toward the doorway, stop just outside: (0, 2.2, −10.5) → (0, 2.2, −7.5), look (0, 1.95, 3) |
   | 5 | 384–431 (48) | Establishing pause at the doorway looking in (hold at (0, 2.2, −7.5), interior fades up) |
   | 6 | 432–527 (96) | Walk in to the tier-0 hall centre: (0, 2.2, −7.5) → (0, 1.95, −0.5), look forward (+Z stairs) |
   | 7 | 528–1151 (624) | Climb all four stair runs (see below), eye = step top + 1.7 m, 36-frame look-ahead + 0.35 m up |
   | 8 | 1152–1295 (144) | Through the tier-4 −Z west window, rise to the balcony (eye 20.95 m), slow 180° pan (−Z → +X → +Z) |
   | 9 | 1296–1367 (72) | At the top: slow pan up the finial (tip ~23.5 m), then to the horizon |
   | 10 | 1368–1439 (72) | Pull-out crane: (0, 20.95, −4) → (−14, 10, −34), look (0, 10, 0) |

   Ground positions are lerped with a smoothstep ease; shot 2 keeps a
   constant angular speed; shot 7 uses explicit per-segment frame counts
   (see `_build_climb`) and looks 36 frames ahead, so landing turns ease
   over ≥1.5 s.
5. Drives the project's own time-of-day control: each frame it sets
   `main.t` (the `PGT` offset variable in `game/main.gd`, `DAY_LENGTH=150 s`)
   from `t=31` (late afternoon, golden) to `t=38` (dusk, lanterns at ~96%).
   `main._process` then updates the sky/sun and calls
   `pagoda.set_lantern_level()` as usual. (Overwriting `t` every frame makes
   `main`'s small `t += delta` drift negligible.)

`run-tour.sh` (bash, run from the workspace root) does exactly:

1. Errors out if `results/runs/q4-gd-t3-S4r-high/gd_t3/game` is missing.
2. `rm -rf results/godot-tour/game`, then `cp -R` the project and
   `tour.gd` there. The original run folder is never touched.
3. Inserts `Tour="*res://tour.gd"` right after the `Game=` line in the
   copy's `project.godot` (inside `[autoload]`; appending at EOF would
   land under `[rendering]` and be ignored), and sets
   `window/size/viewport_width=1280` / `viewport_height=720` in the **copy
   only** (the project default is 1920×1080; `--resolution` alone did not
   change the movie size in the test render — unverified).
4. Runs `$INKLING_REPO/tools/bin/godot -w --path results/godot-tour/game
   --write-movie results/godot-tour/tour.avi --fixed-fps 24
   --quit-after <frames> --resolution 1280x720` with `PGTOUR=1` (absolute
   movie path via `$PWD`). `INKLING_REPO` defaults to
   `$HOME/models/inkling-2-mini-3d-coder`. The `-w` flag spelling and the
   viewport fix are **unverified** (no Godot run was made).

## Geometry taken from the code (all unverified — no Godot run was made)

Pagoda centre is the origin. `game/pagoda.gd`: voxel edge `E=0.5 m`, voxel
centres at `index × E` with half-extent 0.25 m (`lib/voxel.gd`), `FH=8`
voxels = 4 m floor-to-floor, widths `round(12·0.87^i)` voxels:

- Half-widths 6.0 / 5.0 / 4.5 / 4.0 / 3.5 m; floor tops 0.25 / 4.25 / 8.25 /
  12.25 / 16.25 m; eye heights 1.95 / 5.95 / 9.95 / 13.95 / 17.95 m.
- Entrance on the −Z face of tier 0: wall at z=−6 m (voxels centred −6.0,
  inner face −5.75), gap x∈[−1.25, 0.75]; spawn at (0, 0.95, −19); apron
  30×30 m (top 0.5 m) with a step at z=−7. Opening top is 2.25 m
  (carve `y0+1..y0+4`), so the apron eye (2.2 m) clears it without a duck.
- Stair runs (`stair_runs`, 3 voxels = 1.5 m wide at the +Z wall, 8 steps):

  | Run | dir | xw0 | zc | step tops (voxel) | eye (top+1.7) | arrival |
  |---|---|---|---|---|---|---|
  | 0→1 | +1 | −4.5 | 4.5 | 0.75–4.25 | 2.45–5.95 | (−0.5, 4.25 top, 4.5) |
  | 1→2 | −1 | +3.5 | 3.5 | 4.75–8.25 | 6.45–9.95 | (−0.5, 8.25 top, 3.5) |
  | 2→3 | +1 | −3.0 | 3.0 | 8.75–12.25 | 10.45–13.95 | (+1.0, 12.25 top, 3.0) |
  | 3→4 | −1 | +2.5 | 2.5 | 12.75–16.25 | 14.45–17.95 | (−1.5, 16.25 top, 2.5) |

  Shot 7 walks one point per step at `step_top + 1.7` (top step eye equals
  the next floor eye, so the climb is level at each arrival) with hall
  centre-line walks between the arrival and the next foot. The 48-frame
  hold at the tier-1 arrival is the first-landing pause looking up run 1.

## Stairs / clearance assumptions (please check before calling it done)

- **Eye = walking-surface top + 1.7 m.** Tops are the rendered voxel tops
  (`voxel_index × 0.5 + 0.25`): floor tops `i×4 + 0.25`, step tops
  `(y0+1+s)×0.5 + 0.25`. The step collider tops in `pagoda.gd`
  (`(y0+2+s)×0.5`) sit 0.25 m *above* the visual tops; the floor collider
  top matches the visual top. The camera (no collision) follows the
  visual tops. If Godot's voxel faces land 0.25 m off, the camera may float
  ~0.25 m low/high — **unverified**.
- **Centre line.** The camera follows the stair lane centre (`zc`) and
  hall centre-line waypoints. Perimeter clearance is 1.25 m by
  construction: inner wall face `hw − 0.25` minus lane centre `zc` and
  minus lane foot `|xw0|` (each is exactly 1.25 m; see table above and
  `wi − 3` lane placement).
- **Exceptions (geometry, not oversights).** (a) The doorway is traversed
  through its 2 m gap (paused 1.5 m outside, so the pause itself is
  ≥1.2 m from the wall plane). (b) Shaft side rails sit 1.0 m from the
  lane centre by construction; the camera stays on the centre and does
  not cross them. (c) Arrivals sit on the next (narrower) tier, so the
  +Z clearance there is 0.25–0.75 m; the camera leaves the lane immediately
  and regains ≥1.2 m within ~1 m of travel. (d) The tier-4 −Z window
  transit and the eave overhang are flown around (out to z=−6.2 m before
  rising; eave edge ±5.0 m). The climb stages just inside the west window
  (−2.0, −2.8), 0.7 m from the wall plane. All of this is computed from `pagoda.gd`
  arithmetic, not from a render — **unverified**.
- **Turns.** Look is a 36-frame look-ahead (≥1.5 s) plus 0.35 m up, so
  landings ease; position easing is per segment (smoothstep). The 36-frame
  look-ahead value and the per-segment easings are the implementation of
  "ease turns over at least 1.5 s" — **unverified in motion**.
- **Balcony / finial.** Eave top `(y0+6)×0.5 + 0.25 = 19.25 m`, eye
  20.95 m; tier-4 −Z windows are at x≈±2.0 m (no centre window: exiting at
  x=0 would clip solid wall — the old shot 7 did). Exit uses the west
  window (x=−2.0) because the tier-4 arrival is at x=−1.5. The exit
  passes low (18.05 m, inside the 17.25–18.25 m opening) and rises only
  beyond the eave edge. Finial tip ~23.5 m (`(TIERS−1)×FH + 8` plus rings).
  All heights are index arithmetic — **unverified**.
- **Light order.** `main._process` and the `Tour` autoload both write
  `ambient_light_energy` and call `set_lantern_level()`; whichever runs
  last wins. The travelling Omni (camera child, energy 3.0, range 10 m,
  warm orange, shadow off) is the only order-independent fill. Shadow off
  means it leaks through voxels — chosen for readability; with shadows on
  the interior would go dark again. **Unverified** (needs a `PGTOUR=1`
  render to confirm the order and the leak).

## How to adjust a waypoint

Edit in `tools/godot-tour/tour.gd` (comments mark each shot):

- Move a shot: change its `_shotN` function's start/end `Vector3`s.
- Change a shot's length: change its `FN` constant **and** the chained
  `if` offsets in `_place()` and `TOTAL` so the sum stays 1440 (or change
  `TOTAL` and `--quit-after` together if you want a longer/shorter film).
  Shot 7's segment frames in `_build_climb()` must sum to `F7`.
- Re-route the climb: edit the `[waypoint, frames]` list in `_build_climb()`
  (one entry per step top + 1.7 m eye, plus hall links; duplicate a point
  with the same position to hold a pause). Keep every flight at 72–96
  frames (3–4 s) and keep the 36-frame look-ahead in `_shot7()`.
- Change the day→dusk window: `T_START` / `T_END` (remember `t` is in
  seconds of the 150 s `DAY_LENGTH` cycle; noon is `t=0`, dusk `t≈37.5`).
- Change the framing: `_cam.fov` in `_try_setup()`.
- Change the interior light: `LIGHT_ENERGY` / `LIGHT_RANGE` and the ramp
  in `_inside_factor()` (keep peak 2–4 and range 8–12).

Then re-copy with `run-tour.sh` (it resets `results/godot-tour/game`).

## Rendering a few test stills

`PGTOURFRAMES` limits the run — `run-tour.sh` passes it to both Godot's
`--quit-after` and the `Tour` autoload (which calls `quit()` after that many
tour frames, so even a manual `PGTOUR=1 PGTOURFRAMES=N godot --path …` stops):

```
PGTOURFRAMES=120 bash tools/godot-tour/run-tour.sh   # still from shot 1
PGTOURFRAMES=432 bash tools/godot-tour/run-tour.sh   # doorway pause (shot 5)
PGTOURFRAMES=1440 bash tools/godot-tour/run-tour.sh  # full ~60 s film
```

`--write-movie` writes a frame sequence to `results/godot-tour/tour.avi`
(Godot names image-sequence frames there); extract stills with ffmpeg/verapng
as you prefer. Omitting `PGTOURFRAMES` renders the full 1440 frames.

## What is unverified (please check before calling it done)

**Nothing in this folder has been executed.** No Godot run, no movie, no
still was produced for this task; the script was written from reading the
code only. Specifically unverified:

- GDScript syntax/typing (e.g. `set_process` availability on the player
  node, `_main.get("t")` / `_main.t` access, `_pagoda.call(...)`, array
  `as Vector3` casts, `_climb_pos` indexing).
- The `_build_climb()` frame sums (every segment's `[point, frames]` must
  total `F7=624` and `_climb_frames` must end at `F7`); a miscount makes
  the climb too fast/slow or truncates the end.
- Light order vs `main._process` (ambient bump + lantern force) and the
  shadow-off leak; whether the doorway pause reads as lit through the
  2 m gap.
- 1280×720 record size: the viewport rewrite in the copy's `project.godot`
  plus `-w --resolution 1280x720` is the standard fix but was not exercised;
  `movie path absolute` relies on `$PWD` at launch.
- Floor/step top convention (0.25 m offsets above), window/eave exit
  clearances, and the 1.0 m shaft-rail / 0.25–0.75 m arrival exceptions
  (see Stairs / clearance assumptions).
- Framing: exterior waypoints were chosen from dimensions only (no render
  checked); trees (14, at 22–42 m), pond (20, 14), and lantern posts may
  sit in shot 1/2 sightlines differently than expected.
- Shot 9 looks up at the finial from 4.0 m away with a 0.05 m near plane;
  safe only because the camera is offset in z (no degenerate `look_at`).
- `run-tour.sh` was syntax-checked by reading only; the `sed` inserts, the
  Godot binary path, and `--write-movie` output naming were not exercised.
