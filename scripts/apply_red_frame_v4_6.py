#!/usr/bin/env python3
"""V4.6: shared keycap/pop-up readability + Darkroom advisory + PRINTS empty state.

Based on validated V4.5. Restrict changes to text/layout drawing primitives.
"""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(Path(__file__).with_name("apply_red_frame_v4_5.py")),str(root)],check=True)
ui=root/"ml-dev/filmos/fos_ui.c"
s=ui.read_text()

def block(start,end,new):
    global s
    assert s.count(start)==1,(start,s.count(start))
    i=s.index(start)
    assert s.find(end,i+len(start))>=0,end
    j=s.index(end,i+len(start))
    s=s[:i]+new+"\n\n"+s[j:]

# All screens: SET, INFO, MENU, PLAY and arrows use brighter, larger keycaps.
# Their measured widths are shared with the adaptive bottom-row layout.
block("int ui_keycap(int x, int base, const char *key)","/* overlay text:",
r'''static int keycap_w(const char *key)
{
    if (key[0] == '<' || key[0] == '^') return key[1] ? 38 : 26;
    return fos_text_w(&fos_font_md, key, 0) + 16;
}

int ui_keycap(int x, int base, const char *key)
{
    int w=keycap_w(key);
    fos_rrect_line(cv, x, base - 18, w, 25, 6, 1, FC(RAMP_GRAY, 215), OPAQUE);
    if (key[0] == '<' || key[0] == '^')
    {
        int vert=key[0]=='^';
        fos_tri(cv, x+12, base-6, 8, vert ? 3 : 2, C_TEXT, OPAQUE);
        if (key[1]) fos_tri(cv, x+27, base-6, 8, vert ? 1 : 0, C_TEXT, OPAQUE);
        return w;
    }
    fos_text(cv, &fos_font_md, x+8, base+1, key, C_TEXT, OPAQUE, 0);
    return w;
}

void ui_hints(const struct hint *h, int n)
{
    int base=HINTS_Y+23, maxw=FOS_W-48;
    const struct fos_font *font=&fos_font_md;
    int need=0;
    /* Prefer MD labels; preserve all items through measured fallbacks. */
    for (int pass=0;pass<3;pass++)
    {
        font=pass==0 ? &fos_font_md : pass==1 ? &fos_font_sm : &fos_font_xs;
        need=0;
        for (int i=0;i<n;i++)
            need+=keycap_w(h[i].key)+6+fos_text_w(font,h[i].label,0);
        if (need+8*(n-1)<=maxw) break;
    }
    int gap=n>1 ? (maxw-need)/(n-1) : 0;
    if (gap>22) gap=22;
    if (gap<2) gap=2;
    int x=24;
    for(int i=0;i<n;i++)
    {
        x+=ui_keycap(x,base,h[i].key)+6;
        x+=fos_text(cv,font,x,base,h[i].label,C_TEXT,OPAQUE,0)+gap;
    }
}''')

