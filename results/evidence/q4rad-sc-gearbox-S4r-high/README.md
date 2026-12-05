# Two-stage spur-gear 12:1 reduction box (module 1.5, 20° PA)

Printable, working gearbox. All shafts are parallel to **Z**. Every STL is
exported **in its assembled position** in one common coordinate frame, so the
parts can be printed in place (or re-assembled by matching shaft bores).

## Gear train

| gear | teeth | on shaft | role | z-range (mm) |
|------|-------|----------|------|--------------|
| g1   | 12    | input    | stage-1 pinion   | 4 – 12 |
| g2   | 36    | middle   | stage-1 wheel (compound) | 4 – 12 |
| g3   | 12    | middle   | stage-2 pinion (compound) | 14 – 22 |
| g4   | 48    | output   | stage-2 wheel    | 14 – 22 |

- Stage 1: 36/12 = **3 : 1**, stage 2: 48/12 = **4 : 1** → overall **3 × 4 = 12 : 1** (exact).
- Module **m = 1.5 mm**, pressure angle **20°**, face width **8 mm** (spec 6–10).
- Addendum 1.0·m, dedendum 1.25·m, involute flanks (10 samples/flank), radial
  relief below the base circle, tip/root arcs. Standard proportions → no
  profile shift needed; 12 teeth is at the practical limit but meshes cleanly
  (verified below).
- Centre distances (pitch radii touching):
  - input–middle: `m(Z1+Z2)/2 = 36.0 mm`
  - middle–output: `m(Z3+Z4)/2 = 45.0 mm`, output placed at 45° in XY.
- Backlash: each tooth is thinned **0.1 mm** at the pitch circle
  (`THIN`), giving ~0.2 mm circumferential backlash per mesh (spec ≤ 0.2 mm).

## Phasing (tooth interleaving)

Every gear is generated with a **tooth centred on local angle 0°**. For a mesh
along the line of centres at angle α (driver → driven):

- driver:  a tooth points at the driven gear  → `φ_d = α (mod 360/Z_d)`
- driven:  a tooth *space* faces the driver   → `φ_v = α + 180° − half-pitch (mod 360/Z_v)`

With α₁₂ = 0° and α₃₄ = 45° this gives the baked-in phases
**PHI1 = 0°, PHI2 = 5°, PHI3 = 15°, PHI4 = 3.75°** (see `gearbox.scad`).
Because the phases are exact pitch multiples of the mesh geometry, the
interleave is maintained through a full rotation of every gear.

Rotation coupling (used by the `ANIM` parameter): input `+360°·ANIM`,
middle `−input·Z1/Z2`, output `−middle·Z3/Z4`.

## Parts & housing

- **gear_in / gear_out**: single gear, 5.2 mm bore, centred on its shaft.
- **gear_mid**: compound part — g2 and g3 fused by a 6.5 mm-radius hub; the
  two stages are stacked in Z (g2 at z 4–12, g3 at z 14–22) so the large g2
  and g4 never collide. 5.2 mm bore through the whole part.
- **housing**: open-top tray — base plate (z 0–2) + perimeter wall up to z 26,
  outline = hull of the three tip circles + 2 mm clearance + 2.5 mm wall.
  A 5.2 mm through-hole is cut in the base at each shaft axis, so the box
  locates all three shafts; the open top lets the gear/shaft set drop in
  (a sealed box could not be assembled). Cavity keeps ≥ 2 mm clearance to
  every gear (radial and axial); it never touches a gear.

Assembly envelope: **124.8 × 106.8 × 26.0 mm** (limit 130 × 110 × 50).

## Files

- `gearbox.scad` — parametric source; `PART` selects a part (`"all"`,
  `"gear_in"`, `"gear_mid"`, `"gear_out"`, `"housing"`), `ANIM` ∈ [0,1] turns
  the input one revolution.
- `gear_in.stl`, `gear_mid.stl`, `gear_out.stl`, `housing.stl` — one per part,
  assembled positions, shaft axes ∥ Z.
- `assembly.json` — shaft XY positions, part/gear table, mesh pairs.
- `render.png`, `turning.gif`, `turning.mp4` — render and animation (one full
  input revolution; 72 frames, 15 fps).
- `verify.py` — the verification script described below.

Export commands used:

```
openscad -o gear_in.stl  -D 'PART="gear_in"'  gearbox.scad
openscad -o gear_mid.stl -D 'PART="gear_mid"' gearbox.scad
openscad -o gear_out.stl -D 'PART="gear_out"' gearbox.scad
openscad -o housing.stl  -D 'PART="housing"'  gearbox.scad
```

## Verification

`verify.py` (numpy + matplotlib only) parses the exported STLs and checks:

1. **Watertightness** — every edge of every mesh is shared by exactly two
   triangles: all 4 parts pass with 0 bad edges.
2. **Bounding boxes** — per-part and whole-assembly sizes; assembly is
   124.8 × 106.8 × 26.0 mm, inside the 130 × 110 × 50 limit.
3. **Gear motion** — for each mesh pair, the driver is stepped through one
   full tooth pitch in 360 steps with the driven gear counter-rotated at the
   exact ratio; polygon containment (vertices + edge midpoints) finds
   **0 interpenetrating steps** for both meshes, with a minimum sampled
   flank gap of 0.017 mm (g1–g2) and 0.007 mm (g3–g4) — positive everywhere,
   i.e. the teeth interleave without contact or clash, and the 0.2 mm
   backlash is preserved.
4. Centre distances recovered from the STLs: 36.0 and 45.0 mm (exact).
5. Housing clearance — minimum distance from every gear rim to the cavity
   wall ≥ 1.99 mm (radial) and 2 mm (axial): the housing never touches a gear.
6. **Motion on the actual STL files** — each gear is sliced from its exported
   mesh at the mid-face plane and rotated through one tooth pitch (360 steps,
   driver/driven coupled at the exact ratio); even-odd containment over the
   real cross-section segments finds **0 interpenetrating steps** for both
   meshes, so the delivered meshes themselves turn cleanly.
7. **Dense sweep** — the same containment test at 3600 steps per tooth pitch:
   **0/3600** for both meshes, so no clash hides between the coarse samples.
8. **Contact ratio** — 1.556 (g1–g2) and 1.584 (g3–g4), both > 1: at least
   one tooth pair is always in contact, i.e. transmission is continuous.

Run with `python3 verify.py` → prints `ALL OK`.

## Printing notes

- The STLs are exported in **assembled positions** (one common frame, as the
  spec requires) so they can be verified and re-assembled as-is. For printing,
  drop each part onto the bed: the gears are flat discs with vertical bores and
  print face-down without supports; the housing prints open-side up.
- The 5.2 mm bores take 5 mm steel shafts (ream if your printer shrinks holes).
- Recommended: 0.2 mm layers, ≥ 3 perimeters, PLA/PETG.
- The 0.1 mm tooth thinning is what gives running clearance; do not scale the
  model, or the backlash and centre distances change.