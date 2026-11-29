#!/usr/bin/env python3
"""V4.5 single-pass five-screen readability update, based on pinned V4.4."""
from pathlib import Path
import subprocess, sys

root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_red_frame_v4_4.py")), str(root)], check=True)

def modify(filename,changes):
    path=root/"ml-dev/filmos"/filename
    s=path.read_text()
    for old,new in changes:
        n=s.count(old)
        expected=2 if filename=="fos_pages.c" and old=="fos_fill(cv, sx, sy + sh - 14, sw, 14, black);" else 1
        if n!=expected:
            raise RuntimeError(f"{filename}: expected {expected} match(es), got {n}: {old[:110]!r}")
        s=s.replace(old,new,expected)
    path.write_text(s)

# Requirement 1: the LEFT L-leg is black too (V4.4 had only black footer).
modify("fos_shelf.c",[
    ("fos_rrect(cv, x0, y0, w, height, 10, C_PANEL, OPAQUE);",
     "fos_rrect(cv, x0, y0, w, height, 10, FC(RAMP_GRAY, 0), OPAQUE);"),
    ("fos_fill(cv, x0, y0 + height - 6, 22, HINTS_Y - (y0 + height - 6), C_PANEL);",
     "fos_fill(cv, x0, y0 + height - 6, 22, HINTS_Y - (y0 + height - 6), FC(RAMP_GRAY, 0));"),
])

# Requirements 3/4/5: status font and brightness on HOME, DARKROOM, SETTINGS,
# retaining width-aware spacing with clock and battery reserved first.
modify("fos_ui.c",[
    ('int film_status = title && strcmp(title, "FILM") == 0;',
     'int film_status = title && (strcmp(title, "FILM") == 0 || strcmp(title, "HOME") == 0 || strcmp(title, "DARKROOM") == 0 || strcmp(title, "SETTINGS") == 0);'),
])

