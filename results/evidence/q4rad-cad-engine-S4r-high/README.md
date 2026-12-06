# Inline-four engine — printable, watchable, checked

An OpenSCAD model of a four-cylinder inline engine: crankshaft, four connecting
rods, four pistons (with integral piston pins) and a front-cut-away block.
All parts are exported as watertight STLs in the assembled position at the
reference pose (crank angle 0°), in one common coordinate frame
(X along the crankshaft, Y lateral, Z up, millimetres).

## Files

| file | what |
|---|---|
| `engine.scad` | parametric source; parameters at the top |
| `crank.stl` | crankshaft: 5 mains, 4 crankpins, 8 webs + counterweights |
| `rod1..4.stl` | connecting rods, cylinders 1–4 (x = −69, −23, +23, +69) |
| `piston1..4.stl` | pistons with integral 8 mm pins, cylinders 1–4 |
| `block.stl` | fixed block: 4 bores, main bearings, front half (y<0) removed |
| `assembly.json` | part list with roles (`crank`, `rod`, `piston`, `fixed`) |
| `viewer.html` | interactive three.js viewer (play/pause, speed, orbit, zoom) |
| `turning.mp4` | 10 s, 1280×720, 24 fps, one full crank revolution |
| `render.png` | still render at crank angle 30° |

Run the viewer with `python3 -m http.server` and open
`http://localhost:8000/viewer.html`.

## Design (key numbers, mm)

- **Crankshaft** on the X axis. Main journals Ø16 × 12 long at x = 0, ±46, ±92;
  crankpins Ø14 × 16 long at x = ±23, ±69 on a throw radius of 20 (stroke 40).
  Firing order 1–3–4–2: at θ = 0 the pins of cylinders 1 and 4 are at z = +20,
  those of 2 and 3 at z = −20. Eight webs (9 thick) join each journal to its
  pin; each web carries a counterweight lobe opposite its pin (tip radius 28).
- **Rods**: 72 between centres. Big-end bore Ø14.4 over the Ø14 crankpin
  (0.2 radial clearance), small-end bore Ø8.4 over the Ø8 piston pin.
  The rod is a flat plate (shank 8 × 12) whose hole axes lie along X; at
  θ = 0 every rod is vertical with its centreline in the plane y = 0.
- **Pistons**: Ø35.4 (spec max 35.6) in Ø36 bores (0.3 radial clearance),
  38 tall, 6 mm crown, open skirt with a Ø27 cavity. The Ø8 × 28 pin is part
  of the piston, axis along X (parallel to the crank axis), embedded 0.5 mm
  into each skirt wall. At θ = 0 the pin centres are at z = 92 (cyl 1, 4) and
  z = 52 (cyl 2, 3); over the revolution they run 52…92 (stroke 40).
- **Block**: bores Ø36 at x = −69, −23, 23, 69 from z = 36 to the deck at
  z = 124, with a conical mouth lead-in (Ø40 → Ø36 over z = 30…36) so the
  tilted rod shank clears between crankcase and bore; a Ø74 crankcase cavity
  (r = 37, x ±90) clears the crank and rod swings; bulkhead bearing walls at
  x = 0, ±46 carry Ø16.4 bearing bores (0.2 radial clearance) — the mains
  run in real bearings; the ends support the x = ±92 journals. The front
  half (y < 0) is cut away so the mechanism is visible; the cylinder walls
  behind the pistons (y > 0) are kept.

## Motion

The crank turns by θ about +X (right-handed). Crankpin centre of cylinder *i*:
`(y, z) = (−20·sin(θ+φᵢ), 20·cos(θ+φᵢ))` with φ = 0°, 180°, 180°, 0°.
Piston pin height is the slider-crank solution
`z = z_pin + √(72² − y_pin²)`; the rod tilt is `β = asin(y_pin/72)`.
`engine.scad`, `viewer.html` and the frame capture all use these same
expressions, so the STLs, the animation and the interactive viewer agree.

## Why nothing collides over the full revolution

Clearances were computed first (`tmp/geom_numbers.py`), then verified from
the exported geometry with an exact CGAL interference sweep:

- Piston↔bore: 0.3 radial all round; adjacent pistons keep a 10.6 gap;
  piston pins (tips at ±14 from the bore axis) stay inside their own bore
  column; crowns reach z = 116 at TDC, 8 below the deck; the skirt bottom at
  BDC (z = 38) stays inside the bore, which starts at z = 36.
- Rod big-end (outer R13, width 10) vs crank webs: the big end is axially
  centred on the 16-long crankpin, leaving 3 mm to each adjacent web face for
  the whole rotation. Its outer reach (20+13 = 33) stays 4 inside the
  R37 crankcase cavity; counterweight tips (R28) keep 9 mm.
- Rod shank (12 wide, ±16.1° swing): at the bore-mouth plane z = 36 its
  worst lateral reach is 17.2 vs the 18 bore radius; below that the conical
  mouth lead-in (R20 at z = 30) takes over, and further down every shank
  corner stays inside the R37 cavity (worst 35.4). Swept numerically every
  0.25° of crank angle.
- Mains run in Ø16.4 bearings in the bulkhead walls (0.2 radial); the crank
  crosses the bulkheads only through those bearings (webs keep 2 mm axially);
  pistons clear the bulkheads by ≥1.3 axially; the crank ends flush with the
  block faces.
- Every STL was re-imported and checked watertight (each edge shared by
  exactly two triangles) and its bounding box compared against the design
  values (`tmp/check_stl.py`).
- **Exact interference sweep**: OpenSCAD/CGAL intersected every pair of moved
  parts (crank↔rod/piston/block, rod↔block/piston/rod, piston↔block/piston)
  using the exported STLs themselves, at 24 crank angles (every 15°), at 72
  angles (every 5°) and finally at **every degree of the revolution
  (360 angles)**; all results are empty solids — nothing collides anywhere
  in the revolution. The sweep caught two real faults (BDC skirt and shank
  grazing the block at the bore mouth) that the analytic check had missed;
  both were fixed by the lower bore mouth + funnel and the wider cavity.
- Every STL is a single connected solid (union-find over welded vertices),
  so each printed part is one piece.
- The animation was inspected at 0°, 90°, 180°, 270° (all four pistons level
  at 90°/270°, rods vertical at 0°/180°), and rendered frames were checked
  for floating or intersecting parts.

## How it was checked

1. `python3 tmp/geom_numbers.py` — layout, kinematics and clearance table.
2. `openscad --export-format binstl` per part; `python3 tmp/check_stl.py`
   — watertightness, volumes and bounding boxes of all ten STLs.
3. `tmp/interference.scad` — CGAL pairwise intersection of the exported STLs
   at every crank angle in 1° steps (360 angles; also 24/72-angle passes);
   all empty. `tmp/verify_all.sh` re-runs every check.
4. Headless Chrome renders of `viewer.html` at several crank angles
   (composition, pose and clearances verified visually).
5. 240 headless captures (1.5° steps) assembled with ffmpeg into
   `turning.mp4` (10.0 s, 24 fps, 1280×720).
