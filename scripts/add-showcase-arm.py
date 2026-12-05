#!/usr/bin/env python3
"""Add the `showcase` arm to the Inkling harness run_pi.sh (idempotent). Run only when no run_pi.sh is executing."""
import sys
from pathlib import Path
p = Path.home() / "models/inkling-2-mini-3d-coder/bench-suite-local/run_pi.sh"; s = p.read_text()
if "    showcase) cap=" in s: print("showcase arm already present"); sys.exit(0)
s = s.replace("    btc) cap=7200;;\n", "    btc) cap=7200;;\n    showcase) cap=7200;;\n", 1)
anchor = '    # btc: "A year of Bitcoin"'
arm = r'''    # showcase: one arm of the ERNIE suite's showcase set (SC_ARM=orrery|game|...): environment note and brief verbatim
    # from SC_DIR (run_showcase.sh, tasks/<arm>.md); graded afterwards by SC_DIR/hidden/check_<arm>.py, kept outside the work folder
    showcase) SC_DIR="${SC_DIR:-$HOME/models/reference/showcase}"
         if [ -z "${SC_ARM:-}" ] || [ ! -f "$SC_DIR/tasks/$SC_ARM.md" ]; then log "showcase: SC_ARM missing or no brief for ${SC_ARM:-<unset>}"; return 1; fi
         sc_env=$(python3 -c 'import re,sys; t=open(sys.argv[1]).read(); m=re.search(r"ENV_NOTE=\"(.*?)\"\n", t, re.S); print(m.group(1).replace("\\\n","").replace("\\$","$"))' "$SC_DIR/run_showcase.sh")
         prompt="$sc_env"$'\n\n'"$(cat "$SC_DIR/tasks/$SC_ARM.md")"; bash "$SC_DIR/setup_arm.sh" "$SC_ARM" "$d" >/dev/null;;
'''
assert anchor in s; s = s.replace(anchor, arm + anchor, 1)
chk = '''    showcase) "$HOME/.venvs/bench/bin/python" "${SC_DIR:-$HOME/models/reference/showcase}/hidden/check_${SC_ARM}.py" "$1" > "$1/showcase_checker.log" 2>&1
      log "   showcase checker ($SC_ARM): $(grep -E '^passed' "$1/showcase_checker.log" | tail -1)";;
'''
a2 = '    btc) python3 "$ROOT/bench-suite-local/wtf/check_btc.py"'
assert a2 in s; s = s.replace(a2, chk + a2, 1)
tmp = p.with_suffix(".sh.new"); tmp.write_text(s); tmp.chmod(0o755); tmp.replace(p); print("showcase arm added")
