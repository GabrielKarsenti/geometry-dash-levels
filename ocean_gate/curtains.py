"""Musical stage directions for fifteen cut-paper flats and a pair of shutters.

A hard silhouette can cover the very edges of the image. The larger screens
travel one plane behind the entire course, including the lowest dark pier.
All lengths and coverage checks use the level's real speed map.
"""
from collections import defaultdict
from dataclasses import dataclass
from math import ceil
from types import SimpleNamespace

import numpy as np

from layout import X
from render_plan import ORBS,PORTALS
from vectors import gem
from view_motion import camera_y
from .atelier import blade, simulation, streak

# Full close, release, number of beats to enter, number to leave, face, edge,
# reach. The sharp attacks point toward phrase changes in Aura. A few long
# holds follow the slower second voice. No set piece crosses the cipher.
CUTS=(
    (.018,.48,0,1.74,"harbor","LTR",1.05),
    (7.47,7.94,1.16,1.06,"harbor","RT",.85),
    (15.44,15.97,1.63,1.06,"harbor","TL",.96),
    (21.58,22.13,.8,1.4,"deep","R",.74),
    (27.38,27.92,1.1,.97,"deep","LTR",1.07),
    (31.94,32.47,.71,.73,"glass","L",.88),
    (35.93,36.21,.67,.89,"glass","R",.84),
    (39.34,39.93,1.27,.98,"deep","TL",.97),
    (47.28,47.89,1.75,.83,"deep","RTL",1.14),
    (51.48,51.92,.61,.66,"glass","LT",.91),
    (55.48,55.95,.71,.76,"glass","R",.78),
    (62.69,63.18,1.34,.80,"deep","TR",1.05),
    (73.82,74.28,.81,1.23,"harbor","L",.77),
    (79.44,79.9,1.35,1.12,"harbor","LTR",1.00),
    (86.59,87.41,1.43,1.63,"harbor","T",.85),
    (95.45,95.93,1.27,.67,"glass","LTR",1.17),
    (99.48,99.95,.57,.69,"glass","R",.88),
    (103.55,103.95,.81,.68,"fire","LT",.85),
    (107.55,107.91,.68,.86,"fire","R",.97),
    (111.51,111.96,1.21,.76,"fire","LTR",1.0),
    (115.76,116.24,.67,.94,"fire","T",.87),
    (119.56,119.95,.84,.91,"fire","L",1.07),
    (123.55,123.98,.74,.74,"glass","R",.88),
    (127.39,127.96,1.41,.93,"glass","RTL",1.07),
    (135.42,135.95,1.16,.87,"deep","LT",.86),
    (142.22,142.82,1.53,.88,"deep","RT",.89),
    (153.5,153.93,.77,.97,"fire","L",.89),
    (159.43,159.94,1.22,1.04,"dawn","LTR",1.01),
    (167.11,167.89,1.54,1.66,"dawn","TR",.74),
    (175.32,175.93,1.35,1.05,"dawn","TL",.95),
    (185.49,186.14,1.6,1.57,"dawn","RTL",1.12),
)
INK="060e1b"


@dataclass
class Mark:
    kind:str
    style:str
    g:int
    glide:int
    start:float
    peak:float
    release:float
    end:float
    x:float
    y:float
    extent:tuple


def rail(p,group,prev_x,prev_y,x,y,time,after):
    """Park a reusable flat invisibly, in bounded jumps between cues."""
    dx,dy=x-prev_x,y-prev_y
    steps=max(1,ceil(abs(dx)/3100))
    assert time-after>.55,(after,time)
    for j in range(steps):
        t=after+.22+(time-after-.47)*j/steps
        p.move(t,group,dx/steps,dy/steps,.028)


