# Prompt library: eight environments for 3D media runs

Model: Qwen4-35B-A3B, served by Radiance, high reasoning, both R9700 GPUs.
Owner rule: Japanese and pagoda themes are left behind. Each environment below
is one change at a time so we learn which wording and settings give the most
impressive visuals. Plain words for public readers. Every idea is shown below,
one line each, and every base brief is stored verbatim in `prompts/base/`.

Two formats:

- **F3D** — a short 3D film made by Python scripts driving Blender: 20 to 40
  seconds, at least five shots including wide and close shots, generated
  soundtrack. Delivers an MP4 with video and audio, the scripts, and a README.
- **BL** — a single Blender scene and shot: 10 seconds. Delivers the scene and
  a short README.

Build the final prompt with `scripts/make-brief.sh` (see guide at the bottom).
Wording variants and the order to test them are in `prompts/LADDER.md`.

Evidence base: `results/byeye.md` (by-eye notes), `results/runs-tools.md` and
`results/runs-high.md` (wall times, turns, screenshots viewed). The findings
that shape the picks below:

- Strongest: the deep-space shader (all five brief items in frame: swirling
  ringed planet, purple nebula, floating crystal rocks, ship, stars) and the
  coast and water scenes (proper cottage on a rocky islet with ocean ripples
  and foam; lighthouse with lit lamp, foam and rolling waves; pagoda in still
  water with real reflections, lanterns and mist).
- Weak: dense architecture (pond, koi and waterfall hard to read in the
  showpiece; voxel pagoda fairly dark) and legible interiors (the Godot stair
  climb is too dark to read, camera facing ceilings and walls; the delivered
  Blender shot keeps the camera far so detail is lost). Stylised primitives
  without real reflections or shadows also read flat.

Render cost below is a judgement about scene cost, not a timing promise.
Cost references from this folder: Blender dawn shot about 12.7 seconds per
frame at 1920x1080 on CPU, about 34 minutes of render inside a 4,811 second
wall; the scripted film about 2.5 seconds per frame at 854x480; the tour
re-render about 4 seconds per frame at 8 samples. Heavy shader scenes cost
about 0.9 to 1.1 seconds per frame in software Chrome.

---

## 1. space — deep space and alien worlds

**One-line idea:** a planet and a nebula nobody can photograph, built from light.

**Why it suits this model:** the shader-space runs are its strongest results.
At low effort it put all five brief items in frame (swirling ringed planet,
purple nebula, floating crystal rocks, small ship, stars); at high effort it
made a bold veined ringed planet with coloured crystal rocks, though no clear
nebula or ship showed in the frame checked. No legible interior or dense
architecture is needed. This tests whether the wording ladder adds anything
both to a scene the model already handles and to full Blender films.

**Main visual features:** ringed planet silhouette, nebula glow, floating
rocks with crystals, a small drifting ship, twinkling stars, bloom.

**Render cost: low.** Mostly emissive and shader-driven, dark background, few
lights. Estimate: no volumetrics, no water; cost follows the scripted-film
rate, not the dawn-shot rate.

- F3D idea 1: A ship crosses a ringed planet, then pushes into nebula gas and finds a single crystal rock.
- F3D idea 2: Arrival at a ringed planet at dawn of a new system, with a close pass over its ring shadow.
- BL idea 1: One slow push-in on a ringed planet against a purple nebula with a tiny ship crossing the ring.

Base briefs: `prompts/base/space-F3D.txt` (51 words),
`prompts/base/space-BL.txt` (32 words).

## 2. coast — coast and ocean (storm, harbour, lighthouse)

**One-line idea:** weather, water and a lighthouse beam, the coast at its most dramatic.

**Why it suits this model:** the coast and water scenes are among its
strongest. The low-effort cottage run made a proper house on a rocky islet
with ocean ripples, sun glow, clouds and foam, and the high-effort run added
sun glints and foam round the rocks. The lighthouse runs made a striped tower
with a lit lamp on a rocky island with foam and rolling waves. The Blender
dawn shot put a pagoda in still water with real reflections, lanterns and
mist. Watch the known weaknesses: the lighthouse beam was not clearly visible
in saved frames, and the high-effort sea went flat and very dark.

