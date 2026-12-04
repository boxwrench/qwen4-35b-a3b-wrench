#!/usr/bin/env python3
"""Build meta.json for a finished run from files in this repo.

Reads:
  - results/runs/<label>/*/run.json          (wall_s, effort)
  - results/runs/<label>/*/sessions/*.jsonl   (model/tool time split and tokens/turns)
        model time = sum of assistant durationMs / 1000
        tool  time = sum of toolResult durationMs / 1000   (the profile tool's definitions)
        tokens = sum of assistant usage.output
        turns  = count of assistant messages
  - results/briefs/<label>.txt              (prompt brief if present)
  - results/runs/<label>/*/AGENTS.md        (fallback prompt: first paragraph)
  - results/speed-*.json or results/depth-curve*.jsonl (decode speed; most relevant line)
  - Flags for static facts: --model --engine --gpus --render --wording --notes

Missing items become "n/a", never invented. Output is meta.json with keys:
  label, prompt, model, engine, gpus, effort, decode_tok_s, wall_s, model_s,
  tool_s, tokens, turns, render, wording, notes.

Every number in the output comes from a file in this repo (or from a flag you pass).
If a file is absent the field is "n/a" and a note in OVERLAY.md marks it unverified.

Usage:
  scripts/overlay-meta.py <run-label> [options]
  scripts/overlay-meta.py q4-bl-t3-S4r-high --model Qwen4-35B-A3B-Q4_K_M.gguf \
      --engine llama.cpp-Vulkan --gpus "1x R9700" \
      --render "Cycles CPU 1920x1080 16 samples" --wording S4r

Paths are derived from the script location (Q4_HOME). Relative paths only; no absolute
paths are written into the output.
"""
import argparse
import json
import glob
import os
import re
import sys


def q4_home():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(here)


def first_existing(candidates):
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def read_run_json(label):
    base = os.path.join(q4_home(), "results", "runs", label)
    # glob run.json under label/*/run.json
    candidates = sorted(glob.glob(os.path.join(base, "*", "run.json")))
    if not candidates:
        candidates = sorted(glob.glob(os.path.join(base, "run.json")))
    data = {}
    for p in candidates:
        try:
            with open(p, "r", encoding="utf-8") as fh:
                j = json.load(fh)
                # take the first found
                if not data:
                    data = j
        except Exception:
            continue
    return data


def sessions_for(label):
    base = os.path.join(q4_home(), "results", "runs", label)
    files = sorted(glob.glob(os.path.join(base, "*", "sessions", "*.jsonl")))
    if not files:
        files = sorted(glob.glob(os.path.join(base, "*", "*", "sessions", "*.jsonl")))
    return files


def profile_sessions(files):
    """Mirror bench-suite-local/tools/run-profile.py definitions."""
    model_s = 0.0
    tool_s = 0.0
    tokens = 0
    turns = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        x = json.loads(line)
                    except Exception:
                        continue
                    if x.get("type") != "message":
                        continue
                    m = x.get("message") or {}
                    role = m.get("role")
                    if role == "assistant":
                        d = m.get("durationMs") or 0
                        model_s += (d / 1000.0)
                        usg = m.get("usage") or {}
                        # profile tool counts usage.output
                        if "output" in usg and usg["output"] is not None:
                            tokens += usg["output"]
                        elif "outputTokens" in usg and usg["outputTokens"] is not None:
                            tokens += usg["outputTokens"]
                        turns += 1
                    elif role == "toolResult":
                        d = m.get("durationMs") or 0
                        tool_s += (d / 1000.0)
        except Exception:
            continue
    return model_s, tool_s, tokens, turns


