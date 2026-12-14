"""A single porcelain aperture for each physical portal.

The exact native rectangles remain in the original row positions. The
rings are painted independently, including the recessed mode emblem.
The two flanges slide away from the glyph on entry.
"""
from layout import X
from render_plan import PORTALS
from vectors import gem
from .atelier import simulation, streak
from .regalia import filigree

MIDNIGHT = "060d22"
BRONZE = "8c4835"
HONEY = "ffc578"
IVORY = "fff1c6"


def entrances(p):
    p.entries={}
    m,_,_ = simulation()
    for beat,_,event,_ in m.portal:
        assert event.i in PORTALS
        key=(event.i,round(event.x,3))
        assert key not in p.entries
        p.entries[key]=float(beat)
    p.thresholds={}
    assert len(p.entries)==52


def carved(p,s,h,c,move):
    # The luminous comb is bolted to the outside face. It travels with
    # the brass cap, briefly letting the light out as the icon passes.
    a=90*s
    with p.place(0,s*(h-3.2),g=move):
        gem(p,0,0,17.5,16.2,"160f22",1)
        gem(p,0,0,14.8,14.1,BRONZE,2)
        gem(p,0,0.35*s,13,11,HONEY,3)
        gem(p,0,-s,9,8.7,MIDNIGHT,4)
        gem(p,0,-s,5.1,5.8,c,5)
        for n in (-1,1):
            p.oval(n*6,-s*2.55,7.5,2.69,IVORY,6,s*n*41,hd=True)
            p.oval(n*6.7,-s*3.54,7.3,1.43,BRONZE,7,s*n*41,hd=True)
        p.oval(0,-s*0.46,1.8,3.1,IVORY,8,a,hd=True)


def aperture(p,idx,i,x,h,width):
    c=PORTALS[i]
    w=18.95*width
    at=p.entries[i,round(x,3)]
    b=X.beat(x)
    start=len(p.ob)
    assert 0.025<b-at<.23
    # Keep the first silhouette & actual chromatic aperture concentric.
    # Native height can be 1.90; thickness stays consistent, independent
    # of the stretching of the casing.  No vanilla image in front of it.
    p.glow(0,0,102,2.9*h,c,0,.47,hd=True)
    p.oval(0,0,2*w+5,2*h+5,MIDNIGHT,1)
    p.oval(0,0,2*w+2.2,2*h+2.4,BRONZE,2,hd=True)
    p.oval(0,0,2*w,2*h,HONEY,3)
    p.oval(0,0,2*w-2.75,2*h-3,MIDNIGHT,4)
    p.oval(0,0,2*w-4.65,2*h-6.0,c,5)
    p.oval(0,0,2*w-11.3,2*h-15,"0e132c",6)
    p.oval(0,0,2*w-13.65,2*h-22,"202449",7,hd=True)
    p.oval(0,0,2*w-15.2,2*h-25,MIDNIGHT,8)
    # The shaded right bevel and bright left lip suggest depth without
    # the off-axis second rim that was visible in the first build.
    for s in (-1,1):
        p.oval(s*(w-4.34),0,1.35,.77*h,"fff8dc" if s<0 else ("ffffff",.55),10)
        p.oval(s*(w-.37),0,1.45,.86*h,"fff1be",11,hd=True)
        p.oval(s*(w-.15),0,5.4,12.5,MIDNIGHT,12)
        gem(p,s*(w-.15),0,4.1,10.8,HONEY,13)
        p.oval(s*(w-.15),0,2.3,3.5,c,14,hd=True)
        if h>58 or 80<b<96:
            with p.place(z=7,hd=True):
                filigree(p,w,h,s)
        pin=p.group()
        p.move(at-.04,pin,0,6.45*s,.32,ease=3)
        p.move(at+.33,pin,0,-6.45*s,.63,ease=1)
        with p.place(z=13):
            carved(p,s,h,c,pin)
        a=h*.68
        q=h*.29
        streak(p,0,s*a,0,s*q,.64,HONEY,11,hd=True)
        # A cut into the glass resembling a folded wave.
        for d in (-1,1):
            p.oval(d*3.6,s*h*.523,1.62,h*.256,("ffc578",.71),12,-s*d*16,hd=True)
        p.glow(0,s*h*.52,32,.91*h,c,13,.38,hd=True)
    with p.place(z=23):
        from .sigils import glyph
        glyph(p,i,c)
    p.thresholds[idx]=(start,len(p.ob),at,i)