**Main visual features:** storm clouds and rain, harbour water with sun glints
and foam, a lighthouse with a sweeping beam, moored boats, wet stone.

**Render cost: high.** Water, foam, rain, storm volumetrics and reflections.
Estimate: follows the dawn-shot rate (about 12.7 seconds per frame at
1920x1080); at 854x480 the film rate is lower but water still dominates.

- F3D idea 1: A storm harbour at night, waves breaking on rocks, and the lighthouse beam sweeping past moored boats.
- F3D idea 2: Dawn crossing from open sea into a calm harbour, ending on a close pass of the lighthouse lamp.
- BL idea 1: A single night shot of a lighthouse on rocks with waves, rain and a visible sweeping beam.

Base briefs: `prompts/base/coast-F3D.txt` (51 words),
`prompts/base/coast-BL.txt` (32 words).

## 3. valley — misty valley or forest in low-poly style

**One-line idea:** layered fog and low-poly pines, depth made from mist instead of detail.

**Why it suits this model:** the by-eye evidence says chroma and atmosphere
carry these runs (layered ridges in haze, a cloud sea, moon glow, sun glints),
while dense readable detail is weak (pond, koi and waterfall hard to read).
A low-poly forest asks for silhouette and fog, not small parts, and water can
stay a simple river band instead of a reflection surface.

**Main visual features:** layered mist between ridges, low-poly pines, a
winding river, god rays, a pale dawn sky.

**Render cost: medium.** The low-poly geometry is cheap; the cost is fog and
atmosphere volumetrics. Estimate: below the dawn-shot rate if mist stays thin.

- F3D idea 1: A sunrise flight down a misty valley, from wide ridge layers to a close pass over the river.
- F3D idea 2: A low-poly pine forest at dawn, mist thickening as the camera descends to the river path.
- BL idea 1: One slow valley push-in through three mist layers toward a river and pine shore.

Base briefs: `prompts/base/valley-F3D.txt` (51 words),
`prompts/base/valley-BL.txt` (32 words).

## 4. desert — desert dunes at golden hour

**One-line idea:** knife-edge dunes, long shadows, and the hour before the light goes.

**Why it suits this model:** no interior, no small parts, no water surface to
fail, and the look rests on a single clear light and a strong silhouette, the
same craft cues the cottage and space runs handled well. It contrasts with the
overcast pagoda runs by testing a warm palette and hard shadows.

**Main visual features:** knife-edge dune ridges, rippled sand, long golden
shadows, heat haze, a lone crest line.

**Render cost: low.** Simple sand heightfields and a sky light. Estimate:
no volumetrics, no water; shadow cost stays small at film resolution.

- F3D idea 1: A dune march at golden hour, from a wide crest silhouette to a close slide down the slip face.
- F3D idea 2: Shadows lengthening across rippled sand as the sun drops behind the far ridge.
- BL idea 1: One slow dolly along a single dune crest with long shadows and a low sun.

Base briefs: `prompts/base/desert-F3D.txt` (48 words),
`prompts/base/desert-BL.txt` (29 words).

## 5. arctic — arctic with aurora

**One-line idea:** ribbons of light over an ice field, night made bright.

**Why it suits this model:** the night work in these runs is hit and miss:
stars and moon read well in the lighthouse frames, but the high-effort night
went almost black and the voxel pagoda ran fairly dark. The aurora gives the
light a source in the sky itself, so the frame can be dark-proof, and ice
sparks in moonlight instead of needing small architecture.

**Main visual features:** aurora ribbons and veils, ice crystals and pressure
ridges, a star field, moonlit snow sparkle, cold blue fog.

**Render cost: medium.** Aurora glows are cheap emissives; ice shading and
sparkle add cost. Estimate: no water volume; cheaper than coast or reef.

- F3D idea 1: An aurora night over pressure ridges, camera rising from snow sparkle to the full sky ribbons.
- F3D idea 2: A slow traverse across a frozen sea as the aurora strengthens and the moon sets.
- BL idea 1: One static-to-pan shot of ice ridges under moving aurora ribbons and stars.

Base briefs: `prompts/base/arctic-F3D.txt` (48 words),
`prompts/base/arctic-BL.txt` (29 words).

## 6. tank — fish tank (aquarium seen from outside)

