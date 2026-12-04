# Qwen4-35B-A3B task runs, HIGH effort (data file; numbers copied from run.json, the checker logs and run-profile.py output)

Same setup as runs-low.md (pi 1.7.0, llama.cpp Vulkan, Q4_K_M, context 131072, maxTokens 32768, temperature 1.0, vision on, `BUDGET_MODE=floor2` phases 30/70/90 floor 40 with the v1 AGENTS.md text, variant S4r), except effort is `high` and the caps are somewhat more generous. One run per cell. Every run ended by itself (no cap hit). Evidence: results/evidence/<label>/.

| Task (label) | Cap | Wall (high) | Wall (low) | Stopped at | Checker | Turns | Output tokens | Screenshots viewed | Checker frame time (software Chrome) |
|---|---|---|---|---|---|---|---|---|---|
| Lighthouse (q4-lighthouse-S4r-high) | 1800 s | 1,383 s | 585 s | 76% | 8/8 | 102 | 65,243 | 28 | 789 ms |
| Shader space (q4-shader-space-S4r-high) | 1800 s | 803 s | 496 s | 44% | 7/7 | 39 | 39,007 | 13 | 845 ms |
| Shader cottage (q4-shader-cottage-S4r-high) | 1800 s | 1,164 s | 736 s | 64% | 7/7 | 53 | 61,608 | 17 | 888 ms |
| Voxel pagoda (q4-voxel-vision-S4r-high) | 2700 s | 1,183 s | 833 s | 43% | 7/7 | 84 | 59,640 | 27 | 4,015 ms |
| Dusk showpiece (q4-showpiece-S4r-high) | 3600 s | 2,264 s | 2,266 s | 63% | 7/7 | 73 | 113,047 | 22 | 425 ms |

By-eye comparison of high against low (one run each, so a signal, not a rule):
- Dusk showpiece: high is clearly better (glowing perforated bands, bells on the eaves, hazy layered ridges, pond and bridge read well), at the same wall time.
- Voxel pagoda: high is better (a richer black-and-red pagoda with a gold finial, voxel cherry trees and petals, an orange sunset sky), at 1.4 times the wall time. The voxel page is a heavy scene: about 4 seconds per frame in software-rendered Chrome (fine on a real GPU).
- Shader cottage: high is somewhat better (sun glints on the water, foam round the rocks, streaky clouds), at 1.6 times the wall time.
- Shader space: about even (a bold veined ringed planet with crystal rocks, no nebula or ship in the frame checked), at 1.6 times the wall time.
- Lighthouse: low is better (the high version has a flat dark sea and a very dark night), at 2.4 times the wall time.
So high looked better on three of five briefs, even on one, worse on one; it cost between 1.0 and 2.4 times the wall time.
