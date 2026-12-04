# Radiance update watch (hourly, read-only; entries by Ember)

### 2026-12-04T18:38Z (snap-20261204-1038)
Verdict: NOTHING MEANINGFUL
- No upgrade target: newest tag v2.5.0 (2026-12-04T16:07) and Docker tags `latest`/`2.5.0` (2026-12-04T15:09) match our installed 2.5.0; `new_commits: []`, `local_image: latest 8d34f9aeff98 4 hours ago` (guess: local image already current, inferred from timestamps).
- PR #818 (closed, WIP, keywords qwen4/dflash2/iq8r): Qwen4-35B-A3B cd=3 follow-ups and a DFlash2 merge recipe for w6 via `rad-convert --reuse` ("as the official IQ8R+DF2 release"). Directly our `qwen4-35b-a3b-iq8r-df2.rad` lineage, but a recipe PR, not a server/runtime change — no Docker/OpenAI/reasoning change to pull.
- PR #817 (open, docs only, body empty): "checkpoint-slots trade-off, MTP depth and calibrated builds". Checkpoints are the only match to our 200k/tp2 long-context setup (cf. ACTIVITY #779), but no numbers or recommendation are visible; guess only that it is watch-only, not action.
- PR #698 (open, keywords gfx1201/rdna4/hang): heterogeneous-architecture fleet process (e.g. gfx1201 + gfx906), per-engine kernel/tuning caches and AQL synthetic fat-binary handles. We run homogeneous 2x R9700 gfx1201 tp2, so no benefit; no visible crash fix for our fleet.
- Perf commits #683/#684 (2026-11-29, pre-2.5.0: IQR prefill / IQ8R 256-wide GDN fold) are already in our 2.5.0; no changed item touches the OpenAI endpoint, tool calls, reasoning_effort (`off`→`none` workaround unchanged), i8 KV, swap, or crash fixes.
ignore: rest is pre-2.5.0 tags/commits (v2.1.0–v2.4.1, #682/#685 etc.) and hetero-fleet/docs boilerplate.

### 2026-12-04T19:38Z (snap-20261204-1138)
Verdict: NOTHING MEANINGFUL
- No upgrade target: newest tag v2.5.0 (2026-12-04T16:07) and Docker `latest`/`2.5.0` (2026-12-04T15:09) still match installed 2.5.0; `new_commits: []`, `local_image: latest 8d34f9aeff98 5 hours ago`.
- PR #815 (open, WIP): prefix-cache sweep for KV left by LRU-dropped snapshots; PR claims wasted memory and ~17% of prefill time. Only item touching our 200k KV pressure, but open/WIP and in no Docker tag — watch only.
- PR #740 (open): `--sched-policy throughput` (default `latency` unchanged) aimed at agent/batch workloads; no merge/tag yet and no Qwen4/DFlash2/tp2/OpenAI/reasoning_effort change — watch only.
- PR #741 (open): KV-drop metrics/dashboard (`kv_dropped_tokens_total` etc. for #653); observability for KV pressure only, no fix or tag — watch only.
- Issue #798 (open): MedGemma 2 26B recipe request reporting 2x R9700 gfx1201, 44 GiB container, no swap — same hardware class as ours but a different model; no Qwen4/int8/DFlash2/OpenAI/reasoning bug or fix shown.
ignore: rest is pre-2.5.0 tags/commits (v2.1.0–v2.4.1) and Docker boilerplate.

