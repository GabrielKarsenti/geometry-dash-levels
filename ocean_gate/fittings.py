"""Play plane. Dressing is registered to each serialized object's pre-move transform."""

from layout import X
from render_plan import ORBS, PORTALS, SPEED
from vectors import gem

from .atelier import GOLD, SUN, blade, shape_size
from .blossoms import starwheel
from . import locks, thresholds
from .pier import face
from .regalia import pearl
from .floodwood import leaf as latch
from .reef_arms import hazard
from .atelier import simulation

BASALT = "071223"
ENAMEL = "101e33"
SHADE = "081427"
GILT = "b17243"
FIRE = "ff7453"
RIM = "ffb063"
VINE = "723c45"
JADE = "277176"


def traffic(p):
    thresholds.entrances(p)
    # Stop blocks and J blocks retain their normal behavior and have no illustration.
    for idx, o in enumerate(p.builtins):
        i, x, y = o[1], o[2], o[3]
        first = len(p.ob)
        b = X.beat(x)
        if i in ORBS:
            s = o.get(32, 1)
            # Leave late-revealed memory rings on their original reveal group.
            with p.place(x, y, g=p.companions(o), s=s, z=-14, layer=35):
                pearl(p, i, b, o)
                if x in p.keys:
                    locks.key(p,p.keys[x])
        elif i in PORTALS:
            with p.place(x, y, z=-13, layer=36, g=p.companions(o)):
                thresholds.aperture(p,idx,i,x,45 * o.get(129, 1),o.get(128,1))
        elif i in SPEED:
            hue, cnt = SPEED[i]
            with p.place(x, y, z=-18, layer=34):
                # A pair of trim pieces leaves the native chevron count readable.
                h = o.get(129, 1) * 16 + 3
                for u in (-1, 1):
                    gem(p, 0, h * u, 20 + cnt * 4, 2.7, "bd8658", 1)
                    gem(p, 0, (h + 1) * u, 6, 6.5, "ffca73", 2)
                p.glow(0, 0, 66, 90, hue, 0, 0.18, hd=True)
        elif i == 35:
            with p.place(x, y, z=-14, layer=34):
                p.rect(0, 0, 35, 5, BASALT, 1)
                p.rect(0, -1, 32, 2, GOLD, 2)
                for u in (-1, 1):
                    gem(p, 17 * u, 3, 3, 8, SUN, 3)
                p.glow(0, 1, 44, 13, "ffcd45", 4, 0.61)
        elif i in (3624, 3628) and o.get(20) == 3:
            # A dark keyline reads over the bright water and the final sky.
            with p.place(x, y, layer=33, z=6):
                if i == 3624:
                    gem(p, 0, 0, 10.8, 14.5, BASALT, 1)
                    gem(p, 0, 0, 4.1, 6.4, "fff6c1", 5, hd=True)
                    p.glow(0, 0, 31, 31, "ffac32", 2, 0.28, hd=True)
                else:
                    blade(p, 0, 0, 13.5, 11.3, BASALT, 1, -o.get(6, 0))

        if len(p.ob) > first:
            p.orb_bindings[idx] = (first, len(p.ob))


def fang(p, w, h, flip, j):
    u = -1 if flip else 1
    a = 180 if flip else 0
    # The crisp rim follows the literal tip. The blade facet stays inside it.
    blade(p, 0, 0, w, h, "ffbf8b", 0, a)
    blade(p, 0, -u * 0.037 * h, w * 0.86, h * 0.90, "f15847", 1, a)
    blade(p, 0, -u * 0.083 * h, w * 0.72, h * 0.79, "561f32", 2, a)
    blade(p, 0, -u * 0.151 * h, w * 0.64, h * 0.66, "13122a", 3, a)
    gem(p, 0, -u * 0.092 * h, w * 0.16, h * 0.47, p.lights["embers"], 4)
    gem(p, -w * 0.168, -u * 0.032 * h, w * 0.069, h * 0.78, "ffd39c", 4, -u * 23, hd=True)
    p.rect(0, -u * h * 0.427, w * 0.92, h * 0.101, "602733", 3)
    if min(w, h) > 25:
        for side in (-1, 1):
            gem(
                p,
                w * 0.154 * side,
                -u * h * 0.305,
                w * 0.106,
                h * 0.283,
                "ff8154",
                5,
                -u * side * 35,
                hd=True,
            )
        p.dot(0, -u * h * 0.335, w * 0.121, "ffdc83", 6, hd=True)
    p.glow(0, -u * 0.17 * h, w * 1.52, h * 0.83, "f54c2c", 5, 0.28, hd=True)


