#!/usr/bin/env python3
"""V4.8: FULL 36-exposure ROLL ring plus larger LAST FRAMES numbers.
Central large shot counter is deliberately unchanged from V4.7.
"""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(Path(__file__).with_name("apply_red_frame_v4_7.py")),str(root)],check=True)
p=root/"ml-dev/filmos/fos_pages.c"
s=p.read_text()
def one(old,new):
    global s
    assert s.count(old)==1,(old[:115],s.count(old))
    s=s.replace(old,new,1)

# Geometry: 720x480. Dial centered (176,244), radius 128. Drawing bounds:
# x 30..322; y 94..390. Right-hand panel begins x=336.
one("#define DIAL_R   118","#define DIAL_R   128")

# Original camera UI clipped labels whose relative frame distance exceeded 22;
# this incorrectly hid marks 26..36 near the start of a 36-frame roll.
# Instead, place every even exposure label (including 36) around ONE complete
# circumference, plus red S. 20 slots at 18 degrees for 36-frame rolls.
# Total exposures are dynamic (24 or 36, etc.), not hardcoded into the UI.
start=s.index("    /* 7.5 degrees a frame; frame \"frames\" sits at the top */",s.index("static void counter_dial("))
end=s.index("    /* the fixed mark */",start)
ring=r'''    /* One complete, exposure-aware 360 degree ring. The old +/-22-frame
     * visibility window caused frames 26..36 to disappear near the start.
     * Place S, 0, 2 ... N around the full ring; rotate with actual shot.
     * For 36 frames there are exactly 20 distinct slots, 18 deg apart. */
    const int total = ui_roll.exposures > 0 ? ui_roll.exposures : 36;
    const int slots = 2 + (total + 1) / 2;
    const int step = 65536 / slots;
    const int max_label = total;
    for (int j = 0; j < slots; j++)
    {
        int f = (j == 0) ? -2 : 2 * (j - 1);
        if (f > max_label) f = max_label;
        /* For odd-length rolls, let the final slot identify final exposure. */
        if (j == slots - 1 && (total & 1)) f = total;
        int a = -16384 + j * step - (int) ((frames + 2.0f) * step / 2.0f);
        int r = DIAL_R - 15;
        int px = (cx + fos_cos(a) * r / 16) >> 8;
        int py = (cy + fos_sin(a) * r / 16) >> 8;
        if (f < 0)
            fos_text_c(cv, &fos_font_lg, px, py + 8, "S",
                       FC(RAMP_RED, 235), OPAQUE, 0);
        else
        {
            char label[8];
            snprintf(label,sizeof(label),"%d",f);
            /* This radius gives ~35px between 36-shot labels. Use the largest
             * real font that physically fits within one ring slot. */
            const struct fos_font *font=&fos_font_lg;
            if (fos_text_w(font,label,0) > 34) font=&fos_font_mdb;
            fos_text_c(cv,font,px,py + 8,label,C_TEXT,OPAQUE,0);
        }
        const int t0=DIAL_R-4,t1=DIAL_R;
        fos_line(cv,
                 cx+fos_cos(a)*t0/16,cy+fos_sin(a)*t0/16,
                 cx+fos_cos(a)*t1/16,cy+fos_sin(a)*t1/16,
                 300,FC(RAMP_METAL,140),OPAQUE);
    }
'''
s=s[:start]+ring+s[end:]

# Keep exactly the V4.7 central shot counter font & position.
assert 'fos_text_c(cv, &fos_font_num, DIAL_CX, DIAL_CY + 26, b, C_TEXT, OPAQUE, 0);' in s

# The two/three recent shots in the user photo have ample whitespace.
# Use large bold fonts and more generous row spacing, with a tight layout
# for a full five-record list. Reserve 36px right of timestamp before f-stop.
one("for (int i = 0; i < ui_roll.nrecent && i < FOS_RECENT; i++, y += 34)",
    "for (int i = 0; i < ui_roll.nrecent && i < FOS_RECENT; i++, y += ui_roll.nrecent <= 3 ? 46 : 34)")
one("fos_text_r(cv, &fos_font_mdb, x + 30, y, b, i == 0 ? C_TEXT : C_TEXT2, OPAQUE, 0);",
    "fos_text_r(cv, &fos_font_lg, x + 36, y + 3, b, C_TEXT, OPAQUE, 0);")
one("fos_text(cv, &fos_font_mdb, x + 64, y, ui_roll.recent[i].time, C_TEXT, OPAQUE, 0);",
    "fos_text(cv, &fos_font_lg, x + 74, y + 3, ui_roll.recent[i].time, C_TEXT, OPAQUE, 0);")
one("fos_text(cv, &fos_font_mdb, x + 172, y, b, C_TEXT, OPAQUE, 0);",
    "fos_text(cv, &fos_font_lg, x + 204, y + 3, b, C_TEXT, OPAQUE, 0);")
one('fos_text(cv, &fos_font_md, x, y, "LAST FRAMES", C_TEXT, OPAQUE, 0);',
    'fos_text(cv, &fos_font_lg, x, y + 1, "LAST FRAMES", C_TEXT, OPAQUE, 0);')
one("int y = 236;","int y = 228;")
one("    y += 34;\n    if (!ui_roll.nrecent)","    y += 38;\n    if (!ui_roll.nrecent)")
p.write_text(s)
print("V4.8 full adaptive 0..36 circular labels; central counter unchanged; larger LAST FRAMES.")
