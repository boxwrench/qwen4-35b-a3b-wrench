---
license: apache-2.0
base_model:
- Qwen/Qwen4-35B-A3B
- RadixArk/Qwen4-35B-A3B-Dflash2
pipeline_tag: image-text-to-text
tags:
- radiance
- rocm
- amd
- rdna4
- int8
- w8a8
- hadamard
- dflash2
- moe
---

# Qwen4-35B-A3B IQ8R (RTN int8, Hadamard-rotated) + DFlash2 — radiance container

[Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) quantised data-free (RTN with scale
search, each 128 of K rotated by an unnormalised Hadamard transform) with
[RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) merged into
a single `.rad` container for the **radiance** inference engine (2.5.0+, AMD RDNA4 / ROCm).

| | |
|---|---|
| File | `qwen4-35b-a3b-iq8r-df2.rad` — 54.19 GiB |
| Trunk & Experts | every trunk linear and all 256 routed experts as rotated int8 (codes −127..127, bf16 scale per row and 128 of K, FWHT-128, RTN with scale search) |
| Hyper-Connections | `hc_down` / `hc_up` as FP8 E4M3 with f32 scales (`group=128` / `group=64`) |
| PLE n-gram table | 160M × 128 streamed E4M3 with fixed bf16 scale `8.72802734375e-3` |
| lm_head | unrotated int8 (`group=128`, bf16 scale, RTN with scale search) |
| Drafter | RadixArk DFlash2 block-diffusion drafter (`block_size=8`, `max_spec=7`), merged via `rad-convert --reuse` |
| Vision | bf16 vision tower |
| Context | 262,144+ tokens (trained up to 1M) |

## Serve

On two Radeon AI PRO R9700 cards (`tp: 2`, `kv-cache-dtype: i8`):

```yaml
models:
  qwen4-35b-a3b:
    model: /models/qwen4-35b-a3b-iq8r-df2.rad
    tp: 2
    max-num-seqs: 16
    max-model-len: 200000
    kv-cache-dtype: i8
    checkpoint-slots: 32
```
