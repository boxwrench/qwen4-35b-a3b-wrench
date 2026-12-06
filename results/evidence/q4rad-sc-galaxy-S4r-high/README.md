# Galaxy collision — two disk galaxies

Interactive N-body simulation of two spinning stellar disks falling together, passing
through each other and throwing out bridges and tidal tails. Open `galaxy.html`
directly (double-click, `file://` works — no server, no network).

## Files

- `galaxy.html` — the page (UI, rendering, test hook).
- `physics.js` — the dynamics core (plain script; also runnable under node for testing).
- `vendor/three.global.js` — three.js **r160**, converted from the provided
  `vendor/three.module.min.js` (its single `export{...}` block rewritten to a
  `globalThis.THREE={...}` assignment) so the page works from `file://` where ES
  modules are blocked. `vendor/three.module.min.js` and `vendor/addons/` are untouched.
- `screenshot.png` — 1280×800 render at t = 10.5 (just past pericenter).

## Physics (as specified)

- Units G = 1, total mass 1 (two galaxies of 0.5), Plummer softening ε = 0.05:
  pair potential −mᵢmⱼ/√(r²+ε²), force = −∇U, every particle attracts every other
  (direct O(N²/2) summation with Newton's third law halving the work).
- Integrator: kick-drift-kick **leapfrog** (symplectic), δt = 0.005. State stored in
  Float32 arrays (energy computed in double precision from them).
- Disks: exponential surface density, scale length 0.5, truncated at r = 2
  (half-mass radius ≈ 0.85, i.e. "about 1 unit"); stars on circular orbits at the
  rotation curve of the disks' own enclosed mass, plus small velocity dispersion
  (0.02) and thin vertical thickness (0.04).
- Encounter: relative position (3, 0, 5.5) (≈ 6.3 units apart, "a few radii"),
  relative speed 0.92 × escape → **bound, near-parabolic**; N-body pericenter ≈ 1.4
  (about one disk radius) at t ≈ 9.6, verified through the page's own hook (< 10 ✓).
- Encounters: **prograde** (disk spins ∥ orbital angular momentum, default),
  **retrograde** (anti-parallel), **polar** (spins ⊥ orbital plane).

## UI

Drag to orbit the camera, wheel to zoom, space or the button to play/pause, speed
slider, encounter and star-count selectors, colour by galaxy or by speed, seed
input + Reset (new random seed). Live readout: t, total energy E, and ΔE/E₀ since t = 0.
The on-page "Method & conservation check" note summarises all of the above.

## Conservation checks (how they were done)

`physics.js` runs identically under node and in the page. A node harness stepped the
same simulation the page runs and recomputed E = KE + PE from the live state:

- t = 10, n = 1000: ΔE/E₀ = −1.5×10⁻⁴ (sampled band: −1.5×10⁻⁴ … +1×10⁻⁶ — a bounded
  oscillation with **no secular drift**, the signature of a symplectic integrator).
- Long run to t = 300: max |ΔE/E₀| = 2.9×10⁻⁴ — still bounded.
- Total momentum constant to ~10⁻⁴ over the run (its tiny non-zero value is set once
  by the random velocity dispersion at t = 0 and never changes).
- Total mass exactly 1.000000; `init(seed, n)` verified deterministic (same seed →
  bit-identical state).
- The same checks run headless through the page's own hook:
  `window.__galaxy.init(1000)` → `step()` to t = 10 → `state()`/`energy()`,
  via `galaxy.html?test=1` in headless Chrome (results land in `document.title`).

## Test hook

`window.__galaxy.init(seed, n [, mode])` builds the encounter deterministically and
**stops the page from self-advancing**; `step(k)` advances k steps; `state()` returns
`{t, mass[], pos[[x,y,z]...], vel[...], galaxy[0|1...]}`. Pressing Play or Reset
resumes the on-screen animation.

## Known limits

- This mass/radius/encounter combination is a **deep major merger**: bridges and
  tidal tails/streams are clearly visible around pericenter (t ≈ 9–18), but the two
  cores coalesce by t ≈ 20 rather than forming kilometre-scale Antennae tails — the
  honest consequence of the specified total mass, disk size and encounter timing.
  (Long-lived tails would need a dark-matter halo or a more grazing encounter; the
  spec fixes stars-only pair forces and the encounter window.)
- The disks use an approximate self-gravity rotation curve, so they relax/puff
  slightly even in isolation (checked: median radius 0.34 → 0.23, outer halo grows,
  over t = 16) before the encounter; this is mild.
- Direct summation: 8000 stars runs at ~10 steps/s on CPU; 2000 (default) at ~90.
- Float32 state keeps memory/CPU low; energy is evaluated in double precision, and
  the measured drift is dominated by the integrator, not the storage precision.