def playhead(p):
    from .proof import HEIGHTS
    m,_,_=simulation()
    q=SimpleNamespace(m=m,bands=tuple(zip(*HEIGHTS)),height=np.zeros_like(m.b))
    points=[]
    for o in p.builtins:
        if o[1] in PORTALS or o[1] in ORBS or o.get(20)==3 and o[1] in (3624,3628):
            r=17 if o[1] in ORBS or o[1] in PORTALS else 8
            points.append((o[2],o[3]+r))
    return q,points


def aim(q,points,key,reach,start,peak,release,end):
    b=.5*(peak+release)
    center=camera_y(q,b)
    width=566 if b<7 or 14<b<25 or 79<b<84 or 120<b<130 or 165<b<175 else 622
    if key=="T":
        # Ceiling clearance looks through to the next cue, on both lanes.
        ceiling=max(y for x,y in points if X(start)-32<=x<=X(end)+235) if any(
            X(start)-32<=x<=X(end)+235 for x,y in points) else 0
        high=np.nanmax(q.m.ys[:,round(start/q.m.step):round(end/q.m.step)+1])
        roof=round(max(center+width*.267-21*reach,ceiling+63,high+78))
        if 103 < peak < 104 or 27<peak<28 or 142<peak<143:
            roof+=11
        return .154*width,roof,0,147
    if key=="L":
        return max(-222,-.349*width+16*(reach-.85)),center,-167,14
    return max(378,.651*width-25*(reach-.81)),center,167,-13


def fly(p,styles,key,acts,q,points):
    """Pan in with a stagger, settle, then peel out on the accent."""
    from .stagewings import canopy, wing
    g=p.group("wings | "+styles+" "+key)
    glide=p.group()
    extent=None
    for peak,release,rise,fall,reach in acts:
        start=peak-rise
        end=release+fall
        tx,ty,dx,dy=aim(q,points,key,reach,start,peak,release,end)
        x,y=tx+(dx if rise else 0),ty+(dy if rise else 0)
        stage_x=X(start)+x
        if extent is None:
            if start>.1:
                p.alpha(.017,g,0)
            first=len(p.ob)
            scale=1.19 if key=="T" else 1.083
            with p.place(stage_x,y,g=[g,glide],z=222 if key=="T" else 286,s=scale,layer=40):
                if key=="T":
                    p.rect(0,88,810,177,INK,-1)
                    canopy(p,styles)
                else:
                    side=1 if key=="L" else -1
                    p.rect(-side*84,0,169,540,INK,-1)
                    wing(p,styles,side)
            extent=(first,len(p.ob))
        else:
            rail(p,glide,px,py,stage_x,y,start,previous)
        p.move(start,g,0,0,end-start,lock=True)
        if rise:
            p.alpha(start,g,1,min(.23,rise*.38))
            p.move(start,glide,-dx,-dy,rise,ease=3)
        # Swing back slightly before the full release. More force on the downbeat.
        kick=-.037
        p.move(peak+.018,glide,dx*kick,dy*kick,release-peak-.045,ease=1)
        p.move(release,glide,dx*(1-kick),dy*(1-kick),fall,ease=2)
        # No trigger is stored beyond the native finish, even for a long recoil.
        fade=min(end-.24,186.54)
        p.alpha(fade,g,0,end-fade)
        px,py=X(end)+tx+dx,ty+dy
        previous=end
        p.shots.append(Mark(key,styles,g,glide,start,peak,release,end,tx,ty,extent))


def wings(p):
    p.shots=[]
    acts=defaultdict(list)
    for peak,release,rise,fall,style,keys,reach in CUTS:
        for j,key in enumerate(keys):
            lag=.074*j if rise else 0
            acts[style,key].append((peak+lag,release+.045*j,rise+lag*.2,fall,reach))
    q,points=playhead(p)
    for (style,key),marks in acts.items():
        fly(p,style,key,marks,q,points)
    p.shots.sort(key=lambda s:s.peak)


