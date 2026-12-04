# Qwen4-35B-A3B on the Blender and Godot briefs (HIGH effort, the Qwen default for now; numbers from run.json, grade.log and run-profile.py)

Same setup as runs-high.md (pi 1.7.0, llama.cpp Vulkan, Q4_K_M, context 131072, maxTokens 32768, temperature 1.0, vision on, `BUDGET_MODE=floor2` phases 30/70/90 floor 40 with the v1 AGENTS.md text, variant S4r), plus the starter kit for each engine and guidance_v4, like the Inkling T38 runs. One run each. Neither run hit its cap, so the retry-with-stop-fix watcher found nothing to retry. Evidence: results/evidence/<label>/.

| Task (label) | Cap | Wall | Stopped at | Result | Turns | Output tokens | Screenshots viewed |
|---|---|---|---|---|---|---|---|
| Blender cinematic dawn shot, `bl_t3` (q4-bl-t3-S4r-high) | 5400 s | 4,811 s | 89% | Delivered `shot.mp4` (10 s, 1920x1080, 24 fps, 240 frames) plus `shot.blend`; no automatic grader exists, judged by eye | 68 | 73,360 | 27 |
| Godot explorable pagoda, `gd_t3` (q4-gd-t3-S4r-high) | 7200 s | 4,270 s | 59% | Grader 7/7 (`grade.log`), 0 script errors | 186 | 160,693 | 13 |

By eye:
- Blender: a five-tier pagoda standing in still water with real reflections, stone lanterns, soft pre-dawn mist, birds and a small sun disc rising while the camera pushes in and cranes up. Cycles on CPU, about 12.7 s per frame (the model's README says about 34 minutes of render, with the GPU path crashing on first render). The sky is pale and a little washed out.
- Godot: a first-person walker can climb a five-tier voxel pagoda (red and dark blue voxel tiers, gold finial, a pond, trees, day-night cycle with lanterns, fireflies and petals) and trigger an ending with a title card. Graphics are plain flat colour. The model's README says its frame rate was 1.0 fps on software GL and 7.5 fps on the R9700 under Vulkan in the headless session, and does not claim 60 fps.

Inkling on the same briefs (earlier ledger rows; different model, runtime and quantisation; one run each):
- Blender `bl_t3`: delivered at low in 3,344 s (E051) and 4,523 s with the floor clock (E059); at high with the floor clock in 4,561 s (E059); without the clock the runs hit their caps with no video (E055, E059). Its shots are flat-shaded; none shows mirrored water reflections.
- Godot `gd_t3` with the kit at low and no clock: grader 7/7 but hit the 7,200 s cap (E054).
Notes for the page: Qwen's Blender run spent about 36 minutes inside one blocking render command before the clock could speak again; it still finished with time to spare.

## Python 2D movie with sound (`pymovie`, high effort)

| Task (label) | Cap | Wall | Stopped at | Result | Turns | Output tokens | Screenshots viewed |
|---|---|---|---|---|---|---|---|
| Python 2D pagoda film with sound, `pymovie` (q4-pymovie-S4r-high) | 5400 s | 421 s | 8% | Checker 6/6; `pagoda_movie.mp4`, 30 s, 854x480, 24 fps, H.264 plus AAC audio (mean volume -19.2 dB) | 29 | 20,358 | 12 |

By eye: a short film titled "The Pagoda Light": a silhouette pagoda under a starry night, a spark, a flash with expanding rings, lanterns rising among petals, then a dawn sky with title cards. Plain 2D shapes, but it has a clear beginning, climax and resolution. Inkling's earlier runs on the same brief: low (E045) and high 6/6 in 988 s (E048).

## Unity pagoda garden (`unity_pagoda`, high effort)

| Task (label) | Cap | Wall | Stopped at | Result | Turns | Output tokens | Screenshots viewed |
|---|---|---|---|---|---|---|---|
| Unity explorable pagoda garden (q4-unity-pagoda-S4r-high) | 5400 s | 2,123 s | 39% | Finish check passed: `Assets/Scenes/PagodaGarden.unity`, `Captures/turntable.png` and three shots, `README.md` all present | 70 | 82,576 | 33 |

The brief is ERNIE's Unity pagoda prompt (a five-tier red lacquer pagoda, pond, stone path, torii, pines and maples, lanterns, a dusk sky). By eye: a red five-tier pagoda with dark curved roofs and glowing eave lanterns, a torii at the start of a stepping-stone path, a pond, stone lanterns, pines and maples and an orange-to-blue dusk sky; stylised primitives, no real reflections or shadows (the run's own README says so), no player controller or audio.
Setup differences from ERNIE's run (another model, another machine, Unity 6000.3.30f1): here Unity 6000.0.85f2 runs in batch mode through a small screenshot tool (`unity-shot`) and an editor script, because the `unity pipeline` and `unity projects open` commands need a Unity sign-in to install the pipeline package; ERNIE drove an open Editor through an MCP bridge. So the two runs are not like for like and are not compared here.

## Tour films of the Blender and Godot scenes (re-renders, not new runs)

The delivered Blender shot keeps the camera far from the pagoda and the delivered Godot clip showed only the ending orbit, so most detail was lost. Both tours reuse the model's own scene and game unchanged and add a camera script written by another agent (Ember), tools/blender-tour.py and tools/godot-tour/tour.gd.
- Blender tour: 24 s, 576 frames, 960x540, Cycles CPU, 8 samples with OIDN, about 4 s per frame (about 40 minutes of render). Nine shots: far wide with reflection, push-in, low angle, facade and railing, stone lantern, eave brackets, balcony corner, finial, final wide. The lantern and balcony framings needed one correction pass after a test render.
- Godot tour: 60 s film recorded at 1280x720, 24 fps (software GL). The exterior, doorway and hall read well, a balcony, the finial with the moon and a final pull-out at dusk read well; the interior stair climb is too dark to read (camera faces ceilings and walls), so the web version is a 28 s highlights cut of the good parts. Fixing the interior is open work.

## 3D film made by scripts (`pymovie3d`, high effort)

| Task (label) | Cap | Wall | Stopped at | Result | Turns | Output tokens | Screenshots viewed |
|---|---|---|---|---|---|---|---|
| 3D pagoda film, `pymovie3d` (q4-film3d-S4r-high) | 7200 s | 4,155 s | 57% | Checker 9/9; `pagoda_movie_3d.mp4`, 24 s, 854x480, 24 fps, H.264 plus AAC (mean volume -17.7 dB); six shots of 4 s, wide and close; Blender (Cycles, CPU) driven by Python | 50 | 35,450 | 12 |

By eye: a clean low-poly 3D film: wide push-in on a red five-tier pagoda in a pine forest, a low orbit, a close-up of the studded door and lantern, a hanging lantern with a tilt, a high crane over the roofs to the finial, a wide pull-back. Brief and checker were added by Ember (bench-suite-local/pymovie3d in the Inkling repo); the run did not hit its cap, so the retry watcher did nothing.
