"""A trip out to sea and back. Nothing from a second shoreline is visible
until the outgoing sky has closed. Draw in editor units with +Y up.
"""

import math
from random import Random

from vectors import bezier,gem

from .art import plane
from .atelier import mist,poly,taper
from .bay import cloud,swallows
from .dissolve import location
from .inkshore import Brush


def plane_in(p,name,z,x=94,y=0,drift=3,layer=14,scale=1):
    a,b,_=p.sets[p.showing]
    return plane(p,p.showing+" | "+name,a,b,(a+b)*.5,cx=x,y=y,speed=drift,z=z,layer=layer,scale=scale)


def strata(p, y, shades, seed, *, high=72, shift=0):
    """Silhouette mountains recede towards the low saddle."""
    rnd=Random(seed)
    for j,c in enumerate(shades):
        with plane_in(p,'ridge '+str(j),-600+j*9,x=85+shift,y=y,drift=1.65+j*2):
            pts=[]
            for k in range(-16,17):
                x=k*42+rnd.uniform(-16,16)
                u=(.79-.21*j)*min(1.0,abs(x+47*j-38)/202)
                d=high*(.27*math.sin(x*.013+seed+j*.9)+1)*max(0,u+rnd.uniform(-.22,.22))
                pts.append((x,d))
            poly(p,[(-725,-75),*pts,(725,-75)],c,0)
            for k in range(3+j,31,6):
                u,v=pts[k]
                with p.place(u,v):
                    taper(p,[(-37,-13),(0,0),(56,-14)],[.1,1.4,.12],('efb887',.13),3,hd=True)


def river(p, y, body, depths, light, high, seed, lamp, *, width=118, floor=-631):
    """One waterline with broken ribbons of reflected light at the landmark."""
    rnd=Random(seed)
    with plane_in(p,'anchorage',floor,x=lamp,y=y,drift=3.1):
        p.rect(0,-304,1520,608,body)
        mist(p,0,-149,1520,-297,(light,.71),1)
        mist(p,0,-194,1520,385,depths,2)
        mist(p,0,-253,1520,475,(depths,.72),3)
        p.shape(1888,0,-30,width*2.3,123,(high,.33),4)
        for j in range(85):
            x=rnd.uniform(-445,431)
            v=rnd.random()**1.52
            w=rnd.uniform(6,92)*(1+.44*v)
            c=(light,.19) if j%4 else (depths,.54)
            gem(p,x,-v*161,w,rnd.uniform(.54,1.61),c,5,hd=j%7!=0)
        for k in range(3):
            g=p.group()
            a,b,_=p.sets[p.showing]
            for j in range(0, math.ceil((b-a)/3.2)):
                start=a+j*3.2+.31*k+.05
                if start+1.53>185:break
                sign=(-1)**k
                p.move(start,g,4.24*sign,-.74,1.47,ease=1)
                p.move(start+1.54,g,-4.24*sign,.74,1.49,ease=1)
            with p.place(g=g):
                for j in range(19):
                    f=(j+rnd.random())/19
                    v=width*(1.05-.42*f)
                    x=rnd.gauss(0,v*.18)
                    yh=-f**1.45*109
                    gem(p,x,yh,rnd.uniform(.12,.57)*v,.65+.9*rnd.random(),(high,.73-.58*f),6,hd=(j+k)%4!=0)
                    if j%5==0:
                        p.shape(1888,x,yh,54,8,(high,.39-.26*f),7,hd=True)
        for j in range(11):
            x=rnd.uniform(-319,316)
            gem(p,x,rnd.uniform(-3,0),rnd.uniform(64,146),1.23,(high,.42),9,hd=j%2==1)


def air(p,color,rim,seed,n=5,x=90,y=230):
    rnd=Random(seed)
    with plane_in(p,'high cloud',-632,x=x,y=y,drift=2.86):
        for j in range(n):
            w=-353+(j+.5)*726/n+rnd.uniform(-59,48)
            cloud(p,w,rnd.uniform(-32,46),rnd.uniform(.96,2.2),color,rim,1,seed+j)


