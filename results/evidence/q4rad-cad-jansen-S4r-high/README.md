# Theo Jansen walking leg — one printable Strandbeest leg

A Jansen linkage leg in OpenSCAD: turning the crank (red, Z–X) makes the foot
(purple triangle, tip S) walk. All lengths are the spec values in millimetres,
scaled x2. The linkage moves in the XY plane; every pin axis is parallel to Z.

## Files

| file | what |
|---|---|
| `jansen_leg.scad` | the source; all parameters at the top |
| `frame.stl`, `crank.stl`, `bar_j.stl`, `bar_k.stl`, `tri_bde.stl`, `bar_c.stl`, `bar_f.stl`, `foot.stl` | one STL per part, each a closed solid exported **in its assembled position at the reference pose** (crank angle 0, crank along +X), all in one coordinate frame |
| `assembly.json` | parts and roles (`crank`, `bar_j`, `bar_k`, `tri_bde`, `bar_c`, `bar_f`, `foot`, `fixed`) |
| `viewer.html` | interactive three.js viewer (play/pause, speed, orbit, zoom); run `python3 -m http.server` and open it |
| `turning.mp4` | 11 s, 1280x720, 24 fps — one full crank revolution, slow camera orbit |
| `render.png` | still of the assembly at the reference pose |

Re-export a part with, e.g.:

    openscad -D 'part="crank"' -o crank.stl jansen_leg.scad

## Design

Seven moving parts, one per link, plus a fixed frame plate that carries the two
fixed pivots Z and Y:

- `crank` Z–X, `bar_j` X–W, `bar_k` X–U, `tri_bde` (triangle Y-W-V),
  `bar_c` Y–U, `bar_f` V–T, `foot` (triangle T-U-S, tip S solid — the ground
  contact).

**Joints.** Every joint is a 5.2 mm hole (for a 5 mm pin) in each part that
meets there, except one part per joint carries a fused 4.8 mm pin (under the
5.0 mm limit) that runs up through the holes of the parts above it:

| joint | fused pin on | 5.2 holes in |
|---|---|---|
| Z | frame | crank |
| Y | frame | tri_bde, bar_c |
| X | crank | bar_j, bar_k |
| W | bar_j | tri_bde |
| V | tri_bde | bar_f |
| U | bar_k | bar_c, foot |
| T | bar_f | foot |

**Stacking.** The parts sit in eight Z layers with 1.5 mm gaps, bottom to top:
frame (z 0–4), crank (5.5–9.5), bar_k (11–15), bar_j (16.5–20.5), tri_bde
(22–26), bar_c (27.5–31.5), bar_f (33–37), foot (38.5–42.5). Two parts can
never touch because they never share a Z band; the only geometry that crosses
layers is the fused pins, which pass through concentric 5.2 mm holes
(0.4 mm diametral clearance).

## How collisions were ruled out over the whole revolution

1. **Kinematics** (`tmp/fk.py`): a circle–circle forward-kinematics solver
   reproduces the reference pose to <0.005 mm and tracks the mechanism through
   a full 360° crank revolution in 0.5° steps. All eleven link-length
   constraints stay satisfied to 5.7e-14 mm; no singularities (the circles
   always intersect properly), so no branch can flip.
2. **Pin clearance** (`tmp/clearance.py`): for every fused pin, the minimum
   distance from the pin axis to every *foreign* part's footprint (the 2D hull
   of its joint circles) was computed at every 1.5° of the revolution. The
   worst case is the frame's Y pin vs bar_k at **3.42 mm**; everything else is
   > 18 mm. Pins only ever share a joint with concentric holes.
3. **Watertightness** (`tmp/check_stl.py`): every exported STL was parsed and
   checked — each edge is shared by exactly two triangles with consistent
   orientation (0 bad edges in all 8 files); OpenSCAD also reports each part as
   `Simple: yes`, one volume.
4. **Fit**: assembly bounding box at the reference pose is
   193.6 × 259.0 × 43.5 mm; over a full revolution the moving parts sweep
   244 × 251 × 44 mm — inside the 260 × 300 × 80 limit.
5. **Visual check**: the viewer was rendered headless at quarter-cycle poses
   (`tmp/pose_*.png`) and the final `turning.mp4` frames confirm the links stay
   connected, layered and collision-free through the cycle.

## Motion

The crank turns counter-clockwise seen from +Z (drive angle θ = 360°·t/11 s in
the video). Every other joint follows from the link lengths by the same
solver used to verify the design, so the animation is the mechanism, not a
guess. The foot tip S traces the classic Jansen curve: flat-ish stroke near
y ≈ −184, lifting to y ≈ −139 during swing.
