#!/usr/bin/env bash
# Nimo loom-serve watchdog (2026-12-06). loom-serve hit amdgpu page faults (IREE DATA_LOSS on gpu.event_wait) at 08:55 and
# 10:52 under sustained agent load; after a fault the process stays alive with the model's registration "failed", so its
# systemd unit never restarts. Every 30 s this checks /v1/status through the q4-nimo-tunnel; on "registration":"failed" it
# restarts the qwen-ultra user unit on Nimo, waits for ready, and logs the crash time for the model author's telemetry.
LOG=$HOME/models/qwen4-35b-a3b/results/telemetry/nimo-crashes.log; mkdir -p "$(dirname "$LOG")"
while true; do
  s=$(curl -s -m10 http://127.0.0.1:18080/v1/status)
  if echo "$s" | grep -q '"registration":"failed"'; then
    k=$(timeout 20 ssh -o BatchMode=yes nimo 'journalctl -k --since "-3min" --no-pager | grep -m1 "amdgpu.*page fault"' 2>/dev/null)
    echo "$(date '+%F %T') registration failed; kernel: ${k:-none}; restarting qwen-ultra" >> "$LOG"
    timeout 30 ssh -o BatchMode=yes nimo 'systemctl --user restart qwen-ultra' >> "$LOG" 2>&1
    for i in $(seq 1 40); do sleep 15; curl -s -m10 http://127.0.0.1:18080/v1/status | grep -q '"registration":"ready"' && break; done
    echo "$(date '+%F %T') status after restart: $(curl -s -m10 http://127.0.0.1:18080/v1/status | grep -o '"registration":"[a-z]*"' | head -1)" >> "$LOG"
  fi
  sleep 30
done