def caustics(p, seed, tint, white, y, ax, strength=.45):
    """Directional light through the water. Brightest just under the waves."""
    a,b,_=p.sets[p.showing]
    rng=Random(seed)
    with plane_in(p,'surface',-533,x=ax,y=y,drift=3.22,layer=14):
        for n in range(4):
            startx=rng.uniform(-90,132)
            z=rng.uniform(50,170)
            h=rng.uniform(254,426)
            light=p.group()
            p.move(max(.08,a-.01),light,(-1)**n*rng.uniform(28,68),0,b-a,ease=1)
            with p.place(startx,0,g=light):
                # Soft-edged, feathered rays with no visible end caps on a camera lift.
                p.glow(-42,-h*.21,z*1.52,h*1.84,tint,3,strength*(.28+.18*(n%3)),-18)
                p.glow(-66,-h*.37,z*.54,h*1.57,white,4,strength*.21,-18,hd=True)
                for i in (-1,1):
                    p.glow(-33+i*z*.32,-h*.187,z*.19,h*1.51,white,4,strength*.09,-18,hd=True)
        p.glow(5,-18,586,230,white,5,strength*.59)
        for j in range(6):
            x=-490+172*j+rng.uniform(-31,26)
            for k in range(2):
                pts=bezier((x-92,18+k*9),(x-12,-17-k*3),(x+24,13+k*4),(x+126,8+k*5),8)
                taper(p,pts,[.11,.54,1.3,.94,.46,1.42,2.72,1.59,.14],(white,.38 if not k else .24,True),5,hd=k==1)
    with plane_in(p,'deep snow',-221,x=85,y=y,drift=13.32,layer=19):
        g=p.group()
        p.move(a-.34,g,13,63.5,b-a+.46)
        with p.place(g=g,hd=True):
            for i in range(82):
                u=rng.uniform(-472,498)
                v=-rng.uniform(32,438)
                w=rng.uniform(.31,1.61)
                p.oval(u,v,w,w*1.34,(white,.34,True),2)
                if i%6==0:
                    p.glow(u,v,w*12,w*11,tint,2,.39)


def opening(p):
    from . import bay
    bay.overture(p)
    # A single shore stays in place while the sun goes into eclipse.
    with plane_in(p,'blue hour',-134,drift=0,layer=18):
        shade=p.group('eclipse | breath')
        p.alpha(.01,shade,0)
        p.alpha(3.11,shade,.62,4.81)
        p.alpha(10.76,shade,.21,4.27)
        mist(p,0,-94,1230,342,('0e1845',.66),1,g=shade)
        mist(p,0,245,1230,-397,('0a1237',.46),2,g=shade)


def ferry(p):
    from .river import lantern_ferry
    strata(p,103,('286572','134058','0c3041'),43,high=108)
    air(p,'48788a','c09470',967,y=242)
    river(p,103,'0a4252','041325','1e7977','f9aa5f',16,125,width=78,floor=-550)
    with plane_in(p,'between hills',-566,x=57,y=109,drift=4):
        swallows(p,-31,102,87,-21,7,1.25,675,"102c40",9)
    lantern_ferry(p)


def bridge(p):
    from . import koi,w14_bridge
    air(p,'793f6a','ffc092',312,y=289)
    strata(p,123,('753f65','522955'),269,high=133)
    river(p,123,'482657','140e31','844061','ffdba2',35,86,width=209,floor=-571)
    with plane_in(p,'arched drum bridge',-463,x=97,y=123,drift=5.58,scale=1.46):
        w14_bridge.paint(Brush(p),'140f26 301836 642444 954059 a12c36 d97c4a ffd295 da9b86'.split())
        p.glow(-6,29,224,85,'f08441',40,.41)
        for side in (-1,1):
            p.shape(1888,side*91,-8,79,37,('9f4746',.53),51)
    koi.twin(p)


def ruins(p):
    from . import chime,w14_reef
    caustics(p,26,'2398bb','aaeada',328,160,.58)
    with plane_in(p,'long descent',-478,x=75,y=13,drift=5.4,scale=2.07):
        w14_reef.paint(Brush(p),'05152a 0b253b 0d384f 235b68 702d48 d27349 fdc47d 38958d'.split())
        mist(p,0,7,618,81,'041932',49)
        p.rect(0,-102,660,219,'041932',50)
    chime.bronze_toll(p)