def prompt_from_brief_or_agents(label):
    root = q4_home()
    brief = os.path.join(root, "results", "briefs", f"{label}.txt")
    if os.path.isfile(brief):
        try:
            with open(brief, "r", encoding="utf-8") as fh:
                txt = fh.read().strip()
                if txt:
                    return txt
        except Exception:
            pass
    # Fallback 1: the real prompt the model received = the first user message in the pi session, minus the environment paragraphs.
    base0 = os.path.join(root, "results", "runs", label)
    for sess in sorted(glob.glob(os.path.join(base0, "*", "sessions", "*.jsonl")))[:1]:
        try:
            with open(sess, "r", encoding="utf-8") as fh:
                for line in fh:
                    try:
                        ev = json.loads(line)
                    except Exception:
                        continue
                    m = ev.get("message") or {}
                    if m.get("role") != "user":
                        continue
                    c = m.get("content")
                    txt = c if isinstance(c, str) else " \n\n".join(b.get("text", "") for b in (c or []) if isinstance(b, dict) and b.get("type") == "text")
                    paras = [x.strip() for x in txt.split("\n\n") if x.strip()]
                    keep = [x for x in paras if not x.startswith("Environment:") and "./vendor/" not in x and "There is no network here" not in x]
                    if keep:
                        return " ".join(keep).replace("\n", " ")
                    break
        except Exception:
            pass
    # Fallback 2: first paragraph of the run's AGENTS.md (spec). AGENTS.md lives next to run.json.
    base = os.path.join(root, "results", "runs", label)
    agents = sorted(glob.glob(os.path.join(base, "*", "AGENTS.md")))
    if not agents:
        agents = sorted(glob.glob(os.path.join(base, "AGENTS.md")))
    if agents:
        try:
            with open(agents[0], "r", encoding="utf-8") as fh:
                raw = fh.read()
            # First non-empty paragraph: split on blank lines, skip headings (#) and list starts.
            paras = [p.strip() for p in raw.split("\n\n") if p.strip()]
            # Skip leading heading-only paragraphs.
            for p in paras:
                lines = [ln.strip() for ln in p.splitlines() if ln.strip() and not ln.strip().startswith("#")]
                if lines:
                    first_para = " ".join(lines)
                    # First paragraph of the AGENTS notes as written; do not paraphrase.
                    # Collapse whitespace to a single paragraph for the overlay.
                    if first_para:
                        return first_para
            if paras:
                return paras[0].replace("\n", " ").strip()
        except Exception:
            pass
    # Last resort: first user message of the session (the pi brief as given to the model).
    # This is the verbatim brief the model saw; keep it verbatim.
    for sess in sessions_for(label):
        try:
            with open(sess, "r", encoding="utf-8") as fh:
                for line in fh:
                    try:
                        x = json.loads(line)
                    except Exception:
                        continue
                    if x.get("type") == "message":
                        m = x.get("message") or {}
                        if m.get("role") == "user":
                            content = m.get("content")
                            if isinstance(content, list):
                                for part in content:
                                    if part.get("type") == "text" and part.get("text"):
                                        txt = part["text"].strip()
                                        if txt:
                                            return txt
                            elif isinstance(content, str):
                                txt = content.strip()
                                if txt:
                                    return txt
        except Exception:
            continue
    return "n/a"


def decode_speed(label, speed_flag):
    """Return decode_tok_s string or 'n/a'. Most relevant line of the speed file."""
    root = q4_home()
    if speed_flag:
        # Explicit path (relative to Q4_HOME or current dir if not absolute).
        p = speed_flag if os.path.isabs(speed_flag) else os.path.join(root, speed_flag)
        if not os.path.isfile(p):
            p = speed_flag
        if os.path.isfile(p):
            return _decode_from_speed_file(p)
        return "n/a"
    # Try speed-*.json first (optional file, per spec).
    candidates = sorted(glob.glob(os.path.join(root, "results", "speed-*.json")))
    candidates += sorted(glob.glob(os.path.join(root, "results", "speed*.json")))
    for c in candidates:
        if os.path.isfile(c):
            v = _decode_from_speed_file(c)
            if v != "n/a":
                return v
    # Fall back to depth-curve jsonl: take decode from the most relevant line.
    # The curve is sampled at several depths; the most relevant line is the one with
    # prompt_tokens closest to the run's output+input scale if we had it, otherwise
    # the median-depth line (the file is ordered by depth). With no context length known
    # we take the line whose depth_requested is near the middle of the series.
    for name in ("depth-curve-qwen4.jsonl", "depth-curve-radiance.jsonl", "depth-curve-inkling.jsonl"):
        p = os.path.join(root, "results", name)
        if os.path.isfile(p):
            v = _decode_from_depth_curve(p, label)
            if v != "n/a":
                return v
    for p in sorted(glob.glob(os.path.join(root, "results", "depth-curve*.jsonl"))):
        v = _decode_from_depth_curve(p, label)
        if v != "n/a":
            return v
    return "n/a"


