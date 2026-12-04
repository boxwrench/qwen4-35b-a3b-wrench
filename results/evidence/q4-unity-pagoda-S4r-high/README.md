# Pagoda Garden — Unity dusk scene

An explorable five-tier pagoda garden at late dusk, built entirely procedurally
from C# in an editor script (no imported assets). 1 unit = 1 m, Y up.

## What was built

- **Pagoda** (`Assets/Editor/Builder.cs`): 5 tiers, red-lacquer bodies
  (half-widths 6 m → 2.9 m, total height ≈ 30 m incl. gold sorin spire), on a
  1.5 m stone platform with a 5-step flight on the approach side. Dark tiled
  pyramid roofs with overhanging eaves; a warm emissive lantern sphere hangs
  under every eave corner (20 lanterns + point lights).
- **Garden**: ~80 m across. Circular pond (r = 9 m) with dark water and
  emissive "reflection" blobs; stone path (stepping-stone slabs) from the pond
  shore to the pagoda steps; 11 trees (stacked-cone pines 8–12 m, blob
  maples); 4 stone lanterns with warm point lights along the path; a ~6 m
  red torii at the path start.
- **Sky/lighting**: `Assets/Shaders/DuskSky.shader` gradient dome — deep blue
  zenith → purple mid → orange horizon with a west sun glow. Cool ambient plus
  a low warm directional sun and a cool sky-fill light; no shadows (fast,
  headless-friendly).

## How to run

- Rebuild the scene: `unity-batch project -executeMethod Builder.Build`
- Capture a frame: `unity-shot project Assets/Scenes/PagodaGarden.unity out.png [WxH] [--pos x,y,z --look x,y,z]`
- Open `project/` in Unity 6 (URP) and press Play; the walk camera starts at
  the torii (0, 1.7, −36) looking up the path at the pagoda. Eye height 1.7 m.

## Deliverables

- `project/Assets/Scenes/PagodaGarden.unity` — the scene.
- `project/Captures/turntable.png` — pagoda from the south-east.
- `project/Captures/shot_torii.png` — walk-camera view from the torii.
- `project/Captures/shot_pond.png` — from the pond edge toward the pagoda.
- `project/Captures/shot_steps.png` — looking up the tiers from the steps.

## What works / what does not

Works: all geometry, materials, sky gradient, lantern glow, water sheen and
the four captures above (each verified by rendering and inspecting the PNG).

Does not / limitations: no real-time reflections or refraction on the pond
(fake emissive blobs instead); no shadows or post-processing; trees and roofs
are stylized primitives (cones/boxes), not sculpted meshes; the scene has no
player controller script — the walk camera is a fixed viewpoint (move it by
hand or add a controller); no audio.
