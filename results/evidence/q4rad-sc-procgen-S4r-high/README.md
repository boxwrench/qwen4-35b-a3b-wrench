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
- Screenshots `map1.png` (seed 42), `map2.png` (seed 7), `map3.png` (seed 2024), all size 192,
  rendered headless and visually inspected (objects visible, no floating/intersecting roads,
  rivers rise in the highlands and reach the sea or a junction, labels legible). Edge sizes 64
  and 256 also rendered and inspected.

## Run

Open `worldgen.html` directly (file://), or serve the folder: `python3 -m http.server` and
visit `http://localhost:8000/worldgen.html`. URL params: `?seed=123&size=256`.
