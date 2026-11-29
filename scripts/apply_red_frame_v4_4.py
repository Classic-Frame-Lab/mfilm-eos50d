#!/usr/bin/env python3
"""V4.4: V4.3 + opaque true-black full-width footer on the FILM shelf only.

The footer is baked once into the static background (y=444..479).
Keep the left L-shape leg, all six help actions, white text, and animations.
Do not change camera control/film processing/other screens.
"""
from pathlib import Path
import subprocess
import sys

root=Path(sys.argv[1]).resolve()
subprocess.run(
    [sys.executable, str(Path(__file__).with_name("apply_red_frame_v4_3.py")), str(root)],
    check=True,
)

p=root/"ml-dev/filmos/fos_shelf.c"
s=p.read_text()
old="    fos_fill(cv, 24, HINTS_Y, FOS_W - 48, FOS_H - HINTS_Y, C_PANEL);"
new="""    /* Full-width opaque black footer: isolate help text from the scene.
     * This is rendered into the fixed background before help glyphs.
     * Keep the left-hand L leg (drawn separately) and centered hints. */
    fos_fill(cv, 0, HINTS_Y, FOS_W, FOS_H - HINTS_Y, FC(RAMP_GRAY, 0));"""
assert s.count(old)==1,("Expected exactly one V4.3 footer",s.count(old))
assert "int x = (FOS_W - need) / 2, base = HINTS_Y + 23;" in s
assert "fos_fill(cv, x0, y0 + height - 6, 22, HINTS_Y - (y0 + height - 6), C_PANEL);" in s
s=s.replace(old,new,1)
p.write_text(s)
assert "FOS_W, FOS_H - HINTS_Y, FC(RAMP_GRAY, 0)" in s
print("V4.4: opaque black full-width shelf footer, all controls and L side retained.")