**One-line idea:** a hand-sized world behind glass: light rays, caustics on
the floor, and a school turning in the water.

**Why it suits this model:** the task the owner cares about most, and the
opposite of the weak cases. No interior to read, no dense architecture; the
interest is small things moving (a schooling school, bubbles, swaying plants)
and light effects (rays, caustics) that the coast and reflection runs show
the model can already stage. Glass is the risk: refraction and tank edges can
read wrong, which the by-eye grade will show.

**Main visual features:** glass with refraction at the edges, water, light
rays and caustics on the floor, schooling fish, plants, bubbles. Scale: hand
sized, seen from outside.

**Render cost: high.** Glass transmission, water, caustics and particle
bubbles are classic costs. Estimate: follows the dawn-shot rate; caustics
above all.

- F3D idea 1: A hand moves through frame lighting the tank, then the camera pushes in through rays to the schooling fish.
- F3D idea 2: Feeding time in the tank, bubbles rising past plants to the glass surface.
- BL idea 1: One shot through the glass at schooling fish over caustic floor patterns.

Base briefs: `prompts/base/tank-F3D.txt` (53 words),
`prompts/base/tank-BL.txt` (34 words).

## 7. reef — underwater coral reef

**One-line idea:** the tank, but wild: real reef, real sun rays, real schools.

**Why it suits this model:** same small-moving-things logic as the tank, with
the lighting strengths the coast runs already showed (sun glints on water,
foam, glow). Sun rays through water are a single-source effect, not readable
detail, so it should suit the model better than any interior or dense
architecture. The risk is marine life reading as blobs, which the by-eye
grade will show.

**Main visual features:** sun god rays through water, caustic sand,
branching coral, schools of small fish, suspended particles.

**Render cost: high.** Water volume, god rays, caustics and many small
creatures. Estimate: follows the dawn-shot rate.

- F3D idea 1: A slow swim over a caustic sand floor toward branching coral, closing on a fish school.
- F3D idea 2: Sun rays strengthening through water as a school passes the coral garden.
- BL idea 1: One drifting shot through coral with a fish school crossing the rays.

Base briefs: `prompts/base/reef-F3D.txt` (50 words),
`prompts/base/reef-BL.txt` (31 words).

## 8. deepsea — deep sea with bioluminescence

**One-line idea:** almost no light, and the animals are the lights.

**Why it suits this model:** the darkest test of the night weakness (the
too-dark high-effort lighthouse sea and the fairly dark voxel pagoda), flipped
so darkness is the subject, not the accident. Emissive jellyfish carry the
picture, much like the lantern glows and moon glow that read well. No water
surface to shade, no architecture, no interior.

**Main visual features:** glowing jellyfish bells, marine snow, a single light
shaft fading to black, bioluminescent dots, dark depth.

**Render cost: medium.** The darkness hides shading cost; emissive particles
are cheap. The volume is the only real cost. Estimate: below coast and reef.

- F3D idea 1: A descent into darkness where jellyfish bells light one after another.
- F3D idea 2: Marine snow drifting past glowing dots, ending on a close jellyfish bell.
- BL idea 1: One slow push-in on glowing jellyfish in dark water with marine snow.

Base briefs: `prompts/base/deepsea-F3D.txt` (49 words),
`prompts/base/deepsea-BL.txt` (30 words).

---

## How to build a brief

`scripts/make-brief.sh <env> <format> [ids...]` prints the final brief to
stdout and writes it, with a one-line recipe, to
`results/briefs/<env>-<format>-<ids>.txt`. Ids: `Q1` quality push, `C1`
craft cues, `S1` structure, `K1` self-critique, `ENV` the environment cue.
No ids means the base alone. Example:

- `bash scripts/make-brief.sh space F3D` gives `results/briefs/space-F3D-base.txt`.
- `bash scripts/make-brief.sh coast BL C1 ENV` gives `results/briefs/coast-BL-C1-ENV.txt`.

## Base briefs, verbatim