# HOME: two measured description lines as needed. No silent truncation. If a
# single word is wider than the column, use the existing width-clipping helper.
# The row heights remain unmodified to preserve scrolling and selection.
home_helper=r'''
/* Readable two-line explanation for compact HOME rows.
 * Use larger text when it fits, else split at a measured word boundary.
 * Never shorten the original description text in the data model. */
static void home_explanation(int x, int base, const char *s, int width, int first)
{
    if (fos_text_w(&fos_font_md, s, 0) <= width)
    {
        fos_text(cv, &fos_font_md, x, base, s, C_TEXT, OPAQUE, 0);
        return;
    }
    int best=0, best_score=0x7fffffff;
    const int n=(int) strlen(s);
    for (int i=1;i<n;i++)
    {
        if (s[i]!=' ') continue;
        char a[96], b[96];
        int n1=i<95 ? i:95, n2=n-i-1<95 ? n-i-1:95;
        memcpy(a,s,n1); a[n1]=0;
        memcpy(b,s+i+1,n2); b[n2]=0;
        int w1=fos_text_w(&fos_font_md,a,0), w2=fos_text_w(&fos_font_md,b,0);
        if (w1<=width && w2<=width)
        {
            int score=(w1>w2?w1-w2:w2-w1);
            if (score<best_score) {best=i;best_score=score;}
        }
    }
    if (!best)
    {
        /* A two-line MD pair cannot fit; retain readable SM or XS fallback. */
        if (fos_text_w(&fos_font_sm, s, 0) <= width)
            fos_text(cv, &fos_font_sm, x, base, s, C_TEXT, OPAQUE, 0);
        else
            fos_text_fit(cv, &fos_font_xs, x, base, s, C_TEXT, OPAQUE, 0, width);
        return;
    }

    char left[96], right[96];
    memcpy(left,s,best);left[best]=0;
    snprintf(right,sizeof(right),"%s",s+best+1);
    fos_text(cv,&fos_font_md,x,first ? base-3 : base-7,left,C_TEXT,OPAQUE,0);
    fos_text(cv,&fos_font_md,x,first ? base+17 : base+13,right,C_TEXT,OPAQUE,0);
}

'''
modify("fos_pages.c",[
    ('static void home_row(int i, int selected)', home_helper+'static void home_row(int i, int selected)'),
    ('fos_text_c(cv, &fos_font_xs, cx, CARD_Y + 26, "IN CAMERA", C_TEXT3, OPAQUE, 48);',
     'fos_text_c(cv, &fos_font_md, cx, CARD_Y + 26, "IN CAMERA", C_TEXT, OPAQUE, 0);'),
    ('fos_text_c(cv, &fos_font_sm, cx, sy + 36, b, left > 0 ? C_TEXT2 : C_RED, OPAQUE, 0);',
     'fos_text_cfit(cv, &fos_font_md, cx, sy + 36, b, left > 0 ? C_TEXT : C_RED, OPAQUE, 0, CARD_W - 24);'),
    ('fos_text_fit(cv, &fos_font_sm, x + 46, y + 70, sub, C_TEXT2, OPAQUE, 0, FOS_BIG(FOS_W, LIST_X + LIST_W - 36 - (x + 46)));',
     'home_explanation(x + 46, y + 70, sub, LIST_X + LIST_W - 36 - (x + 46), 1);'),
    ('fos_text(cv, &fos_font_mdb, x + 46, y + 31, title, selected ? C_TEXT : C_TEXT2, OPAQUE, 0);',
     'fos_text(cv, &fos_font_mdb, x + 46, y + 24, title, selected ? C_TEXT : C_TEXT2, OPAQUE, 0);'),
    ('fos_text_fit(cv, &fos_font_sm, x + 46, y + 52, sub, C_TEXT3, OPAQUE, 0, FOS_BIG(FOS_W, LIST_X + LIST_W - 36 - (x + 46)));',
     'home_explanation(x + 46, y + 52, sub, LIST_X + LIST_W - 36 - (x + 46), 0);'),
    # SETTINGS: left subtitle, preview explanatory copy, selected-row help.
    ('fos_text(cv, &fos_font_sm, P_X + 4, 104, pages[page].sub, C_TEXT3, OPAQUE, 0);',
     'fos_text_fit(cv, &fos_font_md, P_X + 4, 104, pages[page].sub, C_TEXT, OPAQUE, 0, P_W);'),
    ('fos_text_cfit(cv, &fos_font_xs, PV_X + PV_W / 2, PV_Y + PV_H - 14, s, C_TEXT3, OPAQUE, FOS_BIG(48, 16), FOS_BIG(FOS_W, PV_W - 16));',
     'fos_text_cfit(cv, &fos_font_md, PV_X + PV_W / 2, PV_Y + PV_H - 14, s, C_TEXT, OPAQUE, 0, PV_W - 16);'),
    ('''    static const char *const about[] = { "An SLR's finder: scale, needle, LEDs", "A small readout in the corner",
                                         "Bright frame lines and a needle", "The count after each shot, no more",
                                         "Canon's own screen only" };''',
     '''    /* Keep each explanation fully readable inside the 252px preview. */
    static const char *const about_a[] = { "An SLR's finder:", "A small readout",
                                           "Bright frame lines", "The count after each",
                                           "Canon's own screen" };
    static const char *const about_b[] = { "scale, needle, LEDs", "in the corner",
                                           "and a needle", "shot, no more", "only" };'''),
    ('fos_text_cfit(cv, &fos_font_sm, PV_X + PV_W / 2, sy + sh + 32, about[fos_clamp(style, 0, FOS_HUD_STYLES)], C_TEXT2, OPAQUE, 0, FOS_BIG(FOS_W, PV_W - 16));',
     'fos_text_cfit(cv, &fos_font_md, PV_X + PV_W / 2, sy + sh + 25, about_a[fos_clamp(style, 0, FOS_HUD_STYLES)], C_TEXT, OPAQUE, 0, PV_W - 16);\n    fos_text_cfit(cv, &fos_font_md, PV_X + PV_W / 2, sy + sh + 46, about_b[fos_clamp(style, 0, FOS_HUD_STYLES)], C_TEXT, OPAQUE, 0, PV_W - 16);'),
    ('fos_text_cfit(cv, &fos_font_sm, PV_X + PV_W / 2, sy + sh + 54, l2, C_TEXT3, OPAQUE, 0, FOS_BIG(FOS_W, PV_W - 16));',
     'fos_text_cfit(cv, &fos_font_sm, PV_X + PV_W / 2, sy + sh + 67, l2, C_TEXT, OPAQUE, 0, PV_W - 16);'),
    ('fos_text_fit(cv, &fos_font_sm, P_X + 22, HINTS_Y - 14, items[page_sel].help, C_TEXT3, (int) (ease_out(a) * 256), 0, FOS_BIG(FOS_W, FOS_W - P_X - 22 - 16));',
     'fos_text_fit(cv, &fos_font_md, P_X + 22, HINTS_Y - 14, items[page_sel].help, C_TEXT, (int) (ease_out(a) * 256), 0, FOS_BIG(FOS_W, FOS_W - P_X - 22 - 16));'),
    ('int lit = fos_port_get(FS_LEDS) ? 60 : 150, batt = fos_port_get(FS_HUD_BATT);',
     'int lit = fos_port_get(FS_LEDS) ? 190 : 235, batt = fos_port_get(FS_HUD_BATT);'),
    # Make black preview bar taller for SM red labels (all four HUD preview styles).
    ('fos_fill(cv, sx, sy + sh - 14, sw, 14, black);',
     'fos_fill(cv, sx, sy + sh - 22, sw, 22, black);'),
    ('fos_text(cv, &fos_font_xs_fine, sx + 50, sy + sh - 3, "125   f4   12", led, OPAQUE, 16);',
     'fos_text(cv, &fos_font_sm, sx + 58, sy + sh - 4, "125   f4   12", led, OPAQUE, 0);'),
    ('if (wind) fos_text(cv, &fos_font_xs_fine, sx + 6, sy + sh - 3, "WIND", FC(RAMP_RED, 150), OPAQUE, 16);',
     'if (wind) fos_text(cv, &fos_font_sm, sx + 4, sy + sh - 4, "WIND", FC(RAMP_RED, 235), OPAQUE, 0);'),
    ('fos_text(cv, &fos_font_xs_fine, sx + sw - 74, sy + sh - 3, "f4   12/36", led, OPAQUE, 16);',
     'fos_text_r(cv, &fos_font_sm, sx + sw - 6, sy + sh - 4, "f4   12/36", led, OPAQUE, 0);'),
    ('fos_text(cv, &fos_font_xs_fine, sx + 22, sy + sh - 3, "125  f4", led, OPAQUE, 16);',
     'fos_text(cv, &fos_font_sm, sx + 12, sy + sh - 4, "125  f4", led, OPAQUE, 0);'),
    ('fos_text(cv, &fos_font_xs_fine, sx + 164, sy + sh - 3, "12/36", led, OPAQUE, 16);',
     'fos_text_r(cv, &fos_font_sm, sx + sw - 4, sy + sh - 4, "12/36", led, OPAQUE, 0);'),
    ('fos_text(cv, &fos_font_xs_fine, sx + sw - 42, sy + sh - 3, "12/36", FC(RAMP_RED, 150), OPAQUE, 16);',
     'fos_text_r(cv, &fos_font_sm, sx + sw - 4, sy + sh - 4, "12/36", led, OPAQUE, 0);'),
])

