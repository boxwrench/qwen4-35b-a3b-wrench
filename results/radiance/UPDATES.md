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

### 2026-12-04T20:38Z (snap-20261204-1238)
Verdict: NOTHING MEANINGFUL
- No upgrade target: newest tag v2.5.0 (2026-12-04T16:07) and Docker `latest`/`2.5.0` (2026-12-04T15:09) still match installed 2.5.0; `new_commits: []`, `local_image: latest 8d34f9aeff98 6 hours ago`.
- Issue #829 (open): `reasoning_effort: "off"` 400 on Qwen4 iq8r /v1/chat/completions, `none` works — confirms our `off`→`none` workaround; no fix yet.
- PR #830 (open): loads DFlash2 drafter at tp4 by replicating 2 KV heads (2.5.0 errors `draft num_key_value_heads = 2 is not divisible by world_size = 4`); we run tp2 so unaffected, no tag.
- PR #831 (open): chains two-rank sparse i8 attention behind `R4D_ATTN_GQ_CHAIN` for decode ≥1025 tokens (verify pass `attn_decode_ghq_h256_gqa12_i8`); direct tp2/i8/long-context relevance but opt-in and unmerged, unset = no change.
- Issues #832 (open) / #3 (closed): #832 verifies our exact config (2x R9700 gfx1201, 2.5.0, tp2/i8, 200000, loads 17.8 s, ~29.15 GiB/card) — data only; #3 reports 2x R9700 crash on Btrfs direct-I/O alignment in `avx_embed_lookup_q`, but no fix/commit/tag visible in this snapshot.
ignore: #698 hetero-fleet, #793 dashboard skew, #808 (already in 2.5.0), disaggregated P2P (#823–#828, #730, #824) and MI60 libv20 (#820–#822, #778).

