# Qwen4 creative benchmark results

Source: `~/Desktop/BENCHES for Qwen.md`. Each task uses a fresh Qwen4 session, high reasoning, and GPU-only inference because FastFlowLM occupies the NPU. Outputs are under this Desktop folder rather than `~/qwen-bench` as requested. Qwen has no vision encoder; checks use numerical methods unless otherwise stated. The coordinator may redirect or stop unproductive work as requested.

| Task | Wall time | All deliverables? | Summary | Biggest problem |
| --- | --- | --- | --- | --- |
| 01 Lighthouse | ~24 min | yes | Self-contained page and three timed stills; checked with SwiftShader and pixel probes. | Qwen exhausted a reasoning response, required redirection; 1600×900 render hung, 960×540 used; temporary files outside task folder. |
| 02 Voxel pagoda | ~20 min | yes | Page and 1600×1000 screenshot; numerical checks only. | 11/13 checks passed; tier heuristic, resource 404 and occluded panels; Qwen was redirected twice. |
| 03 Blender pagoda | ~35 min | yes | Scene, 854×480 still and five-second 24 fps orbit produced. | Manual indentation fix and render continuation; flat lighting, minimal mist, tiles are texture. |
| 04 Unity garden | ~15 min, setup excluded | no | Project and eGPU editor initialized; no garden scene or captures produced. | Qwen exhausted reasoning limits across initial and two focused attempts. |
| 05 Blender dawn film | ~61 min, ~17.5 min final render | yes | 1920×1080, 24 fps, 240-frame film, blend, poster and scripts. | Initial frame nearly black; volume replaced with fog sheets; late sky clipped; coordinator fixed code, reviewed frames, completed render and encode. |
| 06 Voxel film | ~35 min active; resumed later | yes | 36-second 1280×720, 30 fps film, source, plan and poster. | Qwen timed out mid-fix; coordinator restored its shader helper, rendered and encoded; some shots dark/cropped. |
| 07 Kaiju film | ~43 min | yes | 36-second film, poster, source and three proxy/fix passes. | Godzilla remains dark; first proxy used eight workers despite four-worker rule; coordinator reviewed proxies and fixed a checker. |
| 08 Printable pagoda | ~15 min | no | No OpenSCAD source, STL or views produced. | Three high-reasoning attempts exhausted output without writing a model. |

Independent coordinator visual review of task 01: the 6-second still shows a readable striped lighthouse, water and sky, but several rocks appear suspended in mid-air. Qwen's numerical checks did not catch this. No model-generated visual assessment was possible.

Prompt fidelity: tasks 01–02 were passed from the listed briefs; tasks 03–06 were transcribed by the coordinator and lost some Markdown backticks or apostrophes (for example, “didn't” became “didnt”). Their wording otherwise followed the source. This is a deviation from the word-for-word rule. Task 07 onward uses direct extraction of the original fenced text. Showcase side panels use the original source text.

Task 06 coordinator rechecked seeking at 21 seconds in two fresh SwiftShader browser sessions: the PNG hashes matched. This is one timestamp, not exhaustive proof for the whole timeline. A browser 404 was logged, and the dark/cropped shots remain a visual limitation.
