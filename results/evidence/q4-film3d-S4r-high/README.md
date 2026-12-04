# Pagoda — a short 3D animated film

A 24-second 3D animated film about a five-tiered pagoda at dawn, built entirely
with Python scripts run headless (no generative models, no GPU).

## What it is

- **Story**: dawn arrival → a low orbit around the pagoda's base → the door and
  lanterns come alive with light (climax) → a close-up of a hanging lantern as
  the sun rises → a high crane past the golden finial → a final wide pull-back
  with the whole pagoda silhouetted against the morning sky.
- **Six distinct camera shots** (4 s each): wide establishing push-in (24 mm),
  low orbit (26 mm), door/lantern close-up (40 mm), hanging-lantern close-up
  with tilt (50→46 mm), high crane over the roofs (35→30 mm), final wide
  pull-back and rise (24→21 mm). Both wide and close shots, varied positions,
  orientations and focal lengths.
- **Real 3D**: everything is modeled as meshes in Blender and rendered with
  Cycles CPU — genuine perspective, parallax and occlusion. The pagoda is
  built from primitives: tiered walls, corner pillars, balcony rings, flared
  pyramid roofs with eave slabs and gold trim, a stone platform and path,
  pine trees, background hills, stone and hanging lanterns (emission-animated
  with point lights inside), and a golden finial (sorin).
- **Soundtrack**: generated with Python's stdlib `wave` module — pentatonic
  plucked melody with echoes, wind ambience, a low drone, bells at the lantern
  and closing beats, and soft whooshes at each shot cut.
- **Output**: `pagoda_movie_3d.mp4`, 854x480, 24 fps, 24 s, H.264 + AAC.

## How to run

```bash
blender -b -P build_scene.py -- --start 1 --end 576   # render frames (Cycles CPU, ~2.5 s/frame)
python3 gen_audio.py                                  # write soundtrack.wav
ffmpeg -y -framerate 24 -i frames/frame_%04d.png -i soundtrack.wav \
       -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -b:a 192k \
       -shortest pagoda_movie_3d.mp4
```

`blender -b -P build_scene.py -- --test-frame 120` renders a single frame for
quick checks.

## How I checked it

- Rendered single test frames at several points in the timeline and opened the
  images to verify composition (pagoda visible, doors/lanterns framed, nothing
  intersecting or floating, sky/lighting reading as dawn).
- Verified the MP4 with `ffprobe` (video + audio streams, duration, size) and
  checked frame counts and encode time.
- Spot-checked rendered frames from every shot for camera framing.

## Honest limits

- Rendered on CPU with Cycles at only 24 samples + denoising, so there is
  visible softness/noise compared to a production render; no motion blur.
- Geometry is built from primitives (boxes, cones, cylinders, spheres): the
  pagoda is stylized, not ornate. Carvings are suggested by trim rings, not
  modeled.
- The soundtrack is synthesized tones only — no recorded or sampled audio.
- 854x480 at 24 fps was chosen to keep CPU render time (~25 min) feasible.