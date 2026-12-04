# Optimizations borrowed from others, and what we measured (2026-12-04)

Policy (owner, 2026-12-04): many people are tuning these models, so borrow their findings and verify them on our box instead of doing our own kernel work. High reasoning stays the Qwen default.

## Borrowed
| Idea | Source | Our check | Verdict |
|---|---|---|---|
| Larger micro-batch `-ub 2048` (with `-b 4096`) for llama.cpp Vulkan | R9700 tuning thread, llama.cpp discussion 21043 (Qwen3.5-35B-A3B: pp2048 2,381 to 3,074 tok/s, decode unchanged) | Qwen4 Q4_K_M, GPU 0, `llama-bench`, 2 repetitions: pp2048 2,086 to 2,418 tok/s (+16%), pp2048 at depth 32K 1,695 to 1,764 (+4%); decode 74.5 to 87.2 tok/s and 67.7 to 79.5 at 32K, but decode is noisy (+/-9) because Blender was rendering on the same machine | Adopted: `Q4_UB=2048`, `Q4_B=4096` are the server defaults now (`scripts/run-qwen4-server.sh`). Needs a quiet-machine repeat for the decode numbers, and a check that the larger buffer still fits with bigger quants. |
| `GGML_VK_ALLOW_GRAPHICS_QUEUE=1` | same thread (a commenter lists it among differences) | pp2048 2,418 to 2,525 (+4%), decode 87 to 77 (within noise) | Not adopted; no clear gain |
| Stay on Vulkan (RADV), not HIP/ROCm, for MoE with small active parameters on RDNA4 | runaihome RDNA4 benchmark write-up and several forum threads (single-card Qwen3.5-35B-A3B decode: Vulkan 54 vs ROCm 43 tok/s on a 9070 XT) | not re-measured | Consistent with our choice; a HIP build is low priority |
| AMDVLK instead of RADV | same thread: decode +3 to 5% but prefill 25 to 40% lower | not tried | Skip |
| R9700 power profile (power cap, clock and voltage offsets) can change decode a lot | thread comment on dual R9700 | not tried (changes hardware settings; owner's call) | Open |
| MTP speculative decoding (`--spec-type draft-mtp`) | model card, llama.cpp | not tried; one forum post saw lower decode with MTP on a Vulkan layer split | Open, test on one GPU |

## Quant question: is Q6 or Q8 worth it?
What the model card says (KL divergence against BF16, 20x512 tokens): Q4_K_M 0.1252 (87.9% same top token), Q6_K 0.0479 (92.9%), Q8_0 0.0359 (94.0%). So Q6 removes most of Q4's divergence and Q8 adds little beyond that.
What others found on the sibling Qwen3.5-35B-A3B (perplexity, AesSedai): Q8_0 6.535, Q5_K_M 6.534, Q4_K_M 6.560 (+0.4%). A write-up on APEX MoE quants says Q6_K is the ceiling worth paying for (Q8_0 buys no perplexity). Those are a different model, so they only suggest a direction.
Fit on one 32 GB R9700 (GPU-resident main file; the n-gram table stays on disk/RAM under llama.cpp lazy mode): Q4_K_M about 22 to 24 GB (measured 26.9 GB used at 128K), UD-Q5_K_M 27.0, UD-Q5_K_XL 27.8, Q6_K 29.2, UD-Q6_K_XL 30.5, Q8_0 38.2, UD-Q8_K_XL 40.5 GB (unsloth part sizes; ggml-org Q6_K/Q8_0 match). With about 5 GB of cache and buffers at 128K, Q5 is borderline and Q6 does not fit on one card at full context; Q8 needs both GPUs or CPU offload.
Note: the ggml-org GGUF repo was re-uploaded in a different layout on 2026-12-04 (split files, no Q6_K any more; Q8_0 is now about 49 GB in three parts), so Q6 comes from Unsloth's dynamic quant UD-Q6_K (two shards, 29.2 GB + 21.8 GB, download to `unsloth-q6/`).
Plan: UD-Q6_K download in progress; then fit test (smaller context or two-GPU split), speed (`llama-bench`), a code-text perplexity comparison (`llama-perplexity` on our own generated code) and a small task A/B at high effort (showpiece, voxel pagoda, cottage) against the Q4_K_M runs. Q8_0 only if Q6 shows a clear gain.

## Radiance + DFlash2 option (owner suggestion, 2026-12-04)
Candidate: https://huggingface.co/StillDeadcode/qwen4-35b-a3b-iq8r-rtn . Facts from its card (not measured by us): a single `.rad` container (54.19 GiB) for the Radiance inference engine (https://codeberg.org/StillDeadcode/radiance, 2.5.0+, AMD RDNA4/ROCm); int8 round-to-nearest weights with Hadamard rotation (W8A8), FP8 hyper-connections, an int8 KV cache, and RadixArk's DFlash2 block-diffusion drafter merged in (block size 8, up to 7 speculative tokens); context 262K+; served with tensor parallelism over two R9700s (`tp: 2`, `max-num-seqs: 16`, `max-model-len: 200000`). The card gives no speed or quality numbers.
Radiance runs from the Docker image `stilldeadcode/radiance` (compose files `tp1.yaml`/`tp2.yaml` in its repo; no host ROCm needed) or builds from source (ROCm 7.2, CMake, Ninja; ROCm 7.2.1 is installed here). It exposes OpenAI-compatible and llama-server-compatible APIs, so pi works against it.
We looked at Radiance earlier for Inkling and set it aside for Loom (see RADIANCE-PLAN.md in the Inkling repo, historical).
Plan: downloads in progress (`radiance-iq8r/`, Docker image); run it after the Qwen film run ends (it needs both GPUs); same depth-curve script and the same task set at high effort as the llama.cpp runs; compare speed, prefill, memory and the pictures. Caveats to record: it uses both GPUs (so no parallel runs while it is up), the weights are a different quantisation (int8 W8A8 against Q4_K_M or Q6), and a drafter changes decode speed but not the model's output distribution (verify output quality, not just tok/s).

## Radiance + DFlash2: first measurements (2026-12-04, our box)
Setup: Docker image `stilldeadcode/radiance:latest` (2.5.0), `qwen4-35b-a3b-iq8r-df2.rad` (58.2 GB), `tp: 2` across both R9700s, `kv-cache-dtype: i8`, `max-model-len: 200000`, one model entry, compose files in `radiance-compose/` (API key in a git-ignored `.env`). Loaded in 17.8 s, 29.15 GiB per card. The server notes that both cards' links are capped at PCIe x8 by the board and that 8 GiB of host swap was in use (it recommends turning swap off on a serving machine).
Method: `scripts/depth-curve.py` from the client (streaming, cold unique prompt, greedy unless stated; not the server dashboard, whose speeds have a known skew bug, Radiance issue 793). Raw: `results/depth-curve-radiance.jsonl`, `results/depth-curve-radiance-code.txt`.

| Prompt tokens | llama.cpp Q4_K_M decode | Radiance counting-prompt decode | Radiance code-generation decode | llama.cpp cold TTFT | Radiance cold TTFT |
|---|---|---|---|---|---|
| near 0 | 75.5 tok/s | 745 | about 382 (temp 0 and 1.0: 391 and 383) | 0.35 s | 0.04 s |
| 9K | 73.7 | 310 | not run | 4.05 s | 0.66 s |
| 37K | 73.4 | 709 | about 355 (360 at temp 0, 350 at temp 1.0) | 16.7 s | 2.7 s |
| 74K | 67.9 | 698 | not run | 37.7 s | 5.5 s |
| 120K | 63.8 | 644 | not run | 69.2 s | 9.0 s |

Reading it: the counting prompt ("write the numbers 1 to 50") is trivially predictable, so the DFlash2 drafter accepts nearly every token and decode looks like 700 tok/s; that overstates real work. Generating real three.js code, at the agent's sampling settings, Radiance decodes at about 380 tok/s at short context and about 350 at 37K, so about 5 times llama.cpp's decode; cold prefill is about 13,500 tok/s against about 1,800 to 2,200 (6 to 7 times), so a cold 120K prompt takes 9 s against 69 s. A community report on the Radiance Qwen4 thread (362 tok/s on two R9700, a different quant) is consistent with our code-generation number. These are speed numbers only; quality is the open question (int8 round-to-nearest weights; the pictures from the pi task runs against Radiance, labels `q4rad-*`, are the check).
Compatibility finding (for the upstream report): Radiance rejects `reasoning_effort: "off"` with a 400 and says its template takes `low`, `high`, `xhigh`, and that `none` or `minimal` turn thinking off; llama.cpp accepted `off`. Harnesses that send "off" will fail against Radiance. Also: `run_pi.sh` now accepts an optional `MODEL_API_KEY` for servers that need a bearer key.
