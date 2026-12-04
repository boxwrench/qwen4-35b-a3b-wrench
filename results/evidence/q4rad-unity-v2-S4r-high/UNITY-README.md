# Pagoda Garden at Dusk

A walkable Unity 6 (URP 17.0.4) scene: a five-tier red-lacquer pagoda in a dusk
garden with a reflective pond, a stone path, pines and maples, stone lanterns and
a torii gate. Built so someone would want to walk around it at sunset.

## How to run

- Open `project/` in Unity 6000.0.85f2. The scene is `Assets/Scenes/PagodaGarden.unity`
  (it is the project's build scene).
- Press **Play**. The walk camera starts **at the torii, looking up the stone path**
  at the pagoda (eye height 1.7 m).
- **Move:** WASD or arrow keys. **Look:** hold the left mouse button and drag, or use
  the left/right arrow keys. Speed 5 m/s.

## What was built

- **Pagoda** — 5 tiers, ~30 m to the roof ridge (~31.7 m to the sōrin tip), 12 m base.
  Red-lacquer walls, dark tiled roofs with eaves that sweep out and turn up at the
  corners, a warm lantern under every eave, lit windows on every tier, and a gold
  sōrin finial. It stands on a 1.5 m stone platform at the top of a short flight of
  8 steps.
- **Garden** (~80 m across) — an elliptical reflective pond (dark, smooth, metallic
  water + a reflection probe) that catches the lantern light; a 16-slab stone path
  from the shore up to the steps; 12 conical pines (8–12 m) and 5 red maples; four
  stone tōrō lanterns along the path; a ~6 m vermilion torii at the path's start;
  scattered rocks.
- **Dusk look** — a custom `Custom/DuskSky` shader (deep-blue zenith → purple mid →
  orange horizon, sun just down at −1°), the VisualKit dusk profile (bloom, vignette,
  tonemapping on the main camera), fog, and lighting from the lanterns plus a cool sky.

## Captures (`Captures/`)

- `turntable.png` — ¾ view of the pagoda, garden and sky.
- `shot_torii.png` — from the torii, up the path (the scene's starting view).
- `shot_pond.png` — from the pond's edge, the pagoda across the water.
- `shot_steps.png` — looking up from the bottom of the steps.

## What works

- The scene renders correctly — every material is a `.mat` **asset** and the pine cone
  is a persisted mesh asset, so nothing shows the magenta error shader after a reload.
- The walk camera starts at the torii and moves/looks as described above.
- Lanterns glow via HDR emission + bloom; the water mirrors the sky and the lantern light.

## What does not / caveats

- **No collision.** You can walk through the pagoda and trees and off the ground edge
  (the camera is locked at 1.7 m, so you cannot fall, but there is nothing to stop you).
- **Light count is capped.** Only 6 point lights + 1 sun exist, to stay under URP's
  per-object light limit on this OpenGL driver. The eave lanterns are emissive-only —
  their glow comes from bloom, not from individual lights.
- **Materials must be asset files.** Inline-in-scene materials render magenta after a
  scene reload on this GL driver; that was the root cause of an earlier all-magenta bug
  (see the comments in `AgentScripts/BuildGarden.cs`).

## Notes for rebuilding

- `AgentScripts/BuildGarden.cs` builds the whole scene: run `BuildGarden.Run`, then
  `BuildGarden.Finish` once the sky shader has imported (two-phase, because the custom
  shader must exist before the sky material can reference it). Invoke with
  `unity command script run --project-path project --file <absolute path> --entry ...`.
- Custom look assets live in `Assets/Looks/`: `DuskSky.shader`, `dusk_sky.mat`,
  `pineCone.asset`, `dusk_profile.asset`. Materials live in `Assets/Materials/`.