### 2026-12-04T21:38Z (snap-20261204-1338)
Verdict: NOTHING MEANINGFUL
- No upgrade target: newest tag v2.5.0 (2026-12-04T16:07) and Docker `latest`/`2.5.0` (2026-12-04T15:09) still match installed 2.5.0; `new_commits: []`, `local_image: latest 8d34f9aeff98 7 hours ago` (same image ID as prior entries).
- Issue #742 (open, tp2/hang): deterministic first-request hang on 2x gfx1100 tp2 with p2p in fused all-reduce (`ar_rmsnorm_quant_fp8_kernel`); fix = `hipDeviceMallocUncached` peer flags. We run tp2 on gfx1201, not gfx1100 — guess only that it is a different collective path, so no action here.
- PR #753 (closed, i8): ports that all-reduce family to libr3d for gfx110x only, towards #742; no tag/commit containing it is visible in this snapshot (`new_commits: []`, newest tag still v2.5.0), so nothing to pull even for gfx110x.
- No changed item touches our stack: no Qwen4/DFlash2, iq8r/i8-KV, gfx1201, OpenAI endpoint, tool-call, or reasoning_effort (`off`→`none`) change, and no crash/memory/swap fix.
ignore: pre-2.5.0 tags (v2.1.0–v2.4.1) and commits (#683/#684/#685 etc., already in 2.5.0).

### 2026-12-04T22:38Z (snap-20261204-1438)
Verdict: NOTHING MEANINGFUL
- No upgrade target: newest tag v2.5.0 (2026-12-04T16:07) and Docker `latest`/`2.5.0` (2026-12-04T15:09) still match installed 2.5.0; `new_commits: []`, `local_image: latest 8d34f9aeff98 8 hours ago` (same image ID as prior entries).
- PR #830 (closed, qwen4/dflash2/iq8r): loads DFlash2 drafter at tp4 for `qwen4-35b-a3b-iq8r-df2.rad` (2.5.0 error `draft num_key_value_heads = 2 is not divisible by world_size = 4`); we run tp2 so unaffected, and no tag/commit in snapshot contains it — watch only until next release.
- PR #728 (closed, qwen4/r9700/tp2/i8/memory): CPU tail (`RADIANCE_CPU_TAIL=1`, off by default) for host-pool int8 experts, but only for Qwen3.8-Flash-Next qwen4exp on 2x R9700 tp2 `expert_tiered`, not our Qwen4-35B-A3B; no tag to pull.
- PR #734 (closed, r9700/tp2) and #769 (closed, gfx1201/rdna4/memory, --checkpoint-dir): #734 is Ling 3.0 Flash MLA prefill for TP2 R9700 drop (#660/#591, 2,456 tok/s at 8k), #769 is opt-in disk-backed linear/sliding-window checkpoint store verified on gfx1201 for Qwen3.8-27B/Gemma — neither touches Qwen4-35B-A3B, i8 KV at 200k, OpenAI, tool calls, or reasoning_effort `off`→`none` in visible text; no new tag/commit to pull.
- No changed item touches our OpenAI endpoint/tool calls/reasoning_effort, and no breaking/regression for our config is visible; all closed PRs lack a containing tag/commit (`new_commits: []`, newest tag still v2.5.0) so nothing is pullable even where relevant (#819 i8/Hadamard fused gated-Q attention, #740 throughput sched default unchanged, #741 KV-drop metrics, #797 prefix-cache-save).
ignore: #705 Qwen3.8 GGUF base, #791/#768 LoRA/Qwen-Image, #786 SSD relayout, #811 /classify, #813 w4a16 asym, #698 hetero-fleet.

### 2026-12-04T23:38Z (snap-20261204-1538)
Verdict: WAIT
- No upgrade target: newest tag v2.5.0 (2026-12-04T16:07) and Docker `latest`/`2.5.0` (2026-12-04T15:09) still match installed 2.5.0; `new_commits: []`, `local_image: latest 8d34f9aeff98 9 hours ago` (same image ID as prior entries).
- Issue #816 (closed, qwen4/dflash/dflash2/r9700/gfx1201/tp2): exact-match config — 2.5.0, `qwen4-35b-a3b-iq8r-df2.rad`, TP2 on 2x R9700 gfx1201, KV i8 — reports DFlash2 at num-speculative-tokens 7 changes greedy output vs no speculation (depth 3 matches); guess only that depth 7 is the container default so our runs may be affected. `new_commits: []` / newest tag still v2.5.0 show no fix to pull — verify greedy with/without speculation, guess: use depth 3 until a containing tag appears.
- Issue #829 (closed, qwen4/reasoning/iq8r/openai/chat/completions): `reasoning_effort: "off"` returns 400 on Qwen4 2.5.0, `none` works — confirms our pi `off`→`none` workaround; no fix commit/tag in snapshot (guess: closed without a visible fix), so keep sending `none`.
- Issue #742 (closed, tp2/hang): deterministic first-request hang on 2x gfx1100 tp2 with p2p in `ar_rmsnorm_quant_fp8_kernel`, fixed by uncached peer flags; we run tp2 on gfx1201 — guess only that the collective path differs, and no fix commit/tag is visible here, so watch only.
- Memory/swap/prefix watch: Issue #718 (closed, memory, ~5–6 GB extra host RAM while idle, possible leak), PR #815 (open, WIP, LRU-dropped snapshot leaves unreachable KV, ~17% prefill waste), PR #833 (open, WIP, R9700 swap-reload slowdown), Issue #760 (closed, preserve host-tiered prefix cache across `Engine::park()` on 2x R9700) — guess only that #718/#815 bear on our 200k KV pressure; none shows a merged fix/tag to pull.
ignore: #666 Clef/Laya, #655 KV dump, #787 hy4 i8, #750 inkling tiered, #812 autodiagnose, #798 MedGemma, #717 groups UI, #793 dashboard skew, #795 kbench sampler, #810 minimax video, #836 DeepSeek RDNA4, #834/#835 looped, ernie #756–#780/#809, #792 Raon, #707 GLM, #711 GPT-OSS, pre-2.5.0 tags/commits.

