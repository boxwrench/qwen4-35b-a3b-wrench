# Qwen4-35B-A3B, left alone: 3D, CAD, games and data on two Radeon R9700s

Qwen4-35B-A3B (35 billion parameters, about 3 billion active per token) works through the pi coding agent with a shell, a headless browser and a few tools, one fresh session per task and nobody watching. Most runs use the [Radiance](https://codeberg.org/StillDeadcode/radiance) engine on two AMD Radeon AI PRO R9700 cards (iq8r int8, DFlash2 speculative decoding, tensor parallel 2, high reasoning). Graded tasks are checked by hidden graders the model never sees, and every transcript is scanned for any reference to them (none found). Each task gets one run; since 2026-12-05 the model also gets follow-up passes on its own work (seeded with its deliverable, told what failed or what to improve, re-checked by the same grader), and the first run stays in the record.

**Live site:** [results](https://boxwrench.github.io/qwen4-35b-a3b-wrench/) · [games](https://boxwrench.github.io/qwen4-35b-a3b-wrench/games.html) · [aquarium](https://boxwrench.github.io/qwen4-35b-a3b-wrench/aquarium.html) · [data stories](https://boxwrench.github.io/qwen4-35b-a3b-wrench/stories.html) · [runs log](https://boxwrench.github.io/qwen4-35b-a3b-wrench/runs.html) · [all runs, every video](https://boxwrench.github.io/qwen4-35b-a3b-wrench/all.html). **Write-up:** [Qwen4-35B-A3B, Left Alone](https://boxwrench.dev/posts/qwen4-35b-a3b-bench/). Sibling project: [Inkling 2 Mini 3D Coder](https://github.com/boxwrench/inkling-2-mini-wrench).

## Highlights (newest first)

<table>
<tr><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-cad-engine-S4r-high/index.html"><img src="docs/assets/runs/q4rad-cad-engine-S4r-high/video-poster.jpg" alt="Inline-four engine (CAD)"></a><br><b>Inline-four engine (CAD)</b><br>Crank, rods, pistons, cut-away block in OpenSCAD; turned a full revolution with no collisions. 12/12.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-cad-engine-S4r-high/index.html">Spin it (3D viewer)</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-cad-jansen-S4r-high/index.html"><img src="docs/assets/runs/q4rad-cad-jansen-S4r-high/video-poster.jpg" alt="Theo Jansen walking leg (CAD)"></a><br><b>Theo Jansen walking leg (CAD)</b><br>Seven links on one crank, solved and turned a full cycle. 11/11.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-cad-jansen-S4r-high/index.html">Spin it (3D viewer)</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-sc-maps-dm-S4r-high/index.html"><img src="docs/assets/runs/q4rad-sc-maps-dm-S4r-high/video-poster.jpg" alt="Atlas for dungeon masters"></a><br><b>Atlas for dungeon masters</b><br>Seeded islands, kingdoms, adventure sites, hex grid with travel days, player view. 14/14.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-sc-maps-dm-S4r-high/index.html">Build a map</a></td></tr>
<tr><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-sc-orrery-fix2-S4r-high/index.html"><img src="docs/assets/runs/q4rad-sc-orrery-fix2-S4r-high/video-poster.jpg" alt="Orrery, with a viewer's sliders"></a><br><b>Orrery, with a viewer's sliders</b><br>All eight planets on any date 1800-2050; size and spread sliders from true scale to 3,000x. 21/21.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-sc-orrery-fix2-S4r-high/index.html">Try the sliders</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/aquarium.html"><img src="docs/assets/aquarium/wall-poster.jpg" alt="One prompt, six aquariums"></a><br><b>One prompt, six aquariums</b><br>The fish-tank prompt with only the habitat swapped; every tank a live three.js page. 7/7 each.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/aquarium.html">Visit the aquarium</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-sc-game-story-S4r-high/index.html"><img src="docs/assets/runs/q4rad-sc-game-story-S4r-high/video-poster.jpg" alt="Frostslide: Ember's Crossing"></a><br><b>Frostslide: Ember's Crossing</b><br>A puzzle game, then a follow-up pass that gave it a story with characters. 14/14.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/assets/live-evidence/q4rad-sc-game-story-S4r-high/index.html">Play it</a></td></tr>
<tr><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/games.html"><img src="docs/assets/game/lantern-poster.jpg" alt="Lantern Keeper (Godot), before and after"></a><br><b>Lantern Keeper (Godot), before and after</b><br>A graded Godot game, then a visual pass: light and shadow, characters, a temple. 22/22 both.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/games.html">Games page</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/build/q4rad-sc-planetary-v2-S4r-high/"><img src="docs/assets/runs/q4rad-sc-planetary-v2-S4r-high/video-poster.jpg" alt="Planetary gearbox, second pass"></a><br><b>Planetary gearbox, second pass</b><br>0/35 on file format first, then fixed with a housing and exploded view: 35/35.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/build/q4rad-sc-planetary-v2-S4r-high/">Watch it build</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/"><img src="docs/assets/voxel8/grid-poster.jpg" alt="8-World Voxel Art Benchmark"></a><br><b>8-World Voxel Art Benchmark</b><br>Eight voxel worlds, one run each, all pass the 7-point browser check.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/">Results page</a></td></tr>
<tr><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/"><img src="docs/assets/desert/ladder-poster.jpg" alt="One desert film, three wordings"></a><br><b>One desert film, three wordings</b><br>Does prompt wording change the film? All pass 8/8; the viewer decides.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/">Results page</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/"><img src="docs/assets/runs/q4rad-sc-gearbox-S4r-high/video-poster.jpg" alt="12:1 gearbox (OpenSCAD)"></a><br><b>12:1 gearbox (OpenSCAD)</b><br>Tooth counts measured from the meshes, no interference while turning. 30/30.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/">Results page</a></td><td width="33%" valign="top"><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/stories.html"><img src="docs/assets/runs/q4rad-wtf-v3-S4r-high/video-poster.jpg" alt="Data stories"></a><br><b>Data stories</b><br>Bitcoin, DDR5 and wages, written and charted offline by Qwen, with our notes. 47/47 and 29/31.<br><a href="https://boxwrench.github.io/qwen4-35b-a3b-wrench/stories.html">Read them</a></td></tr>
</table>

## The numbers

### Graded tasks (Radiance, high reasoning, one run each unless noted)

| Task | Score | Time | Notes |
|---|---|---|---|
| Inline-four engine (CAD, owner's brief) | 12/12 | 4,883 s | Ran its own 360-step collision sweep before finishing; run alongside other sessions |
| Theo Jansen walking leg (CAD, owner's brief) | 11/11 | 939 s | Linkage solved and turned a full cycle by the checker |
| Geneva drive (CAD, owner's brief), two tries | 0/13, 11/13 | 133 s, 2,550 s | Both cut off when one reply hit the 32,768-token output limit while thinking |
| 12:1 two-stage gearbox (OpenSCAD) | 30/30 | 1,388 s | Tooth counts, tips and bores measured from the meshes |
| Planetary gearbox (owner's brief), then second pass | 0/35, then 35/35 | 925 s, +250 s | First run ignored the file format; geometry passed 35/35 when mapped by hand |
| Board enclosure (OpenSCAD, parametric) | 19/19 | 431 s | Re-rendered correctly for a larger board |
| Orrery | 21/21 | 426 s | Positions match the reference to about 3e-16 AU |
| Orrery, two viewer-feedback passes | 21/21, 21/21 | 133 s, 194 s | Relabelled distance switch; then size and spread sliders and a new night sky |
| Frostslide puzzle game, then two passes | 14/14 x3 | 216 s, +173 s, +232 s | "Make it nicer" got surface effects; "a story with characters" got Ember's Crossing |
| Lantern Keeper (Godot), then visual pass | 22/22, 22/22 | 2,874 s, +1,158 s | Re-graded after a fix to the hidden test |
| World-map generator, then visual and dungeon-master passes | 14/14 x3 | 1,233 s, +941 s, +2,682 s | Default maps unchanged by the later passes |
| Dijkstra explorable explainer | 10/11 | 509 s | The miss is a grader artifact |
| WTF index data story (third brief) | 47/47 | 269 s | Replaced the first brief's 27/27 story |
| Bitcoin data story | 29/31 | 674 s | All 17 answers exact |
| 8-World Voxel Art Benchmark | 8/8 worlds pass 7/7 | 1 h 41 min total | Prompts verbatim from the benchmark |
| Aquarium (five habitat tanks) and fish tank | 7/7 each | 583-1,312 s | By eye: kelp forest and deep sea strongest |

### Speed

Radiance on 2x R9700, measured client-side on a real code prompt (600 tokens, high reasoning): decode about 230-290 tok/s on a single session (mean 267 tok/s on 2.5.0, 284 on 2.6.0, one run per row, within noise), prefill about 14,000 tok/s. Earlier llama.cpp Vulkan figures on one R9700 are under [Older material](#older-material).

Several agent sessions at once (Radiance 2.6.0, per-reply decode speed from the session logs, replies of at least 200 tokens):

| Sessions generating at once | Replies | Per session | Total |
|---|---|---|---|
| 1 | 469 | 224 tok/s | 224 tok/s |
| 2 | 82 | 164 tok/s | 329 tok/s (+47%) |
| 3 | 4 | about 124 tok/s | about 373 tok/s (few samples) |

### What went wrong (kept on purpose)

- **Orrery visual pass, 1/21:** its final page never loads in headless CPU Chrome, so the grader timed out; it also hung its own checks twice. Skipped; the original orrery and the viewer-feedback versions are the ones shown.
- **Geneva drive, cut off twice:** each time one reply spent the whole 32,768-token output limit on thinking, and the harness stops on a truncated reply.
- **Dijkstra, 10/11:** the grader photographs the top 800 px of the page and the graph starts at 805 px; it redraws on every step when in view.
- **Lantern Keeper:** the first grading crashed Godot because the hidden test read a spirit after a level restart had freed it; the test was fixed and the same game re-graded.
- **Planetary gearbox:** the first run's assembly file ignored the given format (partly our brief, which named a position key "axis"); the second pass fixed it.
- **Bitcoin story:** its headline link, yesterday's S&P 500 against today's Bitcoin (r = +0.43), may be partly a timestamp effect, since CoinGecko stamps each day at 00:00 UTC.

> An earlier version of the hosted page was redesigned by Qwen4-35B-A3B itself, in its own style (prompt: [results/redesign/prompt.md](results/redesign/prompt.md); the page before that redesign is kept as `results/redesign/index.before-redesign.html`).

## Full history

The dated record below keeps every run's details, newest first.

### 2026-12-05

#### 8-World Voxel Art Benchmark — eight worlds, one run each (Radiance, high)

The [8-World Voxel Art Benchmark](https://github.com/ivanfioravanti/8-world-voxel-benchmark) asks for eight single-file voxel worlds from three-sentence prompts. Qwen4 built each world in its own pi session on Radiance (2x R9700, high reasoning, cap 1,800 s), with the prompt verbatim plus one line naming the output file ([prompts/VOXEL8.md](prompts/VOXEL8.md)). All eight passed our 7-point browser check (loads, zero console errors, fills the window, animates, drag orbits, wheel zooms, frame time). Build times ranged from 7 min 24 s (medieval castle) to 17 min 47 s (Mediterranean harbor), 1 h 41 min in total. n=1 per world; nothing here is judged by the benchmark's author.

![All eight worlds at once](docs/assets/voxel8/grid-poster.jpg)

*All eight worlds playing at once: [docs/assets/voxel8/grid.mp4](docs/assets/voxel8/grid.mp4) (1920x1080, 16 s; built by `scripts/build-voxel8-grid.sh`). Each world's own 16 s video and live page are on the [results page](https://boxwrench.github.io/qwen4-35b-a3b-wrench/) and in `results/evidence/q4rad-voxel8-<world>-S4r-high/`. Videos were recorded with the controlled-clock page recorder (software rendering) on a separate 32-core workstation.*

#### Dawn pagoda film re-rendered, plus a showcase tour

The assisted bench's Blender dawn shot had its authored mist switched off because it rendered black. The cause was in the scene, not the GPU: Qwen's mist material still had Blender's default surface shader connected, which made the 340 x 560 m mist box opaque. With that one link removed, the shot was re-rendered on 2x R9700 (Blender 5.2.0, 256 samples), and a 20 s showcase camera tour was added (our camera path, Qwen's scene and its own dawn lighting; not made by Qwen). Scripts: `scripts/rerender/`.

#### Iteration 5: does prompt wording change film quality? (desert, n=1 per rung)

Same desert film brief, one run each on Radiance (high, cap 7,200 s); all three passed the film check 8/8 (MP4 with audio, 20-40 s, at least 854x480, five shots, README, scripts). Briefs: `results/briefs/desert-F3D-{base,Q1,C1-ENV}.txt`.

| Rung | Added to the brief | Wall | By eye (10 frames each) |
|---|---|---|---|
| L0 | nothing (base) | 2,778 s | Rolling dunes, low sun, rocks, a grass tuft; flat soft light, weak long shadows; one shot has the camera inside a dune (frames 253-277, also caught by the new camera check) |
| L1 | generic push ("stunning, cinematic, award-winning") | 3,427 s | Moodier: hazy orange light, sun disc, silhouetted ridges; but one colour throughout and two near-abstract close shots of blank sand |
| L2 | concrete cues (one light, three colours, depth layers, lens; knife-edge ridges, rippled sand, long shadows, heat haze) | 2,583 s | The named details show most visibly: knife-edge ridges, close rippled sand, a lone walker with a long shadow, a wide dune sea, a gold-to-navy sky |

We leave the verdict open: L2 shows the concrete cues most visibly, L1 has the strongest mood, and both are better than L0 (n=1 per rung). The side-by-side video `docs/assets/desert/ladder.mp4` poses the question to the viewer.

#### Isometric fish tank (owner request)

One three.js page on Radiance (high): an orthographic isometric glass tank on a turntable with sand, rippling light, rocks, plants, a sunken column, bubbles and schools of colourful fish. Browser check 7/7 in 623 s. Prompt: `prompts/base/fish-tank-iso.txt`.

#### Graded showcase tasks: orrery and game, then two follow-up passes on the game

Two tasks from a showcase suite with hidden graders, briefs verbatim (Radiance, high, one run each). **Orrery:** 21/21 in 426 s; planet positions match the reference to about 3e-16 AU. **Frostslide** (an original ice-slide puzzle with 10 levels and an editor): 14/14 in 216 s.

Then two follow-up passes, each starting from that same first build. **"Make it nicer"** (it works, make it visually nicer and bring it to life; 173 s) got surface effects: stars and an aurora, bevelled ice, a rotating beacon, a sliding trail. **"A visual narrative with characters"** (same mechanics; 232 s) got a real change: Ember, a flame-fox cub carrying her village's last spark across the ice to free Lumi, an aurora-wisp trapped in the Beacon, with an opening, illustrated scenes between levels, a world that changes through five stretches and an ending. The hidden playtester passed all three 14/14. The three-way video `docs/assets/game/ladder.mp4` plays the same six levels with the same moves; the story pass's card has the full playthrough. Briefs: `results/briefs/q4rad-sc-game-polish-S4r-high.txt`, `results/briefs/q4rad-sc-game-story-S4r-high.txt`. No transcript referenced the hidden graders.

#### Afternoon batch: explainer, world maps, CAD, Godot, and second chances (Radiance, high)

Graded with hidden checkers; no transcript referenced them. Showcase briefs verbatim; Godot and CAD briefs from the Inkling harness (Inkling never ran these two, so there is no Inkling comparison).

| Task | Result | Time |
|---|---|---|
| Dijkstra explorable explainer | 10/11 (the miss is a grader artifact: it photographs the top 800 px and the graph starts at 805 px; it redraws on every step) | 509 s |
| World-map generator, "Atlas of the Inner Isles" | 14/14 | 1,233 s |
| 12:1 two-stage gearbox (OpenSCAD) | 30/30 | 1,388 s |
| Board enclosure (OpenSCAD, parametric) | 19/19 | 431 s |
| Lantern Keeper (Godot game) | 22/22, re-graded after a grader fix (the test read a freed spirit and crashed Godot) | 2,874 s |
| Lantern Keeper visual pass (light and shadow, characters, temple) | 22/22 | +1,158 s |
| Planetary gearbox (owner's task: sun, 3 planets, internal ring, carrier, 5:1) | 0/35: assembly.json ignored the format; the geometry passes 35/35 when mapped by hand | 925 s |
| Planetary second pass (fix + housing, exploded view, animation) | 35/35 | +250 s |

From here on Qwen also gets follow-up passes on its own work (seeded with its deliverable, told what failed, same checker). Videos: `docs/assets/game/lantern.mp4` (before/after), and each run's card.

#### Aquarium: one prompt, six tanks (Radiance 2.5.0, high)

The fish-tank prompt with only the habitat swapped (`prompts/aquarium/*.txt`): coral reef, Amazon planted, deep sea, jellyfish, kelp forest. All five pass the 7-point page check (583, 1,081, 858, 1,312 and 1,007 s). With the original tank they make `docs/aquarium.html`, a page of live three.js tanks, and a wall video. By eye: the kelp forest and deep sea are the strongest; the reef and Amazon tanks draw the lid as a heavy black outline; the jellyfish tank is seen front-on rather than isometric.

#### Atlas: visual pass, then a dungeon master's tool (Radiance 2.6.0)

Both passes start from Qwen's own map generator and are re-graded by the unchanged hidden grader (`check_procgen.py`). **Visual pass:** hillshaded relief, height tints, a shallow shelf fading into deep water, land-cover symbols, named regions and seas, legend, scale bar, compass; 14/14 in 941 s. **Dungeon-master pass:** seeded world options (land amount, island or archipelago, climate, town and river counts, 0-5 kingdoms with borders), 0-40 adventure sites (some secret), rename and notes, markers to drop and drag, a hex or square grid with a travel-time measure (foot and horse), town details with rumours, a player-map switch that hides secrets, PNG export and JSON save and load. With default options the maps are byte-identical to before: 14/14 in 2,682 s.

#### CAD mechanisms: engine, walking leg, Geneva drive (Radiance 2.6.0, run in parallel)

Owner-designed briefs (`results/briefs/q4rad-cad-*`), each asking for STLs in assembled position, an `assembly.json`, a 720p turning animation and an interactive three.js viewer of the STLs. Hidden checkers (kept outside the repo) turn each mechanism through a full revolution and measure every pair of parts for collisions, plus feature probes; each was validated on a reference design (passes) and a sabotaged one (fails).

| Task | Result | Time |
|---|---|---|
| Inline-four engine (crank, 4 rods, 4 pistons, cut-away block) | 12/12; Qwen ran its own 360-step collision sweep before finishing | 4,883 s |
| Theo Jansen walking leg (crank, six links, frame) | 11/11 | 939 s |
| Geneva drive, first try | 0/13: its first reply was 32,768 tokens of thinking with no tool call, and the harness stops on a truncated reply | 133 s |
| Geneva drive, second try | 11/13: a colliding design (223 mm³) and no README, render or animation, cut off the same way after 35 replies | 2,550 s |

The engine and walking-leg viewers are live on the site with their STLs, and each CAD run has a watch-it-build replay (below).

#### Orrery: a skipped visual pass and two viewer fixes

**Visual pass (Radiance 2.5.0):** 1/21. Its final page does not load in headless CPU Chrome, so the grader timed out, and it hung its own headless checks twice. Skipped at the owner's request; it never produced a screenshot of its own. **Viewer fix 1:** a viewer said the compress-distances switch felt inverted (turning compression on spread the inner planets apart) and asked for an actual-size switch; Qwen relabelled the switch for what it does and added Actual sizes with a Focus menu: 21/21 in 133 s. **Viewer fix 2:** true sizes make every planet vanish, so size and spread became sliders with sticky stops (Actual to 3,000x; true linear distances to strong spread), the Sun is capped so it never swallows the inner orbits, and a new night sky is drawn once to an offscreen canvas: 21/21 in 194 s (both on Radiance 2.6.0).

#### Radiance 2.6.0 and running sessions in parallel

**Upgrade:** a brief matched test before switching (`scripts/depth-curve.py`, code prompt, 600 tokens, high reasoning, one run per row): mean decode 267 tok/s on 2.5.0 and 284 on 2.6.0 (about 6% faster, within noise), prefill about 14k tok/s on both, and both answer 17 x 23 = 391. `stilldeadcode/radiance:latest` now points at 2.6.0; the old image is kept as `2.5.0-local`. 2.6.0 also carries the fix for the multi-session GPU fault reported upstream.

**Concurrency** (per-reply decode speed from the session logs, `scripts/concurrency-speed.py`, replies of at least 200 tokens):

| Sessions generating at once | Replies | Per session | Total |
|---|---|---|---|
| 1 | 469 | 224 tok/s | 224 tok/s |
| 2 | 82 | 164 tok/s | 329 tok/s (+47%) |
| 3 | 4 | about 124 tok/s | about 373 tok/s (few samples) |

Agents spend much of their time in tools, so parallel sessions overlap less than the table suggests, and wall-clock gains are larger. About an hour of 2-3 sessions showed no GPU faults or evictions. Runs made in parallel are not comparable on speed with the earlier one-at-a-time runs. Launcher: `scripts/run-parallel.sh` (slot count read live from `results/radiance/parallel-slots`).

#### Tooling added today

- **Chrome hang guard** (`scripts/chrome-hang-guard.sh`): headless Chrome with `--virtual-time-budget` never returns on a page that animates forever, and the agent's shell calls have no timeout. The guard stops such a Chrome after 180 s so the call returns an error; every kill is logged (`results/radiance/chrome-guard.log`). It stops when `results/radiance/guard-stop` exists.
- **Watch-it-build replays** (`scripts/build-replay.py`, pages under `docs/build/<label>/`): built from a run's session log alone. Left, the commands and code Qwen wrote, typed out over the time it spent generating them; right, the image it was looking at (the log embeds every render it read). Replays exist for the planetary second pass and the three CAD runs. Fix: the embedded event data now escapes `</`, because runs that wrote HTML cut the page's script short.
- **Designed videos** (`scripts/build-compare-video.py` for "which would you pick?" comparisons, `scripts/build-trailer.py` for single runs, configs in `scripts/video-configs/`): titles and labels are HTML rendered in headless Chrome, clips composited with ffmpeg. Every video opens on a hero frame (the best moment with the title over it), so the first frame works as a thumbnail.

#### Data stories (new page: `docs/stories.html`)

Qwen's data articles, published as they came out with the checker result and our notes, for readers to judge. **The Year Bitcoin Stopped Being Gold** (one year of daily Bitcoin prices; it fetched six outside series itself): 29/31 in 674 s, all 17 answers exact. Its headline link, yesterday's S&P 500 against today's Bitcoin (r = +0.43), may be partly a timestamp effect, since CoinGecko stamps each day at 00:00 UTC. Three lagged correlations differ from our recomputation, and two share cards carry those figures. The cards are also on the page with a credit strip, ready to post on X. **The WTF index** (Bitcoin, DDR5 memory, real wages): the first brief scored 27/27 in 187 s; the third brief (a big-picture frame, hidden signals, share cards whose headlines must be literally true) scored 47/47 in 269 s and replaced it on the site.

### 2026-12-04 and before

#### Classic voxel pagoda (2026-12-04)

![Classic voxel pagoda, high-effort run](docs/assets/qwen4/voxel-high.jpg)

*Classic voxel pagoda, high-effort run (q4-voxel-vision-S4r-high, 1,183 s, checker 7/7): a detailed black-and-red five-tier pagoda with a gold finial, voxel cherry trees and petals, and an orange sunset sky. See [results/runs-high.md](results/runs-high.md). The bench drives the model with the pi coding agent on the same briefs and budget clock as the Inkling 2 Mini 3D Coder runs, on AMD Radeon AI PRO R9700 hardware (32 GB, RDNA 4, gfx1201).*

#### Radiance on two R9700s — 2026-12-04

Setup: Docker image `stilldeadcode/radiance:latest` (2.5.0), `qwen4-35b-a3b-iq8r-df2.rad` (58.2 GB), `tp: 2` across both R9700s, `kv-cache-dtype: i8`, `max-model-len: 200000`, loaded in 17.8 s at 29.15 GiB per card. Engine is Radiance, quantisation is iq8r int8 with the DFlash2 drafter merged in, reasoning high. Speed was measured client-side with the depth-curve script, not from the server dashboard (which has a known skew fault). Full method and raw files: [results/optimizations/NOTES.md](results/optimizations/NOTES.md) and [results/radiance/ACTIVITY.md](results/radiance/ACTIVITY.md).

Corrected decode is about 200 to 245 tok/s at high reasoning (temp 1.0, real three.js code generation). Cold prefill is about 13,500 tok/s (6 to 7 times the llama.cpp Vulkan rate). Time to first token for a cold prompt is about 0.04 s near 0 tokens, 0.66 s at 9K, 2.7 s at 37K, 5.5 s at 74K and 9.0 s at 120K, against llama.cpp cold TTFT of 0.35 s, 4.05 s, 16.7 s, 37.7 s and 69.2 s at the same depths. The high-reasoning re-measure gives the same short-context values (0.06 s, 0.67 s and 2.74 s at about 100, 8K and 32K tokens) with prefill 13,671 tok/s at 8K and 13,488 tok/s at 32K.

| Prompt tokens (about) | Radiance decode (corrected) | Radiance cold TTFT | llama.cpp Q4_K_M decode (reasoning off) | llama.cpp cold TTFT |
|---|---|---|---|---|
| near 0 | 200 to 245 tok/s | 0.04 s | 75.5 tok/s | 0.35 s |
| 9K | 200 to 245 tok/s | 0.66 s | 73.7 tok/s | 4.05 s |
| 37K | 200 to 245 tok/s | 2.7 s | 73.4 tok/s | 16.7 s |
| 74K | not re-run at high | 5.5 s | 67.9 tok/s | 37.7 s |
| 120K | not re-run at high | 9.0 s | 63.8 tok/s | 69.2 s |

Radiance decode was measured once each at about 100, 8K and 32K tokens (600 generated tokens per run, 197 to 244 tok/s, source: results/depth-curve-radiance-code-high.jsonl), so read the band as a range, not a curve. Earlier figures were too high because about 745 tok/s came from a trivial counting prompt the drafter accepts nearly whole, and about 380 tok/s came with reasoning off; the corrected band is high reasoning at the agent's sampling settings on real code.

#### New Unity run on Radiance (live Editor bridge and visual kit) — 2026-12-04

Run `q4rad-unity-v2-S4r-high` (Radiance, high effort): 1,922 s of a 5,400 s cap (36%), 212 turns, 43 screenshots viewed. The scene file is 715,093 bytes and every material is a saved `.mat` asset, so nothing shows the magenta error shader after a reload. The model saved its captures beside the project folder, which made the first check fail; the check now accepts that layout and all four captures are present (one extra stray capture inside the project renders magenta and is not a deliverable). What it shows and lacks is from the run README.

| Item | New run (Radiance, live bridge) | Earlier iteration (llama.cpp, batch) |
|---|---|---|
| Label | `q4rad-unity-v2-S4r-high` | `q4-unity-pagoda-S4r-high` |
| Wall / cap | 1,922 s / 5,400 s | 2,123 s / 5,400 s |
| Turns / screenshots | 212 / 43 | 70 / 33 |
| Effort | high | high |
| Setup | Radiance, live Editor bridge, VisualKit dusk profile (bloom, vignette, tonemapping) | Batch mode through `unity-shot`, no live bridge |
| Gives | Walkable five-tier pagoda garden at dusk, with walk camera | Finish check passed |
| Withholds | No collision; capped lights (emissive-only eave lanterns) | No real reflections or shadows; stylised primitives; no player controller or audio |

What the new run shows: a walkable Unity 6 (URP 17.0.4) scene — a five-tier red-lacquer pagoda about 30 m high with dark roofs, eave lanterns and lit windows on a stone platform, an elliptical reflective pond with a reflection probe, a 16-slab stone path, 12 conical pines and 5 red maples, four stone lanterns and a vermilion torii, under a custom dusk sky shader and VisualKit dusk profile. The walk camera starts at the torii looking up the path (eye height 1.7 m, WASD plus mouse look, 5 m/s).

What it lacks, in the model's own words: no collision (you can walk through the pagoda and trees), only 6 point lights plus 1 sun (eave lanterns are emissive-only and glow through bloom, not through real lights), and materials must be asset files or they render magenta after a reload. There is no by-eye note for this label yet; the by-eye file below has no row for it. Data: [results/evidence/q4rad-unity-v2-S4r-high/run.json](results/evidence/q4rad-unity-v2-S4r-high/run.json), [results/evidence/q4rad-unity-v2-S4r-high/UNITY-README.md](results/evidence/q4rad-unity-v2-S4r-high/UNITY-README.md) and [results/byeye.md](results/byeye.md). Stills: [unity-turntable](docs/assets/qwen4/unity-turntable.jpg).

#### Radiance quality batch: five tasks — 2026-12-04

One run each, high reasoning, pi, same briefs and clock as the llama.cpp high runs. All five stopped at 15 to 44 percent of their time budget. Wall time fell less than decode speed because the faster model iterated more instead of finishing sooner. By eye (frames compared with the llama.cpp high runs, n=1) the int8 build looks at least as good: the lighthouse is richer, the showpiece pond now shows koi, the cottage is good. One regression against the brief: the Radiance lighthouse sky is still sunset at 120 s (the llama.cpp one had reached night with stars), so it passed the checker but shows less of sunset into night in the captured window.

| Task | Wall (Radiance vs llama.cpp high) | Checker | Turns | Screenshots viewed |
|---|---|---|---|---|
| Lighthouse (`q4rad-lighthouse-S4r-high`) | 744 s vs 1,383 s (1.9 times) | 8/8 | 32 | not stated in evidence |
| Shader cottage (`q4rad-shader-cottage-S4r-high`) | 923 s vs 1,164 s (1.26 times) | 7/7 | 118 | 40 (was 17) |
| Voxel pagoda (`q4rad-voxel-vision-S4r-high`) | 423 s vs 1,183 s (2.8 times) | 7/7 | 80 | not stated in evidence |
| Dusk showpiece (`q4rad-showpiece-S4r-high`) | 1,604 s vs 2,264 s (1.4 times) | 7/7 | 149 | 78 (was 22) |
| Python 2D movie (`q4rad-pymovie-S4r-high`) | 336 s vs 421 s (1.25 times) | 6/6 | 48 | not stated in evidence |

Notes: the lighthouse frame time was 90.2 ms per frame in software Chrome; the cottage frame time was 621.4 ms per frame. Data: [results/optimizations/NOTES.md](results/optimizations/NOTES.md), evidence folders [results/evidence/q4rad-lighthouse-S4r-high/meta.json](results/evidence/q4rad-lighthouse-S4r-high/meta.json), [results/evidence/q4rad-shader-cottage-S4r-high/meta.json](results/evidence/q4rad-shader-cottage-S4r-high/meta.json), [results/evidence/q4rad-showpiece-S4r-high/meta.json](results/evidence/q4rad-showpiece-S4r-high/meta.json), [results/evidence/q4rad-voxel-vision-S4r-high/meta.json](results/evidence/q4rad-voxel-vision-S4r-high/meta.json), [results/evidence/q4rad-pymovie-S4r-high/meta.json](results/evidence/q4rad-pymovie-S4r-high/meta.json).

#### Strix Halo reference measurements (separate AMD Strix Halo workstation, 2026-12-03)

The numbers below were measured on a 128 GB AMD Strix Halo (gfx1151, iGPU plus NPU) with the gufo engine and the UD-Q4_K_XL quantisation plus a Q8_0 MTP sidecar, by 700-token greedy chat requests, not by this repo's scripts. Prefill was measured with the engine's own bench. They are not comparable to the R9700 numbers as if the method were the same. Source notes: [results/reference/strix-halo/SOURCE.md](results/reference/strix-halo/SOURCE.md) and [results/reference/strix-halo/BENCHMARKS.md](results/reference/strix-halo/BENCHMARKS.md).

Prefill (tok/s): at 2048 tokens 3,042 (GPU only) and 3,063 (GPU plus NPU); at 4096 tokens 2,980 and 3,140; at 8192 tokens 2,786 and 3,306; at 16384 tokens not measured GPU-only and 3,131 two-bank. An 8192-token chunk prefilled after 32K, 64K, 128K and 256K context gives 2,888, 2,908, 2,715 and 2,388 tok/s (two-bank).

| Decode (tok/s, greedy 700 tokens) | Plain | With MTP | Acceptance |
|---|---|---|---|
| Prose | 58 | 78.1 | 0.69 |
| Code | 58 | 94.3 | 0.84 |
| JSON | 58 | 101.1 | 0.83 |

Plain decode by depth: 58.2 at 0, 54.0 at 32K, 55.1 at 64K, 54.1 at 128K, 51.7 at 256K. A repeated 12.6K-token prompt restores from cache in about 2 ms; an edit after the first 8192 tokens prefills only the remainder (time to first token 4.8 s to 1.7 s). Quality checks are in [results/reference/strix-halo/QUALITY.md](results/reference/strix-halo/QUALITY.md); needle, perplexity and task scores are not measured.

#### Strix Halo assisted creative bench (eight tasks, separate group)

**A human coordinator intervened in this bench.** The model produced nothing for the Unity garden task (04) and the printable OpenSCAD pagoda task (08): in both cases repeated high-reasoning attempts exhausted output without writing the requested scene or model. These assisted runs are not comparable to the autonomous R9700 runs and are kept as their own labelled group. Source: [results/reference/strix-halo-tasks/RESULTS.md](results/reference/strix-halo-tasks/RESULTS.md) and [results/reference/strix-halo-tasks/SUMMARY.md](results/reference/strix-halo-tasks/SUMMARY.md).

| Task | Wall | All deliverables? | Where it stopped |
|---|---|---|---|
| 01 Lighthouse | about 24 min | yes | Reasoning exhausted and needed redirection; 1600 by 900 render hung, 960 by 540 used |
| 02 Voxel pagoda | about 20 min | yes | 11 of 13 checks passed; redirected twice |
| 03 Blender pagoda | about 35 min | yes | Manual indentation fix and render continuation |
| 04 Unity garden | about 15 min (setup excluded) | no | Project initialised, no garden scene or captures; reasoning limits exhausted |
| 05 Blender dawn film | about 61 min (about 17.5 min final render) | yes | Initial frame nearly black; coordinator fixed code and finished render and encode |
| 06 Voxel film | about 35 min active | yes | Mid-fix timeout; coordinator restored the shader helper and finished render and encode |
| 07 Kaiju film | about 43 min | yes | Godzilla stays dark; coordinator reviewed proxies and fixed a checker |
| 08 Printable pagoda | about 15 min | no | No OpenSCAD source, STL or views; three attempts exhausted output |

Six of eight have their deliverable files; file completeness is not a claim that every artistic or technical requirement was met. The coordinator supplied redirects, mechanical fixes, render continuations and (for 07) visual feedback plus a checker repair. Tasks 03 to 06 were transcribed with small wording deviations (lost backticks or apostrophes). Qwen had no vision encoder, so it used numeric checks; the showcase videos were made by the coordinator, not by Qwen.

#### Iteration plan and prompt library — 2026-12-04, planned

The wording ladder (L0 base, L1 plus a generic push, L2 plus craft and environment cues, L3 plus structure, L4 plus self-critique) and a prompt library of eight environments (space, coast, valley, desert, arctic, tank, reef, deepsea) are now in [prompts/LIBRARY.md](prompts/LIBRARY.md) and [prompts/LADDER.md](prompts/LADDER.md). Iterations are planned and logged in [experiments/ITERATIONS.md](experiments/ITERATIONS.md). Rule since 2026-12-05: each iteration must answer a question through a comparison, and only its favourite run gets a showcase video. Iteration 5 (desert film L0 vs L1 vs L2) is running; Iteration 1 (the same ladder on a space film) runs only if the desert result is unclear.

#### In progress and planned

The redesigned results page is live (2026-12-04): it was planned, built and reviewed by Qwen4 itself, leads with the best work, and has a Machines view and an Apps view, planned slots for the RX 7900 XT and Strix Halo, a labelled Strix Halo reference group and an assisted-runs group. It is generated by `scripts/build-site.py` from the evidence folders and data files (how to add a run, machine or note: [docs/ADDING.md](docs/ADDING.md); Qwen's own review of its page: [docs/REVIEW.md](docs/REVIEW.md); plan: [docs/PAGE-PLAN.md](docs/PAGE-PLAN.md)). The automatic [runs log](https://boxwrench.github.io/qwen4-35b-a3b-wrench/runs.html) lists every run, and [all runs](https://boxwrench.github.io/qwen4-35b-a3b-wrench/all.html) shows every run's video (the front page shows only the best of each iteration); the previous page is kept as [classic.html](https://boxwrench.github.io/qwen4-35b-a3b-wrench/classic.html).

## Machines and setups

| Setup | Engine | Quantisation | Status |
|---|---|---|---|
| Single R9700 | llama.cpp Vulkan | Q4_K_M | Populated (speed, low and high task runs, engine tasks) |
| Two R9700 | Radiance 2.5.0, then 2.6.0 from 2026-12-05 afternoon; tp 2, DFlash2 drafter | iq8r int8 (round-to-nearest) | Populated (speed, quality batch, Unity v2, showcase, CAD, data stories) |
| Strix Halo reference (separate AMD Strix Halo workstation, 128 GB) | gufo, iGPU plus NPU | UD-Q4_K_XL plus Q8_0 MTP sidecar | Reference measurements only, plus assisted group; no autonomous task runs |
| RX 7900 XT | not chosen | not chosen | Planned, nothing measured |

## Limits

- One run per cell (n=1). Small differences are noise; treat every comparison as a signal, not a rule.
- The checkers cannot see content: a pass count is not a quality score. The by-eye notes and saved frames are the quality record, and the two are never merged.
- Models, runtimes and quantisations differ across every comparison (llama.cpp Vulkan Q4_K_M versus Radiance iq8r int8 versus gufo UD-Q4_K_XL). Speed and quality differences mix engine, quantisation and model.
- Assisted runs are excluded from comparisons: the Strix Halo creative bench had a human coordinator, so it is kept apart from the autonomous R9700 runs.
- Speed numbers were measured client-side, not from the server dashboard, whose finished-request rows can overstate tokens per second.

## Older material

<details>
<summary>Earlier llama.cpp speed and task results on one R9700 (2026-12-03 to 2026-12-04)</summary>

### Speed on one R9700 each

One R9700 each, 128K context, same depth-curve script (streaming request, unique filler so no prefix cache, 128 generated tokens, greedy, reasoning off). TTFT is time to first token for a cold prompt of that length. One pass per depth, so treat differences of a few percent as noise. Source: [results/speed.md](results/speed.md).

| Prompt tokens (about) | Inkling decode tok/s | Qwen4 decode tok/s | Inkling cold TTFT | Qwen4 cold TTFT |
|---|---|---|---|---|
| near 0 (150) | 115.0 | 75.5 | 0.15 s | 0.35 s |
| 9.5K | 102.1 | 73.7 | 2.11 s | 4.05 s |
| 37-38K | 72.8 | 73.4 | 9.26 s | 16.74 s |
| 74-76K | 61.6 | 67.9 | 21.73 s | 37.65 s |
| 120-124K | 46.5 | 63.8 | 42.27 s | 69.19 s |

For the single Inkling read values (different shapes, not directly comparable to the TTFTs above): decode about 108 tok/s median, first token 0.42 s, cached 32K prefix 0.40 s versus 7.7 s cold, cold 120K prefill about 40 s, about 27 GiB resident at 128K. Source: [FACTS.md](FACTS.md).

Qwen's decode barely falls with context (about 75 to 64 tok/s across the whole window), as expected from a hybrid with linear attention, while Inkling starts far faster and falls to 46.5 tok/s at 124K; the lines cross near 38K tokens and at 120K Qwen decodes about 37% faster. Inkling's cold prefill is about 1.6 to 2.1 times faster at every depth (for example 42 s against 69 s at 120K). Between 50K and 100K context decode is roughly even to slightly in Qwen's favour and prefill favours Inkling, with prompt caching reducing how often prefill matters, so the task runs below carry the detail.

### Low-effort gallery

All: pi 1.7.0, llama.cpp Vulkan, Q4_K_M, context 131072, `BUDGET_MODE=floor2` phases 30/70/90 floor 40 with the v1 text (variant S4r). Source for wall time and checker: [results/runs-low.md](results/runs-low.md).

|  |  |
|---|---|
| ![Lighthouse, day](docs/assets/qwen4/lighthouse-day.jpg) <br>Lighthouse — 585 s, checker 8/8 | ![Dusk pagoda showpiece](docs/assets/qwen4/showpiece-low.jpg) <br>Showpiece — 2,266 s, checker 7/7 |
| ![Shader space](docs/assets/qwen4/space.jpg) <br>Shader space — 496 s, checker 7/7 | ![Shader cottage](docs/assets/qwen4/cottage.jpg) <br>Shader cottage — 736 s, checker 7/7 |

### Task results (pi, low effort, one run each)

Every run ended by itself (no cap hit). Checker and by-eye are kept in separate columns and never merged. Sources: Qwen columns from [results/runs-low.md](results/runs-low.md) and [results/byeye.md](results/byeye.md); Inkling column from the same briefs (ledger rows E057, E058, E060, E061, E062, E063 and the T36 E-rows), each one run, different model, runtime and quantisation. Short filled table: [results/RESULTS.md](results/RESULTS.md).

| Task | Cap | Wall | Stopped at | Checker | Screenshot | By-eye note | Inkling comparison (same brief, n=1) |
|---|---|---|---|---|---|---|---|
| Lighthouse (`q4-lighthouse-S4r-low`) | 1200 s | 585 s | 47% | 8/8 | 10 | Red-and-white striped lighthouse with lit lamp on low-poly rocky island, sun glow to stars and moon; beam not clearly visible in saved frames | floor/status clock arms at low, 459 to 1,131 s, 7/8 or 8/8 (E057, E058) |
| Shader cottage (`q4-shader-cottage-S4r-low`) | 1200 s | 736 s | 60% | 7/7 | 12 | Proper cottage (roof, chimney, door, glowing windows) on rocky islet, ocean, sun glow, clouds, foam; heavy shader in software Chrome | 555 s 7/7 with no cottage in frame, and 1,113 s 6/7 with a plain box; no-clock 1,200 s cap 6/7 (E062) |
| Shader space (`q4-shader-space-S4r-low`) | 1200 s | 496 s | 41% | 7/7 | 10 | Swirling ringed planet, purple nebula, floating rocks with crystals, small ship, stars: all five items in the brief; heavy shader in software Chrome | 1,067 s 7/7 washed-out pink pattern; 1,156 s 7/7 ringed planet with ball-like islands; 382 s 4/7 black screen (E063) |
| Voxel pagoda (`q4-voxel-vision-S4r-low`) | 1800 s | 833 s | 46% | 7/7 | 20 | Five-tier voxel pagoda with teal roofs and red bands, lanterns, pines, glowing moon, green island; fairly dark overall | earlier pair: low 187 s 4/7 and high 3,217 s 7/7 (E-rows for T36) |
| Dusk pagoda showpiece (`q4-showpiece-S4r-low`) | 3600 s | 2,266 s | 62% | 7/7 | 25 | Four rounded white slabs with perforation grid, thin upturned eaves, ringed spire, huge moon, blue ridges, cloud sea, torii, lanterns, bridge, trees, petals; pond and koi hard to read, waterfall not visible in first frame | low at cap 3,601 s 7/7, high 2,386 s 6/7, low with end-of-run lines 1,902 s 6/7 (E060, E061) |

### High effort: does it help?

The same five briefs at `high` effort, caps somewhat more generous (1,800 s; 2,700 s for the voxel pagoda), one run each, every run ended by itself (data: [results/runs-high.md](results/runs-high.md), by-eye notes: [results/byeye.md](results/byeye.md)).

| Task | Low: wall, checker | High: wall, checker | By eye, high against low |
|---|---|---|---|
| Dusk showpiece | 2,266 s, 7/7 | 2,264 s, 7/7 | Clearly better |
| Voxel pagoda | 833 s, 7/7 | 1,183 s, 7/7 | Better |
| Shader cottage | 736 s, 7/7 | 1,164 s, 7/7 | Somewhat better |
| Shader space | 496 s, 7/7 | 803 s, 7/7 | About even |
| Lighthouse | 585 s, 8/8 | 1,383 s, 8/8 | Worse (flat dark sea, very dark night) |

High looked better on three of five briefs, even on one and worse on one, at 1.0 to 2.4 times the wall time. One run each, so a signal and not a rule. Videos and live pages for every run are on the [hosted page](https://boxwrench.github.io/qwen4-35b-a3b-wrench/).

### Blender, Godot, Python films and first Unity run (high effort)

Qwen also took the two engine tasks at `high` (now the default for Qwen), with the starter kits and the same budget clock as the Inkling T38 runs (data: [results/runs-tools.md](results/runs-tools.md)). Neither hit its cap.

| Task | Wall | Result |
|---|---|---|
| Blender cinematic dawn shot | 4,811 s (cap 5,400 s) | Delivered a 10 s 1080p video: a pagoda in still water with real reflections, lanterns, mist and a rising sun (judged by eye; no automatic grader) |
| Godot explorable pagoda | 4,270 s (cap 7,200 s) | Grader 7/7; a walkable voxel pagoda with a day-night cycle and an ending title card; plain flat-colour graphics |
| Python 2D pagoda film with sound | 421 s (cap 5,400 s) | Checker 6/6; 30 s film with H.264 plus AAC audio (mean volume -19.2 dB) |
| 3D pagoda film by scripts | 4,155 s (cap 7,200 s) | Checker 9/9; 24 s film, six shots, Blender Cycles driven by Python |
| First Unity pagoda garden | 2,123 s (cap 5,400 s) | Finish check passed; stylised primitives, no real reflections or shadows, no player controller or audio |

![Blender dawn shot, Qwen4 high effort](docs/assets/qwen4/blender-high.jpg)

Tour films reuse the models' own scenes with a camera script written by another agent: the Blender tour (24 s, nine shots) and the Godot tour (60 s recorded, shown as a 28 s highlights cut because the interior stair climb is too dark to read). One run each. Inkling's earlier Blender and Godot runs are summarised in [results/runs-tools.md](results/runs-tools.md). Heavy shaders are slow in software-rendered Chrome (about 1.1 s per frame for shader cottage, about 0.9 s for shader space in the checker frames). That is a rendering artefact; the pages are fine on a real GPU. Qwen is not on Loom. Loom-serve has no models built in; each model is a Loom program written for its architecture, and no program exists for Qwen4. See [FACTS.md](FACTS.md).

</details>

<details>
<summary>How to reproduce and repo layout (2026-12-03 to 2026-12-04)</summary>

### What is in this repo

- `scripts/` — launchers for the server, smoke test, depth curve and bench batches; site builders (`build-site.py`, `build-runs-log.py`, `build-all-view.py`); voxel8 runner, publisher and grid (`run-voxel8.sh`, `publish-voxel8.sh`, `build-voxel8-grid.sh`); iteration runners (`run-desert-ladder.sh`); Blender re-render scripts (`rerender/`).
- `configs/` — `pi-models.json` for pi and `qwen4-low.cordis.yml` for DSH.
- `results/` — measured outputs: [speed.md](results/speed.md), [runs-low.md](results/runs-low.md), [byeye.md](results/byeye.md), [setup-log.md](results/setup-log.md) and the short table [RESULTS.md](results/RESULTS.md).
- `docs/` — hosted-page assets: stills and videos under `docs/assets/qwen4/` and live pages under `docs/assets/live/`.
- `prompts/` and `results/briefs/` — base briefs, addenda and the exact brief texts each iteration used. `experiments/` — the iteration protocol and log.
- `ember/` — worker-agent prompts that describe how parts of this repo were built.
- [SETUP.md](SETUP.md) — how to build and run the bench on the R9700 (the benchmark harness itself — pi launcher, tools, checker and budget-clock extension — lives in the Inkling repo checkout, found through `INKLING_REPO`).
- [PLAN.md](PLAN.md) — the first comparison plan (historical). [HANDOFF.md](HANDOFF.md) — current status for whoever picks this up. [FACTS.md](FACTS.md) — the only source of model facts in this repo. [NOTICE.md](NOTICE.md) — what is included and not.

### Licences and acceptable use

- Code (scripts, configs and generated pages under `docs/assets/live/`): Apache-2.0, see [LICENSE](LICENSE).
- Docs and results (this file, [FACTS.md](FACTS.md), [results/README-CHANGELOG.md](results/README-CHANGELOG.md) and the images under `docs/assets/qwen4/`): CC BY 4.0, see [LICENSE-docs](LICENSE-docs).

This is an unofficial bench project, not affiliated with the Qwen team or Alibaba. The Qwen4 weights are Apache-2.0 from the Qwen team and are NOT included in this repo; see [NOTICE.md](NOTICE.md).

Use this repo and its published numbers freely, with attribution, for research and evaluation. The results come from one run each on local hardware and say what happened in those runs; they are not a guarantee of what the model will do in another setup. Do not present the by-eye notes or checker counts as endorsements, and keep the caveats above attached when you quote them.

</details>