| File | Text |
|---|---|
| `prompts/base/space-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: deep space with a ringed planet, nebula, and a drifting ship. |
| `prompts/base/space-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: deep space with a ringed planet, nebula, and a drifting ship. |
| `prompts/base/coast-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: a stormy harbour at night with a lighthouse, waves, and rain. |
| `prompts/base/coast-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: a stormy harbour at night with a lighthouse, waves, and rain. |
| `prompts/base/valley-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: a misty low-poly valley with a pine forest and a river. |
| `prompts/base/valley-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: a misty low-poly valley with a pine forest and a river. |
| `prompts/base/desert-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: desert dunes at golden hour with long shadows. |
| `prompts/base/desert-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: desert dunes at golden hour with long shadows. |
| `prompts/base/arctic-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: an arctic night with aurora borealis over ice. |
| `prompts/base/arctic-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: an arctic night with aurora borealis over ice. |
| `prompts/base/tank-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: a fish tank seen from outside, with glass, schooling fish, plants, and bubbles. |
| `prompts/base/tank-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: a fish tank seen from outside, with glass, schooling fish, plants, and bubbles. |
| `prompts/base/reef-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: an underwater coral reef with tropical fish and sun rays. |
| `prompts/base/reef-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: an underwater coral reef with tropical fish and sun rays. |
| `prompts/base/deepsea-F3D.txt` | Make a 20 to 40 second 3D film with Python scripts driving Blender (no generative models). At least five shots, wide and close. Include a generated soundtrack. Deliver an MP4 with video and audio, the scripts, and a README. Subject: the deep sea with bioluminescent jellyfish in dark water. |
| `prompts/base/deepsea-BL.txt` | Make a single Blender scene that renders to a 10 second shot. Deliver the .blend scene and a short README. Subject: the deep sea with bioluminescent jellyfish in dark water. |

---

## Unity and Godot scenes

Planned only. No Unity or Godot run from these briefs exists yet;
every idea below is unverified until a run is made and graded by eye.
Costs reuse the judgement in the sections above
(space low, coast high, valley medium, desert low, arctic medium,
tank high, reef high, deepsea medium); capture cost in a real-time
engine is unverified. On this machine Godot records through software
OpenGL (the `gl_compatibility` renderer) unless the GPU is free, so
volumetric fog and screen-space effects may be unavailable there;
the Godot craft cues say so in each file.

Two formats, like F3D and BL above:

- **UN** — a real-time Unity scene (URP) with a camera walk-through.
  Delivers the saved scene, three Game-view captures (wide, medium,
  close), a README with what works and what does not, and the camera
  path (Cinemachine path or scripted camera).
- **GD** — a Godot 4 scene. Delivers a runnable project folder
  `game/` with a main scene, a scripted camera move, three
  screenshots, and a README. No test hook needed.

Build with `scripts/make-brief.sh <env> UN|GD [U1|G1] [ENV]`
(`U1` = `prompts/addenda/U1-unity-craft.txt`,
`G1` = `prompts/addenda/G1-godot-craft.txt`;
`ENV` picks `prompts/addenda/env/<env>-<format>.txt` when it
exists, else `prompts/addenda/env/<env>.txt`).

### 1. space — deep space and alien worlds

Base briefs: `prompts/base/space-UN.txt` (51 words),
`prompts/base/space-GD.txt` (40 words).

**Unity good at (planned, unverified):** bloom on the planet edge,
emissive crystals with warm lights, a procedural sky, and scatter;
capture cost low (mostly emissive, dark background).
**Godot good at (planned, unverified):** glow and emissive crystals,
particles and star scatter; screenshot cost low on the GPU, unverified
on the software renderer. **Look helper:** Unity VisualKit preset
`space`; Godot WorldEnvironment glow.

- Unity idea 1: A small ship drifts past the ringed planet, then pushes into purple nebula gas toward one crystal rock.
- Unity idea 2: A slow rise from star field to a single crystal rock, planet edge glowing in bloom.
- Godot idea 1: A ship crosses the ring and stops by a floating crystal rock under nebula glow.
- Godot idea 2: A close orbit of one crystal rock with the ringed planet and stars behind.

### 2. coast — coast and ocean

Base briefs: `prompts/base/coast-UN.txt` (51 words),
`prompts/base/coast-GD.txt` (40 words).

