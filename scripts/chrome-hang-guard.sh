#!/usr/bin/env bash
# Harness guard (2026-12-05): headless Chrome with --virtual-time-budget never returns on a page that animates forever,
# and the model's bash calls have no timeout. Kill any such Chrome started from a Qwen work dir after 180 s, so the call
# returns an error instead of stalling the run. Logs every kill. Stops when results/radiance/guard-stop exists.
L=~/models/qwen4-35b-a3b/results/radiance/chrome-guard.log
while [ ! -f ~/models/qwen4-35b-a3b/results/radiance/guard-stop ]; do
  ps -eo pid=,etimes=,args= | awk '$2>180 && /chrome --headless/ && /virtual-time-budget/ && !/--type=/' | while read -r pid et rest; do
    cwd=$(readlink /proc/$pid/cwd 2>/dev/null)
    case "$cwd" in *pi-iso-*) kill "$pid" && echo "[$(date '+%F %T')] killed chrome $pid after ${et}s in $cwd" >> "$L";; esac
  done; sleep 30; done