# Darkroom: a larger summary but keep it in the 720px page. Right-aligned
# statuses are width constrained, preserving all camera/processing flags.
modify("fos_dark.c",[
    ('int w = fos_text(cv, &fos_font_sm, DK_X, 106, b, C_TEXT3, OPAQUE, 0);',
     'int w = fos_text_fit(cv, &fos_font_md, DK_X, 106, b, C_TEXT, OPAQUE, 0, DK_W - 20);'),
    ('fos_text(cv, &fos_font_sm, x + 42, y + 48, b, C_TEXT3, OPAQUE, 0);',
     'fos_text_fit(cv, &fos_font_md, x + 42, y + 48, b, C_TEXT, OPAQUE, 0, 404);'),
    ('fos_text_r(cv, &fos_font_xs, DK_X + DK_W - 24, y + 36, b, c, OPAQUE, 48);',
     'fos_text_r(cv, &fos_font_md, DK_X + DK_W - 24, y + 36, b, c == C_TEXT3 ? C_TEXT : c, OPAQUE, 0);'),
])

# Plate improvements measured against the reference bright /36 glyph.
# Increase visibility while retaining full scale endpoints and meter logic.
modify("fos_hud.c",[
    ('int w = fos_text_w(&fos_font_sm, b, 24);',
     'int w = fos_text_w(&fos_font_lg, b, 0);'),
    ('int nx = 28 + text_gray(&fos_font_md, 28, 40, "M" "\\x80" "FILM", 92, 0);',
     'int nx = 28 + text_gray(&fos_font_lg, 28, 42, "M" "\\x80" "FILM", 96, 0);'),
    ('text_gray(&fos_font_sm, W - 28 - w, 74, b, 90, 24);',
     'text_gray(&fos_font_lg, W - 28 - w, 78, b, 96, 0);'),
    ('int tw = fos_text_w(&fos_font_sm, b, 0);\n            text_gray(&fos_font_sm, x - tw / 2, my + 30, b, 88, 0);',
     'int tw = fos_text_w(&fos_font_lg, b, 0);\n            text_gray(&fos_font_lg, x - tw / 2, my + 34, b, 96, 0);'),
    ('text_gray(&fos_font_sm, mx0 - 86, my + 5, "UNDER", 88, 0);',
     'text_gray(&fos_font_lg, 20, my + 8, "UNDER", 96, 0);'),
    ('text_gray(&fos_font_sm, mx1 + 16, my + 5, "OVER", 88, 0);',
     'text_gray(&fos_font_lg, mx1 + 17, my + 8, "OVER", 96, 0);'),
    ('int hw = fos_text_w(&fos_font_sm, hint, 0);\n    text_gray(&fos_font_sm, W - 28 - hw, H - 22, hint, 90, 0);',
     'int hw = fos_text_w(&fos_font_md, hint, 0);\n    text_gray(&fos_font_md, W - 28 - hw, H - 22, hint, 96, 0);'),
])
print("V4.5 five-screen batch applied successfully.")
