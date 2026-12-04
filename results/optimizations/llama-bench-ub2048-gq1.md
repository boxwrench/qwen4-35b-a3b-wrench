| model                          |       size |     params | backend    | ngl | n_batch | n_ubatch |  fa | dev          |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ------: | -------: | --: | ------------ | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      |          pp2048 |      2525.42 ± 60.65 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      |           tg128 |         76.65 ± 5.39 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      | pp2048 @ d32768 |       1776.73 ± 4.84 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      |  tg128 @ d32768 |         74.33 ± 4.74 |

build: 59b71652 (2595)
