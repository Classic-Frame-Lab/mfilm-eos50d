#!/usr/bin/env python3
"""V4.3: one-pass legibility upgrade for the M-Film 0.2.1 English UI.
Builds on V4.2. No changes to film simulation, camera control or autoexec.
"""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(Path(__file__).with_name("apply_red_frame_v4_2.py")),str(root)],check=True)
def modify(rel,actions):
    p=root/rel
    s=p.read_text()
    for old,new in actions:
        n=s.count(old)
        if n!=1: raise RuntimeError(f"{rel}: expected one match, got {n}: {old[:95]!r}")
        s=s.replace(old,new,1)
    p.write_text(s)

# All non-primary English labels on ordinary film OS screens gain luminance,
# while the bright primary text and amber active selections stay unchanged.
modify("ml-dev/filmos/fos_ui.h",[
 ("#define C_TEXT2     FC(RAMP_GRAY, 170)","#define C_TEXT2     FC(RAMP_GRAY, 220)"),
 ("#define C_TEXT3     FC(RAMP_GRAY, 112)","#define C_TEXT3     FC(RAMP_GRAY, 180)"),
])
# Darkroom uses a separate named palette; adjust without changing colours,
# colour transforms, or settings.
modify("ml-dev/filmos/fos_dark.c",[
 ("#define SL_TEXT2        SL(160)","#define SL_TEXT2        SL(205)"),
 ("#define SL_TEXT3        SL(104)","#define SL_TEXT3        SL(168)"),
])
# Increase bottom hints only if the measured full set fits. Use a font fallback,
# rather than clipping settings/darkroom controls on narrower lists.
modify("ml-dev/filmos/fos_ui.c",[
 ('''    int need = 0;
    for (int i = 0; i < n; i++)
        need += keycap_w(h[i].key) + 8 + fos_text_w(&fos_font_sm, h[i].label, 0);
    int gap = 22, room = FOS_W - 48 - need;''',
  '''    const struct fos_font *hint_font = &fos_font_md;
    int need = 0;
    for (int i = 0; i < n; i++)
        need += keycap_w(h[i].key) + 8 + fos_text_w(hint_font, h[i].label, 0);
    if (need + (n > 1 ? 8 * (n - 1) : 0) > FOS_W - 48)
    {
        hint_font = &fos_font_sm;
        need = 0;
        for (int i = 0; i < n; i++)
            need += keycap_w(h[i].key) + 8 + fos_text_w(hint_font, h[i].label, 0);
    }
    int gap = 22, room = FOS_W - 48 - need;'''),
 ('''x += fos_text(cv, &fos_font_sm, x, base - 1, h[i].label, C_TEXT3, OPAQUE, 0) + gap;''',
  '''x += fos_text(cv, hint_font, x, base - 1, h[i].label, C_TEXT2, OPAQUE, 0) + gap;''')
])

# Shoot-screen plate: labels, under/over meter and button instructions.
# Only UI text and static tick contrast are changed; not the exposure values,
# metering / brightness logic, seven-segment numbers or warning colours.
p=root/"ml-dev/filmos/fos_hud.c"
s=p.read_text()
start=s.index("void fos_hud_plate_rows(")
end=s.index("/* the plate off:",start)
head,body,tail=s[:start],s[start:end],s[end:]
def replace_plate(old,new):
    global body
    n=body.count(old)
    if n!=1: raise RuntimeError(f"HUD plate expected once, got {n}: {old[:95]!r}")
    body=body.replace(old,new,1)

replace_plate('''int nx = 28 + text_gray(&fos_font_sm, 28, 40, "M" "\\x80" "FILM", 46, 40);''',
'''int nx = 28 + text_gray(&fos_font_md, 28, 40, "M" "\\x80" "FILM", 92, 0);''')
replace_plate('''text_gray(&fos_font_xs, nx + 48, 39, b, h->batt <= 10 ? 80 : 46, 16);''',
'''text_gray(&fos_font_sm, nx + 48, 39, b, h->batt <= 10 ? 95 : 88, 0);''')
replace_plate('''text_gray(&fos_font_sm, W - 28 - w, 74, b, 55, 24);''',
'''text_gray(&fos_font_sm, W - 28 - w, 74, b, 90, 24);''')
replace_plate('''text_gray(&fos_font_xs, col[i], 132, names[i], 40, 48);''',
'''text_gray(&fos_font_sm, col[i], 132, names[i], 92, 16);''')
replace_plate('''text_gray(&fos_font_md, col[1], ty + 62, "f", h->lit ? 70 : 30, 0);''',
'''text_gray(&fos_font_lg, col[1], ty + 62, "f", h->lit ? 96 : 65, 0);''')
replace_plate('''text_gray(&fos_font_md, col[2] + fw + 4, ty + 62, b, 55, 0);''',
'''text_gray(&fos_font_lg, col[2] + fw + 4, ty + 62, b, 92, 0);''')
replace_plate('''fill(mx0, my, mx1 - mx0, 1, p->gray[30]);''',
'''fill(mx0, my, mx1 - mx0, 2, p->gray[66]);''')
replace_plate('''p->gray[t == 0 ? 70 : big ? 45 : 25]''',
'''p->gray[t == 0 ? 95 : big ? 75 : 58]''')
replace_plate('''int tw = fos_text_w(&fos_font_xs, b, 0);
            text_gray(&fos_font_xs, x - tw / 2, my + 30, b, 40, 0);''',
'''int tw = fos_text_w(&fos_font_sm, b, 0);
            text_gray(&fos_font_sm, x - tw / 2, my + 30, b, 88, 0);''')
replace_plate('''text_gray(&fos_font_xs, mx0 - 70, my + 5, "UNDER", 30, 24);''',
'''text_gray(&fos_font_sm, mx0 - 86, my + 5, "UNDER", 88, 0);''')
replace_plate('''text_gray(&fos_font_xs, mx1 + 16, my + 5, "OVER", 30, 24);''',
'''text_gray(&fos_font_sm, mx1 + 16, my + 5, "OVER", 88, 0);''')
replace_plate('''int hw = fos_text_w(&fos_font_xs, hint, 24);
    text_gray(&fos_font_xs, W - 28 - hw, H - 22, hint, 36, 24);''',
'''int hw = fos_text_w(&fos_font_sm, hint, 0);
    text_gray(&fos_font_sm, W - 28 - hw, H - 22, hint, 90, 0);''')
p.write_text(head+body+tail)
assert "int hw = fos_text_w(&fos_font_sm, hint, 0)" in body
print("V4.3 complete: common UI contrast, darkroom, dynamic hints, DSLR HUD legibility.")