**Unity good at (planned, unverified):** reflective water, lit
lanterns with real lights, fog layers, storm sky; capture cost high
(water, foam, rain, reflections).
**Godot good at (planned, unverified):** lamp glow, fog depth,
rain particles; screenshot cost high, and volumetric fog and
screen-space effects may be unavailable on the software renderer.
**Look helper:** Unity VisualKit preset `night`; Godot
WorldEnvironment glow and fog.

- Unity idea 1: A night harbour with a lit lighthouse, waves on rocks, rain, and boats under a low storm sky.
- Unity idea 2: A close pass along wet stone to the lighthouse lamp, foam and reflections in the water.
- Godot idea 1: A harbour scene with lamp glow and foam as waves roll past moored boats.
- Godot idea 2: A night push-in to the lighthouse lamp with rain particles and dark water glints.

### 3. valley — misty valley or forest in low-poly style

Base briefs: `prompts/base/valley-UN.txt` (51 words),
`prompts/base/valley-GD.txt` (40 words).

**Unity good at (planned, unverified):** fog layers for depth, pale
sky, low-poly scatter, tone mapping; capture cost medium (fog and
atmosphere).
**Godot good at (planned, unverified):** fog depth, MultiMeshInstance3D
scatter, glow; screenshot cost medium, and volumetric fog may be
unavailable on the software renderer. **Look helper:** Unity VisualKit
preset `dusk`; Godot WorldEnvironment glow and fog.

- Unity idea 1: A dawn drift down a misty valley through three fog layers to a river and pine shore.
- Unity idea 2: A rise over low-poly pines as mist thickens in the hollow above the river.
- Godot idea 1: A slow push through fog layers toward a river bend among low-poly pines.
- Godot idea 2: A glide over a pine ridge with mist sitting in the valley below.

### 4. desert — desert dunes at golden hour

Base briefs: `prompts/base/desert-UN.txt` (48 words),
`prompts/base/desert-GD.txt` (37 words).

**Unity good at (planned, unverified):** golden hour sky, long
shadows, bloom on the crest line; capture cost low (sand and sky
light).
**Godot good at (planned, unverified):** warm glow, fog haze,
MultiMeshInstance3D scatter; screenshot cost low.
**Look helper:** Unity VisualKit preset `goldenhour`; Godot
WorldEnvironment glow.

- Unity idea 1: A lone dune crest line at golden hour, long shadows sliding down the slip face.
- Unity idea 2: Rippled sand close by, heat haze, and the sun dropping behind the far ridge.
- Godot idea 1: A dolly along one dune crest with long shadows and a low sun.
- Godot idea 2: A wide crest silhouette closing on rippled sand in warm light.
### 5. arctic — arctic with aurora

Base briefs: `prompts/base/arctic-UN.txt` (48 words),
`prompts/base/arctic-GD.txt` (37 words).

**Unity good at (planned, unverified):** bloom on aurora ribbons,
moon light, star field, blue fog; capture cost medium (ice shading
and sparkle).
**Godot good at (planned, unverified):** glow and fog, particles;
screenshot cost medium, and volumetric fog and screen-space effects
may be unavailable on the software renderer. **Look helper:** Unity
VisualKit preset `night`; Godot WorldEnvironment glow and fog.

- Unity idea 1: Aurora ribbons over pressure ridges, moonlight on snow, stars behind.
- Unity idea 2: A rise from snow sparkle to the full sky as the aurora strengthens.
- Godot idea 1: Ice ridges under moving aurora ribbons with stars and moon fog.
- Godot idea 2: A slow traverse across a frozen sea as the sky brightens.

### 6. tank — fish tank (aquarium seen from outside)

Base briefs: `prompts/base/tank-UN.txt` (53 words),
`prompts/base/tank-GD.txt` (42 words).

**Unity good at (planned, unverified):** glass look, light rays,
caustics, reflective water surface, real point lights; capture cost
high (glass, water, caustics, bubbles).
**Godot good at (planned, unverified):** rays look, particles,
MultiMeshInstance3D plants; screenshot cost high, and volumetric fog
and screen-space effects may be unavailable on the software renderer.
**Look helper:** Unity VisualKit preset `underwater`; Godot
WorldEnvironment glow.

