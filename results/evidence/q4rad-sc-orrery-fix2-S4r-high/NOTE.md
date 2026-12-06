# Display fix (not Qwen's work)

2026-12-05: a viewer noticed the orbit rings did not line up with the planets. Cause: `project()` returned
x/y scaled by the device pixel ratio, the orbit segments divided it back out, and the planets did not, so on
high-DPI screens (pixel ratio 2: most laptops with Retina-class screens and phones) the rings were drawn
offset towards the top-left and the planets twice as far out. At pixel ratio 1 (how the grader and the
recordings render) the two were identical, which is why the checker (21/21) and the videos never showed it.

The bench maintainer (Claude) changed two lines in this published copy: `project()` now returns CSS pixels,
and the orbit segments no longer divide by the pixel ratio. Qwen's original file is kept unchanged in the run
record (results/runs/q4rad-sc-orrery-fix2-S4r-high/showcase/orrery.html). Nothing changes at pixel ratio 1.
