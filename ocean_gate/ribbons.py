"""Two continuous sea creatures for tight gatherings of hazards.

Ink stops at the tethers of the source plates. The octopus swims above
its tentacles. A single bright ribbonfish carries the fox during the last
counter. Each body section still moves with exactly one physical parent.
"""
from math import sin,cos,pi
from itertools import pairwise
from .emissaries import fan,thread,STRAW,FOAM,INK,SEAGLASS,GOLD

REEF=(1502,1504,1506,1507,1508,1510,1511)
RIBBON=(1717,1718,1719,1721,1722)
VIOLET="443478"
PLUM="6b408a"
BLUE="133875"
CYAN="29bece"
GARNET="8e2853"
CORAL="fc7f62"

def band(f,pts,heights,colors,level):
    for k,(p,q) in enumerate(pairwise(pts)):
        a=(p[0],p[1]-heights[k])
        b=(q[0],q[1]-heights[k+1])
        f.tri(p,q,b,colors[k%len(colors)],level)
        f.tri(p,a,b,colors[(k+1)%len(colors)],level)

def octopus(f,seed):
    # Fleshy coils, brighter along the inner curve, paired hooks beneath.
    for leg in range(6):
        k=leg-2.5
        x=k*.246
        sign=1 if x>0 else -1
        dx=.117*sin(seed+leg*1.92)
        f.s.limb(1 if sign>0 else -1)
        pts=[(x*.74,.05),(x,-.25),(x*1.55+dx,-.47),(x*1.67+dx,-.76+.15*abs(k)),
             (x*1.4+dx,-1.07+.152*abs(k)),(.83*x,-1.16+.216*abs(k))]
        if leg in (0,5):pts[-1]=(x*1.93,-.28)
        if leg in (1,4):pts[-1]=(x*1.55,-.51)
        widths=(.32,.25,.203,.16,.076)
        for j,(a,b) in enumerate(pairwise(pts)):
            f.seam(a,b,widths[j],PLUM if leg%2 else VIOLET,3)
            f.seam(a,b,widths[j]*.38,CORAL if leg%2 else "cc77c6",4)
        f.tri(pts[-1],pts[-2],(pts[-1][0]+.128*sign,pts[-1][1]+.134),STRAW,4)
    f.s.limb()
    # High rounded mantle and broad lashes, followed by two gold eyes.
    fan(f,(0,.32),[(-.81,.06),(-.75,.53),(-.54,.98),(-.29,1.19),(.07,1.29),
                       (.52,1.08),(.74,.76),(.86,.38),(.76,-.05),(.25,-.34),(-.31,-.34),(-.81,.06)],
        [VIOLET,PLUM,"a84d90","e87673",CORAL,"be5579",PLUM,VIOLET],5)
    for h in (-1,1):
        x=h*.389
        f.tri((x-h*.23,.19),(x+.28*h,.39),(x-.03*h,-.19),INK,6)
        f.tri((x-h*.21,.15),(x+.19*h,.244),(x-.03*h,-.088),STRAW,7)
        f.seam((x,.183),(x,.007),.103,INK,8)
        f.seam((x-.094,.164),(x-.068,.18),.053,FOAM,9)
        thread(f,[(.19*h,.98),(.365*h,.79),(.58*h,.53),(.80*h,.42)],.033,STRAW,7)
        f.tri((x-.07,.645),(x,.813),(x+.071,.64),SEAGLASS,8,True)
    f.tri((-.095,-.07),(.094,-.07),(.01,-.29),GOLD,10)

