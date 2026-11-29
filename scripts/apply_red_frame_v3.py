#!/usr/bin/env python3
"""Shelf-only English UI enlargement for EOS 50D M-Film 0.2.1.
Do not modify Canon firmware or the shooting pipeline.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
shelf_path = root / "ml-dev/filmos/fos_shelf.c"
s = shelf_path.read_text()

def replace_once(old, new):
    global s
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"Expected one source anchor, got {n}: {old[:70]!r}")
    s = s.replace(old, new, 1)

# Use a larger shelf-tab font where the measured width permits it.
replace_once(
'''    int tw = -30, recent = fos_port_get(FS_RECENT) != 0;
    for (int k = recent ? 0 : 1; k < NSHELVES; k++) tw += fos_text_w(&fos_font_xs, shelf_name(shelf_order[k]), 64) + 30;
    int tx = 360 - tw / 2;
    for (int k = recent ? 0 : 1; k < NSHELVES; k++)
    {
        int g = shelf_order[k];
        int w = fos_text_w(&fos_font_xs, shelf_name(g), 64);
        fos_text(cv, &fos_font_xs, tx, TABS_Y, shelf_name(g), g == group ? C_ACCENT : C_TEXT3, alpha, 64);
        if (g == group) fos_rrect(cv, tx + w / 2 - 8, TABS_Y + 6, 16, 3, 1, C_ACCENT, alpha);
        tx += w + 30;
    }''',
'''    int recent = fos_port_get(FS_RECENT) != 0;
    const struct fos_font *tab_font = &fos_font_sm;
    int tracking = 16, tab_gap = 18, tw = -tab_gap;
    for (int k = recent ? 0 : 1; k < NSHELVES; k++)
        tw += fos_text_w(tab_font, shelf_name(shelf_order[k]), tracking) + tab_gap;
    if (tw > FOS_W - 48)
    {
        tab_font = &fos_font_xs;
        tracking = 64; tab_gap = 30; tw = -tab_gap;
        for (int k = recent ? 0 : 1; k < NSHELVES; k++)
            tw += fos_text_w(tab_font, shelf_name(shelf_order[k]), tracking) + tab_gap;
    }
    int tx = FOS_W / 2 - tw / 2;
    for (int k = recent ? 0 : 1; k < NSHELVES; k++)
    {
        int g = shelf_order[k];
        int w = fos_text_w(tab_font, shelf_name(g), tracking);
        fos_text(cv, tab_font, tx, TABS_Y, shelf_name(g), g == group ? C_ACCENT : C_TEXT3, alpha, tracking);
        if (g == group) fos_rrect(cv, tx + w / 2 - 8, TABS_Y + 6, 16, 3, 1, C_ACCENT, alpha);
        tx += w + tab_gap;
    }''')

# Bottom: essential three actions, fit on the right.
# The other three controls get a dedicated left-lower panel (within MOVING region).
insert = '''/* Shelf-only enlarged English hints. Keep shared UI untouched. */
static int shelf_hint_key_width(const char *key)
{
    return fos_text_w(&fos_font_xs, key, 16) + 14;
}

static void shelf_footer_hints(const struct hint *h, int n)
{
    const struct fos_font *font = &fos_font_md;
    int gap = 10, need = 0;
    for (int i = 0; i < n; i++)
        need += shelf_hint_key_width(h[i].key) + 6 + fos_text_w(font, h[i].label, 0) + (i ? gap : 0);
    if (need > FOS_W - 260)
    {
        font = &fos_font_sm; need = 0;
        for (int i = 0; i < n; i++)
            need += shelf_hint_key_width(h[i].key) + 6 + fos_text_w(font, h[i].label, 0) + (i ? gap : 0);
    }
    if (need > FOS_W - 260)
    {
        font = &fos_font_xs; need = 0;
        for (int i = 0; i < n; i++)
            need += shelf_hint_key_width(h[i].key) + 6 + fos_text_w(font, h[i].label, 0) + (i ? gap : 0);
    }
    int x = FOS_W - 24 - need, base = HINTS_Y + 23;
    for (int i = 0; i < n; i++)
    {
        x += ui_keycap(x, base, h[i].key) + 6;
        x += fos_text(cv, font, x, base - 1, h[i].label, C_TEXT2, OPAQUE, 0) + gap;
    }
}

static void shelf_side_hints(void)
{
    /* x 24..226, y 317..420: below the shelf canisters, left of film details. */
    const struct hint h[3] = { { "<>", "Film" }, { "^v", "Shelf" }, { FOS_KEY_INFO, "Exposures" } };
    const int x0 = 24, y0 = 315, w = 202, height = 84;
    fos_rrect(cv, x0, y0, w, height, 10, C_PANEL, OPAQUE);
    for (int i = 0; i < 3; i++)
    {
        int x = x0 + 12, base = y0 + 23 + i * 26;
        x += ui_keycap(x, base, h[i].key) + 9;
        fos_text_fit(cv, &fos_font_md, x, base - 1, h[i].label, C_TEXT2, OPAQUE, 0, x0 + w - 10 - x);
    }
}

'''
replace_once('''static void draw_static(int alpha)
{''',insert+'''static void draw_static(int alpha)
{''')
replace_once('''    if (alpha >= OPAQUE) ui_hints(h, has_samples ? 6 : 5);''',
'''    if (alpha >= OPAQUE) shelf_footer_hints(h + 3, has_samples ? 3 : 2);''')
replace_once('''    draw_info();
    draw_sheet();''',
'''    draw_info();
    shelf_side_hints();
    draw_sheet();''')

shelf_path.write_text(s)
assert "ui_hints(h, has_samples ? 6 : 5)" not in s
assert s.count("shelf_side_hints();") == 1
print("Applied shelf-only upper English tabs + split lower English controls.")
