#!/usr/bin/env python3
"""Per-reply decode speed from pi session logs (usage.output / durationMs), tagged with how many Qwen sessions were
generating at that moment (from the session logs themselves: overlapping reply windows).
  scripts/concurrency-speed.py <label> [<label> ...]   -> table by concurrency level"""
import glob, json, sys
from datetime import datetime
R = "/home/boxwrench/models/qwen4-35b-a3b/results"
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
reps = []
for lab in sys.argv[1:]:
    for f in glob.glob(f"{R}/pi-iso-{lab}/*/work/sessions/*.jsonl") + glob.glob(f"{R}/runs/{lab}/*/sessions/*.jsonl"):
        for l in open(f):
            r = json.loads(l); m = r.get("message") or {}
            if m.get("role") == "assistant" and m.get("durationMs") and (m.get("usage") or {}).get("output"):
                end = ts(r["timestamp"]); d = m["durationMs"] / 1000; out = m["usage"]["output"]
                if out >= 200 and d > 0: reps.append((lab, end - d, end, out, out / d))
reps = list({(a, round(b, 1)): (a, b, c, o, v) for a, b, c, o, v in reps}.values())
def conc(s, e):
    mid = (s + e) / 2
    return sum(1 for _, s2, e2, _, _ in reps if s2 <= mid <= e2)
rows = {}
for lab, s, e, out, v in reps:
    rows.setdefault(conc(s, e), []).append((out, e - s))
print("sessions generating | replies | output tokens | tok/s per session (token-weighted) | total tok/s")
for k in sorted(rows):
    o = sum(x for x, _ in rows[k]); t = sum(y for _, y in rows[k]); per = o / t
    print(f"{k:19d} | {len(rows[k]):7d} | {o:13d} | {per:34.1f} | {per * k:.1f}")
