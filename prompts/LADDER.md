# Wording ladder: test one layer at a time

Read with `prompts/LIBRARY.md` for the environments and `experiments/PROTOCOL.md`
for the run rules. Addenda snippets live in `prompts/addenda/`. Build each rung
with `scripts/make-brief.sh`; save its output to `results/briefs/` so the exact
prompt is stored with every result.

Addenda, verbatim:

- **Q1** (`prompts/addenda/Q1-quality-push.txt`, 17 words): Make it stunning,
  cinematic, and award-winning. Aim for a beautiful, polished, professional
  result that will impress viewers.
- **C1** (`prompts/addenda/C1-craft-cues.txt`, 28 words): Use one clear light
  source and a palette of three colors. Add atmosphere and depth layers:
  foreground, midground, background. Choose a lens and depth-of-field. Make a
  strong silhouette.
- **S1** (`prompts/addenda/S1-structure.txt`, 29 words): Structure it in three
  acts. List each shot (wide, medium, close) and give the reason for each cut
  in one phrase. Each cut must tighten, reveal, or pay off.
- **K1** (`prompts/addenda/K1-self-critique.txt`, 22 words): View your preview
  stills. Name the single weakest frame and fix it before finishing. Do not
  finish with a known weak frame.
- **ENV** (`prompts/addenda/env/<env>.txt`, 17 to 24 words each): the cue for
  that environment, for example for the tank: Caustic light on the floor,
  bubbles, refraction at the glass, fish scale, swaying plants, and light
  rays. Hand-sized scale, seen from outside.

## The ladder

Do not skip rungs if you can avoid it. Each step adds exactly one idea, so a
difference between two rungs can be credited to that idea alone.

| Rung | Prompt | Question it answers |
|---|---|---|
| **L0** | base only | What does the short brief give on its own? The control. |
| **L1** | base + Q1 | Does a generic push help? Superlatives alone. |
| **L2** | base + C1 + ENV | Do concrete cues help? One light, three colours, depth layers, lens, silhouette, plus what makes that scene look great. |
| **L3** | L2 + S1 | Does structure help? Three acts and a shot list with a reason for each cut. Expected to matter most in F3D, least in BL. |
| **L4** | L3 + K1 | Does self-critique help? Look at preview stills, name the weakest frame, fix it before finishing. |

Keep the order. Adding everything at once teaches nothing: if L4 beats L0 you
cannot say which layer did it.

## Other factors, one at a time, after the ladder

Vary these only after the ladder settles, one factor per iteration, same
one-change rule. Each row says what to record so the runs stay comparable.

| Factor | Settings to try | Record per run |
|---|---|---|
| Reasoning effort | high (current default) vs xhigh. Note: Radiance takes `low`, `high`, `xhigh`; it rejects `off` with a 400. High looked better on three of five briefs, even on one, worse on one at 1.0 to 2.4 times the wall time (`results/runs-high.md`). Small task A/B at xhigh still unverified. | wall time, stopped at, output tokens, turns, by-eye note |
| Scene and shader kit | kit on vs off. Blender and Godot runs so far used the starter kits with guidance v4; the scripted film run used no engine kit. | kit files present in the run folder, wall time, by-eye note, what the kit changed |
| Render budget | low light (for example 854x480, few samples, 24 fps, model renders the final itself within its cap) vs higher (for example 1920x1080, more samples, higher fps with ffmpeg `minterpolate` interpolation) vs deferred final render through the render queue (`BL_DEFER=1`, model ships `.blend` plus `render.json` with frames, fps, resolution, engine, samples; `scripts/render-queue.sh` renders finals on the free GPUs). | resolution, samples, fps and interpolation, render time and engine, render.json if deferred, wall time |
| Temperature | 1.0 (recommended for thinking mode) vs 0.7 (recommended for non-thinking) vs one lower value to test stability | temperature, wall time, output tokens, by-eye note |
| Second run for noise | repeat the same prompt and setup unchanged | both runs side by side, variance in wall time and by-eye note |

## What we expect, and what would change our mind

- **Expect:** L0 to produce a competent but plain result. Q1 (L1) to do little
  or nothing; generic words rarely change output and may inflate claims in the
  README instead of the picture. C1 + ENV (L2) to be the first rung that
  helps, through lighting, palette and depth. S1 (L3) to help F3D films
  (shot variety, story) and matter little in a single BL shot. K1 (L4) to
  help where there is time left for a fix, at the cost of more screenshots
  viewed and wall time.
- **Change of mind:** if L1 beats L2 twice in a row, generic push is doing
  real work and we keep it. If L2 never helps, concrete cues are noise for
  this model and we drop them. If K1 costs time without fixing the weakest
  frame, self-critique goes. Any single run that contradicts this is a hint,
  not a finding.

Note: every result is n=1 until repeated. One run per rung is not a rule. Do
not call a rung a winner until the same prompt and setup has been run twice
and the difference repeats. Publish failures too, with the same rows.
