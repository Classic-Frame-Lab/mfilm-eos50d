#!/usr/bin/env python3
"""V4.7: larger ROLL counter/readout and SETTINGS row/about/help typography.
Based on installed V4.6; no sensor, film, controls, data, or firmware changes.
"""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(Path(__file__).with_name("apply_red_frame_v4_6.py")),str(root)],check=True)
p=root/"ml-dev/filmos/fos_ui.c"
s=p.read_text()
old='strcmp(title, "PRINTS") == 0);'
assert s.count(old)==1,("ROLL status",s.count(old))
s=s.replace(old,'strcmp(title, "PRINTS") == 0 || strcmp(title, "ROLL") == 0);',1)
p.write_text(s)
p=root/"ml-dev/filmos/fos_pages.c"
s=p.read_text()
def one(old,new):
    global s
    n=s.count(old)
    if n!=1:raise RuntimeError(f"Expected 1 match, got {n} for {old[:115]!r}")
    s=s.replace(old,new,1)

# ROLL frame dial: single numerals are larger, double numerals are enlarged
# only to the size permitted by the 15-degree spacing at dial radius.
one('''fos_text_c(cv, &fos_font_mdb_fine, x >> 8, (y >> 8) + 7, b, c, OPAQUE, 0);''',
'''fos_text_c(cv, f < 10 ? &fos_font_lg : &fos_font_mdb,
                           x >> 8, (y >> 8) + 8, b, c, OPAQUE, 0);''')
one('''fos_text_c(cv, &fos_font_mdb_fine, x >> 8, (y >> 8) + 7, "S", FC(RAMP_RED, 140 + (int) (near * 40)), OPAQUE, 0);''',
'''fos_text_c(cv, &fos_font_lg, x >> 8, (y >> 8) + 8, "S", FC(RAMP_RED, 230), OPAQUE, 0);''')
one('''fos_text_c(cv, &fos_font_xs, DIAL_CX, DIAL_CY + 52, "FRAMES", C_TEXT3, OPAQUE, 48);''',
'''fos_text_c(cv, &fos_font_md, DIAL_CX, DIAL_CY + 64, "FRAMES", C_TEXT, OPAQUE, 0);''')

# ROLL panel: use large, bright captions in pre-existing white space; bounds
# 336..696. Keep metadata on separate lines and adapt to long film names.
one('''fos_text(cv, &fos_font_xs, x, 96, b, C_ACCENT, OPAQUE, 64);''',
'''fos_text(cv, &fos_font_md, x, 94, b, C_ACCENT, OPAQUE, 0);''')
one('''fos_text(cv, &fos_font_lg, x, 132, f->name, C_TEXT, OPAQUE, 0);''',
'''fos_text_fit(cv, &fos_font_lg, x, 132, f->name, C_TEXT, OPAQUE, 0, 356);''')
one('''fos_text(cv, &fos_font_sm, x, 158, b, C_TEXT2, OPAQUE, 0);''',
'''fos_text_fit(cv, &fos_font_md, x, 164, b, C_TEXT, OPAQUE, 0, 356);''')
one('''fos_text(cv, &fos_font_sm, x, 180, b, C_TEXT3, OPAQUE, 0);''',
'''fos_text_fit(cv, &fos_font_md, x, 191, b, C_TEXT, OPAQUE, 0, 356);''')
one('''int y = 220;
    fos_text(cv, &fos_font_xs, x, y, "LAST FRAMES", C_TEXT3, OPAQUE, 48);''',
'''int y = 236;
    fos_text(cv, &fos_font_md, x, y, "LAST FRAMES", C_TEXT, OPAQUE, 0);''')
one('''if (!ui_roll.nrecent)
        fos_text(cv, &fos_font_sm, x, y, "Nothing shot yet " T_MDASH " the roll is fresh.", C_TEXT3, OPAQUE, 0);''',
'''if (!ui_roll.nrecent)
        fos_text_fit(cv, &fos_font_md, x, y, "Nothing shot yet " T_MDASH " the roll is fresh.", C_TEXT, OPAQUE, 0, 356);''')
one('''fos_text(cv, &fos_font_md, x + 54, y, ui_roll.recent[i].time, C_TEXT2, OPAQUE, 0);''',
'''fos_text(cv, &fos_font_mdb, x + 64, y, ui_roll.recent[i].time, C_TEXT, OPAQUE, 0);''')
one('''fos_text(cv, &fos_font_md, x + 140, y, b, C_TEXT3, OPAQUE, 0);''',
'''fos_text(cv, &fos_font_mdb, x + 172, y, b, C_TEXT, OPAQUE, 0);''')
one('''for (int i = 0; i < ui_roll.nrecent && i < FOS_RECENT; i++, y += 30)''',
'''for (int i = 0; i < ui_roll.nrecent && i < FOS_RECENT; i++, y += 34)''')

