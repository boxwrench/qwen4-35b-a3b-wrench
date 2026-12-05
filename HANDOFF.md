# Handoff (updated 2026-12-05, about 19:10 PST)

Where everything stands, so another agent or the owner can pick it up cold. Facts come from the files named.

- Qwen repo https://github.com/boxwrench/qwen4-35b-a3b-wrench (local `~/models/qwen4-35b-a3b`; weights in the same folder, git-ignored), page https://boxwrench.github.io/qwen4-35b-a3b-wrench/ (also `runs.html` and `all.html`).
- Harness: the Inkling repo checkout `~/models/inkling-2-mini-3d-coder` (`bench-suite-local/run_pi.sh`; arms added here: `voxel8`, `film_env`).
- Server: Radiance 2.5.0 in Docker (`radiance-compose/tp2.yaml`, `.env` holds the API key; never print or commit it), both R9700s, `tp 2`. Stop it before GPU renders, restart after.

## Running now

- Iteration 5, desert film wording ladder (`experiments/ITERATIONS.md`): L0 running (`q4rad-iter5-desert-F3D-L0-S4r-high`), then `scripts/run-desert-ladder.sh` runs L1 and L2 automatically (logs `results/radiance/desert-ladder.log`). Cap 7,200 s each. Checker: `bench-suite-local/pymovie3d/check_film_env.py`.
- After it finishes: export evidence, add the three runs to `docs/data/hardware.json`, judge by eye, feature only the favourite, render a showcase tour only for the favourite.

## Done 2026-12-04/05

- 8-World Voxel benchmark: 8/8 worlds, all pass the 7-point browser check, videos, contact sheet, grid video (`docs/assets/voxel8/grid.mp4`) for the owner to share. Nothing was posted externally.
- Assisted group fixes: lighthouse and voxel one-line re-recorded from the delivered pages; Unity and OpenSCAD show "No scene produced".
- Dawn film: mist bug found (default surface shader left on the mist material), shot re-rendered and a showcase tour added (`scripts/rerender/`).
- Site: lead is the classic voxel pagoda (owner's choice); `all.html` shows every run's video; public text names hardware, not hostnames.
- Codeberg: #829 closed by the maintainer ("fixed ... next version"; keep sending `none` until then), #832 open with no reply.
- Repo tidy: 335 MB of tour PNG frames untracked (still in history; a history purge needs the owner's go and a force-push), stale day-one docs marked historical.

## Prepared, not queued (owner picks)

`experiments/ITERATIONS.md`, section NEXT CANDIDATES: revision pass, vision on/off, xhigh vs high, Blender kit on/off, deferred GPU render. One new run each against an existing baseline.

## Rules from the owner

- Every iteration answers a question through a comparison; showcase videos only for the favourite.
- Front page features the best of each iteration; every run stays in the record.
- Show exact text and get a yes before any external post. Never commit weights, `.env`, or tokens.
