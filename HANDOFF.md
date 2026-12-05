# Handoff (written 2026-12-04, about 06:45)

Where everything stands, so another agent or the owner can pick it up cold. Facts here come from the files named; anything uncertain is marked. Pages and repos:
- Qwen repo https://github.com/boxwrench/qwen4-35b-a3b-wrench (local `~/models/qwen4-35b-a3b`, weights in the same folder, git-ignored), page https://boxwrench.github.io/qwen4-35b-a3b-wrench/
- Inkling repo https://github.com/boxwrench/inkling-2-mini-wrench (local `~/models/inkling-2-mini-3d-coder`, the benchmark harness lives there), page https://boxwrench.github.io/inkling-2-mini-wrench/
Both link to each other. The Qwen page was redesigned by Qwen itself (disclaimer banner at the top; prompt and the pre-redesign page are in `results/redesign/`).

## Running right now
| What | Detail | Where to look |
|---|---|---|
| (DONE 2026-12-04 07:47, published: 9/9, 4,155 s) Qwen 3D Python film (`pymovie3d`, arm added by Ember in the Inkling repo) | Label `q4-film3d-S4r-high`, high effort, variant S4r, cap 7,200 s, started 06:37, at about 3% of budget at 06:41. Output goes to `results/runs/q4-film3d-S4r-high/pymovie3d/` when it ends; `results/logs/q4-film3d-S4r-high.done` marks the end. A watcher (`scripts/retry-on-cap.sh`, log `results/logs-retry-film3d.log`) re-runs it once as `q4-film3d-S4r-high-retry-v2` with the stop-fix wording (variant S4v2) only if it hits the cap. | `results/logs/q4-film3d-S4r-high.log`, `bash scripts/collect.sh q4-film3d` |
| Qwen server on GPU 1 | systemd user unit `qwen4-bench`, port 18497, llama.cpp Vulkan, Q4_K_M, 128K context, default effort high. Stop with `systemctl --user stop qwen4-bench` after the film run. | `scripts/start-qwen4.sh` |
Nothing else is running. The Inkling Loom bench units and the production unit `inkling-loom-coder.service` are all stopped (the production unit is enabled at login; restore or disable is the owner's call).

## Do not break
- Do not edit `bench-suite-local/run_pi.sh` in the Inkling repo while a run is executing (bash reads it as it runs; this broke a run before). Its pymovie3d arm is currently uncommitted until the film run ends (see below).
- The harness needs `INKLING_REPO` (default `~/models/inkling-2-mini-3d-coder`) for every Qwen script.

## Queued next (nothing started yet)
1. When the film run ends: collect results (`bash scripts/collect.sh q4-film3d`), look at the film frames and audio, record or encode a web version, add a card to the page's top section ("Blender, Godot, Unity and a Python film" in `docs/index.html`; match the existing card markup), a row in `results/runs-tools.md`, `results/byeye.md`, `bash scripts/export-evidence.sh`, commit and push. If it looks good, move it up; if it hit the cap and the retry ran, publish both and say which is which.
2. Commit the Inkling-side pymovie3d files (`bench-suite-local/pymovie3d/`, the arm in `bench-suite-local/run_pi.sh`) after the film run ends, then push.
3. Godot tour, interior pass: `tools/godot-tour/tour.gd` already enters the doorway and hall and reaches the balcony, top and a final pull-out, but the interior stair climb is too dark to read (camera faces ceilings and walls). The web film is a 28 s cut without it. Next pass (Ember): lights in the stair shafts, camera paths checked against the voxel walls, then re-render (`bash tools/godot-tour/run-tour.sh`, about 2 to 3 minutes alone on the machine; do not run it next to a Blender render, it times out) and re-cut.
4. Unity setup: the live Editor bridge uses Unity's pipeline package, which needs a Unity sign-in here. Our Unity runs use batch mode and `unity-shot` instead. Not run: Unity T1 inventory and T2 puzzle (tasks exist in `bench-suite/capability/unity/tasks`; their hidden tests were never compiled).
5. Qwen docs catch-up: `PLAN.md` and `README.md` still describe low as the first pass; the owner made high the Qwen default on 2026-12-04 (the scripts already default to high). Add the Blender, Godot, Unity, film and tour results to the README gallery and to the Inkling repo's `PRODUCTION-INSIGHTS.md` (effort depends on the task; a blocking render command ate about 36 minutes of a Blender run; Qwen read frames more often than Inkling).
6. Open harness work (from the Inkling repo's `PRODUCTION-INSIGHTS.md`): a default shell-command timeout, treating a reply with no text and no tool call as "keep going", and the untested hard stop (`BUDGET_ENFORCE`).
7. Inkling follow-ups not started: repeat the budget-ratio sweep with more runs (only n=1 so far), and an Inkling run at high effort on the showpiece for a same-effort comparison with Qwen.

## Open questions for the owner
1. Purge the 60 MB test video from the Qwen repo's git history? A normal commit already removed it from the tree, but it stays in history (clone size). Purging needs a force-push; I did not do it.
2. Should the next Unity step be giving Unity a sign-in so the live bridge can run, or is batch mode enough?
3. Loom port of Qwen4: not feasible quickly (loom-serve has no built-in models; the architecture is new). Pursue later, or stay on llama.cpp?
4. llama.cpp is the Vulkan build only. Try a HIP/ROCm build (speed), MTP speculative decoding (`Q4_MTP=1`, head downloaded, untested) and `--image-min-tokens 1024` (image-reading accuracy)?
5. DSH leg for Qwen: the DSH model patch composes but no task has run through DSH; DSH's own launchers cover only the voxel, CAD, Blender and Godot arms.
6. Keep high as the Qwen default? Evidence (one run each): better on showpiece, voxel pagoda and cottage, even on space, worse on lighthouse, at 1.0 to 2.4 times the time.
7. Older owner decisions still open (from the Inkling handoff): DSFlash (waiting on the author's BF16 or adapter), Strix Halo and RX 7900 XT dispatch (`kit/DISPATCH.md`), the 50 GB `ccore-bf16` keep or delete, the unverified Gufo DFlash2 lead, and any weights, adapter or drafter release (the repos contain none; licences "not stated locally" in `NOTICE.md`).

## Qwen4 harness adapters (found 2026-12-04)
harness-hub is training Qwen4-35B-A3B LoRA adapters with RL on UltraTerminal-Hard (1,103 tasks, xhigh reasoning, 300 steps) for six harnesses: pi, hermes, opencode, codex, oh-my-pi and **dsh**. Live dashboard: https://harness-hub-harness-adapters-live.hf.space/ (its data: /api/state). When checked: pi at step 165/300 (about 9 minutes per step, roughly 20 hours left, solve rate 0.44); opencode 51, oh-my-pi 22, codex 2, dsh 1, hermes 0 (their ETAs are not reliable yet). No checkpoints or model repos were public (the dashboard names a bucket `harness-hub/harness-adapters-checkpoints`, which was not reachable without auth). Watch with `bash scripts/check-harness-hub.sh`. When a pi or dsh adapter appears: it is a LoRA on the BF16 Qwen4, so for llama.cpp it must be converted to a GGUF LoRA (not yet checked for the qwen4 architecture), compare against the plain model on our briefs, and note that the adapters are trained at xhigh effort (our default is high; try xhigh with an adapter).

## Reasoning effort (owner, 2026-12-04): high everywhere
All task runs use high (the Qwen default; `scripts/run-qwen4-bench.sh` defaults to high, the llama.cpp server defaults to high). The first speed curves (llama.cpp, Radiance counting prompt and code prompt) were measured with reasoning off to isolate decode; `scripts/depth-curve.py` now defaults to high (`EFFORT=` to change; Radiance spells off as `none`). DONE for Radiance (about 200 to 245 tok/s at high, temp 1.0, code; see results/optimizations/NOTES.md "What we learned"). Still TODO: re-measure llama.cpp at high (`TASK=code MAXTOK=600 EFFORT=high`) and replace the speed tables.

## Codeberg access (2026-12-04)
The owner created the Codeberg account `boxwrench` and saved an application token in `~/Downloads/codeberg-token.txt` (owner-only permissions; never print it, never copy it into a repo or a prompt). Verified read-only: the token authenticates as `boxwrench`; reading Radiance's public issues works. Write permission (issues) is not proven until the first post. Rule: show the owner the exact text and get a yes before every post (issues, comments, pull requests); nothing is posted automatically. Drafts waiting for data: the Radiance verification report (needs the quality runs `q4rad-*` and the high-reasoning speed re-measure), the `reasoning_effort: "off"` rejection (Radiance returns 400 and wants `none`; llama.cpp accepts `off`), and the agent-harness compatibility notes. Target repo: https://codeberg.org/StillDeadcode/radiance (the Radiance model card is on Hugging Face, which needs a separate login).

## Plan order (owner, 2026-12-04)
1. 3D Python films (Iteration 1: deep-space film at wording levels L0, L1, L2; see `experiments/ITERATIONS.md`, prompts in `prompts/`, assemble with `scripts/make-brief.sh`), on Radiance at high reasoning, with the render queue for final renders (needs the `ember/run_pi.defer-render.patch` applied once no run is using run_pi.sh).
2. Then Blender scenes (Iteration 2: coast and ocean, BL format, L0 vs L2).
3. Then Unity: the pagoda garden brief again with the live bridge and the visual kit (Inkling repo `bench-suite-local/unity/`, patch `run_pi.unity-bridge.patch` from Ember), compared by eye with the first Unity run; then the Unity inventory and puzzle tasks.
Overlay: `scripts/overlay-meta.py <label> --model ... --engine ... --gpus ... --render ...` writes `meta.json`; `scripts/overlay.sh in.mp4 meta.json out.mp4` burns a small bottom-left label for 6 s, then a one-line chip (tested on the 3D film); the page overlay is `docs/overlay.js` and `docs/overlay.css` (see `docs/OVERLAY.md`; not yet wired into `docs/index.html`).

## Radiance update watch (set up 2026-12-04, runs until about 15:38)
`scripts/radiance-watch.sh` runs once an hour (six transient systemd timers `radiance-watch-1..6` at 10:38, 11:38, 12:38, 13:38, 14:38, 15:38; they run without a chat session). Each run is read-only: it queries Codeberg's public API (tags, last commits, recently updated issues and PRs) and Docker Hub tags, diffs against the previous good snapshot (`results/radiance/watch/snap-*.json`), and only if something changed asks an Ember to judge what matters for our setup and append one entry (verdict UPGRADE NOW / WAIT / NOTHING MEANINGFUL plus up to five bullets) to `results/radiance/UPDATES.md`. It never upgrades, restarts or posts anything. Codeberg's API was slow when set up (20+ s per call, issue and PR lists timing out); partial results are kept and marked in the snapshot. Stop early: `systemctl --user stop 'radiance-watch-*.timer'`. Check: `cat results/radiance/UPDATES.md`; `systemctl --user list-timers 'radiance-watch-*'`.

## How to do the common things
- Start the Qwen server: `bash scripts/start-qwen4.sh` (env `Q4_PORT`, `Q4_DEVICE`, `Q4_EFFORT`; second server: `Q4_PORT=18498 Q4_DEVICE=Vulkan0 bash scripts/start-qwen4.sh qwen4-bench2`).
- One bench run: `bash scripts/run-qwen4-bench.sh <label> <arm> <variant> <effort> <cap_s>` (variants S0, S1, S2, S4r, S4v2; arms include lighthouse, shader_cottage, shader_space, voxel_vision, pagoda_showpiece, bl_t3, gd_t3, pymovie, pymovie3d, unity_pagoda). Outputs: `results/runs/<label>/`, logs `results/logs/<label>.log` and `.done`.
- Summarise runs: `bash scripts/collect.sh <label-prefix>`; export small evidence files: `bash scripts/export-evidence.sh`.
- Recording a page on a fixed clock: `python3 $INKLING_REPO/bench-suite-local/tools/page-video.py <folder> <out.mp4> [seconds fps WxH]`; a still of a page: `python3 $INKLING_REPO/bench-suite-local/tools/chrome-shot <file.html> <out.png> [secs WxH]` (it is a Python script, run it with python3).
- Ember (muse headless worker): `muse exec --model muse-ember-1.0 --reasoning-effort xhigh --trust-workspace --disable-approval --prompt-file <file>`; give it one folder as workspace (run it from there), relative paths only, and tell it not to touch running jobs. It cannot run Blender, Chrome, Godot or Unity; the owner's assistant tests what it writes. Prompts used so far are in `ember/`.
- Publish: commit and push to `main`; GitHub Pages serves `docs/` (check with a cache-busting query).

## Gotchas learned
- A `pkill -f` or `pgrep -f` pattern can match the shell running it; use a script file or a bracket pattern, and prefer killing by PID.
- Godot resolves a relative `--write-movie` path against the project folder; use an absolute path. Do not run it while a heavy render is running (the wrapper's time limit kills it).
- The pass/fail checkers cannot see content (a scene with no cottage passed 7/7); always look at frames.
- `BUDGET_TEXT=v2` is an alias for `floor2` now; earlier launchers passed `v2` and silently got the old text (T47 to T49).
- The checker needs exactly one HTML file in the folder; if there are backups, it still tests the root `index.html` and fails only the one-file check.
- Unity: run the Editor directly (`Unity -batchmode -projectPath ... -executeMethod ...`); `unity projects open` and `unity pipeline` need a sign-in.
- Hero and page text: results are n=1 and models, runtimes and quantisation differ; keep that wording.

## Status 2026-12-04 midday (admin catch-up)

Done and pushed: README headlines the latest data; Unity v2 (Radiance, live bridge, visual kit) replaced the first Unity run on the page; runs log page (docs/runs.html, built by scripts/build-runs-log.py); prompt library for Unity and Godot scenes (prompts/, make-brief.sh formats UN and GD); Strix Halo reference numbers and the assisted Strix Halo workstation bench copied unchanged (results/reference/).
Godot visual kit tested (10/10 checks, bugs fixed). Unity walkthrough tool written, test running on a copy of the Unity v2 project.
Qwen designs the new site in results/site-v3/work (plan, build, hardware, unity, review passes); NOT yet public. After review by eye: copy work/docs over docs/ (keep docs/classic.html), commit, push.
Queue: walkthrough test then add to run_pi finisher (ref patch); GPU render test (stop Radiance); Iteration 1 space film L0/L1/L2; Iteration 3 Unity scenes; Iteration 4 Godot scenes; Q6/Q8 quant test; harness adapters when published (pi at step ~181/300 at 10:11).
Decided 2026-12-04: only Qwen material on the Qwen site and repo; purge the 60 MB blob (force-push); Codeberg posts approved in principle, exact text still shown first. Codeberg posts need exact text approval.

## TOP OF QUEUE (owner, 2026-12-04): 8-World Voxel Art Benchmark
https://github.com/ivanfioravanti/8-world-voxel-benchmark (reference clone in ../reference, not committed; no licence file, link only). Qwen4 on Radiance, high, one run per world (8), verbatim prompts, harness records the videos and builds the contact sheet. Ember is writing the runner (ember/prompt-voxel8.md). Starts AFTER the catch-up below (videos for every run, site rebuilt and checked).
Catch-up in progress: videos for every run (record-evidence-videos.sh, Unity v1 walkthrough), Radiance is STOPPED for rendering (restart: docker compose -f radiance-compose/tp2.yaml --env-file radiance-compose/.env up -d), git history purged and force-pushed (backup at ~/models/backup-qwen4-pre-purge.git), overlay click bug fixed.
