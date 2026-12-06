# Handoff (updated 2026-12-05, about 17:00 PST)

Where everything stands, so another agent or the owner can pick it up cold. Facts come from the files named.

- Qwen repo https://github.com/boxwrench/qwen4-35b-a3b-wrench (local `~/models/qwen4-35b-a3b`; weights in the same folder, git-ignored), site https://boxwrench.github.io/qwen4-35b-a3b-wrench/ (pages: `index.html`, `games.html`, `aquarium.html`, `stories.html`, `runs.html`, `all.html`, replays under `build/<label>/`).
- Blog post (live): https://boxwrench.dev/posts/qwen4-35b-a3b-bench/ (site repo `boxwrench/boxwrench`; deploy follows that repo's own deploy skill).
- Harness: the Inkling repo checkout `~/models/inkling-2-mini-3d-coder` (`bench-suite-local/run_pi.sh`). Most of today's runs use its `showcase` arm with `SC_DIR` pointing at a reference suite and `SC_ARM` naming the task.
- Server: **Radiance 2.6.0** in Docker (`radiance-compose/tp2.yaml`; `.env` holds the API key, never print or commit it), both R9700s, `tp 2`. `stilldeadcode/radiance:latest` is retagged to 2.6.0; `2.5.0-local` is kept for rollback.

## State: idle, paused for the owner's review

Nothing is running. The last batch (engine, Jansen leg, Geneva retry, dungeon-master atlas, two orrery viewer fixes) is graded, on the site and in the review artifact.

## Waiting on the owner

1. **Posted items to clear:** the owner's "Posted" ticks live only in their browser. Ask which numbers (1-15) were posted, then remove them from the review page, `~/Desktop/qwen-x-posts` and its `posts.txt`.
2. **Geneva drive:** two tries, both stopped when one reply hit the 32,768-token output limit while thinking. Options: a third try at lower reasoning effort, or drop it.
3. **Promote to the posting queue:** the engine, Jansen leg and dungeon-master atlas sit in the review page's "For review" section (Desktop files R1-R3).
4. **Orrery:** the slider version (`q4rad-sc-orrery-fix2-S4r-high`, 21/21) is live but not featured and has no video; feature it and record one if the owner approves.
5. **Memes:** five reaction-GIF homages are prepared; start with `bash scripts/run-memes.sh` (serial) or through the parallel scheduler, three at a time.

## Where things live

- **Review page (private, owner's account):** built from the session scratchpad (`review/make.py`, `head.html`, `body.html`); every card has a post draft, links and the video file. The link is in the owner's artifact list.
- **Posting folder:** `~/Desktop/qwen-x-posts` (files numbered as the artifact, `posts.txt` with texts and counts; R1-R3 are the review items).
- **Reference suites (never in the repo, never shown to Qwen):** `~/models/reference/showcase` (ERNIE suite with hidden graders), `showcase-polish` (follow-up passes: game, orrery, atlas), `showcase-extra` (planetary), `showcase-godot` (Lantern visual pass), `showcase-cad` (engine, Jansen, Geneva; checkers validated on references and sabotaged designs). Each has `tasks/`, `hidden/`, `setup_arm.sh` and `run_showcase.sh` (the environment note).
- **Meme references:** a private reference folder outside the repo (source GIFs, frames, briefs, checker). Private input only: never commit, publish or show the originals.
- **Video configs and builders:** `scripts/video-configs/*.json`, `scripts/build-compare-video.py`, `scripts/build-trailer.py`; replays `scripts/build-replay.py`.

## Run tooling

- `scripts/run-parallel.sh`: runs a job list with N sessions at once; N is read live from `results/radiance/parallel-slots` (2-3 measured fine). Log: `results/radiance/parallel.log`.
- `scripts/chrome-hang-guard.sh`: stops headless Chrome with `--virtual-time-budget` after 180 s inside a Qwen work folder; touch `results/radiance/guard-stop` to end it. Kills are logged in `results/radiance/chrome-guard.log`.
- `scripts/concurrency-speed.py <labels...>`: per-reply decode speed by how many sessions were generating at once.
- About 50 headless Chrome processes from two days ago are still resident; killing them was blocked by the permission check, so the owner may want to clear them.

## Rules from the owner

- Every iteration answers a question through a comparison; showcase videos only for the favourite. Follow-up passes on Qwen's own work are allowed (seed with its deliverable, say what failed, same checker, keep the first run in the record).
- Front page features the best of each iteration; every run stays in the record.
- Show exact text and get a yes before any external post. Never commit weights, `.env`, tokens, or the private meme references.
- Public text names hardware, not hostnames.
