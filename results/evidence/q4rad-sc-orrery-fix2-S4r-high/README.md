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

- **Display scaling:** by default distances use the `r^0.55` power law, which squashes the
  78:1 AU range to 11:1 so all eight orbits fit on screen (stated on screen, toggleable to
  linear AU). It acts only on the radial distance — every heliocentric **angle is exactly the
  computed one**. "Earth" is the Earth–Moon barycentre, as given.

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

## Viewer-feedback fixes (this revision)

1. **The distance switch no longer reads inverted.** It was labelled "Compress distances",
   but switching it *on* uses `r^0.55`, which actually *spreads* the inner planets (Mercury
   moves from 0.8 to 6.5 display units) while stretching Neptune only slightly — the opposite
   of what "compress" suggests. The control is now labelled for what it does: **"Spread inner
   planets (r^0.55 range compression)"**, with a tooltip explaining that it squashes the 78:1
   distance range to 11:1 so all eight orbits fit, and that unchecking gives true linear AU
   scale where Mercury hugs the Sun. The mapping itself is unchanged (and angles were never
   affected); the on-screen scale note now states plainly what each mode does.
2. **New "Actual sizes" switch.** When on, the Sun and all eight planets are drawn at their
   true relative radii (real radii in km over 1 AU, one constant size-per-AU factor for every
   body, so they stay exactly proportional to each other; the factor matches the current
   distance mode at 1 AU). At system zoom the disks are genuinely sub-pixel (Jupiter ≈ 0.005
   display units), so two things keep it useful:
   - a **Focus dropdown** (Whole system / Sun / each planet) that re-points the camera at the
     chosen body and sets the distance so its true disk fills ~30 px; the camera tracks the
     body while the date plays, and wheel-zoom still works from there (double-click resets);
   - a bottom scale note that always says what is to scale: in actual-size mode it reads
     "Sizes: Sun & planets at true relative scale — sub-pixel at this zoom, use Focus to zoom
     in", plus the current distance mode. Sub-pixel disks are drawn as a tiny colour marker
     (a point, not a claimed size) so planets remain findable.

   In actual-size mode the *distance* scale is whatever the distance switch says; with linear
   distances the planet-to-orbit size ratio is also physically true, with `r^0.55` it is true
   only against a 1-AU orbit — the note no longer claims more than that.

   Everything else is untouched: position maths, dates, play controls, oppositions panel and
   `window.__orrery`. Re-verified in headless Chrome: hooks return the same values (Earth
   position at JD 2460000, Mars opposition 2460691.6 = 2025-01-16, setDate/getDate round-trip),
   both distance modes and actual-size mode change the render as expected, and focusing
   Jupiter shows its true disk at the view centre.
## Update: size/spread sliders and a real night sky

The single "actual sizes" checkbox and the single "spread" checkbox were replaced by two
sticky-stop sliders (the position maths, dates, play controls, oppositions panel and
`window.__orrery` are byte-identical in behaviour and untouched):

- **Size slider** (`#sizeSlider`): planet radii are `true radius (km) × factor`, all planets
  scaled by the same factor so they stay exactly proportional. Sticky stops at **Actual (1×),
  10×, 100×, 1,000×, 3,000×** — dragging snaps to a stop inside ±5.5 % of its position and
  interpolates smoothly in between; the readout shows the current factor. The **Sun is capped**
  at 30 % of Mercury's displayed orbit radius (its true radius at 1 AU × factor would swallow
  the inner planets above ~10×); the on-screen note says so whenever the cap is active.
- **Spread slider** (`#spreadSlider`): display radius = `C·r^p` with sticky stops
  **True distances (linear AU, p=1)**, **Gentle (r^0.75)**, **Medium (r^0.55)**,
  **Strong (r^0.40)**; C is set per mode so Neptune's orbit stays at the same 63 display units.
  The readout names the current setting (or shows the interpolated exponent between stops).
  Planet angles are true in every setting.
- The bottom **scale note** now reports the current settings exactly, e.g.
  "Distances: Medium spread (r^0.55) · Sizes: 1,000× of true relative radii · Sun capped at
  30% of Mercury's orbit (its true size would swallow the inner planets) · angles always true".
- **Background**: the old 420 projected dots were replaced by a generated deep-space sky
  rendered **once** to an offscreen canvas (rebuilt only on resize): dark base gradient, six
  soft coloured nebulae, a Milky Way band of ~1,100 glow blobs with a bright core glow,
  ~80 dark dust lanes, and ~3,600 stars of varied size, brightness and colour (ten tints,
  field + band clustering). Only 14 bright "twinklers" are redrawn per frame with a soft
  sine pulse, so frames stay cheap.

Verified after the change: node harness (play forward/back, step buttons, opposition dates,
setDate/getDate round-trip, Earth position at J2000), slider-stop mapping and Earth/Jupiter
radius-ratio proportionality checked numerically, and headless Chrome screenshots at the
default view (1,000×, medium), at 1× + true distances (sub-pixel markers, honest note) and at
3,000× + strong spread (large proportional planets, Sun capped).
