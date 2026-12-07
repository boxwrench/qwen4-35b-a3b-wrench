#!/usr/bin/env python3
"""Scrub a published meme homage page so it never names the original (owner rule): drop HTML, block and line comments
(Qwen's comments often name the clip, the character or its file), and give the page a neutral <title>. Code is untouched.
usage: scrub_page.py <index.html>...   (rewrites in place; prints any remaining suspicious words)"""
import re, sys
from pathlib import Path
SUSPECT = re.compile(r"[\w-]+\.(gif|mp4|webm)\b|pikachu|shaq|picard|whiplash|macbook|apple|leonardo|dicaprio|spider-?man|roll.?safe|"
                     r"travolta|shrek|\bfry\b|futurama|glover|harold|kermit|elmo|doge|shiba|deal with it", re.I)
def scrub(h):
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    h = re.sub(r"<title>.*?</title>", "<title>Qwen4-35B-A3B · 3D loop</title>", h, flags=re.S | re.I)
    def js(m):
        code = re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S)
        code = re.sub(r"(?m)^[ \t]*//.*\n?", "", code)                 # whole-line comments
        code = re.sub(r"(?m)([;{}),\]])[ \t]*//.*$", r"\1", code)      # trailing comments after code (URLs have ':' before //)
        return m.group(1) + code + m.group(3)
    return re.sub(r"(<script\b[^>]*>)(.*?)(</script>)", js, h, flags=re.S | re.I)
if __name__ == "__main__":
    for f in sys.argv[1:]:
        p = Path(f); h = scrub(p.read_text()); p.write_text(h)
        left = sorted({m.group(0) for m in SUSPECT.finditer(h)} - {"DEAL WITH IT"})
        if left: print(p.parent.name, "still mentions:", left)
