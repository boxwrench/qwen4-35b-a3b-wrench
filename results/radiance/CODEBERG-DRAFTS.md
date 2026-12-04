# Codeberg drafts for StillDeadcode/radiance (NOT POSTED; owner approves the exact text first)
Account: boxwrench. Both are new issues. No keys, names or emails in them.

## Draft 1 (issue)
**Title:** `reasoning_effort: "off"` returns 400 on /v1/chat/completions for Qwen4 (accepts none/minimal)

**Body:**
While running Qwen4-35B-A3B (`qwen4-35b-a3b-iq8r-df2.rad`) on Radiance 2.5.0 (Docker image `stilldeadcode/radiance:2.5.0`) from an OpenAI-style coding agent, a request with `"reasoning_effort": "off"` fails with HTTP 400. The error says the template takes `low`, `high` or `xhigh`, and that `none` or `minimal` turn thinking off. `none` works.

Why it matters: several OpenAI-compatible clients and harnesses send `off` to mean "no thinking" (llama.cpp's server accepts it), so they fail against Radiance until the value is rewritten client-side. I worked around it by sending `none`.

Question: is rejecting `off` intended? If not, accepting `off` as an alias of `none` would make these clients work unchanged. Happy to test a change.

Repro: POST /v1/chat/completions with model `qwen4-35b-a3b`, a one-line user message, `"reasoning_effort": "off"` -> 400; same request with `"none"` -> 200.

## Draft 2 (issue)
**Title:** Verification report: Qwen4-35B-A3B iq8r + DFlash2 on 2x Radeon AI PRO R9700 (gfx1201), client-measured

**Body:**
A data point for other R9700 owners. Everything below was measured on our side with a client script (not the dashboard, because of the known skew in #793), one run per row, so treat small differences as noise.

Setup: 2x Radeon AI PRO R9700 (gfx1201), Ubuntu 24.04.5, kernel 7.0.0, ROCm 7.2.1 on the host, Docker image `stilldeadcode/radiance:2.5.0`. Model `qwen4-35b-a3b-iq8r-df2.rad` (58.2 GB). Config: `tp: 2`, `max-num-seqs: 16`, `max-model-len: 200000`, `kv-cache-dtype: i8`, `checkpoint-slots: 32`. Loads in 17.8 s, about 29.15 GiB per card.

Speed (reasoning high, temperature 1.0, real code-generation prompt, 600 generated tokens, one run each): decode 231, 204, 197 and 244 tok/s at roughly 100, 100, 8K and 32K prompt tokens. Cold prefill 13,671 tok/s at 8K and 13,488 tok/s at 32K. Cold time to first token: about 0.04 s near 0 tokens, 0.66 s at 9K, 2.7 s at 37K, 5.5 s at 74K and 9.0 s at 120K. Decode was not re-measured at 74K or 120K. A trivial counting prompt gave about 745 tok/s because the drafter accepts nearly everything, so that number is not representative of coding work.

Agent use: the pi coding agent (tool calls, reasoning content) ran five coding tasks end to end against the OpenAI endpoint at high reasoning, all finishing on their own with exit 0 (a three.js lighthouse, a shader cottage, a voxel pagoda, a dusk-pagoda showpiece and a Python film). The four three.js tasks passed their local page checks (8/8, 7/7, 7/7, 7/7); the film has no automatic check, so I judged it by eye. The checks cannot judge picture quality, so I also looked at the output. One client incompatibility: `reasoning_effort: "off"` is rejected, see my other issue.

Not verified: output equality with and without the drafter, any quality metric against BF16, concurrency above one request.

Raw numbers and method: https://github.com/boxwrench/qwen4-35b-a3b-wrench (results/optimizations/NOTES.md, results/depth-curve-radiance-code-high.jsonl). Happy to run anything else on this hardware that would help.