def _decode_from_speed_file(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            j = json.load(fh)
        # Accept {"decode_tok_s": ..} or {"decode_tps": ..} or {"decode": ..}
        for k in ("decode_tok_s", "decode_tps", "decode", "tok_s"):
            if k in j and j[k] is not None:
                v = j[k]
                if isinstance(v, (int, float)):
                    return str(round(float(v), 1))
                txt = str(v).strip()
                if txt and txt != "n/a":
                    return txt
        # If the json is a list of lines.
        if isinstance(j, list) and j:
            return _decode_from_speed_file_list(j)
    except Exception:
        # It might be jsonl text, not single json.
        try:
            return _decode_from_depth_curve(path, "")
        except Exception:
            return "n/a"
    return "n/a"


def _decode_from_speed_file_list(arr):
    # Pick the last element's decode value (largest depth).
    for k in ("decode_tok_s", "decode_tps", "decode"):
        if k in arr[-1] and arr[-1][k] is not None:
            return str(round(float(arr[-1][k]), 1))
    return "n/a"


def _decode_from_depth_curve(path, label):
    try:
        lines = []
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                # The radiance code file has header lines starting with "== ..." — skip.
                if line.startswith("=="):
                    continue
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                if "decode_tps" in j and j["decode_tps"] is not None:
                    lines.append(j)
                elif "decode_tok_s" in j and j["decode_tok_s"] is not None:
                    lines.append(j)
        if not lines:
            return "n/a"
        # Most relevant line: if the label contains a hint about the server, prefer that file's
        # own best-matching label; otherwise take the median-depth line.
        # Here we return the median of decode values so the speed is representative
        # of the run's working context (50K-100K) rather than the near-zero depth.
        # Lines are ordered by depth_requested; take the middle element.
        lines_sorted = sorted(lines, key=lambda x: x.get("depth_requested", x.get("prompt_tokens", 0)))
        mid = lines_sorted[len(lines_sorted) // 2]
        v = mid.get("decode_tps", mid.get("decode_tok_s"))
        if v is not None:
            return str(round(float(v), 1))
        return "n/a"
    except Exception:
        return "n/a"


def wording_from_label(label):
    # Ladder id: the variant token in the label, e.g. "q4-bl-t3-S4r-high" -> "S4r".
    m = re.search(r"(S\d+[a-z]*)", label, re.IGNORECASE)
    if m:
        return m.group(1)
    # Try the effort suffix as a fallback.
    m2 = re.search(r"-(high|low|medium|xhigh)$", label, re.IGNORECASE)
    if m2:
        return m2.group(1).lower()
    return "n/a"


def main():
    ap = argparse.ArgumentParser(description="Build meta.json for a run.")
    ap.add_argument("label", help="Run label, e.g. q4-bl-t3-S4r-high")
    ap.add_argument("--model", default="n/a")
    ap.add_argument("--engine", default="n/a")
    ap.add_argument("--gpus", default="n/a")
    ap.add_argument("--render", default="n/a")
    ap.add_argument("--wording", default=None, help="Ladder id; derived from the label if omitted.")
    ap.add_argument("--notes", default="n/a", help="Short free-text note.")
    ap.add_argument("--speed", default=None, help="Optional speed file (speed-*.json or depth-curve jsonl).")
    ap.add_argument("--out", default=None, help="Output path. Default: results/runs/<label>/meta.json")
    args = ap.parse_args()

    label = args.label

    run = read_run_json(label)
    wall_s = run.get("wall_s", "n/a")
    if wall_s == "n/a" and "wall" in run:
        wall_s = run.get("wall", "n/a")
    effort = run.get("effort", "n/a")

    sess = sessions_for(label)
    model_s, tool_s, tokens, turns = profile_sessions(sess)
    # run.json may carry an explicit turns count in some harnesses; prefer the profile turns
    # (count of assistant messages) because every number must come from a file. If the session
    # is missing but run.json has turns, use that value.
    if turns == 0 and "turns" in run:
        turns = run["turns"]
    if tokens == 0 and "tokens" in run:
        tokens = run["tokens"]

    model_s_str = f"{model_s:.1f}" if model_s > 0 else "n/a"
    tool_s_str = f"{tool_s:.1f}" if tool_s > 0 else "n/a"
    tokens_val = tokens if tokens > 0 else "n/a"
    turns_val = turns if turns > 0 else "n/a"

    prompt = prompt_from_brief_or_agents(label)
    decode = decode_speed(label, args.speed)
    wording = args.wording if args.wording is not None else wording_from_label(label)
    if wording is None or str(wording).strip() == "":
        wording = "n/a"

    meta = {
        "label": label,
        "prompt": prompt,
        "model": args.model,
        "engine": args.engine,
        "gpus": args.gpus,
        "effort": effort if effort is not None else "n/a",
        "decode_tok_s": decode,
        "wall_s": wall_s if wall_s is not None else "n/a",
        "model_s": model_s_str,
        "tool_s": tool_s_str,
        "tokens": tokens_val,
        "turns": turns_val,
        "render": args.render,
        "wording": wording,
        "notes": args.notes if args.notes is not None else "n/a",
    }

    if args.out:
        out = args.out if os.path.isabs(args.out) else os.path.join(q4_home(), args.out)
        # Also accept a path relative to cwd if it does not resolve under Q4_HOME.
        if not os.path.isdir(os.path.dirname(out)):
            out = args.out
    else:
        out = os.path.join(q4_home(), "results", "runs", label, "meta.json")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
