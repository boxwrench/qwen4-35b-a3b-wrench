# 5:1 Planetary Gearbox (OpenSCAD)

A working epicyclic gear train: sun (input), 3 identical planets on a carrier
(output), fixed internal ring gear. Spur gears, module 1.5 mm, 20° pressure
angle, involute tooth flanks, 8 mm face width.

## Tooth counts and ratio

| gear   | teeth | pitch r | tip r  | root r |
|--------|-------|---------|--------|--------|
| sun    | 12    | 9.000   | 10.500 | 7.125  |
| planet | 18    | 13.500  | 15.000 | 11.625 |
| ring   | 48    | 36.000  | 34.500 | 37.875 |

- Reduction (sun fixed-carrier formula): `1 + Nr/Ns = 1 + 48/12 = 5.000` exactly (spec 5:1 ±1%).
- Assembly conditions: `Nr = Ns + 2·Np` → 48 = 12 + 36 ✓; `(Ns + Nr)/3 = 20` integer → 3 planets at 120° ✓.
- Centre distance `a = rs + rp = 9 + 13.5 = 22.5 mm` (planet axes), pin circle r = 22.5.
- Backlash: 0.2 mm total per mesh (tooth thinned by 0.1 mm per flank at pitch), within the ≤0.2 mm spec.
- Radial clearances: planet tip → sun root 0.375 mm; planet tip → ring root 0.375 mm.
- Envelope: Ø82 × 13 mm tall, fits 110 × 110 × 60; main axis = Z.

## Meshing and phasing

All three planets sit at 120°/240°, exact multiples of the sun pitch (30°) and
ring pitch (7.5°), so one phasing rule works for all three:

- Planet local phase: **+10°** = half the planet pitch (20°). This puts a planet
  tooth space exactly on the sun–planet line of centers (interleaves with the
  sun) and a planet tooth exactly on the ring tooth space at 3.75° (interleaves
  with the ring), simultaneously.
- Kinematics used everywhere (STL positions, `assembly.json`, animation):
  `sun_angle = 5 · carrier_angle`, `planet_world_spin = −(5/3) · carrier_angle + 10°`.
- Ring teeth are *internal* involute teeth (thin at tip, fat at root, rack-like),
  generated with the same base pitch (π·m·cos α) as the planets, so the
  planet–ring mesh is conjugate.

## Files

- `gearbox.scad` — parameters at top (`part`, `anim`, module, teeth, backlash…);
  `part="sun|planet1..3|ring|carrier|all"`, `anim` = carrier angle for animation.
- `sun.stl`, `planet_1..3.stl`, `ring.stl`, `carrier.stl` — each part exported
  **in its assembled position**, one common frame (main axis = Z, ring/sun/planet
  teeth z ∈ [0, 8]; carrier disc z ∈ [9, 13] with three ⌀5.0 pins fused, z ∈ [0.5, 9.5]).
  Bores: sun/planet/carrier ⌀5.2 mm; planets turn on the ⌀5.0 carrier pins.
- `assembly.json` — axis, per-part file/role/teeth, gear z-ranges, kinematics note.
- `render.png`, `turning.mp4`, `turning.gif` — still and one full carrier turn
  (sun makes 5 turns; 180 frames at 2° carrier steps).

## Verification (all done headless; run `python3 verify.py` to re-check)

1. **Watertight**: every STL checked edge-by-edge (each undirected edge used by
   exactly 2 triangles) → all 6 parts manifold, 0 defects.
2. **Geometry identity**: STL vertices matched against an independent Python
   re-generation of the same involute profiles → max deviation 7.4e-5 mm, so the
   meshes *are* the verified profiles (tooth counts re-counted from the STLs:
   12 / 18 / 48).
3. **Turning sweep**: carrier 0→72° in 1° steps (sun 0→360°, planets spinning and
   orbiting), point-in-polygon interference test sun–planet, planet–ring,
   planet–planet → **0 interfering samples**. (A 0.25°-step sweep with 40-segment
   flanks shows max 0.0097 mm chord-level touch, i.e. discretization noise, not
   design interference.)
4. **Dimensions from STLs**: bores ⌀5.200, pins ⌀5.000, ring OD 82.0, heights as above.
5. **Animation kinematics**: planet spin is applied relative to the carrier
   (−8/3·carrier), which composes to the correct absolute −5/3·carrier; close-up
   renders at several carrier angles confirm the teeth stay interleaved while
   turning (an earlier −5/3-relative variant mis-phased the planets and was fixed).

Re-export: `openscad -D 'part="sun"' -o sun.stl gearbox.scad` (etc.).
Animate: `openscad -D 'part="all"' -D 'anim=36' --camera=0,0,6.5,62,0,25,225 --imgsize=854,480 -o f.png gearbox.scad`.