# Lantern Keeper

A small, complete Godot 4 (4.7.2, GDScript) game. A temple keeper walks a dark
temple relighting lanterns while spirits patrol. Light every lantern in a level
to open the exit; step into the open exit to advance. Three hand-built levels
that get harder (more lanterns, denser walls, faster and wider-seeing spirits).
Touching a spirit restarts the level.

## Run / rebuild

- Play from source: `godot --path game` (or open `game/` in the editor).
- Linux export (needs the 4.7.2-stable export templates installed):
  `godot --headless --path game --export-release "Linux"` -> `build/lantern_keeper.x86_64`.
- The shipped binary keeps the test hooks. `LK_SELFTEST=1 ./build/lantern_keeper.x86_64
  --headless --quit-after 8000` runs the logic suite inside the binary
  (prints `CHECKS: PASS`).

## Controls

- Move: WASD or arrow keys.
- Walk into a lantern to light it; walk into the open (green) exit to advance.
- Menu: New Game / Continue / Quit. Continue is enabled only when a save exists.

## Spirit AI

Each spirit is an Area2D in group `spirits` with `state` in
{patrol, notice, chase, return}, colour-coded blue/yellow/red:

- **patrol** - walks between grid waypoints.
- **notice** - keeper within `notice_radius` *and* unobstructed line of sight
  (raycast against walls): pause briefly, then chase.
- **chase** - moves at the keeper's position at `chase_speed` while LOS holds;
  after 2 s without LOS it loses track.
- **return** - walks back to its nearest waypoint, then patrol again.

Touching a spirit (within 32 px) restarts the level.

## Save

`user://save.json` holds `{"level": n, "lit": [bool,...]}`. Written when a new
level is reached and on quit (window close / `_exit_tree`). Continue reloads it.

## Test hooks (autoload `Game`, shipped in the binary)

`start_new_game()`, `load_game()`, `current_level() -> int`, `lanterns() -> Array`
(each has `var lit: bool`), `light_all_lanterns()`, `player() -> Node2D`,
`save_game()`. Exit node is in group `exit`; overlapping it while open loads the
next level within 1 s.

## Tests and results

- Logic suite: `godot --headless --path game tests/check.tscn --quit-after 8000`
  -> `CHECKS: PASS` (38 assertions): hooks, level flow, lantern lighting, exit
  opens + next level loads in a measured 402 ms (< 1 s), save/load round-trip
  incl. partial lit-pattern restore, all four spirit states, touch-restart,
  victory menu + flag, menu Continue wiring, simulated-key controls. Same suite via `LK_SELFTEST=1` inside the
  exported binary -> `CHECKS: PASS`.
- Level geometry: BFS reachability script confirmed every lantern and exit
  reachable from the spawn on all three grids.
- Visual checks (godot-shot sheets): main menu, levels 1-3, lit vs unlit
  lanterns, open green exit, spirit in patrol (blue) / notice (yellow) /
  chase (red), touch-restart, victory screen. No SCRIPT ERRORs in any run.
- Playability test: a temporary driver walked all three levels using simulated
  key presses only (BFS path spawn -> lanterns -> exit, spirits removed);
  result: `PLAYTEST: PASS`, level 3 finish raises the victory flag.
- `selfcheck godot game` -> READY.

## Acceptance (requirement -> evidence)

- Main menu with New Game / Continue / Quit; Continue loads the save ->
  visual sheet + `_test_menu_continue` (Continue enabled with save, loads
  saved level, menu frees itself).
- Three hand-built levels, harder each time (3/5/6 lanterns, 1/2/2 spirits,
  denser walls) -> visual sheets of all three; grids validated by BFS.
- Exit opens when all lanterns lit; overlap loads next level < 1 s ->
  logic assertion + measured 402 ms; open green door on camera.
- Spirit state machine patrol/notice/chase/return with LOS raycast ->
  logic assertions for all four states; patrol/notice/chase colours on
  camera; `return` proven by logic checks (state transitions asserted).
- Touch restarts the level -> logic assertion + camera sheet.
- Save on new level and on quit, partial lit patterns restored ->
  save-file content checks incl. 2-of-6 pattern round-trip; binary wrote
  `~/.local/share/godot/app_userdata/Lantern Keeper/save.json` on exit.
- Export at `build/lantern_keeper.x86_64`, hooks live in the shipped build ->
  `LK_SELFTEST=1` runs the suite inside the binary: `CHECKS: PASS`.
- Error-free headless logs -> every run grepped; 0 SCRIPT ERRORs.
## Polish pass (look and feel)

Gameplay, hooks, groups, save format and spirit state names are untouched;
everything below is presentation only.

- **Darkness and light.** `scripts/art.gd` generates every texture in code
  (stone floor tiles with grout, speckle and a carved disc; offset brick wall
  courses with carving marks; fluted pillar; radial glow gradients) — no
  external images, no network. Levels run under a night-blue `CanvasModulate`
  with a soft screen vignette. Every wall run carries a `LightOccluder2D`, so
  `PointLight2D` pools are clipped by geometry (lit wall faces stay dark
  beyond the wall). The keeper carries a flickering lamp (layered-sine
  flicker on energy and scale); lighting a lantern opens a warm pool that
  pushes the dark back, with an ignition flare and rising embers.
- **Characters.** The keeper is a drawn figure (robe, belt, hood, eyes, arm,
  lantern) with walk bob, lean, alternating steps and a facing flip driven by
  input. Spirits are ghostly shrouds with an animated wavy tail and glowing
  eyes; state reads from looks and motion, not just colour: patrol = calm blue
  drift, notice = yellow flash, "!" mark and eyes locked on the keeper,
  chase = red flare, angry brows, hot ember trail and brighter aura; eyes
  track the keeper while he is in view.
- **Temple.** Merged wall runs get repeating brick texture, isolated wall
  columns grow fluted pillars, floors are tiled stone; drifting dust
  particles and a vignette sell the interior.
- **Life.** Lantern flames flicker, embers and dust drift, the exit door
  visibly sinks open behind a carved frame with green glow and rising motes,
  levels fade in under a "LEVEL n" banner and fade out on completion, and the
  title screen is a designed scene: temple backdrop with pillars and arch,
  two swaying great lanterns with flicker light, dust, and the button panel.
- **Screenshot hook.** `LK_PREVIEW=<n>` env var (used only for the shot
  sheet): n=1..3 boot a level, 10+n lights all lanterns, 20+n stands the
  keeper next to a spirit, 30+n steps into the exit, 40+n walks left (for
  checking facing); `LK_VICTORY=1` shows the title in its "you lit every
  flame" variant. Inert by default.

Verified after the pass: 0 SCRIPT ERRORs in every headless and rendered run;
flow test (level advance + `save.json` content) and victory test (all three
levels, `lantern_keeper_victory` flag) pass; godot-shot sheets reviewed for
menu, levels 1-3 lit/unlit, lantern lighting, notice/chase states, open exit
and the level transition; Linux export rebuilt at
`build/lantern_keeper.x86_64` and smoke-tested headless; `selfcheck godot
game` -> READY.
