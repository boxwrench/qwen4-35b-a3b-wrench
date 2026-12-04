| model                          |       size |     params | backend    | ngl | n_batch | n_ubatch |  fa | dev          |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ------: | -------: | --: | ------------ | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      |          pp2048 |      2417.93 ± 11.24 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      |           tg128 |         87.21 ± 2.18 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      | pp2048 @ d32768 |      1764.44 ± 11.69 |
| qwen4exp 35B.A3B Q4_K - Medium |  33.52 GiB |    55.52 B | Vulkan     |  99 |    4096 |     2048 |   1 | Vulkan0      |  tg128 @ d32768 |         79.45 ± 9.65 |

build: 59b71652 (2595)
