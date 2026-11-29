#!/usr/bin/env python3
"""EOS 50D V4.8 UI-Fix3: real-camera 4-point correction.

Preserve pinned v0.2.1 + complete V4.8 patch chain and UI-Fix2.
(1) Center FILM title, no trimming.
(2) Lower left 3-key guide without covering film info or ISO chips.
(3) Match Home/Prints and icon appearance to upper-right large white title.
(4) Match SHUTTER/APERTURE/FRAME, f, /36 and battery to UNDER brightness/size.
No Canon boot, capture, key binding or film-processing changes.
"""
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
subprocess.run(
    [sys.executable, str(Path(__file__).with_name("apply_50d_uifix2.py")), str(root)],
    check=True,
)

def replace_one(file, old, new):
    path = root / "ml-dev" / "filmos" / file
    s = path.read_text()
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{file}: expected exactly 1 anchor, got {n}: {old[:100]!r}")
    path.write_text(s.replace(old, new, 1))

# Film title and its fade-mask use the SAME center and font. There is no
# ellipsis in either draw path. Below it, the short brand and description
# return to the stage center, matching the canister above.
replace_one("fos_shelf.c",
            "#define FILM_INFO_CX 470\n#define FILM_NAME_MAX_W (2 * (FOS_W - 24 - FILM_INFO_CX))",
            "#define FILM_INFO_CX (FOS_W / 2)\n#define FILM_NAME_MAX_W (FOS_W - 48)")

# Side panel must finish before the footer begins (HINTS_Y=444) AND stay
# LEFT of ISO/PROCESS chips (~x=174 and above). Place below film title.
# The existing 3 vertical keycaps remain, but each label uses a measured
# small font to fit a narrower side panel with full Exposures text.
replace_one("fos_shelf.c",
            "const int x0 = 24, y0 = 325, w = 202, height = 74;",
            "const int x0 = 8, y0 = 382, w = 158, height = 62;")
replace_one("fos_shelf.c",
            "int x = x0 + 12, base = y0 + 17 + i * 23;",
            "int x = x0 + 6, base = y0 + 16 + i * 20;")
replace_one("fos_shelf.c",
            "fos_text_fit(cv, &fos_font_md, x, base - 1, h[i].label, C_TEXT, OPAQUE, 0, x0 + w - 10 - x);",
            "fos_text_fit(cv, &fos_font_sm, x, base - 1, h[i].label, C_TEXT, OPAQUE, 0, x0 + w - 6 - x);")

# Battery has a dedicated plate-only larger bright icon. Leave original
# batt_icon() untouched for the other HUD modes.
battery_helper = r'''/* Bright large battery icon on the DSLR plate only. */
static void plate_batt_icon(int x, int y, int pct)
{
    uint8_t ink = pal->gray[96];
    fill(x, y, 28, 2, ink);
    fill(x, y + 16, 28, 2, ink);
    fill(x, y, 2, 18, ink);
    fill(x + 26, y, 2, 18, ink);
    fill(x + 28, y + 6, 4, 6, ink);
    fill(x + 2, y + 2, 24, 14, pal->black);
    int w = pct <= 0 ? 0 : 1 + pct * 21 / 100;
    fill(x + 4, y + 4, w, 10, pct <= 10 ? pal->red : ink);
}

'''
replace_one("fos_hud.c", "/* ---------------------------------------------------------------- the top plate */",
            battery_helper + "/* ---------------------------------------------------------------- the top plate */")
replace_one("fos_hud.c",
            "batt_icon(nx + 20, 29, h->batt);",
            "plate_batt_icon(nx + 20, 30, h->batt);")
replace_one("fos_hud.c",
            "text_gray(&fos_font_sm, nx + 48, 39, b, h->batt <= 10 ? 95 : 88, 0);",
            "text_gray(&fos_font_lg, nx + 61, 41, b, 96, 0);")

# All three section names match the 96%-white and large UNDER label.
# Lift the larger header slightly so it never sits over the segment numerals.
replace_one("fos_hud.c",
            "text_gray(&fos_font_sm, col[i], 132, names[i], 92, 16);",
            "text_gray(&fos_font_lg, col[i], 134, names[i], 96, 0);")
replace_one("fos_hud.c",
            'text_gray(&fos_font_lg, col[1], ty + 62, "f", h->lit ? 96 : 65, 0);',
            'text_gray(&fos_font_xl, col[1], ty + 62, "f", 96, 0);')
replace_one("fos_hud.c",
            "text_gray(&fos_font_lg, col[2] + fw + 4, ty + 62, b, 92, 0);",
            "text_gray(&fos_font_lg, col[2] + fw + 4, ty + 62, b, 96, 0);")

# Footer becomes upper-right-film-title-sized. Responsive right alignment
# retains the real hardware-button icon silhouettes and bottom safe margin.
replace_one("fos_hud.c",
            "const struct fos_font *hint_font = &fos_font_md;",
            "const struct fos_font *hint_font = &fos_font_lg;")
replace_one("fos_hud.c",
            "const int play_x = hx - 32;\n    for (int r = 0; r < 15; r++)\n    {\n        int span = r < 8 ? r + 1 : 15 - r;\n        fill(play_x, hint_y - 13 + r, span, 1, p->gray[90]);\n    }",
            "const int play_x = hx - 38;\n    for (int r = 0; r < 23; r++)\n    {\n        int span = r < 12 ? r + 1 : 23 - r;\n        fill(play_x, hint_y - 20 + r, span, 1, p->gray[96]);\n    }")
replace_one("fos_hud.c",
            "const int bin_x = hx - 33;\n    fill(bin_x + 1, hint_y - 13, 16, 2, p->gray[90]);\n    fill(bin_x + 6, hint_y - 16, 6, 2, p->gray[90]);\n    fill(bin_x + 3, hint_y - 10, 2, 12, p->gray[90]);\n    fill(bin_x + 14, hint_y - 10, 2, 12, p->gray[90]);\n    fill(bin_x + 4, hint_y + 1, 11, 2, p->gray[90]);",
            "const int bin_x = hx - 41;\n    fill(bin_x + 1, hint_y - 20, 24, 3, p->gray[96]);\n    fill(bin_x + 9, hint_y - 24, 8, 3, p->gray[96]);\n    fill(bin_x + 4, hint_y - 16, 3, 19, p->gray[96]);\n    fill(bin_x + 20, hint_y - 16, 3, 19, p->gray[96]);\n    fill(bin_x + 5, hint_y + 1, 17, 3, p->gray[96]);")

# Guard against name moving off the center or panel intersecting chip region.
shelf=(root/"ml-dev/filmos/fos_shelf.c").read_text()
hud=(root/"ml-dev/filmos/fos_hud.c").read_text()
assert "#define FILM_INFO_CX (FOS_W / 2)" in shelf
assert "FILM_NAME_MAX_W (FOS_W - 48)" in shelf
assert "int x = FILM_INFO_CX - w / 2;" in shelf
assert "FILM_INFO_CX + xo, NAME_Y" in shelf
assert "film_name_font(f->name)" in shelf
assert 8 + 158 < 174 and 382 + 62 == 444
assert 'text_gray(&fos_font_lg, col[i], 134, names[i], 96, 0)' in hud
assert "const struct fos_font *hint_font = &fos_font_lg;" in hud
print("EOS 50D V4.8 UI-Fix3: four real-camera requests applied.")