# Both shutter leaves sweep through the painting in the pause before a
# drop. Their join catches light from the same channel as the water.
# They pass *behind* the gameplay. The last opening releases the ship.
IRISES=((.018,.33,0,1.47,93),(47.67,47.98,1.08,.83,137),
        (95.72,96,1.03,.73,111),(127.67,127.98,.83,1.03,113),
        (185.84,186.32,1.21,1.1,165))


def screen(p,s):
    # Broad planes cut as a fan. One long brass seam and alternating
    # paneled lacquer ribs, facing each other across the horizontal join.
    p.rect(0,s*154,1040,308,INK)
    p.rect(0,s*115,948,221,("203049",.64),1)
    p.rect(0,s*86,944,144,("08122c",.86),2)
    p.rect(0,s*62,932,87,("0e111f",.66),3)
    p.rect(0,s*34,913,32,"222239",4)
    p.rect(0,s*27,949,3.2,"754237",5)
    p.rect(0,s*49,938,1.42,"a46141",5)
    p.rect(0,s*13.5,943,2.65,p.lights["lacquer"],5)
    for j in range(-8,9):
        x=j*54
        far=x*1.24
        v=s*(70+(4-abs(j)%5)*4)
        p.line(x,20*s,far,244*s,13.8,"091226",6)
        p.line(x+4.7,20*s,far+4.7,245*s,1.22,"573545",7,hd=True)
        blade(p,x+10,v,6,95,"1c304a",7,-s*j*1.01,hd=True)
        p.line(x,44*s,x+24,17*s,3.42,"1f1c2f",8)
        p.line(x+24,17*s,x+54,44*s,3.42,"1f1c2f",8)
        streak(p,x,44*s,x+24,17*s,1.58,"b47744",9,hd=True)
        streak(p,x+24,17*s,x+54,44*s,1.58,"b47744",9,hd=True)
    for j in (-2,-1,1,2):
        x=j*116
        p.rect(x,s*131,18.21,245,"050d19",10)
        p.rect(x,s*131,13,245,p.lights["lacquer"],11)
        p.rect(x+4.2,s*131,1.27,246,"b37956",12,hd=True)
        for h in (21,67,156):
            p.rect(x,s*h,22,10,"3a2938",13)
            p.rect(x,s*h,23,1.37,"ab7149",14)
    p.rect(0,s*4.5,968,7.78,"8a4534",15)
    p.rect(0,s*6.2,969,1.23,"ffbb69",16)
    p.rect(0,s*.84,965,1.78,p.lights["ward"],16)
    p.rect(0,s*2.25,967,1.21,"ffefbf",18,hd=True)
    p.glow(0,s*.6,830,29,"f79b53",19,.38)
    for n in (-1,1):
        gem(p,n*146,s*2,262,1.65,"fff3ce",20)
        p.glow(n*124,s*2,226,50,"ffbc6e",21,.43,hd=True)


def shutters(p):
    p.screens=[]
    for s in (-1,1):
        g=p.group("horizon | screen "+str(s))
        shuttle=p.group()
        for j,(peak,cut,rise,fall,center) in enumerate(IRISES):
            a,b=peak-rise,cut+fall
            far=256*s
            x,y=X(a)+91,center+(far if rise else 0)
            if not j:
                first=len(p.ob)
                with p.place(x,y,g=[g,shuttle],layer=41,z=-138):
                    screen(p,s)
                extent=first,len(p.ob)
            else:
                rail(p,shuttle,px,py,x,y,a,prev)
                p.alpha(a,g,1,.17)
            p.move(a,g,0,0,b-a,lock=True)
            if rise:
                p.move(a,shuttle,0,-far,rise,ease=2)
            p.move(cut,shuttle,0,far,fall,ease=3)
            fade=min(186.54,b-.22)
            p.alpha(fade,g,0,b-fade)
            px,py,prev=X(b)+91,center+far,b
            p.screens.append(Mark(str(s),"shutter",g,shuttle,a,peak,cut,b,91,center,extent))

