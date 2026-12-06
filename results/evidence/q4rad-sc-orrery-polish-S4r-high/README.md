# Orrery — the eight planets, truly placed

Open `orrery.html` in any browser (works straight from `file://`, no server, no network,
no external libraries — the 3D view is drawn with Canvas 2D and a hand-rolled projection).

## What it does

- All eight planets on their Keplerian orbits, with labels and orbit paths.
- Date picker, ±1-day stepping, play forwards/backwards at adjustable speed
  (0.1–1000 days/s, logarithmic slider), and a **Today** button.
- **Next oppositions** panel for Mars, Jupiter and Saturn: the date of the first opposition
  after the currently shown date, with a "go" button that jumps there.
- Drag to rotate the view, wheel to zoom, double-click to reset.
- On-page note explaining the computation and its accuracy.

## How positions are computed

Elements are JPL's approximate Keplerian elements (valid 1800–2050) at epoch J2000
(JD 2451545.0) with linear rates per Julian century, exactly as specified in the task.
For time `T = (JD − 2451545.0)/36525` each element is `element + rate·T`. Then:

1. Mean anomaly `M = L − ϖ`, Kepler's equation `M = E − e·sin E` solved by Newton iteration
   (converges in a few iterations for these small eccentricities).
2. Radius `r = a(1 − e·cos E)`, true anomaly from `atan2(√(1−e²)·sin E, cos E − e)`.
3. Rotate into the J2000 ecliptic frame (x → vernal equinox, z → north ecliptic pole) using
   the argument of perihelion `ω = ϖ − Ω`, inclination `I` and node `Ω`:
   `x = r(cosΩ·cos u − sinΩ·sin u·cos I)`, `y = r(sinΩ·cos u + cosΩ·sin u·cos I)`,
   `z = r·sin u·sin I`, with `u = ω + ν`. (Using `u = ϖ + ν` here would double-count Ω —
   that bug was caught by the checks below.)

**Oppositions** are defined as the planet's heliocentric ecliptic longitude equaling Earth's
(Earth exactly between Sun and planet). The code scans `wrap180(λ_planet − λ_Earth)` in 2-day
steps for the first sign change and bisects it to machine precision. Sign changes at the ±180°
wrap (solar conjunctions) are rejected by jump magnitude, so only true oppositions are found.

**Display scaling:** by default distances are compressed as `r^0.55` so all eight planets fit
on screen (stated on screen, toggleable to linear AU). Compression acts only on the radial
distance — every heliocentric **angle is exactly the computed one**. Planet sizes are not to
scale. "Earth" is the Earth–Moon barycentre, as given.

## Test hook

`window.__orrery`:

| Call | Returns |
|---|---|
| `position(name, jd)` | `[x, y, z]` in AU, J2000 ecliptic frame |
| `nextOpposition(name, jd)` | JD of first opposition of mars/jupiter/saturn after `jd` |
| `setDate(jd)` | shows the system at that date (rendered by the next animation frame) |
| `getDate()` | the Julian date shown |

## How it was checked

- **Earth vs. the calendar:** heliocentric longitude at the 2024-03-20 equinox = 180.04°
  (expected 180°); at the 2022-12-21 solstice = 89.3° (expected 90°); perihelion found on
  2022-01-03 (expected ~Jan 4). An independent Python implementation of the same formulas
  agrees with the page's JS to all printed digits.
- **Great conjunction:** on 2020-12-21 the model places Jupiter and Saturn within 0.1° of
  each other geocentrically — the hallmark of that famous event.
- **Known oppositions reproduced exactly:** Mars 2022-12-08 and 2025-01-16; Jupiter 2023-11-03
  and 2024-12-07; Saturn 2024-09-08. Full series 2022–2028 match published opposition lists
  (e.g. Mars 2027-02-19, Jupiter 2026-01-10 and 2027-02-11, Saturn 2025-09-21 and 2026-10-04).
- **Hooks tested in a real browser** (headless Chrome, iframe harness): `position` values match
  the Python reference; `nextOpposition` returns the verified dates; `setDate`/`getDate` round-trip
  and sync the date picker.
- **Playback tested** by driving the page's real script with stubbed DOM and simulated animation
  frames: forward and reverse playback advance the date at the set rate, step buttons work,
  the opposition table and readout update.
- **Visual check:** headless renders at 1280×800 inspected for composition (all planets visible,
  labels legible over the Sun's glare, panels correct) — `screenshot.png` is the delivered view.

## Known limits

- JPL's linear-rate approximations: a few arcminutes of longitude error over 1800–2050
  (≈ a few thousandths of a degree per year of drift from the rate terms). Fine for viewing and
  for opposition dates to within hours; not for eclipse/timing work (use VSOP87/DE series).
- No mutual planetary perturbations, no light-time correction, no nutation/aberration —
  the frame is the fixed J2000 ecliptic.
- Dates outside 1800–2050 are outside the elements' validity (the date picker is bounded to it).
- Oppositions are computed for the given heliocentric-longitude criterion; apparent
  geocentric oppositions differ by at most a day or so.