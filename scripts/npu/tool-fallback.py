#!/usr/bin/env python3
"""Local fallback for HTR-XDNA2 server 8f966ff (our copy only; suggested upstream fix, 2026-12-07).
In long agent sessions the NPU Qwen sometimes ends a turn with a complete `<function=...>...</function>` block but no
`<tool_call>` wrapper (and no `</think>`), so the server returns finish_reason=stop with no tool_calls and the agent
loop ends. This wraps bare function blocks before parsing, in both the streaming and non-streaming paths.
usage: tool-fallback.py <server/src/qwen4_server.py>   (idempotent)"""
import sys
from pathlib import Path
p = Path(sys.argv[1]); s = p.read_text()
MARK = "# [local tool-fallback]"
if MARK in s:
    print("already patched"); sys.exit(0)
helper = f'''
{MARK} wrap bare <function=...> blocks that arrive without <tool_call> (and without </think>)
import re as _re_fb
def _wrap_bare_function_calls(raw: str) -> str:
    if "<tool_call>" in raw or "<function=" not in raw or "</function>" not in raw:
        return raw
    i = raw.find("<function=")
    head, tail = raw[:i], raw[i:]
    tail = _re_fb.sub(r"<function=", "<tool_call>\\n<function=", tail)
    tail = _re_fb.sub(r"</function>", "</function>\\n</tool_call>", tail)
    if "</think>" not in head:
        head = head + "\\n</think>\\n"
    return head + tail
'''
anchor = "class ChatRequest(BaseModel):"
assert s.count(anchor) == 1
s = s.replace(anchor, helper + "\n\n" + anchor, 1)
old = 'raw_text = payload.get("raw_text", payload["text"])'
n = s.count(old); assert n >= 1, "raw_text line not found"
s = s.replace(old, 'raw_text = _wrap_bare_function_calls(payload.get("raw_text", payload["text"])) if req.tools else payload.get("raw_text", payload["text"])  ' + MARK)
old2 = """parse_assistant_output(
                        payload.get("raw_text", payload["text"]),"""
assert s.count(old2) == 1, "non-streaming site not found"
s = s.replace(old2, """parse_assistant_output(
                        _wrap_bare_function_calls(payload.get("raw_text", payload["text"])) if req.tools else payload.get("raw_text", payload["text"]),""")
p.write_text(s); print(f"patched {n} streaming + 1 non-streaming site")
