#!/usr/bin/env python3
"""Concurrency and speed probe for Qwen4-35B-A3B Ciru Ultra on Nimo (loom-serve, Strix Halo), through the tunnel.
  nimo-concurrency.py <out.json> [levels=1,2,4]
For each level N, N streaming chat requests run at once (same ~3k-token coding prompt with a per-stream nonce so the
prefix cache cannot share work beyond the system part, max_tokens 1200, reasoning low). Records per-stream time to first
token, decode tok/s (from the stream's own token count over time after the first token), aggregate tok/s, errors, and
whether the server still answers afterwards. Also one long-prompt prefill probe (~24k tokens, max_tokens 16).
Stops escalating at the first level with an error or a dead server."""
import json, sys, threading, time, urllib.request

URL = "http://127.0.0.1:18080/v1/chat/completions"; MID = "Qwen4-35B-A3B-CiruHaloUltra"
out = sys.argv[1]; levels = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1,2,4").split(",")]
BASE = ("You are reviewing a three.js scene module. " + "The renderer, camera, lights, materials and an animation loop are set up in a typical way; "
        "consider performance, determinism and memory use. " * 120)

def alive():
    try:
        return MID in urllib.request.urlopen("http://127.0.0.1:18080/v1/models", timeout=10).read().decode()
    except Exception:
        return False

def stream(i, prompt, max_tokens, res):
    body = json.dumps({"model": MID, "stream": True, "max_tokens": max_tokens, "reasoning_effort": "low",
                       "stream_options": {"include_usage": True},
                       "messages": [{"role": "user", "content": f"[stream {i} nonce {time.time_ns()}] " + prompt +
                                     "\nWrite a detailed numbered review with code snippets."}]}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    t0 = time.time(); first = None; n = 0; usage = None; err = None
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            for raw in r:
                line = raw.decode(errors="replace").strip()
                if not line.startswith("data:") or line == "data: [DONE]": continue
                d = json.loads(line[5:])
                if d.get("usage"): usage = d["usage"]
                for c in d.get("choices", []):
                    delta = c.get("delta") or {}
                    if delta.get("content") or delta.get("reasoning_content") or delta.get("reasoning"):
                        n += 1; first = first or time.time()
    except Exception as e:
        err = repr(e)[:300]
    t1 = time.time()
    toks = (usage or {}).get("completion_tokens") or n
    res[i] = {"ttft_s": round(first - t0, 2) if first else None, "wall_s": round(t1 - t0, 2), "completion_tokens": toks,
              "prompt_tokens": (usage or {}).get("prompt_tokens"), "decode_tok_s": round(toks / (t1 - first), 1) if first and t1 > first else None,
              "error": err}

report = {"model": MID, "server": "loom-serve (hrx-loom 0.3.0) on Nimo, AMD Ryzen AI Max+ 395 / Radeon 8060S (gfx1151)",
          "started": time.strftime("%Y-%m-%d %H:%M:%S"), "levels": []}
for N in levels:
    if not alive(): report["stopped"] = f"server not answering before level {N}"; break
    res = {}; th = [threading.Thread(target=stream, args=(i, BASE, 1200, res)) for i in range(N)]
    t0 = time.time(); [t.start() for t in th]; [t.join() for t in th]; wall = time.time() - t0
    tot = sum(r["completion_tokens"] or 0 for r in res.values())
    lvl = {"concurrency": N, "wall_s": round(wall, 1), "aggregate_tok_s": round(tot / wall, 1), "streams": [res[i] for i in range(N)],
           "server_alive_after": alive()}
    report["levels"].append(lvl); print(json.dumps({k: v for k, v in lvl.items() if k != "streams"}), flush=True)
    json.dump(report, open(out, "w"), indent=1)
    if any(r["error"] for r in res.values()) or not lvl["server_alive_after"]:
        report["stopped"] = f"errors or dead server at concurrency {N}"; break
if alive():
    res = {}; stream(0, BASE * 8, 16, res); report["prefill_probe"] = res[0]
    pt, tt = res[0].get("prompt_tokens"), res[0].get("ttft_s")
    if pt and tt: report["prefill_probe"]["prefill_tok_s"] = round(pt / tt, 1)
    print("prefill", json.dumps(report["prefill_probe"]), flush=True)
report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(report, open(out, "w"), indent=1)
