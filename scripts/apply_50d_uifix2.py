#!/usr/bin/env python3
"""EOS 50D V4.8 UI-Fix2: safely compact the shifted lower-left hint plate.

Retain the V4.8 + UI-Fix1 HUD icons and adaptive shelf text. UI-Fix1's
expanded side panel touched the ISO chips at y=406. Keep the plate entirely
above that row, with compressed keycap spacing.
"""
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_50d_uifix1.py")), str(root)], check=True)
path = root / "ml-dev/filmos/fos_shelf.c"
s = path.read_text()

def replace(old, new):
    global s
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"expected one V4.8 UI-Fix1 anchor, found {n}: {old!r}")
    s = s.replace(old, new, 1)

# The original V4.8 plate ended at 399, seven pixels above ISO chip y=406.
# Lower its start by 10px, but keep the end exactly y=399.
replace("const int x0 = 24, y0 = 329, w = 202, height = 94;",
        "const int x0 = 24, y0 = 325, w = 202, height = 74;")
replace("int x = x0 + 12, base = y0 + 23 + i * 26;",
        "int x = x0 + 12, base = y0 + 17 + i * 23;")
assert 325 + 74 < 406, "side hint panel would overlap the ISO/process chips"
path.write_text(s)
print("Applied EOS 50D V4.8 UI-Fix2: compact side plate stays clear of ISO chips.")
