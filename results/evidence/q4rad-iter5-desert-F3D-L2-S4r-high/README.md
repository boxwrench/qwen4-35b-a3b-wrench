# Dune Line — golden-hour dune film

A 26-second (624 frames @ 24 fps) 3D short film of desert dunes at golden
hour, produced entirely with Python scripts driving Blender (EEVEE), with a
procedurally synthesised soundtrack (pure numpy, no external assets).

## Deliverables

- `out/dunes_golden_hour.mp4` — final film, 1280x720, 24 fps, H.264 + AAC audio
- `scripts/dunes.py` — scene builder (terrain, figure, sun, world, cameras,
  compositor, render settings). Also a still-frame previewer:
  `blender -b -P scripts/dunes.py -- --stills`
- `scripts/render.py` — frame renderer: `blender -b -P scripts/render.py -- --range 1 624`
  (writes `out/frames/f%04d.png`)
- `scripts/audio.py` — soundtrack synthesiser (writes `out/soundtrack.wav`)
- `out/soundtrack.wav` — generated soundtrack, 26.0 s, 48 kHz stereo

## Rebuild

```
blender -b -P scripts/audio.py          # soundtrack
blender -b -P scripts/render.py -- --range 1 624   # 624 PNG frames
ffmpeg -framerate 24 -i out/frames/f%04d.png -i out/soundtrack.wav \
       -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k \
       -shortest out/dunes_golden_hour.mp4
```

## The film

Six shots (mix of wide and close), timeline markers bound in `dunes.py`:

| shot | frames | lens | f-stop | intent |
|---|---|---|---|---|
| s1_field | 1-120 | 32 mm | 8.0 | extreme wide, walker on the lone crest, long shadows |
| s2_silhouette | 121-216 | 50 mm | 5.6 | backlit silhouette against the sun glow |
| s3_ripples | 217-312 | 85 mm | 4.0 | close-up: wind ripples, shallow DOF |
| s4_crestwalk | 313-408 | 50 mm | 4.0 | medium tracking shot on the crest |
| s5_pan | 409-504 | 35 mm | 8.0 | wide pan across the dune field |
| s6_lastlight | 505-624 | 35 mm | 8.0 | last light: figure against the sun, crest line |

## Look constraints

- **One light source:** a single SUN lamp (elevation 7 deg, azimuth -115 deg);
  the world gradient + sun glow are shader-driven, not extra lamps.
- **Exactly three colours:** gold `(0.85, 0.36, 0.055)`, rust `(0.14, 0.033,
  0.012)`, dusk `(0.021, 0.032, 0.075)`; everything else (haze, sky ramp,
  sand ramp) is derived by mixing these three.
- **Depth layers:** foreground dune flank / shadow, midground crest + walker,
  background dune field in aerial haze (mist-pass haze masked to geometry via
  the normal pass — the depth pass corrupts the background on this GPU stack).
- **Knife-edge ridges:** ridged-multifractal height field plus one dominant
  lone crest line; sharp silhouettes from the low sun.
- **Heat haze:** compositor displace of a generated noise texture through an
  animated transform, masked to geometry, plus fog-glow glare.
- **Soundtrack:** filtered-noise wind with gust LFOs, warm two-chord drone,
  sub rumble, shimmer, gentle swells at the cut times.

## Verified

- 624 frames rendered headless (EEVEE, 48 spp, Filmic).
- MP4 checked: 26.0 s, H.264 + AAC streams present, full decode clean,
  audio mean -15 dB / max -1.5 dB with swells at the cut times.
- Every shot spot-checked from the encoded MP4: silhouette (S2), ripple
  close-up with shallow DOF (S3), crest walk (S4), wide field (S1/S5),
  last-light figure (S6).
- Heat haze verified with a two-offset displace test (localised pixel
  shimmer, masked to geometry).