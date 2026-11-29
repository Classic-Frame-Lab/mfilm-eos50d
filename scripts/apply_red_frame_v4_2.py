#!/usr/bin/env python3
"""V4.2: continuous L-shaped English hint area, preserving high contrast V4.1."""
from pathlib import Path
import subprocess
import sys

root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(Path(__file__).with_name("apply_red_frame_v4_1.py")),str(root)],check=True)
p=root/"ml-dev/filmos/fos_shelf.c"
s=p.read_text()
def replace_one(old,new):
    global s
    assert s.count(old)==1,("Expected a single anchor",old[:90],s.count(old))
    s=s.replace(old,new,1)

# The footer is baked into the original fixed strip y=444..480. Keep this
# plate within that strip to avoid destructive cross-band redraw artifacts.
replace_one(
'''    int x = FOS_W - 24 - need, base = HINTS_Y + 23;
    for (int i = 0; i < n; i++)''',
'''    /* The broad lower leg of the L: fixed footer, no content beneath it.
     * Center all three groups together over the full 720px canvas. */
    fos_fill(cv, 24, HINTS_Y, FOS_W - 48, FOS_H - HINTS_Y, C_PANEL);
    int x = (FOS_W - need) / 2, base = HINTS_Y + 23;
    for (int i = 0; i < n; i++)''')

replace_one(
'''    /* x 24..226, y 317..420: below the shelf canisters, left of film details. */''',
'''    /* Upper leg of the L. The narrow connecting spine (x=24..46)
     * stays outside the ISO/process/exposure chips that start at y=406. */''')
replace_one(
'''    const int x0 = 24, y0 = 315, w = 202, height = 84;
    fos_rrect(cv, x0, y0, w, height, 10, C_PANEL, OPAQUE);''',
'''    const int x0 = 24, y0 = 315, w = 202, height = 84;
    fos_rrect(cv, x0, y0, w, height, 10, C_PANEL, OPAQUE);
    /* This bridge is redrawn in the moving band to the footer boundary. */
    fos_fill(cv, x0, y0 + height - 6, 22, HINTS_Y - (y0 + height - 6), C_PANEL);''')
p.write_text(s)
assert s.count("shelf_side_hints();")==1
assert "int x = (FOS_W - need) / 2" in s
assert "fos_fill(cv, 24, HINTS_Y, FOS_W - 48" in s
print("V4.2 applied: centered bright footer, connected left side hint panel.")