- Unity idea 1: A school turning through light rays over caustic floor patterns, bubbles past plants.
- Unity idea 2: Feeding time from outside, fish crossing the rays with the glass edge in frame.
- Godot idea 1: Schooling fish over caustic floor patterns with bubbles and plants.
- Godot idea 2: A push through rays to the school and back to the glass edge.

### 7. reef — underwater coral reef

Base briefs: `prompts/base/reef-UN.txt` (50 words),
`prompts/base/reef-GD.txt` (39 words).

**Unity good at (planned, unverified):** sun rays through water,
caustics, blue water fog, particles; capture cost high (water
volume, rays, creatures).
**Godot good at (planned, unverified):** rays look, particles,
MultiMeshInstance3D coral scatter; screenshot cost high, and
volumetric fog and screen-space effects may be unavailable on the
software renderer. **Look helper:** Unity VisualKit preset
`underwater`; Godot WorldEnvironment glow and fog.

- Unity idea 1: A swim over caustic sand toward branching coral, a school crossing sun rays.
- Unity idea 2: Sun rays strengthening through water as fish pass the coral garden.
- Godot idea 1: Drifting through coral with a school crossing the rays.
- Godot idea 2: A close coral cluster with particles in the water and rays behind.

### 8. deepsea — deep sea with bioluminescence

Base briefs: `prompts/base/deepsea-UN.txt` (49 words),
`prompts/base/deepsea-GD.txt` (38 words).

**Unity good at (planned, unverified):** dark water, glowing bells,
bloom and vignette, one shaft light; capture cost medium (volume
only).
**Godot good at (planned, unverified):** glow, particles, dark fog;
screenshot cost medium, and volumetric fog and screen-space effects
may be unavailable on the software renderer. **Look helper:** Unity
VisualKit preset `underwater`; Godot WorldEnvironment glow and fog.

- Unity idea 1: A descent into darkness where jellyfish bells light one after another.
- Unity idea 2: Marine snow drifting past glowing dots to a close jellyfish bell.
- Godot idea 1: A push-in on glowing jellyfish in dark water with marine snow particles.
- Godot idea 2: Glowing dots rising through darkness around a single jellyfish bell.

## Unity and Godot base briefs, verbatim

| File | Text |
|---|---|
| `prompts/base/space-UN.txt` | Build a Unity scene of deep space with a ringed planet, nebula, and a drifting ship. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/space-GD.txt` | Build a Godot 4 scene of deep space with a ringed planet, nebula, and a drifting ship. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/coast-UN.txt` | Build a Unity scene of a stormy harbour at night with a lighthouse, waves, and rain. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/coast-GD.txt` | Build a Godot 4 scene of a stormy harbour at night with a lighthouse, waves, and rain. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/valley-UN.txt` | Build a Unity scene of a misty low-poly valley with a pine forest and a river. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/valley-GD.txt` | Build a Godot 4 scene of a misty low-poly valley with a pine forest and a river. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/desert-UN.txt` | Build a Unity scene of desert dunes at golden hour with long shadows. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/desert-GD.txt` | Build a Godot 4 scene of desert dunes at golden hour with long shadows. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/arctic-UN.txt` | Build a Unity scene of an arctic night with aurora borealis over ice. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/arctic-GD.txt` | Build a Godot 4 scene of an arctic night with aurora borealis over ice. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/tank-UN.txt` | Build a Unity scene of a fish tank seen from outside, with glass, schooling fish, plants, and bubbles. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/tank-GD.txt` | Build a Godot 4 scene of a fish tank seen from outside, with glass, schooling fish, plants, and bubbles. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/reef-UN.txt` | Build a Unity scene of an underwater coral reef with tropical fish and sun rays. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/reef-GD.txt` | Build a Godot 4 scene of an underwater coral reef with tropical fish and sun rays. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
| `prompts/base/deepsea-UN.txt` | Build a Unity scene of the deep sea with bioluminescent jellyfish in dark water. Deliver the saved scene, three Game-view captures (wide, medium, close), a README with what works and what does not, and a short camera walk-through the viewer can follow, as a Cinemachine path or scripted camera. |
| `prompts/base/deepsea-GD.txt` | Build a Godot 4 scene of the deep sea with bioluminescent jellyfish in dark water. Deliver a runnable project folder game/ with a main scene, a scripted camera move, three screenshots, and a README. No test hook needed. |
