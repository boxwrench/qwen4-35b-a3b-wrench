# Qwen4-35B-A3B-CiruHaloUltra on Strix Halo: field report (2026-12-06)

Draft for the model author. Unattended agentic coding (pi harness, tool calls, 3k to 45k-token contexts), served locally
with Loom exactly as the setup in ~/Desktop/qwen-ultra follows the model card.

## Hardware and software
- AMD Ryzen AI Max+ 395, Radeon 8060S iGPU (gfx1151, device 0x1586), 128 GB unified memory (124 GiB visible). An RX 7900 XT
  eGPU (gfx1100) is attached but not used by this server.
- Linux Mint 22.3, kernel 7.3.0-rc6-perfopt+; amdgpu-dkms 6.10.5.60302; ROCm core 7.2.2; linux-firmware 20240318; Mesa 25.2.8.
- Loom: hrx-loom 0.3.0, `loom-serve --device=amdgpu://?completion_spin_ns=4294967295 --memory_bytes=84000000000
  --pool_backing=elastic --heartbeat_ms=1000`; model files: Qwen4-35B-A3B-CiruHaloUltra.gguf (59.4 GB), mtp-Qwen4-35B-A3B-Q8_0.gguf
  (2.0 GB), mmproj-Qwen4-35B-A3B-BF16.gguf (0.9 GB). Context 262,144 advertised; we ran with 131,072 and max 32,768 output.

## Observed speed in real agent sessions (output tokens / reply duration, includes prefill)
| Session | Concurrency | Replies | Max context | Median tok/s (replies of 300+ tokens) | Best |
|---|---|---|---|---|---|
| door-peek meme | 1 | 19 so far | 19.4k | 41.2 | 56.2 |
| pointing meme | 2 | 36 | 38.7k | 27.7 | 42.0 |
| head-tap meme | 2 | 30 | 44.9k | 27.0 | 44.8 |

### Controlled API probe (10:55, through an SSH tunnel)

| Streams | Wall s | Aggregate tok/s | Per-stream decode tok/s | Time to first token s |
|---|---|---|---|---|
| 1 | 27.4 | 43.8 | 63.8-63.8 | 8.59-8.59 |
| 2 | 26.3 | 91.2 | 48.7-51.7 | 1.64-3.11 |
| 4 | 44.1 | 108.9 | 28.7-31.6 | 1.43-5.59 |

Prefill probe: 27970 prompt tokens, first token after 11.13 s (about 2513.0 tok/s).
Each stream: ~3k-token prompt, 1,200 output tokens, reasoning low, streamed; server freshly restarted; no errors, server alive after every level.

## Crashes: GPU page faults in loom-serve under sustained agent load (twice; the second with a single session)
- 08:55:11 local, two agent sessions running at once (contexts about 39k and 45k tokens), both mid-generation.
- loom-serve log: `IREE HAL device event: type=driver_failure severity=error ... status=DATA_LOSS(15) backend_result=0x9
  message="gpu.event_wait"`, then repeated DATA_LOSS; the process stopped serving (connections refused) and did not recover.
- Kernel (first fault; the same block repeats):
```
amdgpu 0000:c5:00.0: [gfxhub] page fault (src_id:0 ring:24 vmid:8 pasid:5168)
amdgpu 0000:c5:00.0:  Process loom-serve pid 1085396 thread amd-numa-0 pid 1085409
amdgpu 0000:c5:00.0:   in page starting at address 0x0000740efa1b0000 from client 10
amdgpu 0000:c5:00.0: GCVM_L2_PROTECTION_FAULT_STATUS:0x00801431
amdgpu 0000:c5:00.0:          Faulty UTCL2 client ID: SQC (data) (0xa)
amdgpu 0000:c5:00.0:          MORE_FAULTS: 0x1
amdgpu 0000:c5:00.0:          WALKER_ERROR: 0x0
amdgpu 0000:c5:00.0:          PERMISSION_FAULTS: 0x3
amdgpu 0000:c5:00.0:          MAPPING_ERROR: 0x0
amdgpu 0000:c5:00.0:          RW: 0x0
amdgpu 0000:c5:00.0: [gfxhub] page fault (src_id:0 ring:24 vmid:8 pasid:5168)
amdgpu 0000:c5:00.0:  Process loom-serve pid 1085396 thread amd-numa-0 pid 1085409
```
  The fault is a gfxhub permission fault from the SQC (data) client in loom-serve's `amd-numa-0` thread.
- Second crash 10:52:50, **one** agent session (about 46 minutes into continuous load, contexts up to ~25k): the same signature
  (gfxhub page fault, SQC (data) client, PERMISSION_FAULTS 0x3, then IREE DATA_LOSS on gpu.event_wait). So concurrency is not
  required to trigger it; sustained load is.
- After the fault the loom-serve process stays alive: /v1/models still lists the model, but /v1/status shows
  `"registration":"failed"` with `error {"code":15}` and chat requests return `503 {"message":"model is unavailable; inspect
  /v1/status","type":"loom_route_error"}`. Because the process does not exit, a supervisor that restarts on exit never fires;
  we now watch /v1/status and restart on "failed" (times logged in nimo-crashes.log).
- A restart with the same flags loads in about a minute and serves normally until the next fault.
