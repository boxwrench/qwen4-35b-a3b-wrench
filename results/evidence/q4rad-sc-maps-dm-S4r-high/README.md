# Atlas of the Inner Isles — procedural island map generator

`worldgen.html` draws a fantasy-atlas-style island map (coastline, relief shading, rivers,
named towns, roads) from an integer seed and a grid size. Open it in a browser, type a seed,
press **Draw map** or **New map**. No network needed; the only local file is `worldgen.js`.

Test hook: `window.__gen.generate(seed, size)` (size 64–256) generates, draws, and returns
`{ size, sea, height, rivers, towns, roads }`.

## How each rule is obeyed

All geometry is computed in `worldgen.js`; the page only draws it.

1. **Deterministic.** A `mulberry32` PRNG seeded from the seed drives every random choice
   (noise offsets, sea target, river starts, town picks, names). Value-noise uses an integer
   hash of (x, y, seed), so the height field is a pure function of (seed, size). Same seed and
   size ⇒ identical map; the noise offsets differ per seed, so different seeds give different
   maps.
2. **Land 30–70%.** Sea level is chosen as a quantile of the height distribution targeting
   44–54% land. After thresholding, only the largest 4-connected land component is kept
   (single island, so roads can always route); if that drops land below 33%, the sea is lowered
   and the step repeated (bounded). Finally the sea level is moved to the *midpoint* between the
   highest ocean cell and the lowest land cell, so no cell ever has height exactly equal to the
   sea — "below sea level" is unambiguous for any checker.
3. **Rivers.** Land heights are sorted; the 60th percentile splits the upper 40%. River starts
   are random land cells strictly above that threshold. From each start a best-first search
   expands only to neighbours with height ≤ the current cell's (a max-heap keyed by height),
   so every step is non-increasing by construction; the search stops at the first ocean cell
   popped and the parent chain gives the path. Up to 24 candidate starts are tried per river and
   the longest descent kept (prettier rivers); a minimum length is enforced early on. 3–6 rivers
   depending on size.
4. **Towns.** Count scales with size (6 at 64, up to 20 at 256). Towns are placed by random
   sampling onto land cells that are not river cells and at Chebyshev distance ≥ 8 from every
   placed town (deterministic lattice-sweep fallback). Names come from a seeded syllable list.
5. **Roads.** The smoothing step (below) guarantees *every* neighbouring pair of cells differs
   by ≤ 0.046, so any land path automatically satisfies the ≤ 0.05 gradient rule. Roads are an
   MST (Prim, Euclidean) over towns; each edge is an A* path over 8-neighbour land cells that
   avoids river cells, preferring gentle terrain. If a river blocks the only way around, a
   second A* allows river crossings with state tracking "river cells so far in a row", forbidding
   3 in a row (a bridge). Every road begins and ends on a town cell, and roads sharing a town
   cell connect, so the network joins every pair of towns.
6. **Fast.** 256×256 generation takes ~100–200 ms in Node and headless Chrome (budget 3 s).
   The only heavy steps are one sort and a handful of A* runs; smoothing converges in a few
   iterations because the base noise wavelength (~size/2.4) is already gentle.

## Testing

- `tests/check.js` / `tests/check2.js` / `tests/check3.js` / `tests/check_big.js` /
  `tests/check_sizes.js` (Node): a rule checker implementing every rule *strictly* (land =
  height ≥ sea, river start strictly above the 60th percentile, Chebyshev ≥ 8, road steps
  ≤ 0.05, ≤ 2 river cells in a row on a road, road-network connectivity via shared cells,
  river endpoints in ocean or on another river, heights in [0,1], timing). Sweeps: 140 maps
  (7 sizes × 20 seeds), 300 maps (10 sizes incl. odd sizes × 30 seeds with negative/large
  seeds), the showcase seeds, a 2000-map random sweep, and **every size 64–256** (579 maps) —
  **3000+ maps, 0 failures**, slowest map 221 ms (run: `node tests/check_sizes.js`).
- Determinism: identical output for repeated (seed, size); different output across seeds.
  Cross-engine: a float-exact fingerprint of the height field, sea level and town list is
  identical between Node and headless Chrome for the same seed.
- `worldgen.html?hooktest=1` runs the real `window.__gen.generate` hook in the browser over
  25 (seed, size) combinations and prints a report; verified `bad=0` in headless Chrome, both
  over `file://` and over `python3 -m http.server`.
- UI smoke test (headless, auto-clicked `Draw map` and `New map` buttons): status line updates,
  seed changes, map redraws — passed.
- Screenshots `map1.png` (seed 42), `map2.png` (seed 7) and the seed-2024 showcase, all
  size 192, rendered headless and visually inspected (objects visible, no floating/intersecting
  roads, rivers rise in the highlands and reach the sea or a junction, labels legible). Edge
  sizes 64 and 256 also rendered and inspected. (The shipped `map1-3.png` are now the
  DM-toolkit renders described at the end of this file; the plain-chart shots were verified
  during the polish pass and re-verified byte-stable after the toolkit was added.)

## Run

