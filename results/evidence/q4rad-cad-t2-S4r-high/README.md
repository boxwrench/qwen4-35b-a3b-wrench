# Parametric PCB enclosure (OpenSCAD)

Two-part 3D-printable enclosure for a 60 × 40 × 1.6 mm PCB with M3 mounting
holes 3.5 mm from each edge, components up to 12 mm above the board, and a
USB-C receptacle on the left short edge.

## Files

- `enclosure.scad` — the fully parametric source
- `base.stl` — base, exported in print orientation (floor on the bed)
- `lid.stl` — lid, exported in print orientation (flat outer face on the bed,
  flipped; no counterbores, so nothing needs support)
- `assembly.stl` — both parts assembled in place, board removed
- `renders/` — headless OpenSCAD renders (assembly, base, base interior, lid,
  `section.png` cutaway of the base walls/floor/standoffs, and
  `fit_check.png`: cutaway with ghost board/component envelope showing fit)

## Fastening choice

**M3 screws into heat-set inserts (4.0 mm holes), not snap fits.** Reasons:

- Heat-set inserts give a strong, wear-resistant thread that survives repeated
  opening/closing; snap tabs on a 2 mm wall fatigue and crack after a few cycles.
- The enclosure will likely be opened for debugging/rework; screws are reusable.
- Snap fits at this scale need flexible living-hinge geometry that is hard to
  print reliably without supports and gives no positive clamping of the lid.
- Everything stays printable without supports: the insert holes are vertical
  cylinders opened upward at the rim.

Screws used: 4 × M3×8 for the lid (2 mm lid + 6 mm insert engagement),
4 × M3×5 for the board (1.6 mm PCB + 3.4 mm into the standoff pilot holes).

## Key parameters (top of `enclosure.scad`)

- `board_length`, `board_width`, `component_height` — required top-level
  variables; every other dimension is derived from them.
- `part = "assembly";` — select `"base"`, `"lid"` or `"assembly"`, e.g.
  `openscad -D 'part="lid"' -o lid.stl enclosure.scad`.

standoff_height: 6.0

(the board's bottom-left corner sits at (0, 0, 6.0) in base coordinates; the
floor top is at z = 2.0, so the posts are 4.0 mm tall.)

## Fit rules (default values)

- Wall and floor thickness: 2.0 mm everywhere.
- Cavity: 60.6 × 40.6 mm (board + 0.3 mm clearance per side), from the floor
  top (z = 2.0) to the rim at z = 19.9.
- Rim height = max(standoff_height + board_thk + component_height + clearance,
  USB opening top + wall) — for the default board this is
  6.0 + 1.6 + 12 + 0.3 = 19.9 mm, so there is exactly 0.3 mm above the
  12 mm component envelope (component top at z = 19.6). The second term
  guarantees the USB opening stays a closed hole in the wall even for very
  short components (e.g. component_height = 2 → rim 14.7, opening top
  12.7 + 2.0 mm of wall above it).
- Board sits on four Ø6.5 standoffs at the hole positions (3.5 mm inset),
  with Ø2.6 × 3.5 pilot holes for self-tapping M3 screws.
- USB-C: rounded-rectangular opening through the left wall (x = 0 edge),
  centred at y = board_width/2 = 20, z = standoff_height + 3.2 = 9.2.
  Opening envelope 12.5 × 7.0 mm (z 5.7–12.7, y 13.75–26.25) — sized for the
  plug overmould clearance; the 9.0 × 3.4 receptacle mouth passes through it.
  1.0 mm corner radii help bridging over the opening when printing.
- Lid: flat 2 mm plate resting on the rim, flanged 5 mm beyond the outer
  walls, with four Ø3.4 clearance holes aligned to the corner bosses. Corner bosses are Ø7 cylinders at the outer corners with
  Ø4.0 × 6.0 heat-set insert holes opening upward.

## Checks performed and how the fit was verified

1. **Derived dimensions** (python script mirroring the SCAD arithmetic):
   rim 19.9; component clearance to rim 0.3; USB opening z 5.7–12.7 inside the
   0–19.9 wall; 1.5 mm of material around each insert hole; 0.83 mm between
   each insert hole and the cavity corner; lid hole edge margin 3.3 mm.
2. **STL measurements** from the exported meshes:
   - All three STLs are watertight/manifold (every edge shared by exactly
     two triangles).
   - Bounding boxes: base x[−5.8, 65.8] y[−5.8, 45.8] z[0, 19.9];
     lid z[0, 2] (flat on the bed); assembly z[0, 21.9].
   - USB opening measured on the outer-wall plane: vertices bound exactly
     y 13.75–26.25 and z 5.70–12.70, none strictly inside the envelope.
   - Four standoff tops at z = 6.0 (438 vertices each) and pilot-hole floors
     at z = 2.5 confirm standoffs and pilots at all four hole positions.
3. **Visual verification**: headless OpenSCAD renders (`renders/`) confirm the
   standoffs, bosses, USB slot, and lid placement; nothing floats or
   intersects. CSG intersection tests of ghost solids against the parts
   (board, component envelope, plug overmould) all return empty volumes — a
   shifted-envelope control does intersect, proving the test is live.
4. **Parametric re-render** with `board_length/board_width/component_height`
   = (90, 55, 20), (45, 30, 8), (120, 80, 30), (30, 20, 5), (60, 40, 2): all
   export without warnings; measured rim heights match the formula
   (27.9 / 15.9 / 37.9 / 12.9 / 14.7 mm) exactly, so all fit rules scale with
   the board. Even at 30 × 20 the USB opening (12.5 wide, centred) stays
   inside the wall, and at component_height = 2 the rim rises to keep 2 mm of
   wall above the opening.
5. `selfcheck cad` → READY.

## Printing

- Base: as exported, floor down. Measured overhang scan of `base.stl`:
  the only downward-facing faces are the USB opening ceiling (flat span
  ≈ 10.5 mm between the 1 mm corner radii — a standard FDM bridge, no
  supports needed); every other face is vertical or upward-facing (the
  pilot/insert holes are open at their tops, so they have no ceilings).
- Lid: as exported, flipped with the flat outer face on the bed; the
  overhang scan finds zero flagged faces — holes are vertical cylinders,
  nothing needs support.