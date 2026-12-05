# Dijkstra explainer — what was built

`explainer.html` is a single self-contained file (no network, no dependencies): an explorable
explanation of Dijkstra's algorithm with an editable SVG graph, a step-through engine, a
prediction quiz, and a live negative-edge failure demo. Open it directly in a browser
(`file://…/explainer.html`) or serve the folder (`python3 -m http.server`).

## What's in it

- **Playground (§2):** move/drag nodes, add nodes, drag-to-create edges, click an edge to edit
  its weight, delete selection, pick source, toggle directed/undirected. Five presets:
  starter triangle, small town, **road map**, **greedy trap** (nearest-next picks the 11-cost
  dead end; Dijkstra finds the 5-cost route), disconnected graph.
- **Stepper:** Back / Step / Run / Reset (also ← → keys). Settled = green, frontier = amber,
  unreached = grey, current shortest-path tree = thick blue; distance table (`dist`, `via`,
  status) and a relaxation log showing every `old → new`.
- **Your turn (§3):** freezes before a settle; click the node you think is settled next (or the
  "nobody" pill when everything left is unreachable). Right/wrong feedback quotes the exact
  tentative distances; running score.
- **Negative edges (§5):** live mini-graph (s→a 2, s→b 5, b→a −4, a→c 2). "Run Dijkstra anyway"
  settles `a` at 2 and then skips the improving −4 edge; the table flags `a` and `c` wrong in
  red against Bellman–Ford truth (1 and 3). Prose covers Bellman–Ford / Johnson / Floyd–Warshall.

## Test hook

`window.__algo.load({n, edges, source, directed})` (rejects negative weights with a banner and
`{ok:false, error}`), `.step()` → `{type: settle|relax|done, node, dist(null for ∞)}`,
`.run()` → final distances, `.reset()`. Undirected edges work both ways; parallel edges resolve
to the minimum; relaxation order is deterministic (by target index, ties by lowest index).
Deep links for screenshots/tests: `?preset=roads&at=15`, `?quiz=1`.

## How it was checked

- `tmp/test.html` drives the real page in a headless Chrome iframe: 52 assertions over
  `__algo` (step-by-step traces, undirected/parallel/zero-weight/unreachable/tie cases,
  negative rejection both via `load()` and through the UI weight editor, invalid input)
  plus DOM-driven checks of the quiz (right + wrong answers, score), weight editing, node
  add/delete, drag-created edges, edge delete, source picker, Back/forward replay, and the
  negative demo's red rows. The page also renders and runs from `file://` with no server.
- Differential test: `tmp/gen.py` (seeded) builds 150 random graphs (n 2–12, directed and
  undirected, self-loops, parallel edges, weights 0–15) with expected distances from an
  independent pure-Python **Bellman–Ford**; the harness replays each through `step()` and
  `run()` (after `reset()`) and compares → 150×2 more passes.
  Total: `SUMMARY pass=202 fail=0`. Run with `python3 -m http.server` then
  `google-chrome --headless=new --disable-gpu --use-angle=swiftshader --enable-unsafe-swiftshader --dump-dom http://127.0.0.1:8341/tmp/test.html`.
- Headless screenshots (CPU/SwiftShader only) of the full page, road-map mid-run, greedy trap,
  small-town, default triangle, quiz state and negative demo were opened and inspected; faults
  found that way were fixed (CSS overriding the blue tree-edge colour; greedy preset edge
  passing through a node; parallel edges bowing to the same side).
- `screenshot.png` is the road-map preset frozen at step 15/25.

## Unfinished / limits

- No node renaming or styled themes; node ids are numbers.
- Quiz only probes "who settles next", not "which edge relaxes next".
- The negative demo is a fixed graph (the playground itself refuses negative weights by design).