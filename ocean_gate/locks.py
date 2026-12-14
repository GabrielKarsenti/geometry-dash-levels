"""Fixtures and feedback. One light circuit per real latch or matched pair.

A primary orb lights its own two terminal claws. The same signal illuminates
the receiver and the inlay on the retracting panel. Contact switches use the
exact sensor footprint. Cipher locks get their light only AFTER the decision.
"""
from collections import Counter
from dataclasses import dataclass

from layout import X
from vectors import gem
from .atelier import shape_size, streak
from .motifs import INK

DOOR = (7, 9, 10, 11)
BONE = "ffdb94"


@dataclass(frozen=True)
class Socket:
    row: int
    u: int
    kind: str
    channel: int
    move: int
    opened: float
    parent: int


def flash(p,index,channel,cold=False,code=False):
    """Fire a separate, short material pulse from an existing opening cue."""
    move = p.builtins[index]
    c = "a3fff1" if cold else "ffea9f" if code else "fff5c7"
    r,g,b = bytes.fromhex(c)
    params = {20:79,36:1,51:channel,7:r,8:g,9:b,45:0.048,46:0.117 if code else 0.072,47:0.30 if cold else 0.195,52:0}
    if move.get(62):
        params.update({62:1,57:move[57]})
    elif move.get(11):
        params.update({11:1,128:move[128],129:move[129]})
    x = move[2] if not code else X(X.beat(move[2])+0.24)
    if move.get(11) or move.get(62):
        p.responses[len(p.ob)] = index
    p.obj(1006,x,move[3] if move.get(11) else 821,params)


def wire(p):
    from .atelier import simulation
    _,_,hits=simulation()
    p.responses={}
    p.sockets={}
    p.keys={}
    p.gate_types=Counter()
    moves = {q[51]:idx for idx,q in enumerate(p.builtins) if q[1]==901}
    labels = {v:k for k,v in p.labels.items()}
    signals={}
    for j,o in enumerate(p.builtins):
        if o[1]!=207 or o[21] not in DOOR:
            continue
        gs=p.companions(o)
        if not gs:
            assert o[21]==11
            continue
        (handle,)=gs
        index=moves[handle]
        event=p.builtins[index]
        assert not event[28] and event[29]
        u = -1 if event[29]>0 else 1
        name=labels[handle]
        kind=("flight" if o[21] in (9,10) else "code" if o[21]==11 else "split" if name.startswith("iris ") else "key" if event.get(62) else "touch")
        if kind=="flight": assert u==(1 if o[21]==9 else -1)
        if kind=="code": assert u==-1
        pair=name.rsplit(" ",1)[0] if kind in ("flight","split") else name
        if pair not in signals:
            shade="44757a" if kind=="flight" else "000000" if kind=="code" else "915840"
            channel=p.locked("unseal | "+pair,shade,blend=kind=="code")
            flash(p,index,channel,kind=="flight",kind=="code")
            signals[pair]=channel
            p.gate_types[kind]+=1
        channel=signals[pair]
        if kind=="key": p.keys[event[2]]=channel
        p.sockets[j]=Socket(j,u,kind,channel,index,hits.get(index,X.beat(event[2])),handle)
    assert p.gate_types=={"flight":5,"code":11,"split":5,"key":25,"touch":53}
    assert len(p.responses)==83 and len(p.sockets)==109
    assert len(p.keys)==25


def key(p,channel):
    # Short twin ears in the setting, leaving the native ring unpainted.
    for s in (-1,1):
        p.oval(s*20.8,0,5.1,9.1,INK,10)
        p.oval(s*20.8,0,3.05,6,channel,11)
        p.shape(1888,s*21,0,21,28,channel,12,hd=True)