# Popups are used by FILM rewind, Darkroom delete, settings prompts, and
# other confirmation dialogs. Break long descriptions into measured lines.
block("void ui_sheet3(float s, const char *title, const char *body, const char *yes, const char *alt, const char *no)","/* small line icons,",
r'''static void sheet_body(int x, int y, const char *body, int width)
{
    if (fos_text_w(&fos_font_md,body,0)<=width)
    {
        fos_text(cv,&fos_font_md,x,y,body,C_TEXT,OPAQUE,0);
        return;
    }
    char a[192],b[192];
    int n=(int)strlen(body), cut=0, score=0x7fffffff;
    for (int i=1;i<n && i<190;i++)
    {
        if (body[i]!=' ') continue;
        int na=i, nb=n-i-1;
        if (nb>190) continue;
        memcpy(a,body,na);a[na]=0;
        memcpy(b,body+i+1,nb);b[nb]=0;
        int w1=fos_text_w(&fos_font_md,a,0),w2=fos_text_w(&fos_font_md,b,0);
        if(w1<=width && w2<=width)
        {
            int d=w1>w2 ? w1-w2:w2-w1;
            if(d<score){score=d;cut=i;}
        }
    }
    if(cut)
    {
        memcpy(a,body,cut);a[cut]=0;
        snprintf(b,sizeof(b),"%s",body+cut+1);
        fos_text(cv,&fos_font_md,x,y-4,a,C_TEXT,OPAQUE,0);
        fos_text(cv,&fos_font_md,x,y+23,b,C_TEXT,OPAQUE,0);
        return;
    }
    /* Fallback retains existing text and allows up to two SM lines. */
    if (fos_text_w(&fos_font_sm,body,0)<=width)
        fos_text(cv,&fos_font_sm,x,y,body,C_TEXT,OPAQUE,0);
    else
        fos_text_fit(cv,&fos_font_sm,x,y,body,C_TEXT,OPAQUE,0,width);
}

void ui_sheet3(float s, const char *title, const char *body,
               const char *yes, const char *alt, const char *no)
{
    if (s<=0.002f) return;
    const int sh=158;
    int y=FOS_H-(int)(sh*ease_out(s))+6;
    fos_scale_levels(cv,0,0,FOS_W,y+18,(int)(256-s*130));
    fos_rrect(cv,12,y,FOS_W-24,sh+20,18,FC(RAMP_GRAY,24),OPAQUE);
    fos_rrect_line(cv,12,y,FOS_W-24,sh+20,18,1,FC(RAMP_GRAY,72),OPAQUE);
    fos_text_fit(cv,&fos_font_lg,40,y+43,title,C_TEXT,OPAQUE,0,FOS_W-80);
    sheet_body(40,y+75,body,FOS_W-82);

    const char *keys[3]={"SET",FOS_KEY_INFO,"MENU"};
    const char *labs[3]={yes,alt,no};
    const struct fos_font *lf=&fos_font_md;
    int count=alt?3:2, need=0;
    for(int pass=0;pass<3;pass++)
    {
        lf=pass==0 ? &fos_font_md : pass==1 ? &fos_font_sm : &fos_font_xs;
        need=0;
        for(int i=0;i<3;i++)
            if(labs[i])need+=keycap_w(keys[i])+8+fos_text_w(lf,labs[i],0);
        if(need+(count-1)*18<=FOS_W-80) break;
    }
    int gap=count>1?(FOS_W-80-need)/(count-1):0;
    if(gap>30)gap=30;
    if(gap<4)gap=4;
    int x=40,base=y+129;
    for(int i=0;i<3;i++)
    {
        if(!labs[i])continue;
        x+=ui_keycap(x,base,keys[i])+8;
        x+=fos_text(cv,lf,x,base+1,labs[i],i==0?C_ACCENT:C_TEXT,OPAQUE,0)+gap;
    }
}''')
# PRINTS also uses the bright, width-aware top status row.
old='strcmp(title, "SETTINGS") == 0);'
new='strcmp(title, "SETTINGS") == 0 || strcmp(title, "PRINTS") == 0);'
assert s.count(old)==1,("PRINTS status anchor",s.count(old))
s=s.replace(old,new,1)
ui.write_text(s)

# Right-hand advisory uses enough available room only when summary does not
# collide. Keep amber tone but boost its brightness.
dk=root/"ml-dev/filmos/fos_dark.c"
s=dk.read_text()
old='''    if (waiting && w + 260 < DK_W)
        fos_text_r(cv, &fos_font_sm, DK_X + DK_W, 106, "Faster: Darkrooms on a computer", C_ACCENT2, OPAQUE, 0);'''
new='''    const char *advice="Faster: Darkrooms on a computer";
    const int advice_w=fos_text_w(&fos_font_md,advice,0);
    (void)w;
    /* Place the advisory on the heading line, using the vacant top-right.
     * Its location is independent of potentially very long roll summaries. */
    if (waiting && advice_w + 210 < DK_W)
        fos_text_r(cv,&fos_font_md,DK_X+DK_W,82,advice,C_ACCENT,OPAQUE,0);'''
assert s.count(old)==1,s.count(old)
s=s.replace(old,new,1)
# Empty PRINTS state with spacious, bright, large explanatory copy.
old='''        fos_text_c(cv, &fos_font_sm, 360, 248, "Develop a roll in the darkroom and its prints show here.", C_TEXT3, OPAQUE, 0);'''
new='''        fos_text_c(cv, &fos_font_md, 360, 254, "Develop a roll in the darkroom", C_TEXT, OPAQUE, 0);
        fos_text_c(cv, &fos_font_md, 360, 280, "and its prints show here.", C_TEXT, OPAQUE, 0);'''
assert s.count(old)==1,s.count(old)
s=s.replace(old,new,1)
dk.write_text(s)
print("V4.6 complete: shared enlarged keycaps, adaptive hints, two-line dialogs, Darkroom/PRINTS.")