# SETTINGS: six-row layout already grants 46px per item; increase text within
# that fixed geometry, and fit lengthy settings labels before value/toggle area.
one('''fos_text(cv, &fos_font_md, P_X + 22, base, it->label, selected ? C_TEXT : C_TEXT2, OPAQUE, 0);''',
'''int label_w = P_W - 142;
    const struct fos_font *label_font =
        fos_text_w(&fos_font_lg, it->label, 0) <= label_w ? &fos_font_lg : &fos_font_mdb;
    fos_text_fit(cv, label_font, P_X + 22, base + 3, it->label,
                 selected ? C_TEXT : C_TEXT2, OPAQUE, 0, label_w);''')
one('''fos_text_r(cv, &fos_font_mdb, rx, base, b, vc, OPAQUE, 0);''',
'''fos_text_r(cv, &fos_font_mdb, rx, base + 2, b, vc, OPAQUE, 0);''')
one('''fos_text_r(cv, &fos_font_md, rx, base, b, C_TEXT3, OPAQUE, 0);''',
'''fos_text_r(cv, &fos_font_mdb, rx, base + 2, b, C_TEXT, OPAQUE, 0);''')
# Heading/section help: preserve all source text and avoid overlap with footer.
one('''fos_text_fit(cv, &fos_font_md, P_X + 22, HINTS_Y - 14, items[page_sel].help, C_TEXT, (int) (ease_out(a) * 256), 0, FOS_BIG(FOS_W, FOS_W - P_X - 22 - 16));''',
'''fos_text_fit(cv, &fos_font_mdb, P_X + 22, HINTS_Y - 15,
                         items[page_sel].help, C_TEXT, (int)(ease_out(a) * 256), 0,
                         FOS_W - P_X - 22 - 20);''')
one('''fos_text_fit(cv, &fos_font_md, P_X + 4, 104, pages[page].sub, C_TEXT, OPAQUE, 0, P_W);''',
'''fos_text_fit(cv, &fos_font_mdb, P_X + 4, 106,
                         pages[page].sub, C_TEXT, OPAQUE, 0, P_W);''')
# ABOUT has abundant vertical space but only ~244px width. Prefer a brighter,
# larger font, with explicit separate date line to prevent truncation.
start=s.index("static void preview_about()")
end=s.index("/* an on / off switch;",start)
old=s[start:end]
new=r'''static void preview_about()
{
    int cx=PV_X+PV_W/2;
    ui_aperture(cx,PV_Y+52,40,1700,5000);
    fos_text_cfit(cv,&fos_font_lg,cx,PV_Y+121,FOS_NAME,C_TEXT,OPAQUE,0,PV_W-12);
    char m[48],b[48];
    snprintf(m,sizeof(m),"Film OS for the %s",fos_port_model());
    fos_text_cfit(cv,&fos_font_sm,cx,PV_Y+148,m,C_TEXT,OPAQUE,0,PV_W-12);
    fos_text_cfit(cv,&fos_font_md,cx,PV_Y+173,FOS_NAME " BY HNGSERIES",C_TEXT,OPAQUE,0,PV_W-12);
    snprintf(b,sizeof(b),"VERSION %s",fos_port_version());
    fos_text_cfit(cv,&fos_font_md,cx,PV_Y+195,b,C_TEXT,OPAQUE,0,PV_W-12);
    fos_text_cfit(cv,&fos_font_md,cx,PV_Y+216,__DATE__,C_TEXT,OPAQUE,0,PV_W-12);
    fos_text_cfit(cv,&fos_font_md,cx,PV_Y+237,"MAGIC LANTERN INSIDE",C_TEXT,OPAQUE,0,PV_W-12);
    fos_text_cfit(cv,&fos_font_sm,cx,PV_Y+257,"BARLOW TYPEFACE " T_DOT " SIL OFL",C_TEXT,OPAQUE,0,PV_W-12);
    fos_text_cfit(cv,&fos_font_md,cx,PV_Y+275,"ABOUT",C_TEXT,OPAQUE,0,PV_W-12);
}

'''
s=s[:start]+new+s[end:]
p.write_text(s)
print("V4.7 complete: large ROLL dial/metadata and SETTINGS labels, ABOUT, help.")
