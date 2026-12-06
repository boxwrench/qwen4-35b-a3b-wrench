# Droppie — a soft-body water droplet toy

Open `droppie.html` in a browser (double-click works: the page is fully
self-contained, three.js r160 is inlined, no network needed). Units are
metres, y is up, the table top is y = 0.

**Controls** — tap Droppie (or press Space) to hop · drag it to stretch and
throw it · tap the bucket to tip it into the pool · drag the background to
orbit · wheel to zoom · Reset button top right.

## Files

| File | Role |
|---|---|
| `droppie.html` | the deliverable, self-contained (generated — don't edit) |
| `droppie-sim.js` | the soft-body simulation, pure ESM, no DOM (node-testable) |
| `src/app.js` | three.js scene, rendering, interaction, test hooks |
| `build.py` | inlines vendor three.js + sim + app into `droppie.html` |
| `vendor/` | three.js r160 (unmodified) |
| `tmp/` | scratch: node tests, headless-render harnesses |

## How the soft body works

Droppie is a closed particle shell: an icosahedron subdivided twice (42
vertices, 80 outward-wound triangles), teardrop-shaped, solved with position-
based dynamics at a fixed 1/240 s step, 7 solver iterations per step:

1. **Gravity + semi-implicit Euler** with slight air drag.
2. **Edge distance constraints** (stiffness 0.42) — surface tension; keeps the
   skin coherent.
3. **Weak second-neighbour bending constraints** (0.10) — resists crumpling.
4. **Global volume constraint** — the signed mesh volume V(x) is driven to V0
   with analytic per-vertex gradients; this is what makes it feel like water
   rather than jelly: it spreads sideways on landing because it can't shrink.
5. **Rotation-only shape matching** — a Newton-iteration polar decomposition
   of the covariance between current and rest positions gives the best-fit
   rotation; positions are blended a few percent toward it each iteration, so
   the drop wobbles but always springs back to its teardrop shape.
6. **Collisions**: table plane y=0 (with friction), the pool basin (floor and
   four walls), the bucket and stool seats.

Everything else is deterministic: all randomness (splash droplets, pour
jitter) comes from a seeded LCG, so `reset()` + `step(n)` reproduces exactly.

Pool ripples are a damped 2D wave equation on a 26×18 grid; splash droplets
and the poured bucket stream are ballistic particles that spawn ripples where
they land. The bucket is a scripted state machine (tip → pour → right →
refill); it tips when tapped, when Droppie is grabbed near its rim, or when
Droppie is thrown into its wall hard enough (radial impact speed > 0.45 m/s).

## Test hook

`window.__droppie` exposes `reset()`, `step(n)`, `hop()`, `grab(x,y,z)`,
`drag(x,y,z)`, `release()`, `surface()` (plus extras `tipBucket()`,
`debugInfo()`, `pick(x,y)`, `project(x,y,z)`).
`surface()` returns `{positions:[x,y,z,...], indices:[i,j,k,...]}` of the
current closed outward-facing triangle mesh. As soon as any hook is called the
page stops advancing the simulation by itself; touching the canvas (pointer or
Space) resumes the on-screen animation.

## How it was checked

- **Node tests** (`tmp/test-sim.mjs`, `tmp/test-pour.mjs`, `tmp/test-bump.mjs`,
  `tmp/test-soak.mjs`): determinism
  (two sims stepped identically give bitwise-equal positions), rest drift
  ~3 mm/s, volume ratio 0.997 at rest and after landings, hop rises ~5 cm and
  lands, landing squash to ~0.79× rest height with ~1.08× sideways spread, grab stretch recovers, throw
  into the pool produces ripples, bucket cycle pours into the pool and refills,
  and the bucket tips from a thrown Droppie (with no false triggers at rest or
  mid-hop). The soak test runs 60 randomized actions (hops, grabs, throws,
  bucket taps, slingshots) and asserts the sim never goes non-finite, the
  drop never escapes the scene, and everything returns to rest.
- **Headless browser hook tests** (`tmp/hooktest.html` via
  `google-chrome --headless --dump-dom`): 12 checks — surface finite, indices
  valid and outward-facing, rest position correct and away from pool/stool,
  determinism, hop, drag-stretch, release-and-settle, and that the sim is
  paused after hook calls. All pass.
- **Headless browser interaction tests** (`tmp/interaction.html`): 6 checks
  driving the real input handlers — hooks pause the sim, Space hops and
  resumes animation, a quick tap on Droppie hops (screen position taken from
  the live camera projection), pointer-drag stretches the body and it settles
  back after release, tapping the bucket tips it, and the Reset button
  restores the start state. All pass. (Note: headless rAF is starved under
  `--virtual-time-budget`, so these advance the sim with `step()` after
  dispatching events; and the headless viewport is 1280×713 for a
  `--window-size=1280,800` window, so test coordinates must come from the
  page's own projection, not off-screen guesses.)
- **Headless renders** inspected visually at 1280×800: rest, mid-hop,
  landing squash + splash, gentle toss into the pool (splash crown + ripples),
  and mid-pour (bucket tipped over the stool edge, stream arcing into the
  pool). One real defect was caught this way: the instanced splash/stream
  meshes were invisible because three.js frustum-culls an `InstancedMesh`
  using a bounding sphere cached from its (initially empty) instance list —
  fixed with `frustumCulled = false`.

## Squash fix (second pass)

The landing squash barely showed: after a hop the height only dipped a few
percent below rest. The cause was the constraints fighting the impact — shape
matching and edge distance constraints pull the body back toward its rest
shape every solver iteration, so the drop stiffened up exactly when it should
have flattened.

**Change** (`droppie-sim.js` only): impact-adaptive softening. The sim already
tracks `landedImpact` (0..1, set on landing, decays ×0.94/step). While it is
hot, the shape-matching stiffness is scaled by `(1 − 0.85·impact)` and the edge
stiffness by `(1 − 0.45·impact)`. Water genuinely deforms more easily during
impact, so this is physical, not a fudge: the drop flattens on contact, then as
`landedImpact` decays the constraints re-stiffen and it springs back to its
rest shape. The volume constraint is untouched, so volume stays preserved
through the squash.

**Measured** (via `window.__droppie`, headless Chrome, `reset → settle →
hop → step` and the height of `surface()`):

| Metric | Before | After |
|---|---|---|
| Min height / rest height at landing | ~94% | **76.4%** (bottoms ~5 frames after contact) |
| Height after spring-back | 100% | 100% |
| Volume at the squash minimum | — | 98.4% of V0 |
| Determinism (`reset`+`step` replay) | exact | exact |

Re-checked and unchanged: rest & settle (lowest particle at y=0, volume
99.7%), drag-stretch to ~125% and release-and-settle, hop → landing splash,
pool toss (splash + ripples), bucket tip → pour → right → refill, and the test
hooks pausing the auto-run. `screenshot.png` now shows Droppie at the
squash-minimum frame.

## Known limits

- The droplet is a shell, not a fluid: it wobbles and keeps volume but has no
  internal flow, so a hard throw looks slightly jelly-like at extremes.
- The bucket pour is scripted (kinematic), not coupled to the soft body.
- Splash droplets and the stream are visual particles (ballistic, no
  two-way coupling back into the droplet or the ripples beyond impulses).
- Transmission-based refraction is expensive; on very weak GPUs the pool
  water and droplet fall back to plain transparency-ish shading.