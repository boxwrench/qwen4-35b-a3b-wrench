#!/usr/bin/env bash
# Qwen4 batch 3: Blender cinematic shot (bl_t3, kit) and Godot explorable pagoda (gd_t3, kit), HIGH effort (the Qwen default for now),
# floor2 + v1 text (S4r), caps as the Inkling clock runs (bl_t3 5400 s, gd_t3 7200 s). Usage: run-qwen4-batch3.sh bl|gd
# bl runs on the server at 18497 (Vulkan1); gd runs on 18498 (Vulkan0).
set -u
cd "$(dirname "$0")/.."
case "${1:-bl}" in
 bl) export Q4_PORT=18497 Q4_UNIT=qwen4-bench Q4_DEVICE=Vulkan1; bash scripts/run-qwen4-bench.sh q4-bl-t3-S4r-high bl_t3 S4r high 5400;;
 gd) export Q4_PORT=18498 Q4_UNIT=qwen4-bench2 Q4_DEVICE=Vulkan0; bash scripts/run-qwen4-bench.sh q4-gd-t3-S4r-high gd_t3 S4r high 7200;;
esac
