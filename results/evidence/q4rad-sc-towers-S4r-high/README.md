# Tower Defense — Crystal Pass

A 3D tower-defense game (three.js r160, local files only). Open `towers.html` directly
(`file://` works; a local HTTP server works too). No network access needed.

## Rules implemented

- 16×11 grid of square cells. Enemies enter at the red **spawn** cell and walk to the yellow
  **goal** cell. Scenery cells (rocks/trees) are blocked; towers block the cell they stand on.
- Enemies always follow a **shortest path** (BFS flow field, N/S/E/W steps between free cells)
  from their current cell to the goal; placing or selling a tower recomputes the field, so
  enemies re-route along the new shortest path immediately.
- Placing a tower that would leave **no path** from spawn to goal (or trap a living enemy)
  is refused; `place()` returns `false`. Spawn, goal, scenery, occupied and out-of-bounds
  cells are also refused, as is any type you can't afford.
- Towers cost gold (Blaster 50, Mortar 90, Frost 70); kills earn gold; each leak costs a life;
  at 0 lives the game is over. Clearing all 12 waves wins.
- Waves scale in count, HP, speed and mix (normal / fast / tank). Three tower behaviours:
  fast single-target (Blaster), slow splash (Mortar), slowing (Frost). Each upgrades to level 3.
- Everything is deterministic for a given seed: fixed 1/60 s steps, seeded PRNGs, deterministic
  tie-breaks. Same actions ⇒ same game.

## Controls

Drag to orbit, wheel to zoom. Click a tower button (or keys 1/2/3), then click a cell to build;
a ghost + range ring + highlighted new path preview while hovering. Right-click/Esc cancels.
Click a built tower to upgrade/sell. **Start wave** sends the next wave (can be sent early);
×1/×2/×4 changes game speed.

## Test hook

`window.__td` exposes `newGame(seed)`, `grid()`, `path()`, `place(type,x,y)`, `towerTypes()`,
`startWave()`, `tick(n)`, `setGold(g)`, `state()` (plus `upgrade`/`sell`). Any call sets a flag
that stops the page from advancing the game on its own — `tick(n)` drives it in fixed 1/60 s
steps. Enemy positions in `state().enemies` are cell units (cell (2,3) spans x 2–3, y 3–4).

## How it was tested

- `tmp/logic-test.js` (node, runs `game-logic.js` headless): path validity/shortest-ness over
  20 seeds, placement refusals, reroute, economy, upgrade costs, determinism across replays,
  win at wave 12 — all pass.
- In-page autotest (`towers.html?test=1`, logs `AUTOTEST PASS/FAIL`): 26 checks over the hook
  API including "no auto-advance after a hook call" — all pass.
- Headless Chrome screenshots of scripted scenes (`?demo=<seed>`, `?demo=preview`,
  `?demo=upgrade`, `?demo=over`, `?demo=win`) inspected to confirm composition: enemies with
  health bars, projectiles, towers, path preview, HUD, game-over and victory overlays.

## Known limits

- Enemy pathing is greedy per-cell along a shortest path; ties are broken by a fixed neighbour
  order, not by aesthetics.
- "Send next wave" while a wave is active replaces the pending spawn list with the new wave's.
- The frost slow is a multiplicative speed factor; it does not stack with itself.
- `vendor/three.global.js` is a generated classic-script wrapper around the provided
  `vendor/three.module.min.js` (r160) so the page also works from `file://`.