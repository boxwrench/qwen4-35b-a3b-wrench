#!/usr/bin/env python3
"""Compare pi agent sessions (e.g. the same meme brief on two serving builds).

usage: compare-pi-sessions.py LABEL=SESSION.jsonl [LABEL=SESSION.jsonl ...]

Per session: model id, wall time (first user message to last assistant message), model turns, tool calls,
compare.py rounds, output tokens, generation time (sum of per-turn durations) and output tokens per second of
generation time. Tokens come from the server's usage fields as pi recorded them.
"""
import json, sys

def stats(path):
    model, turns, tools, compares, out_tok, gen_ms, errors = None, 0, 0, 0, 0, 0, 0
    t_user = t_last = None
    for ln in open(path):
        d = json.loads(ln)
        if d.get("type") != "message":
            continue
        m = d["message"]; r = m.get("role")
        if r == "user" and t_user is None:
            t_user = m.get("timestamp")
        if r == "assistant":
            if m.get("stopReason") == "error":
                errors += 1; continue
            turns += 1; model = m.get("model", model); t_last = m.get("timestamp", t_last)
            u = m.get("usage") or {}; out_tok += u.get("output", 0); gen_ms += m.get("durationMs") or 0
            for c in m.get("content", []):
                if c.get("type") == "toolCall":
                    tools += 1
                    if "compare.py" in json.dumps(c.get("arguments", "")):
                        compares += 1
    wall = (t_last - t_user) / 1000 if t_user and t_last else None
    return dict(model=model, wall_min=round(wall / 60, 1) if wall else None, turns=turns, tool_calls=tools,
                compare_rounds=compares, output_tokens=out_tok, gen_min=round(gen_ms / 60000, 1),
                out_tok_per_s=round(out_tok / (gen_ms / 1000), 1) if gen_ms else None, errors=errors)

if __name__ == "__main__":
    rows = [(a.split("=", 1)[0], stats(a.split("=", 1)[1])) for a in sys.argv[1:]]
    keys = list(rows[0][1])
    print("| run | " + " | ".join(keys) + " |"); print("|---" * (len(keys) + 1) + "|")
    for lbl, s in rows:
        print(f"| {lbl} | " + " | ".join(str(s[k]) for k in keys) + " |")
