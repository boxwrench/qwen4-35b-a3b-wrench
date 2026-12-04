| model                          |       size |     params | backend    | ngl | n_batch |  fa | dev          |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ------: | --: | ------------ | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |   1 | Vulkan0      |          pp2048 |      2086.34 ± 68.92 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |   1 | Vulkan0      |           tg128 |         74.48 ± 9.26 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |   1 | Vulkan0      | pp2048 @ d32768 |      1694.57 ± 54.31 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |   1 | Vulkan0      |  tg128 @ d32768 |         67.72 ± 0.72 |

build: 59b71652 (2595)