Open `worldgen.html` directly (file://), or serve the folder: `python3 -m http.server` and
visit `http://localhost:8000/worldgen.html`. URL params: `?seed=123&size=256`.

## Visual polish pass (what changed)

`worldgen.js` is untouched — every rule, the PRNG and the `window.__gen` hook are exactly as
before (a float-exact fingerprint of height field, sea level and town list is identical to the
pre-polish run). Only the drawing layer in `worldgen.html` was rewritten, as a cartographer's
pipeline over the same geometry:

- **Terrain.** The height field is rasterised once per cell into an offscreen canvas and
  upscaled smoothly: a hypsometric ramp (beach sand → lowland green → olive → upland brown →
  rock → snow), hillshading from a single NW light with vertical exaggeration over a twice
  box-blurred height field, shaded seabed, and ridgeline darkening toward umber where the
  local ridge measure is high (suppressed over snow so the cap stays clean). Faint index
  contours (marching squares, 0.075 step) fade out towards the snowline, and a thin snowline
  stroke caps the highest ground, so summits read as snow, not contour rings or cloud.
- **Water.** Coastline is a crisp 1.6 px ink line with a pale offshore wash. Rivers are
  Chaikin-smoothed and stroked in two passes, widening towards the mouth (taper exponent 1.6)
  and ending in a small mouth fan where they meet the sea.
- **Land cover.** A deterministic draw-only noise (never fed back into the geometry) places
  cover by elevation and moisture: fir-tree symbols in forest, tiny grass tufts in grassland,
  sparse dots in desert, short horizontal dashes in coastal marsh — patterns, not flat blobs.
- **Cartography.** Roads get a dark casing with a warm core so they read as roads (with bridge
  ticks should a road ever cross a river; the generator normally routes around them). Town
  symbols are sized by a seeded importance ranking — the capital is an engraved ring-and-dot —
  and every label is haloed in fine Georgia italic/small-caps. Island, region and sea names are
  placed by a rectangle-occupancy scorer that pre-reserves the legend, compass, scale bar and
  town boxes (sea-name spots additionally keep a label-sized margin from the chrome), so
  nothing collides or spills out of the frame. A double-rule border, title
  cartouche, 8-point compass rose, legend and alternating-segment scale bar complete the sheet;
  all chrome scales down (`K` factor) on small maps so a 64 grid stays legible.
- **Verified.** Same rule checkers (3000+ maps, 0 failures), same hook, same determinism;
  full-page render of a 256 map measures ≤ ~130 ms including drawing (budget 3 s). A
  label-dump self-check across 40+ seeds at sizes 64–256 reports no label collisions beyond a
  few pixels of halo graze at size 64, and two independent headless renders of the same seed
  are byte-identical (PNG md5 match).

## Dungeon-master toolkit (what was added)

`worldgen.html` is now a DM's toolkit. The rule-abiding core is untouched:
`window.__gen.generate(seed, size)` still produces the original cartographer's map with
default options, byte-identical output (same float fingerprint), and every original rule
(land 30–70%, ≥3 downhill rivers, 6–20 towns ≥8 apart, gentle connected roads, <3 s at 256).
All new features live behind *optional* arguments and UI around it. Files: `worldgen.js`
(generator + `WONGEN.generateDM`), `worldgen.html` (drawing), `dm.js` (UI/tools/save-load).

**Shaping controls (all seeded, deterministic):** land amount, one-island vs archipelago
(the archipelago option carves meandering sea channels and drops islets; note roads cannot
join separate islands, so that one rule relaxes when you choose it), climate
(temperate/arid/frozen/tropical — each with its own colour ramps, land cover and ocean),
town and river counts, and 0–5 kingdoms with named provinces, tinted washes and bold borders.

**Adventure sites:** 0–40 seeded POIs (ruins, caves, towers, shrines, dungeons) with
evocative names and map symbols. Ruins and shrines start *secret*.

**Editing:** click a town or site to rename it and add a note (details panel); *Place mark*
tool drops your markers (town, dungeon, camp, encounter, note) — click to place, drag to
move, select + Delete key (or the panel button) to remove.

**Running the game:** toggle a square or hex play grid (hexes are 2 map cells across,
default 6 miles per hex pair, changeable to 3/12); the *Measure* tool shows miles plus
days on foot (24 mi/day) and on horseback (40 mi/day), rounded to half-days; clicking a
town shows size, what it's known for and a seeded rumour.

**Player map vs DM map:** one button hides secret sites, all markers, notes and the
measure line — details become read-only and the legend drops the secret row.

**Keep and share:** *PNG* re-renders the sheet at 3× (≈2600×2700 px) for download;
*Save JSON / Load JSON* stores seed, size, options, view state and every edit, and loads
back exactly (round-trip tested).

**How a DM would use it:** draw a seed → shape it (climate/kingdoms/sites) → drop markers
for the party's next session → measure travel legs between towns → toggle *player map* and
show the screen to the table → PNG it for the handout, JSON it to keep the campaign.

URL params preset the UI: `?seed=&size=&shape=isle|archi&climate=&land=&towns=&rivers=&kingdoms=&sites=&grid=square|hex&mph=&player=1&demo=1`.
`?autotest=1` runs a headless UI smoke test (draw, new, marker, measure, select, rename,
drag, player toggle, 3× PNG, JSON round trip); `?marks=1` is a QA hook that drops one of
each marker type for glyph inspection; `?labelaudit=1` scans 40 seeds/sizes (more with
`&auditseeds=N`) and reports the
worst label-rect overlaps — every worst pair involves the legend, compass disc or an
invisible town-reservation box, all drawn opaque *after* the text, so they mask rather than
collide; no label-over-label collisions remain.

**Verified this pass:** rule checkers still 0 failures (140 + 300 + sweep + all sizes 64–256);
`tests/check_dm.js` re-checks every rule plus the DM invariants over a 6,144-map options
sweep (shape × climate × kingdoms × sites × towns × rivers) — 0 failures; it caught and
fixed an archipelago bug (carved channels wrote heights below 0, outside [0,1]; now
sea-relative); site names are unique at every count (name bags + prefixed variants);
hooktest fingerprint unchanged; autotest all-true including save/load round trip;
screenshots
`map1.png` (DM tools in use: kingdoms, hex grid, measure, markers, open town panel),
`map2.png` (tropical archipelago), `map3.png` (frozen, player view) rendered headless and
inspected; arid/temperate/default/kingdoms-off states inspected too.
