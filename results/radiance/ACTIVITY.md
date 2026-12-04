# Radiance: how active is it, and what could we contribute (checked 2026-12-04, Codeberg public API)

Repo: https://codeberg.org/StillDeadcode/radiance (C++20 and HIP inference server for AMD GPUs; 162 stars, 101 forks; licence not shown by the API, check the repo's LICENSE before reuse).

## Activity
- Releases (tags): v2.0.0 on 2026-11-14, v2.1.0 11-15, v2.2.0 11-19, v2.3.0 11-26, v2.4.0 and v2.4.1 11-29, v2.5.0 on 2026-12-04 (the Docker image `stilldeadcode/radiance:latest` and `:2.5.0` were published the same day). About one release every few days.
- The maintainer merges pull requests manually in batches (commits "Radiance 2.4.0/2.4.1/2.5.0"; several Qwen4 PRs show as closed-unmerged because they were folded into the release). 45 open issues and 44 open pull requests when checked, new ones daily, mostly from community contributors (RDNA3/3.5 support, new model recipes, kernels, endpoints).
- Qwen4-35B-A3B: support requested in issue #799 on the day of release; community pull requests #802 (IQR-V4 convert and serve), #803 (measured w4/w6 quants with KL against BF16), #804 (all TP sizes), #805, #807 (full qwen4_moe support) and #808 (DFlash2 drafter, `RadixArk/Qwen4-35B-A3B-Dflash2`) were folded into 2.5.0; the HF container we plan to test says 2.5.0+.
- A community report in #799 (not verified by us): a Qwen4 IQR-V4 build at gsm8k 95% decoding 229 tok/s on one R9700 and 362 tok/s on two. Compare our llama.cpp Vulkan Q4_K_M: about 75 tok/s on one R9700.

## Cautions that matter for our measurements
- #793 (open): the dashboard's finished-request rows can show a partial token count and an inflated tokens-per-second when a request ends between two history samples. The server log line and the client agree with each other. So measure speed on the client (our `scripts/depth-curve.py`), not from the dashboard.
- #750 (open, Inkling): `placement: expert_tiered` reported non-functional for inkling2; #795 (open): kbench sampler rows fail from summation order, not a kernel bug; #779 (open): dual-R9700 long-context agent configuration (ZFS ARC starving linear-state checkpoint slots on the host; relevant to our long agent sessions: keep host memory free at model init).
- The `.rad` we plan to test is int8 RTN with Hadamard rotation (W8A8), a different quantisation from Q4_K_M/Q6; there are no quality numbers on its card.

## Verification we can offer upstream (drafts only; nothing posted)
We have no Codeberg account or token in this environment, so a person must post. Once the model has run here:
1. A verification report as a new issue (or a comment on the Qwen4 thread): hardware (2x Radeon AI PRO R9700, gfx1201, Ubuntu 24.04, kernel 7.0, ROCm 7.2.1 on the host, Docker image 2.5.0), the exact container and compose settings, client-measured decode and cold time-to-first-token at 0, 10K, 38K, 75K and 120K tokens (our depth-curve script, greedy, same method as our llama.cpp and Loom curves), memory used per card, and whether output with the drafter matches output without it (greedy) on a fixed prompt set.
2. Agent-harness compatibility results: does the pi coding agent (tool calls, reasoning content, image input) work against its OpenAI endpoint; any case where a reply ends after reasoning with no tool call (we have seen that failure class on other servers).
3. Any bug we hit, with a minimal repro, and a patch if it is small and clear.
4. A pointer to the measured speed table on our hosted page, as a data point for other R9700 owners.
