#!/usr/bin/env python3
"""V4.1: high-contrast English UI for EOS 50D real LCD, based on V4."""
from pathlib import Path
import subprocess
import sys

root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(Path(__file__).with_name("apply_red_frame_v4.py")),str(root)],check=True)

shelf=root/"ml-dev/filmos/fos_shelf.c"
s=shelf.read_text()
def one(old,new):
    global s
    assert s.count(old)==1,("shelf anchor",old[:100],s.count(old))
    s=s.replace(old,new,1)

# Maintain selected tab in warm amber; nonselected tabs receive bright white.
one("g == group ? C_ACCENT : C_TEXT3, alpha, tracking","g == group ? C_ACCENT : C_TEXT, alpha, tracking")
# Unlike shared ui_keycap(), shelf-only keycap text and arrows are high contrast.
marker="static int shelf_hint_key_width(const char *key)"
assert s.count(marker)==1
helper='''static int shelf_keycap_bright(int x, int base, const char *key)
{
    int w;
    if (key[0] == '<' || key[0] == '^')
    {
        w = key[1] ? 34 : 22;
        fos_rrect_line(cv, x, base - 15, w, 20, 6, 1, FC(RAMP_GRAY, 175), OPAQUE);
        int vert = key[0] == '^';
        fos_tri(cv, x + 11, base - 5, 7, vert ? 3 : 2, C_TEXT, OPAQUE);
        if (key[1]) fos_tri(cv, x + 23, base - 5, 7, vert ? 1 : 0, C_TEXT, OPAQUE);
        return w;
    }
    w = fos_text_w(&fos_font_xs, key, 16) + 14;
    fos_rrect_line(cv, x, base - 15, w, 20, 6, 1, FC(RAMP_GRAY, 175), OPAQUE);
    fos_text(cv, &fos_font_xs, x + 7, base - 1, key, C_TEXT, OPAQUE, 16);
    return w;
}

'''
s=s.replace(marker,helper+marker,1)
assert s.count("ui_keycap(x, base, h[i].key)")==2
s=s.replace("ui_keycap(x, base, h[i].key)","shelf_keycap_bright(x, base, h[i].key)")
one("h[i].label, C_TEXT2, OPAQUE, 0) + gap","h[i].label, C_TEXT, OPAQUE, 0) + gap")
one("h[i].label, C_TEXT2, OPAQUE, 0, x0 + w - 10 - x)","h[i].label, C_TEXT, OPAQUE, 0, x0 + w - 10 - x)")
shelf.write_text(s)

ui=root/"ml-dev/filmos/fos_ui.c"
s=ui.read_text()
# Change only V4 FILM screen, not other screens.
old='''        int x = 42 + fos_text(cv, name_font, 42, y, FOS_NAME, C_TEXT2, OPAQUE, name_tracking);
        fos_fill(cv, x + 12, 12, 1, 14, C_LINE);
        fos_text(cv, name_font, x + 25, y, title, C_TEXT3, OPAQUE, name_tracking);'''
new='''        int x = 42 + fos_text(cv, name_font, 42, y, FOS_NAME, C_TEXT, OPAQUE, name_tracking);
        fos_fill(cv, x + 12, 12, 1, 14, C_LINE);
        fos_text(cv, name_font, x + 25, y, title, C_TEXT, OPAQUE, name_tracking);'''
assert s.count(old)==1
s=s.replace(old,new,1)
old='''        fos_text(cv, roll_font, rx - w - 6, y - 1, buf, C_TEXT2, OPAQUE, roll_tracking);'''
new='''        fos_text(cv, roll_font, rx - w - 6, y - 1, buf, film_status ? C_TEXT : C_TEXT2, OPAQUE, roll_tracking);'''
assert s.count(old)==1
s=s.replace(old,new,1)
ui.write_text(s)
print("V4.1 high contrast: film status, shelf tabs, left and bottom hints, keycaps.")
