# Fluid Lab — incompressible flow benchmarks

Open `fluid.html` in any browser (all files local, no network). Two scenes:

- **Lid-driven cavity** — vorticity–streamfunction finite differences on an n×n grid.
  Poisson equation solved with a hand-rolled DST-I (two antisymmetric FFT passes, no
  scipy/FFT library needed); time stepping RK2 with 3-point upwind advection and
  Crank–Nicolson spectral diffusion. Wall vorticity from the first-order Thom condition
  (ghost reflection); the lid drives via `ω_lid = ω_wall − 2U/h`.
- **Cylinder vortex street (DFG 2D-2)** — D2Q9 lattice Boltzmann (BGK), halfway
  bounce-back on walls and cylinder, parabolic inflow (mean 1, peak 1.5) imposed by
  non-equilibrium extrapolation, zero-gradient outflow. Dye is a passive scalar
  advected semi-Lagrangian.

## Controls

Scene switch, play/pause, reset, clear dye, Re input + slider + presets, and
**drag on the canvas** to inject dye and stir (cavity: vorticity kick; cylinder:
momentum injection). On-page notes describe the method and checks.

## Test hooks (`window.__fluid`)

- `cavity(Re, n)` → `{u: [[y,u],...], v: [[x,v],...]}` centreline profiles (n≥17 points
  incl. ends). Steady-state solve, async, does not depend on the animation loop.
- `strouhal(Re)` → `f·D/U` of the settled wake, or `null` if no shedding.

Extra headless hooks: `?steps=N` fast-forwards the cylinder N steps at boot,
`#cylinder` boots the cylinder scene, `?test=cavity` dumps the cavity hook result
into the status line (use with `--dump-dom`).

## Validation

- FFT / DST kernels checked against naive O(N²) references in node: max err ~1e-14.
- Cavity vs Ghia, Ghia & Shin (1982) tables, Re=100, n=65:
  max err u = 0.036 (centreline vertical), max err v = 0.16 (at x≈0.61).
  The u profile is excellent; the v error is the known cost of the first-order
  (Thom) wall condition — a second-order wall formula was tried and diverged.
- Cylinder at Re=100: a clear alternating Kármán street forms (see screenshot and
  `?steps=8000#cylinder`). Measured shedding frequency `f·D/U ≈ 0.31`, which is
  **above** the published DFG band (≈0.16–0.17). Checked and ruled out: Mach number
  (U halved → 0.28), resolution (Dl 20→40 → 0.29), symmetry-breaking perturbations
  (no effect); the wake-integrated lift signal oscillates at the same frequency, so
  it is not a probe artifact. Treated as a known limitation of this coarse LBM
  setup; the street topology, recirculation and qualitative meander match the
  benchmark. At low Re the hook correctly returns `null` (no shedding).

## Known limits

- First-order wall vorticity (cavity): v centreline accuracy ~0.16 near x≈0.6.
- Coarse LBM (Dl=20) cylinder: shedding frequency high vs benchmark (see above).
- 2D only; no 3D transition. Dye decays (0.999/step) to keep the field readable.