def medusa(p):
    from .breakers import bloom
    caustics(p,173,'8065f6','ffb0ea',286,135,.32)
    bloom(p)


def moon(p):
    from .seals import seal
    from .sanctuary import threshold
    threshold(p,False)
    seal(p,0)


def sanctum(p):
    from . import openwater,shrine,manta
    caustics(p,742,'217fb8','bcecff',273,162,.55)
    openwater.inlet(p)
    shrine.torii(p)
    shrine.sunset(p)
    manta.passage(p)


def eruption(p):
    """A stream of fire falls through the clouds and runs down the island."""
    from . import w14_crater
    air(p,'42183c','e85c55',321,n=5,y=260)
    strata(p,48,('5b1c38','33152e'),424,high=152)
    river(p,48,'55192d','160922','a33034','ff9054',50,96,width=94,floor=-561)
    with plane_in(p,'volcanic island',-451,x=85,y=48,drift=4.52,scale=1.89):
        w14_crater.paint(Brush(p),'180d24 2d132d 561b38 8e2b40 be332e ff7228 ffd88b c96b59'.split())
        p.glow(20,92,224,134,'ff4c0e',39,.32)
        p.glow(10,3,132,72,'ff9d35',39,.37)
        firelight=p.locked("embers | mouth","ee6129")
        p.shape(1888,21,90,111,48,firelight,43)
        for b in (96,100,104,108):
            p.pulse(b,firelight,'ffb430',1.32,up=.027)
        rng=Random(555)
        for j in range(4):
            pts=bezier((17+j*2,92),(-22+12*j,127),(66+j*4,119-j*3),(32*j-53,181),12)
            taper(p,pts,[2.57+.9*j,.1],('ff7748',.18,True),36,hd=j>1)
        for j in range(6):
            g=p.group()
            p.move(93.75+j*.4,g,-21-9*j,96,17)
            with p.place(g=g,z=35,hd=j>2):
                for k in range(12):
                    x=rng.uniform(-160,205)
                    y=rng.uniform(-38,121)
                    h=rng.uniform(.79,2.19)
                    p.oval(x,y,h*.4,h,'ffb063',2,-31)
                    if k%4==0:p.glow(x,y,h*8,h*8,'ff772c',4,.58)


def inferno(p):
    from . import palace
    strata(p,42,('ac4337','642039','411734'),54,high=155)
    river(p,37,'621a33','210c28','bd4429','ffca6d',127,55,width=212,floor=-554)
    palace.furnace(p)


def whalesong(p):
    from . import pearl
    caustics(p,200,'269da8','c4f4dc',304,152,.43)
    pearl.whales(p)


def dawn(p):
    from .seals import seal
    from .sanctuary import threshold
    threshold(p,True)
    seal(p,1)


def town(p):
    from . import w14_ports,release
    air(p,'875064','f9ac85',437,y=237)
    strata(p,57,('875268','603459'),54,high=195,shift=-90)
    river(p,57,'503453','170f2a','a1464c','ffc984',989,153,width=159,floor=-569)
    with plane_in(p,'lantern town',-466,x=117,y=57,drift=5.53,scale=1.89):
        w14_ports.paint(Brush(p),'170e28 2a1730 54263c 8e4654 b54035 ffa644 ffe7a0 c77972'.split())
        p.glow(30,19,284,62,'f69550',45,.25)
        for x in (-98,-30,46,65,83,102,135):
            p.glow(x,-5,35,22,'ff8532',49,.34,hd=True)
    release.returning(p)


def flight(p):
    from . import bay,soaring
    bay.reprise(p)
    soaring.flight(p)


def compose(p):
    from . import seals
    from .curtains import wings
    p.shots=[]
    p.section(seals.signals)
    pieces=(opening,ferry,bridge,ruins,medusa,moon,sanctum,eruption,inferno,whalesong,dawn,town,flight)
    for key,artist in zip(p.sets,pieces,strict=True):
        with location(p,key):
            p.section(artist)
            if key in ("ruins","bloom","sanctum"):
                wings(p)

