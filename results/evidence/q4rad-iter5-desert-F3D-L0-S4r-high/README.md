# Dunes at Golden Hour

A 30-second 3D short film: desert dunes at golden hour with long shadows.
Everything is generated procedurally by Python scripts driving Blender —
no generative models, no external assets.

## Deliverables

- `desert_golden_hour.mp4` — final film, 1280x720, 24 fps, 30 s, H.264 + AAC
- `desert_film.blend` — the Blender scene (6 cameras, procedural dunes, props)
- `scripts/build_film.py` — builds the whole scene and saves the blend
- `scripts/make_soundtrack.py` — generates the soundtrack (numpy → WAV)
- `scripts/assemble.sh` — one-shot: build → render → soundtrack → mux

## How to run

```bash
bash scripts/assemble.sh          # full pipeline, ~10-15 min on CPU
# or step by step:
blender -b --python scripts/build_film.py                 # save desert_film.blend
blender -b desert_film.blend -o //render/film_#### -F PNG -s 1 -e 720 -a
python3 scripts/make_soundtrack.py                        # tmp/soundtrack.wav
ffmpeg -y -framerate 24 -i render/film_%04d.png -i tmp/soundtrack.wav \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest desert_golden_hour.mp4
```

Quick still previews of every shot: `blender -b --python scripts/build_film.py -- --preview`

## The film (6 shots, 5 s each)

1. **Wide establishing** — high slow dolly over the dune field toward the sun
2. **Ridge track** — camera tracks along a dune crest, lit face vs. long shadow
3. **Close-up** — ripple-lit sand and a rock, slow arc on its sunlit side
4. **Wide into the sun** — dune silhouettes against the low sun disc
5. **Close-up** — dry desert brush in raking light, slow push-in
6. **Wide finale** — crane up and back as the sun nears the horizon

## How it's made

- **Dunes**: a 900x900 grid displaced by a sum of domain-warped ridged sine
  waves (parallel crest trains with along-crest waviness), smooth-shaded.
- **Light**: sun at 6.5° elevation (warm 1.0/0.58/0.28) gives the long shadows;
  a single-scattering sky texture plus an additive warm horizon band and a
  hazy far-sand plane keep the horizon golden instead of black.
- **Props**: displaced icosphere rocks and curve-based dry shrubs.
- **Sand**: principled shader with two wave-texture bump layers (broad drifts +
  fine ripples in object space) and noise-driven color variation.
- **Cameras**: keyframed position/target paths, linear interpolation, bound to
  timeline markers (one per shot).
- **Soundtrack**: brown-noise wind bed with gust LFOs, a low detuned drone, and
  sparse pentatonic bell tones with exponential decay; 30 s stereo 44.1 kHz.