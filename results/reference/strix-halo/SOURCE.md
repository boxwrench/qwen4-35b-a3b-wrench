# Strix Halo reference results (Qwen4-35B-A3B)

Copied unchanged from a separate AMD Strix Halo workstation (a 128 GB AMD Strix Halo, gfx1151, iGPU plus NPU), from the "gufo" engine's docs: BENCHMARKS.md and QUALITY.md, measured 2026-12-03.
Not measured by this repo's scripts. Differences from the R9700 numbers: other engine (gufo, not llama.cpp or Radiance), other quantisation (UD-Q4_K_XL with a Q8_0 MTP sidecar), decode is greedy chat requests of 700 tokens (not sampled at temperature 1.0), prefill measured with the engine's own bench. No coding-task runs exist for Qwen4 on this machine yet. Do not compare these numbers with the R9700 numbers as if the method were the same.
