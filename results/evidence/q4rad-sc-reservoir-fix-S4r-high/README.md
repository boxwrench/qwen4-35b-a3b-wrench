# Calaveras Reservoir — water-level explorer

An interactive 3D explorer for **Calaveras Reservoir, California**, built on USGS 3D
Elevation Program (3DEP) lidar. Drag the level slider (or press **Fill** / **Drain**)
and the lake, the area/storage readouts, and the storage-vs-level chart all update
live from a flood fill over the terrain.

## Run it

Serve the folder over HTTP (ES modules + `fetch` need a real origin), then open the page:

```
python3 -m http.server 8123
# open http://127.0.0.1:8123/reservoir.html
```

three.js r160 is vendored locally in `vendor/` — no network access required.

## Files

| path | what |
|---|---|
| `reservoir.html` | the whole app (terrain, water, slider, readouts, chart, test hook) |
| `storage_curve.csv` | `level_m,area_m2,storage_m3,storage_acre_ft`, every 0.25 m, 223.70 → 226.70 m (last step below spill) |
| `screenshot.png` | hero render at level 226.20 m |
| `data/calaveras_dem.f32` | ground elevation, metres NAVD88, float32 little-endian, 900×1050 |
| `data/lake_mask.u8` | 1 where the lake surface was at the survey (223.7 m), else 0 |
| `data/dem.json` | grid metadata (cell size, layout, CRS, survey level) |

Grid is 900×1050 cells of 10.4616 m (cell area 109.4457 m²), row-major, row 0 = north,
UTM zone 10N. Terrain is drawn at full relief (no vertical exaggeration — the canyon
runs 27.7 → 823.4 m, so relief is already dramatic).

## Method

- **Lake at level L** = the surveyed lake cells, plus every 4-neighbour-connected cell
  whose ground elevation is < L. Computed live in the browser with a breadth-first flood
  fill, and cross-checked offline with an independent numpy BFS over the full grid.
- **Area** = (number of lake cells) × cell area.
- **Storage above survey** = Σ (L − ground elevation) × cell area over the lake cells;
  surveyed lake cells are held at the 223.7 m survey surface, so they contribute 0 at the
  survey level and grow as L rises. 1 acre-foot = 1233.48 m³.
- **Spill level = 226.95 m** — the lowest level at which the lake reaches a grid edge.
  A ~110-cell saddle links the basin to a much larger, lower northern basin that touches
  the north edge; crossing it, the lake area jumps from ~5.31 km² to ~10.21 km².

## Verification

- An **independent BFS flood fill** (offline, numpy) agrees with the browser flood fill
  on area to <1e-6 m² and on storage to <1e-6 m³ at every curve checkpoint.
- Every row of `storage_curve.csv` was re-checked against `window.__reservoir.area(L)` /
  `.storage(L)` in a headless browser: **all 13 rows match**.
- `reservoir.html?selftest=1` re-runs the flood fill in the browser and checks it against
  the embedded curve and the offline values: **all pass** (13 curve points + the spill
  point, 3 BFS cross-checks, spill = 226.95 m, `setLevel`/`getLevel`, animation stops on
  `setLevel`).
- The **Fill/Drain animation** was driven headless over the DevTools protocol in real
  time: clicking Fill climbs the level smoothly 223.70 → 226.95 m, clamps exactly at the
  spill level and stops; Drain then falls back to 223.70 m and clamps. A mid-animation
  frame captured at 225.14 m shows the surface risen and the lake area grown.
- Test hook: `window.__reservoir.storage(L)`, `.area(L)`, `.spillLevel()`, `.setLevel(L)`,
  `.getLevel()`.
- `screenshot.png` was rendered headless and inspected: terrain, water, readouts and
  chart all compose correctly.

## Second pass — CSV fixes

Two problems in the first `storage_curve.csv` were found and fixed:

1. **Final row (226.95 m) removed.** At the spill level the lake crosses the saddle and
   reaches the north grid edge, so area/storage jump to the much larger northern basin
   (10.2 km², 277 M m³). That is no longer the contained lake; the table now ends at
   226.70 m, the last 0.25 m step below the 226.95 m spill level (13 rows, 223.70 → 226.70 m).
2. **First row (223.70 m) storage fixed to 0.** The DEM stores the survey surface as
   `float32(223.7) = 223.6999969 m`, while the level is the double `223.7`, so every one of
   the 42,763 surveyed lake cells carried a phantom depth of 3.05e-6 m — 14.28 m³ of
   storage at the survey level (and the same constant offset at every level). The flood
   fill now pins surveyed cells to exactly 223.7 m, so storage is exactly 0 at 223.70 m
   and every other row drops by the same 14.28 m³. Areas are unchanged.

The same fix was applied to the code that produces the curve: the flood fill in
`reservoir.html` (`computeLake`) and the embedded `CURVE` / `SELFTEST_EXPECT` constants.
After the fix, all 13 CSV rows were re-checked against `window.__reservoir` headlessly
and match. The on-page chart still shows the full range up to the spill level (the step
there is flagged in its caption); the view at any given level is visually unchanged.

## Known limits

- The DEM is float32, so elevations carry a ~0.05 m staircase; area/storage shift by one
  cell at a time as the level rises.
- At the spill level (226.95 m) the lake connects to the lower northern basin, so area
  and storage jump discontinuously. That jump is real, but it is **not a lake any more**
  (the water reaches the grid edge), so the CSV stops at 226.70 m; the on-page chart and
  the `storage()`/`area()` hooks still report the spill level itself.
- Headless (swiftshader) capture needed two workarounds, both handled in the page:
  `RedFormat/UnsignedByte` DataTextures silently fail there, so the lake mask uses
  `FloatType`; and a single render is never composited into a headless screenshot, so
  `?shot=<level>` renders a bounded run of frames before capturing.