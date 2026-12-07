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
- In-page autotest (`towers.html?test=1`, logs `AUTOTEST PASS/FAIL`): 25 checks over the hook
  API including "no auto-advance after a hook call" — all pass.
- Headless Chrome screenshots of scripted scenes (`?demo=<seed>`, `?demo=preview`,
  `?demo=upgrade`, `?demo=over`, `?demo=win`) inspected to confirm composition: enemies with
  health bars, projectiles, towers, path preview, HUD, game-over and victory overlays.

## Attract mode (second pass)

On a plain load the board is no longer frozen: an **attract mode** runs by itself.
At startup the page scripts a mid-battle scene (the same one `?demo=<seed>` builds: seven
upgraded towers along the path, wave 3 already in progress, enemies and projectiles on the
board) and then lets the live game advance on its own — waves start automatically with a
3 s intermission between them, and if the scripted game ends (game over or victory) it
silently restarts, so the scene never sits still. A small badge at the top says
"Attract mode — the demo plays itself · press Start wave to take over".

The test-hook contract is unchanged: the first `window.__td` call stops all auto-advance
and, to keep hook behaviour identical to a fresh page, rewinds any attract progress back to
the initial `seed0` game before running (so e.g. a first `state()` still returns the fresh
wave-0 state). Pressing **Start wave** takes over the same way. `game-logic.js` is untouched.

Verified after the change: the in-page autotest (`?test=1`) passes all 25 checks including
"no auto-advance after hook"; an iframe harness confirmed the first hook call sees the fresh
state, the game then stays frozen, and `tick()` still drives it; two headless screenshots a
second+ apart differ (the scene moves); `?demo=` scripts and `file://` loading still work.

## Units pass (enemy variety + life + tower matching)

`game-logic.js` now derives the wave mix from the seed. `waveSpec(G, wave)` seeds a per-wave
PRNG (`mulberry32(seed ^ hash(wave))`), so the kind mix is deterministic per seed and varies
between seeds. Five kinds, each with its own mesh, colour and gait:

| kind | look | speed / hp | reward | appears |
|---|---|---|---|---|
| normal | red icosahedron, eyes | 1.0× / 1.0× | 5+wave | always |
| fast | yellow dart cone + tail fin | 1.7× / 0.55× | 6+wave | wave ≥ 3 |
| tank | purple armoured box, helmet + studs | 0.6× / 3.2× | 12+wave | wave ≥ 5 |
| swarm | tiny green sphere, antennae (spawns ×3) | 1.4× / 0.30× | 3+wave | wave ≥ 6 |
| boss | big spiked dodecahedron, gold crown | 0.5× / 7× | 40+6·wave | every 4th wave |

Speed/hp match the silhouettes: the dart is quick and fragile, the brute slow and tough, the
swarm dies in pairs, the boss is a hovering wall. Kill events now carry the gold reward
(`events: {type:'kill', x, y, kind, reward}`).

In `towers.html` every kind has a distinct rig with per-kind life: scuttling bob + side wiggle
(swarm), quick bob + forward lean (fast), heavy slow bob (tank), hover bob + slow yaw spin (boss),
medium bob (normal). Enemies face their travel direction, flash emissive white and get knocked
back along −heading when hit, and slowed enemies are wrapped in a translucent ice shell that
spins while `slowT > 0`. Deaths throw a coloured shard burst (bigger for bosses), a ground ring
and a rising "+N" gold pop. Towers aim: the frost cone nozzle and blaster barrel rotate to
track targets, and each tower shows a level rim (grey/silver/gold) plus one gold pip per level,
rebuilt on upgrade/sell.

Verified: all in-page autotest checks still pass (`?test=1`), node replays of 12 waves are
byte-identical across seeds, a scripted bot wins 12 waves on 21/21 seeds with the new mix (and
loses with poor play), and headless screenshots were inspected for every scene —
`?demo=units` (the `screenshot.png` scene: all five kinds alive mid wave-8, boss mid-board with
its death fx and gold pops, towers aiming, projectiles in flight), `?demo=fx` (ice shells on
slowed enemies), `?demo=upgrade` (level-2 rim + pips).

## Known limits

- Enemy pathing is greedy per-cell along a shortest path; ties are broken by a fixed neighbour
  order, not by aesthetics.
- "Send next wave" while a wave is active replaces the pending spawn list with the new wave's.
- The frost slow is a multiplicative speed factor; it does not stack with itself.
- `vendor/three.global.js` is the r160 three.js build exposed as a classic-script global
  (`window.THREE`), so the page also works from `file://` without an import map.