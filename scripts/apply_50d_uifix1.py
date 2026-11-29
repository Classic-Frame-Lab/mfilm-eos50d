#!/usr/bin/env python3
"""EOS 50D V4.8 UI-Fix1; retains all pinned V4.8 features.

Fix 1: visible hardware-button pictograms on shooting HUD.
Fix 2: complete long FILM shelf names with consistent fade and static fonts;
       avoid the left navigation plate and lower the left plate safely.
"""
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(Path(__file__).with_name('apply_red_frame_v4_8.py')), str(root)], check=True)


def change(path, old, new):
    p = root / 'ml-dev' / 'filmos' / path
    s = p.read_text()
    count = s.count(old)
    if count != 1:
        raise RuntimeError(f'{path}: expected exactly one anchor, found {count}: {old[:120]!r}')
    p.write_text(s.replace(old, new, 1))

change('fos_hud.c', '''    /* the way back to the film OS */
    const char *hint = FOS_KEY_TRASH "  Home     PLAY  Prints";
    int hw = fos_text_w(&fos_font_md, hint, 0);
    text_gray(&fos_font_md, W - 28 - hw, H - 22, hint, 96, 0);''', '''    /* The 50D has dedicated trash and playback buttons: draw the key
     * pictograms rather than write TRASH / PLAY on the shooting plate.
     * This is only display ink; the actual camera key bindings are untouched. */
    const struct fos_font *hint_font = &fos_font_md;
    int hint_y = H - 22;
    int hx = W - 28;
    int hw = fos_text_w(hint_font, "Prints", 0);
    hx -= hw;
    text_gray(hint_font, hx, hint_y, "Prints", 96, 0);
    /* PLAY: solid right-pointing triangle. */
    const int play_x = hx - 32;
    for (int r = 0; r < 15; r++)
    {
        int span = r < 8 ? r + 1 : 15 - r;
        fill(play_x, hint_y - 13 + r, span, 1, p->gray[90]);
    }
    hx = play_x - 17;
    hw = fos_text_w(hint_font, "Home", 0);
    hx -= hw;
    text_gray(hint_font, hx, hint_y, "Home", 96, 0);
    /* TRASH: lidded bin with a clearly hollow body. */
    const int bin_x = hx - 33;
    fill(bin_x + 1, hint_y - 13, 16, 2, p->gray[90]);
    fill(bin_x + 6, hint_y - 16, 6, 2, p->gray[90]);
    fill(bin_x + 3, hint_y - 10, 2, 12, p->gray[90]);
    fill(bin_x + 14, hint_y - 10, 2, 12, p->gray[90]);
    fill(bin_x + 4, hint_y + 1, 11, 2, p->gray[90]);''')

# y=315 originally put the left navigation over brand/name level. Moving the
# panel 14px down, while keeping it above the unmovable footer y=444, gives
# the film information more room. Move actual brand/name/desc right of it.
change('fos_shelf.c', '#define NAME_Y      366\n#define DESC_Y      392',
       '#define NAME_Y      356\n#define DESC_Y      392\n#define FILM_INFO_CX 470\n#define FILM_NAME_MAX_W (2 * (FOS_W - 24 - FILM_INFO_CX))')
change('fos_shelf.c', 'const int x0 = 24, y0 = 315, w = 202, height = 84;',
       'const int x0 = 24, y0 = 329, w = 202, height = 94;')
change('fos_shelf.c', 'static void info_build(int film)\n{', '''/* Fit a whole name into the free stage area to the right of the left
 * keycap plate. The very same choice must be used by both fade-mask text
 * (info_build) and the opaque live draw (draw_info). */
static const struct fos_font *film_name_font(const char *name)
{
    if (fos_text_w(&fos_font_xl, name, 0) <= FILM_NAME_MAX_W) return &fos_font_xl;
    if (fos_text_w(&fos_font_lg, name, 0) <= FILM_NAME_MAX_W) return &fos_font_lg;
    if (fos_text_w(&fos_font_md, name, 0) <= FILM_NAME_MAX_W) return &fos_font_md;
    if (fos_text_w(&fos_font_sm, name, 0) <= FILM_NAME_MAX_W) return &fos_font_sm;
    return &fos_font_xs;
}

static void info_build(int film)
{''')
change('fos_shelf.c', '{ &fos_font_xl, NAME_Y, f->name, 0 },',
       '{ film_name_font(f->name), NAME_Y, f->name, 0 },')
change('fos_shelf.c', 'int x = 360 - w / 2;', 'int x = FILM_INFO_CX - w / 2;')
change('fos_shelf.c', 'fos_text_c(cv, &fos_font_xs, 360 + xo, BRAND_Y, f->brand, C_ACCENT, alpha, 64);',
       'fos_text_c(cv, &fos_font_xs, FILM_INFO_CX + xo, BRAND_Y, f->brand, C_ACCENT, alpha, 64);')
change('fos_shelf.c', 'fos_text_c(cv, &fos_font_xl, 360 + xo, NAME_Y, f->name, C_TEXT, alpha, 0);',
       'fos_text_c(cv, film_name_font(f->name), FILM_INFO_CX + xo, NAME_Y, f->name, C_TEXT, alpha, 0);')
change('fos_shelf.c', 'fos_text_c(cv, &fos_font_sm, 360 + xo, DESC_Y, f->desc, C_TEXT2, alpha, 0);',
       'fos_text_c(cv, &fos_font_sm, FILM_INFO_CX + xo, DESC_Y, f->desc, C_TEXT2, alpha, 0);')

print('Applied EOS 50D V4.8 UI-Fix1: HUD pictograms and fully fitted shelf film names.')
