#!/usr/bin/env python3
"""V4: V3 shelf layout + adaptive enlarged English status text on FILM screen only."""
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_red_frame_v3.py")), str(root)], check=True)
p = root / "ml-dev/filmos/fos_ui.c"
s = p.read_text()
old = '''    int x = fos_text(cv, &fos_font_xs, 42, y, FOS_NAME, C_TEXT2, OPAQUE, 40) + 42;
    if (title && *title)
    {
        fos_fill(cv, x + 12, 12, 1, 14, C_LINE);
        fos_text(cv, &fos_font_xs, x + 25, y, title, C_TEXT3, OPAQUE, 40);
    }

    /* right: the roll in the camera, the time and the battery */
    char clock[16], buf[48];
    fos_port_clock(clock, sizeof(clock));
    int rx = FOS_W - 24;
    rx -= ui_battery(rx, y - 12);
    rx -= fos_text_r(cv, &fos_font_mdb, rx, y + 1, clock, C_TEXT, OPAQUE, 0) + 18;
    if (ui_roll.loaded)
    {
        int left = ui_roll.exposures - ui_roll.shot;
        if (left > 0)
            snprintf(buf, sizeof(buf), "%s  %d/%d", fos_films[ui_roll.film].name, ui_roll.shot, ui_roll.exposures);
        else
            snprintf(buf, sizeof(buf), "%s  END OF ROLL", fos_films[ui_roll.film].name);
        int w = fos_text_w(&fos_font_xs, buf, 16);
        fos_rrect(cv, rx - w - 24, 9, w + 24, 20, 10, C_PANEL, OPAQUE);
        fos_disc(cv, (rx - w - 14) * 256, 19 * 256, 3 * 256, left > 0 ? C_ACCENT : C_RED, OPAQUE);
        fos_text(cv, &fos_font_xs, rx - w - 6, y - 1, buf, C_TEXT2, OPAQUE, 16);
    }'''
new = '''    /* Keep other screens unchanged. FILM screen uses a width-aware, enlarged
     * English status row, reserving the clock and battery before drawing labels. */
    int film_status = title && strcmp(title, "FILM") == 0;
    if (!film_status)
    {
        int x = fos_text(cv, &fos_font_xs, 42, y, FOS_NAME, C_TEXT2, OPAQUE, 40) + 42;
        if (title && *title)
        {
            fos_fill(cv, x + 12, 12, 1, 14, C_LINE);
            fos_text(cv, &fos_font_xs, x + 25, y, title, C_TEXT3, OPAQUE, 40);
        }
    }

    /* right: reserve clock and battery; the clock font is unchanged */
    char clock[16], buf[48];
    fos_port_clock(clock, sizeof(clock));
    int rx = FOS_W - 24;
    rx -= ui_battery(rx, y - 12);
    rx -= fos_text_r(cv, &fos_font_mdb, rx, y + 1, clock, C_TEXT, OPAQUE, 0) + 18;

    int have_roll = ui_roll.loaded;
    if (have_roll)
    {
        int left = ui_roll.exposures - ui_roll.shot;
        if (left > 0)
            snprintf(buf, sizeof(buf), "%s  %d/%d", fos_films[ui_roll.film].name, ui_roll.shot, ui_roll.exposures);
        else
            snprintf(buf, sizeof(buf), "%s  END OF ROLL", fos_films[ui_roll.film].name);
    }

    const struct fos_font *name_font = &fos_font_mdb;
    const struct fos_font *roll_font = &fos_font_mdb;
    int name_tracking = 0, roll_tracking = 0;
    if (film_status)
    {
        const struct fos_font *choices[3] = { &fos_font_mdb, &fos_font_md, &fos_font_sm };
        int chosen = 0;
        int fit = 0;
        /* Prefer clock-sized text for both labels and roll indicator.
         * A long film name falls back first, leaving the time and battery fixed. */
        for (int j = 0; j < 3 && !fit; j++)
            for (int k = 0; k < 3 && !fit; k++)
            {
                int left_width = 42 + fos_text_w(choices[j], FOS_NAME, 0) + 25
                               + fos_text_w(choices[j], title, 0);
                int roll_width = have_roll ? fos_text_w(choices[k], buf, 0) + 24 : 0;
                if (left_width + 16 <= rx - roll_width)
                {
                    name_font = choices[j]; roll_font = choices[k];
                    chosen = j; fit = 1;
                }
            }
        if (!fit)
        {
            /* Extremely long film name: show the frame counter instead of
             * letting the full film title overlap the clock or wordmark. */
            if (have_roll)
                snprintf(buf, sizeof(buf), "%d/%d", ui_roll.shot, ui_roll.exposures);
            name_font = &fos_font_sm;
            roll_font = &fos_font_sm;
            name_tracking = 0;
            roll_tracking = 0;
        }
        (void) chosen;
        int x = 42 + fos_text(cv, name_font, 42, y, FOS_NAME, C_TEXT2, OPAQUE, name_tracking);
        fos_fill(cv, x + 12, 12, 1, 14, C_LINE);
        fos_text(cv, name_font, x + 25, y, title, C_TEXT3, OPAQUE, name_tracking);
    }
    else
    {
        roll_font = &fos_font_xs;
        roll_tracking = 16;
    }

    if (have_roll)
    {
        int left = ui_roll.exposures - ui_roll.shot;
        int w = fos_text_w(roll_font, buf, roll_tracking);
        fos_rrect(cv, rx - w - 24, 9, w + 24, 20, 10, C_PANEL, OPAQUE);
        fos_disc(cv, (rx - w - 14) * 256, 19 * 256, 3 * 256, left > 0 ? C_ACCENT : C_RED, OPAQUE);
        fos_text(cv, roll_font, rx - w - 6, y - 1, buf, C_TEXT2, OPAQUE, roll_tracking);
    }'''
assert s.count(old)==1, f"Unexpected status function source: {s.count(old)}"
s=s.replace(old,new,1)
p.write_text(s)
assert s.count("film_status")>=3
print("V4 applied: V3 shelf plus adaptive enlarged FILM-only status row.")