def sleeve(p, w,h, u, c, split=False, flight=False,rich=False):
    """A stepped iron shoe slides into a carved, immobile lintel."""
    cap = "346e7c" if flight else "92382b"
    rim = "a0e3d6" if flight else "d9924d"
    shade = "132c44" if flight else "3b1c2a"
    # Y zero is the open face of the frame. No projection into the gap.
    p.rect(0,-u*7,w+8,13.6,"090d1a")
    p.rect(0,-u*6.8,w+5.6,11.3,shade,1)
    p.rect(0,-u*11.5,w+9,2.2,cap,2)
    p.rect(0,-u*1.3,w+8,1.7,rim,3)
    p.rect(0,-u*3.1,w+6.4,1.55,c,4)
    p.rect(0,-u*6.8,w*.61,2.6,c,5)
    p.shape(1888,0,-u*4,w*2.5,37,c,6,hd=True)
    for side in [-1,1]:
        if split or rich:
            p.rect(side*(w/2+3),-u*9,4.25,14.5,INK,5)
            p.rect(side*(w/2+3),-u*7.45,2.14,10,c,6,hd=True)
            p.line(side*(w/2+4),-u*11,side*(w/2+10),-u*17,3.7,cap,6,hd=True)
        if rich:
            # Curved roof tips, stepping outwards on an apron.
            p.rect(side*(w/2+7.8),-u*5.3,11.5,5.7,shade,5,side*u*19)
            p.rect(side*(w/2+7.33),-u*3.33,10.8,1.22,rim,6,side*u*19,hd=True)
            gem(p,side*(w/2+2.97),-u*7.5,3.2,3.2,BONE,7,hd=True)


def receivers(p):
    # Receivers are set behind the entire playfield. Nothing that projects
    # beyond a moving collider is painted as a touchable or a landing edge.
    for j,gate in p.sockets.items():
        q=p.builtins[j]
        e=p.builtins[gate.move]
        x,y=q[2],q[3]
        w,h=shape_size(q)
        u=gate.u
        tip=y+u*h/2
        end=tip+e[29]
        split=gate.kind in ("flight","split")
        code=gate.kind=="code"
        rich=split or gate.kind=="key"
        shift=0
        gg=None
        if x+w>p.end_x:
            gg=p.group("horizon | twin lintel "+str(j))
            shift=150
            p.move(176.1,gg,shift,0,0.75)
        with p.place(x-shift,0,z=-106,layer=38,g=gg):
            # Shadows and catches are allowed to extend behind neighboring solids.
            # Each gallery receives identical settings. No early cue to solution.
            c=gate.channel
            if code:
                # Light the lane after the note has been taken, centered in the
                # wall thickness and just behind the path, never the next orb.
                p.shape(1888,0,y,w*4.1,h*1.1,c,4)
                p.rect(0,y+33.9,16,1.74,c,6)
                p.rect(0,y-33.9,16,1.74,c,6)
                continue
            with p.place(0,end):
                sleeve(p,w,h,u,c,split,gate.kind=="flight",rich)
            # Two recessed guide lines. They stay dim enough for native
            # arrows, and their reflection flares as the gate unseals.
            travel = abs(tip-end)
            if rich:
                half=(tip+end)*0.5
                # A side post fixed at the actual socket is a visual stop.
                for side in (-1,1):
                    xx=side*(w*.5+1.45)
                    p.rect(xx,half,1.5,travel,("22243a",0.57),0,hd=True)
                    streak(p,xx,tip,xx,end,1.41,c,2,hd=True)
                p.shape(1888,0,half,w*2.11,travel*1.85,c,1,hd=True)
            # Give hanging locks a home instead of floating in midair.
            root=y-u*h/2
            if not split and abs(root-end)>11:
                d=abs(root-end)
                p.rect(0,(root+end)/2,w*.9,d+1,"101829",1)
                p.rect(0,(root+end)/2,w*.62,d+1,"382038",2,hd=True)
                p.rect(0,(root+end)/2,w*.12,d+1,c,3,hd=True)
            if not split and u<0 and end<303:
                length=413-end
                p.rect(0,end+length/2,w*.68,length,"091527",0)
                p.rect(0,end+length/2,w*.45,length,p.lights["lacquer"],1,hd=True)
                p.rect(-w*.17,end+length/2,1.11,length,"ae643f",2,hd=True)


def caplight(p,gate,w,h):
    u,c=gate.u,gate.channel
    yy=u*(h/2-2.65)
    p.rect(0,yy,w*.88,1.43,c,27)
    p.shape(1888,0,yy,w*2.1,22,c,28,hd=True)
    if gate.kind in ("key","flight","split"):
        # A pair of dashes embedded in the foot, matching the orb ears.
        for t in (-1,1):
            p.rect(t*w*.32,yy-u*4.75,w*.072,5.6,c,27,hd=True)