def cast(p):
    moves = {o[51]: o.get(29, 0) for o in p.builtins if o[1] == 901}
    drift = {o[51]: o.get(28, 0) for o in p.builtins if o[1] == 901}
    wheels = iter(p.route.wheels)
    m,_,_=simulation()
    p.flowers=set()
    # A single punctuation mark at each full phrase, with one bouquet
    # where the guardian opens its wings. Everything else is cut coral.
    bouquet={1,34,99,180,181,182,183,188,227,377,390,411}
    j = 0
    for idx, o in enumerate(p.builtins):
        i = o[1]
        if i not in (207, 216, 1707):
            continue
        x, y = o[2], o[3]
        w, h = shape_size(o)
        gs = p.companions(o)
        first = len(p.ob)
        b = X.beat(x + sum(drift.get(g, 0) for g in gs))
        if i == 207:
            c = o[21]
            if x + w * 0.5 > p.end_x:
                # Store the last door's engraving slightly upstream to keep
                # the native finish identical. It follows the same moving jaw.
                inset = p.group(f"horizon | arch trim {idx}")
                p.move(176.1, inset, 150, 0, 0.75)
                gs.append(inset)
                x -= 150
            if c in (7, 9, 10, 11):
                # Face the retracting end of a door. Only the actual moving
                # barrier is clad, not its opening.
                gate = p.sockets.get(idx)
                u = gate.u if gate else -1
                with p.place(x, y, g=gs, z=-42, layer=32):
                    if c == 11 and h > 90:
                        p.rect(0,0,w,h,"101a2c",0)
                        for off in (-43.5,43.5):
                            with p.place(y=off):
                                latch(p,w,h-87,-1,True,False,b)
                    else:
                        latch(p, w, h, u, c == 11, c in (9, 10), b)
                    if gate and c != 11:
                        locks.caplight(p,gate,w,h)
            else:
                u = -1 if c == 3 else 1
                final_y = y + sum(moves.get(g, 0) for g in gs)
                floating = final_y > h / 2 + 2 and final_y + h / 2 < 375
                with p.place(x, y, g=gs, z=-79, layer=30):
                    face(p, w, h, u, b, idx, floating)
        elif i == 216:
            with p.place(x, y, g=gs, z=-8, layer=31):
                fang(p, w, h, o.get(6, 0) == 180, idx)
        elif i == 1707:
            wheel = next(wheels)
            assert abs(wheel.x - X(b)) < 0.004
            with p.place(x, y, g=gs, z=-10, layer=31):
                r=13.5*o[32]
                if j in bouquet:
                    p.flowers.add(idx)
                    starwheel(p,r,b,j,wheel.kind)
                else:
                    # Anchor floor beds upward and roof beds down. Floating
                    # fins present a different profile to the nearest player.
                    y_live=min([m.at(b,lane) for lane in (0,1)],key=lambda yy:abs(yy-wheel.y))
                    side=1 if y_live>wheel.y else -1
                    if wheel.kind not in ("crown","boil","barnacle") and 34<wheel.y<221:
                        side=0
                    hazard(p,r,b,j,wheel.kind,side)
            j += 1
        p.skin_bindings[idx] = (first, len(p.ob))
    assert j == len(p.route.wheels)
