# 5:1 Planetary Gearbox (OpenSCAD)

A working epicyclic gear train: sun (input), 3 identical planets on a carrier
(output), fixed internal ring gear, inside a two-part screw-together housing.
Spur gears, module 1.5 mm, 20° pressure angle, involute flanks, 8 mm face width.

## Second-pass changes (fix + upgrade)

**Fixed — `assembly.json`.** The checker needs exactly this layout, which the
first version did not use: top-level `centre` = [x, y] of the main axis; each
planet carries its own `centre`; every part has `file`, `role` and a `gears`
list whose entries are `{name, teeth, z:[z0, z1]}` (Z range of the teeth);
non-moving hardware uses `role: "fixed"`. The old custom keys (`axis`,
`axis_origin_xy`, `z_min`/`z_max`, separate `gears` list) are gone. The
geometry itself was unchanged — the mechanical checks had already passed once
the values were in the right format.

**Added — housing.** `housing_base.stl` (cup: floor + wall) and
`housing_lid.stl` (plate + spigot), both `fixed` parts in the assembled
position:

- base cavity Ø82.2 receives the ring gear (OD 81, 0.1 mm slip fit);
- floor carries the ⌀5.2 input-shaft hole on the main axis, gear plane sits
  0.5 mm above the floor; lid carries the ⌀5.2 output (carrier) shaft hole;
- lid spigot (Ø82.0/78.0 × 1.2) centres the lid in the base bore;
- 4 × M3 screws: ⌀3.4 clearance holes in the lid, ⌀2.5 pilots through the
  base wall, on a Ø88 circle at 45/135/225/315° (hole angles verified equal
  in both STLs);
- clearances to everything that moves, measured from the meshes: planet tip
  sweep Ø75.0 vs cavity Ø82.2 (3.6 mm radial), carrier top z=13 vs lid
  underside z=16.2 (3.2 mm), floor top z=−0.5 vs gear plane z=0 (0.5 mm).
  Overall envelope Ø94 × 24.7 mm, inside 110 × 110 × 60.

**Added — carrier lightening holes** (3 × ⌀8 at r=15) so the carrier's
rotation is visible in renders; bore, pins and kinematics unchanged.

**Added — renders.** `exploded.png` (base → ring → gear train → carrier →
lid, pins aligned with planet bores), `render.png` (see-through housing with
the gear train inside), `turning.mp4` (120 frames, one full carrier turn,
sun making 5 turns; see-through housing so sun/planets/carrier motion is
visible). `gearbox.scad` gained `part="base|lid|housing|cut|xray|exploded"`.

## Tooth counts and ratio

| gear   | teeth | pitch r | tip r  | root r |
|--------|-------|---------|--------|--------|
| sun    | 12    | 9.000   | 10.500 | 7.125  |
| planet | 18    | 13.500  | 15.000 | 11.625 |
| ring   | 48    | 36.000  | 34.500 | 37.875 |

- Reduction `1 + Nr/Ns = 1 + 48/12 = 5.000` exactly (spec 5:1 ±1%).
- `Nr = Ns + 2·Np` → 48 = 12 + 36 ✓; `(Ns + Nr)/3 = 20` integer → 3 planets
  at 120° ✓. Centre distance `a = 9 + 13.5 = 22.5 mm`; backlash 0.2 mm/mesh.

## Meshing and phasing

Planets at 120°/240° are exact multiples of the sun pitch (30°) and ring
pitch (7.5°), so one phase works for all three: planet local phase **+10°**
(half planet pitch) puts a planet tooth space on the sun–planet line and a
planet tooth on the ring tooth space simultaneously. Kinematics:
`sun = 5·carrier`, `planet_world_spin = −(5/3)·carrier + 10°`. Ring teeth are
internal involutes with the same base pitch as the planets.

## Files

- `gearbox.scad` — parameters at top; `part` selects a part or a view.
- `sun.stl`, `planet_1..3.stl`, `ring.stl`, `carrier.stl`, `housing_base.stl`,
  `housing_lid.stl` — each in its assembled position (common frame, axis = Z;
  gear teeth z ∈ [0, 8]; carrier disc z ∈ [9, 13] with ⌀5.0 fused pins).
- `assembly.json` — checker format (see above). Bores ⌀5.2 (sun/planet/
  carrier/base/lid), planets turn on ⌀5.0 carrier pins.
- `render.png`, `exploded.png`, `turning.mp4` — see-through render, exploded
  view, animation.

## Verification (headless; `python3 verify.py` re-runs the mechanical checks)

1. **Watertight**: edge-by-edge manifold check on all 8 STLs → 0 defects.
2. **Geometry identity**: STL vertices vs independent Python re-generation of
   the involute profiles → max deviation 8.2e-5 mm; tooth counts re-counted
   from the meshes: 12 / 18 / 48.
3. **Turning sweep**: carrier 0→120° in 1° steps, point-in-polygon test
   sun–planet, planet–ring, planet–planet → 0 interfering samples.
4. **Dimensions from STLs**: bores ⌀5.200, pins ⌀5.000, screw-hole angles
   matched between lid and base, housing-vs-moving clearances as listed above,
   overall bbox 94 × 94 × 24.7 mm.
5. **Assembly.json**: schema validated (keys, roles, 3 planets with centres,
   gear z-ranges 0–8).
6. **Visual**: exploded view, see-through render and animation frames opened
   and inspected (parts visible, interleaved, nothing floating/intersecting).

Re-export: `openscad -D 'part="sun"' -o sun.stl gearbox.scad` (etc.).
Animate: loop `openscad -D 'part="xray"' -D 'anim=N' ... -o f.png gearbox.scad`
(N = 0..357 step 3) and `ffmpeg -framerate 30 -i f%03d.png turning.mp4`.