def arm(f,seed):
    # One lavender tentacle folds back on itself at the two ends.
    k=REEF.index(seed)
    step=(38.25,38.25,38.25,38.25,38.25,35.1,32)[k]
    d=step*.511/f.r
    half=min(1.21,d)
    xs=[-half,-half*.43,.14,half*.57,half]
    if k in (0,6):
        xs[0 if k==0 else -1]=-.91 if k==0 else .90
    crest=[(x,(12.6+4.5*sin((k+x/(2*half))*1.75))/f.r) for x in xs]
    under=[(x,y-11/f.r) for x,y in crest]
    band(f,crest,[11.6/f.r]*5,[PLUM,"ab5082",VIOLET,PLUM],3)
    bed=[(x,-.81-.041*cos(k+x)) for x in xs]
    band(f,under,[y-h+.024 for (_,y),(_,h) in zip(under,bed,strict=True)],["241040","291852"],2)
    thread(f,bed,.066,"473477",3)
    for i in (1,3):
        x,y=bed[i]
        f.tri((x-.26,y+.01),(x+.26,y), (x+.03,y-.23),PLUM,4)
    thread(f,crest,.065,CORAL,5)
    thread(f,under,.087,"e68d83",6)
    for j in (1,2,3):
        x,y=under[j]
        f.tri((x-.162,y-.03),(x+.163,y-.05),(x-.04,y-.227),STRAW,7)
    for j in range(2):
        x,y=crest[1+j*2]
        f.tri((x-.131,y-.24),(x+.16,y-.15),(x+.06,y-.365),"f583a3",4,True)
    if k in (0,3,6):
        fx=-1 if k==0 else 1
        f.s.limb("curl")
        thread(f,[(-.41*fx,.51),(-.62*fx,.63),(-.58*fx,.94),(-.27*fx,1.19),(.08*fx,1.15),(.29*fx,.95),(.07*fx,.83)],.218,PLUM,7)
        thread(f,[(-.51*fx,.86),(-.31*fx,1.09),(.076*fx,1.04),(.19*fx,.96)],.051,STRAW,8)

def ribbon(f,seed):
    # A silver oarfish. Dark blue along the belly, copper streamers
    # above a continuous lateral line, wide tail flick on the last section.
    k=RIBBON.index(seed)
    xs=[-1.087,-.62,-.08,.59,1.087]
    if k==0:xs[0]=-1.02
    if k==4:xs[-1]=.93
    def law(v):
        return .132*sin(1.8*v-.61)
    spine=[(x,law(k+x/2.16)) for x in xs]
    hi=[(x,y+.67-.064*(k+x/2.16)) for x,y in spine]
    if k==0:hi[0]=(-1.04,.14)
    if k==4:hi[-1]=(.91,.19)
    band(f,hi,[.65-.058*(k+x/2.16) for x in xs],[CYAN,"1d85ac","30a4b5"],3)
    base=[(x,-.88+.088*cos(k+x*0.45)) for x in xs]
    band(f,spine,[y-h+.03 for (_,y),(_,h) in zip(spine,base,strict=True)],[BLUE,"0f2953"],2)
    thread(f,base,.04,"195480",4)
    thread(f,hi,.056,STRAW,6)
    thread(f,spine,.072,SEAGLASS,6)
    if k==0:
        fan(f,(-.46,.21),[(-1.29,.09),(-.68,.66),(-.11,.88),(.36,.68),(.53,.14),(.13,-.59),(-.57,-.45),(-1.29,.09)],[BLUE,CYAN,SEAGLASS,"195480"],6)
        f.tri((-.86,.05),(-.22,.35),(-.46,-.15),INK,8)
        f.tri((-.78,.06),(-.32,.27),(-.48,-.07),GOLD,9)
        f.seam((-.52,.11),(-.51,.06),.118,INK,10)
        thread(f,[(-1.14,.02),(-.79,-.15),(-.49,-.25)],.049,FOAM,9)
        f.s.limb("plume")
        for j in range(3):
            x=-.59+.21*j
            f.tri((x,.50),(x+.36,.61),(.27+.32*j,1.27-.16*j),CORAL if j else STRAW,9)
    elif k==4:
        f.s.limb("tail")
        fan(f,(-.25,.10),[(.14,.66),(.68,1.06),(1.29,.55),(.69,.06),(1.22,-.66),(.48,-.72),(-.05,-.42)],[BLUE,CYAN,STRAW,"197ea7",SEAGLASS,BLUE],6)
        for x,y in ((.64,.96),(1.14,.55),(.91,-.41)):
            f.seam((-.13,.13),(x,y),.047,STRAW,7)
    else:
        f.s.limb("plume")
        for j,(x,y) in enumerate(hi[:-1]):
            f.tri((x,y-.07),hi[j+1],(x+.71,y+.28+.16*sin(k*5+j)),CORAL if j%2 else GARNET,5)
        f.s.limb()
        for j,(x,y) in enumerate(spine[1:4]):
            thread(f,[(x-.09,y+.22),(x+.09,y),(x+.025,y-.21)],.03,FOAM,7,j>1)

PENS={"octopus":octopus,"tentacle":arm,"ribbonfish":ribbon}

