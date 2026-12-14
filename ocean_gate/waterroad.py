"""The second view after the catch, and the light the ferry left behind.

The camera turns from the side of the ship to a low chase angle. The new
view is drawn in its own perspective. The support of each animated surface
is a moving group, and every independent rotation has a local hinge.
"""

import itertools
from math import cos, pi, sin
from random import Random

from vectors import gem

from . import homefire, homewing, lastshore, skimming
from .atelier import pivot
from .bay import postgate
from .homecoming import GILT, INK, MILK, keys

# v is the signed vertical flex of the wingtips. The strokes are deliberately
# asymmetrical in time. The skimming pose bottoms out just before the bass.
STROKES = (
    (188.24, 0.07),
    (189.83, 0.94),
    (191.49, -0.8),
    (192.83, 1.0),
    (194.62, -0.67),
    (196.55, 0.8),
    (198.91, -0.25),
)
PATH = (
    (188.22, -71, 65, 0),
    (189.93, -27, 2, 1),
    (191.59, 15, -36, 1),
    (192.07, 17, -33, 2),
    (193.91, 7, 12, 3),
    (196.36, -1, 48, 1),
    (198.97, 0, 52, 3),
)


def rear_view(p):
    """Use hand-inked exposures for the curvature, continuous flight for the body."""
    path = p.group("voyage | back of the rider")
    bank = p.group("voyage | roll")
    distance = p.group("voyage | diminishing span")
    keys(p, path, PATH)
    p.alpha(198.31, path, 0, 0.50)
    with p.place(PATH[0][1], PATH[0][2], g=path, z=531, layer=46):
        hinge = pivot(p)
        p.scale(188.22, distance, hinge, 0.043, 10.76)
        for t, turn, dur in (
            (188.24, 12, 1.33),
            (189.58, -18.5, 2.13),
            (191.73, 1.8, 0.90),
            (192.65, 14, 1.66),
            (194.33, -10, 1.93),
            (196.29, 1.4, 1.65),
        ):
            p.rotate(t, bank, hinge, turn, dur, ease=1)
        # Only the foreshortened folds and the flexing tail need redraws.
        # Keep the saddle and head continuously visible through each change.
        sequence = []
        levels = 25
        for (a, from_f), (b, to_f) in itertools.pairwise(STROKES):
            frames = round((b - a) * 16)
            for i in range(frames):
                f = from_f + (to_f - from_f) * (0.5 - 0.5 * cos(pi * i / frames))
                pose = round((f + 1) * 0.5 * (levels - 1))
                if not sequence or pose != sequence[-1][1]:
                    sequence.append((a + (b - a) * i / frames, pose))
        poses = {i: p.group("voyage | wing pose " + str(i)) for i in sorted({i for _, i in sequence})}
        p.wing_keys = sequence
        p.poses = poses
        for g in poses.values():
            p.alpha(182, g, 0)
        prev = None
        for t, k in sequence:
            if prev is not None:
                p.alpha(t, poses[prev], 0)
            p.alpha(t, poses[k], 1)
            prev = k
        rng = Random(5108)
        spots = [
            (rng.uniform(0.1, 0.9), rng.uniform(-0.6, 0.8), rng.uniform(0.9, 1.9)) for _ in range(9)
        ]
        with p.place(g=[bank, distance], s=1.44):
            for k, g in poses.items():
                f = k * 2 / (levels - 1) - 1
                with p.place(g=g):
                    frame = homewing._span(f)
                    for side in (-1, 1):
                        homewing._wing(p, frame, side, f, spots)
                    homewing._tail(p, f)
            for side in (-1, 1):
                homewing._horn(p, side)
            homewing._body(p, 0.03)
            homewing._saddle(p)
            from .oath import marks

            with p.place(z=27):
                marks(p, "sun")
            # A hot thread at the rider's back hands off to the horizon.
            p.glow(0, -3.9, 41, 21, "ff9035", 21, 0.49)
            for sign in (-1, 1):
                p.oval(sign * 5.4, -5.8, 4.2, 1.37, "ffc877", 24, sign * 11, hd=True)


def skim(p):
    # The upstroke raises a sheet of spray from EACH tip. It falls back and
    # leaves a long wake moving out of frame below the camera.
    ring = p.group("voyage | contact")
    p.alpha(183.02, ring, 0)
    p.alpha(190.51, ring, 0.82, 0.96)
    p.alpha(191.48, ring, 0, 1.27)
    with p.place(14, -105, g=ring, z=353, layer=45):
        p.shape(1888, 0, 9, 282, 57, ("0e1936", 0.69), 1)
        p.shape(1888, 0, 6, 138, 21, ("180c32", 0.56), 2)
        p.oval(4, 0, 149, 2.3, ("d47546", 0.61), 4)
        p.glow(0, 1, 271, 22, "ff9d53", 3, 0.5)
    for side in (-1, 1):
        start = 191.28 + (0.14 if side > 0 else 0)
        splash = p.group("voyage | spray " + str(side))
        spread = p.group()
        p.alpha(183.6, splash, 0)
        p.alpha(start, splash, 1, 0.245)
        p.alpha(start + 0.92, splash, 0, 1.03)
        p.move(start, splash, side * 41, -7, 1.02, ease=3)
        p.move(start + 1.03, splash, side * 49, -45, 1.27, ease=2)
        with p.place(15 + side * 30, -97, z=575, g=splash, layer=46):
            origin = pivot(p)
            p.scale(start, spread, origin, 3.55, 0.97, ease=3)
            with p.place(s=0.354 if side == 1 else 0.313, g=spread):
                skimming.curl(p, side)
        # Droplets travel on distinct elliptical arcs. Nothing is suspended.
        rng = Random(33 + side)
        for j in range(8):
            o = p.group()
            fly = start + 0.13 + rng.uniform(0, 0.34)
            high = rng.uniform(15, 54)
            length = rng.uniform(52, 99)
            dur = rng.uniform(0.67, 1.38)
            p.alpha(182.9, o, 0)
            p.alpha(fly, o, 1, 0.15)
            p.alpha(fly + dur * 0.65, o, 0, dur * 0.39)
            p.move(fly, o, side * length, 0, dur)
            p.move(fly, o, 0, high, dur * 0.41, ease=3)
            p.move(fly + dur * 0.42, o, 0, -high - 18, dur * 0.58, ease=2)
            with p.place(16 + side * rng.uniform(53, 119), -83, g=o, z=611, hd=True, layer=46):
                p.oval(0, 0, rng.uniform(2, 6), 1.64, "ffdb92", 1, 21 * side)
                p.glow(0, 0, 18, 13, "ffaa45", 2, 0.77)
        for k in range(4):
            t = 191.62 + k * 0.47
            out = p.group()
            p.alpha(183, out, 0)
            p.alpha(t, out, 0.83, 0.24)
            p.alpha(t + 1.11, out, 0, 1.12)
            p.move(t, out, side * (100 - k * 11), -106, 2.58, ease=2)
            with p.place(side * (56 + k * 4), -92 + 12 * k, s=1.49 - k * 0.18, z=382, g=out, layer=45):
                skimming.glint(p)
    # Perspective ripples move faster as they approach the lens.
    for k in range(11):
        spread = p.group()
        t = 189.86 + k * 0.58
        p.alpha(185, spread, 0)
        p.alpha(t, spread, 0.84, 0.41)
        p.alpha(t + 2.1, spread, 0, 0.81)
        p.move(t, spread, 0, -157, 2.96, ease=2)
        with p.place((1.5 * sin(k)) * 31, -50 + k * 3.51, z=369, layer=45, g=spread):
            gem(p, 7, 0, 162 - 8 * k, 2.05, "ffba67", 0)
            gem(p, -28, 2, 66 - 3 * k, 1.25, "fff1c6", 1)
            p.glow(0, 2, 146, 16, "ffa55a", 2, 0.29, hd=True)


def sanctuary(p):
    """The same lintel comes out of the water. The sea cuts its silhouette."""
    lift = p.group("voyage | door rising")
    p.move(191.17, lift, 0, 133, 2.62, ease=1)
    p.alpha(183, lift, 0)
    p.alpha(191.45, lift, 1, 0.58)
    with p.place(0, -134, z=193, g=lift, layer=44):
        postgate(p, 0, 0, 1.76, 0, lit=True, ropes=True)
    mirror = p.group("voyage | posts in water")
    p.alpha(185, mirror, 0)
    p.alpha(192.63, mirror, 0.8, 1.12)
    p.alpha(201.25, mirror, 0.33, 3.65)
    rng = Random(5731)
    with p.place(z=258, g=mirror, layer=44):
        for s in [-1, 1]:
            for i in range(15):
                v = i**1.13 * 2.82
                gem(
                    p,
                    52 * s + rng.uniform(-4, 4),
                    -v - 1.45,
                    23 + i / 4,
                    3.59 if i < 6 else 2.73,
                    ("271636", 0.77),
                    0,
                )
                if i % 3 != 1:
                    gem(p, 45 * s + rng.uniform(-3, 3), -v - 2, 10, 1.45, "ffa360", 1, hd=True)
            p.glow(49 * s, 0, 66, 24, "ff8c40", 2, 0.63)
        for i in range(4):
            gem(p, 6 * sin(i), -54 - 2.86 * i, 183 - i * 19, 2.8, "5c2842", 1)
    # Light enters the empty opening as the manta slips into the distance.
    out = p.group("voyage | sunrise in the gate")
    p.alpha(183, out, 0)
    p.alpha(196.21, out, 0.27, 1.26)
    p.alpha(197.55, out, 1, 1.26)
    p.alpha(198.89, out, 0, 2.13)
    with p.place(0, 52, layer=46, g=out, z=635):
        p.shape(1888, 0, 0, 205, 184, ("ffed91", 0.71))
        p.glow(0, 0, 224, 214, "ffc263", 1, 0.65)
        p.glow(0, 0, 316, 52, "ffd171", 1, 0.47)
        gem(p, 0, 0, 184, 2.92, "ffe2a8", 4)
        gem(p, 0, 0, 3.47, 100, "fff7cf", 5)
        p.glow(0, 0, 62, 61, "fffeae", 6, 0.89)


def return_light(p):
    # The ember's reflection outlives the guardian. It describes the path
    # that the paper boat will rise into on the resolve.
    spark = p.group("voyage | passenger returns")
    p.alpha(183, spark, 0)
    p.alpha(198.38, spark, 1, 0.43)
    p.alpha(201.06, spark, 0, 0.76)
    track = [(198.24, 0, 51, 0), (199.13, -26, 61, 3), (199.9, 12, -15, 2), (200.85, 51, -54, 3)]
    keys(p, spark, track)
    with p.place(0, 51, g=spark, layer=46, z=638):
        p.glow(0, 0, 139, 83, "ff9e3c", 0, 0.72)
        p.glow(0, 0, 43, 43, "ffed89", 1, 0.94)
        gem(p, 0, 0, 37, 2.35, MILK, 2)
        gem(p, 0, 0, 2.45, 29, "ffeac9", 3)
        p.dot(0, 0, 4.6, "fff3b3", 3)
    # An unbroken, narrowing stroke of gold. Each stroke vanishes in order.
    for j in range(23):
        t = 198.52 + j * 0.095
        k = next(k for k, (b, *_) in enumerate(track[1:]) if b >= t)
        a, x, y, _ = track[k]
        b, u, v, ease = track[k + 1]
        f = (t - a) / (b - a)
        f = f**2 if ease == 2 else 1 - (1 - f) ** 2
        g = p.group()
        p.alpha(183, g, 0)
        p.alpha(t, g, 1, 0.18)
        p.alpha(t + 0.19, g, 0, 0.79)
        with p.place(x + (u - x) * f, y + (v - y) * f, z=639, g=g, layer=46):
            p.glow(0, 0, 19, 17, "ffb13f", 0, 0.68)
            p.oval(0, 0, 2.51, 1.71, "fff2ad", 1, hd=j % 3 == 0)


def paperlight(p):
    # Close-up, the guardian now appears as ink on folded paper.
    hull = p.group("voyage | ferry")
    tilt = p.group("voyage | paper roll")
    change = p.group("voyage | near water")
    wake = p.group("voyage | mirror")
    p.alpha(181, hull, 0)
    p.alpha(199.96, hull, 1, 0.96)
    keys(
        p,
        hull,
        [(199.92, 51, -76, 0), (201.24, 57, -84, 3), (204.7, 90, -80, 1), (207.56, 102, -84, 1)],
    )
    with p.place(51, -76, g=hull, z=554, layer=46):
        joint = pivot(p)
        p.scale(199.91, change, joint, 2.21, 4.37, ease=3)
        for j in range(5):
            t = 199.97 + j * 1.57
            p.rotate(t, tilt, joint, (-1) ** j * (3.6 if j == 0 else 6.9), 1.55, ease=1)
            p.move(t, wake, (-1) ** j * 2.4, (-1) ** j * 1.39, 1.49, ease=1)
        with p.place(g=change, s=0.74):
            with p.place(g=[tilt, wake], z=2):
                homefire.reflection(p)
            with p.place(g=tilt, z=14):
                homefire.lantern(p)
            p.glow(-1, 22, 193, 182, "ff5f1c", 1, 0.34)
            p.glow(0, 1, 147, 27, "ff9433", 2, 0.49)
            for sign in (-1, 1):
                gem(p, sign * 41, -1.13, 67, 1.46, "ffcc67", 58)
                gem(p, sign * 34, -3.36, 40, 1.13, "ff9834", 58)
            pulse = p.locked("voyage | cinder", "ffaf45")
            gem(p, -2, 48, 5, 3.36, pulse, 57)
            for t in (200, 202, 204, 206):
                p.pulse(t, pulse, "fffacf", 1.03, up=0.097)
    for j in range(3):
        rip = p.group()
        t = 200.1 + j * 1.9
        p.alpha(183, rip, 0)
        p.alpha(t, rip, 0.72, 0.38)
        p.alpha(t + 0.73, rip, 0, 1.45)
        p.move(t, rip, -17, -14, 2.09, ease=3)
        with p.place(-41 + j * 33, -83, z=554, g=rip, layer=46):
            gem(p, 0, -2, 77, 1.76, "ffcc86", 2)
            gem(p, 35, -1, 48, 0.83, "ffc270", 2)
            p.glow(15, 0, 87, 11, "ff9737", 2, 0.3)


def flotilla(p):
    """One small light for each of the eleven remembered choices."""
    for j, (x, y, s) in enumerate(
        (
            (-64, -51, 0.41),
            (-128, -27, 0.29),
            (-171, -56, 0.6),
            (-229, -29, 0.29),
            (-237, -82, 0.73),
            (165, -41, 0.43),
            (93, -16, 0.18),
            (197, -65, 0.56),
            (237, -32, 0.33),
            (274, -78, 0.62),
            (-18, -18, 0.19),
        )
    ):
        turn = 201.32 + j * 0.407
        boat = p.group()
        p.alpha(184.31, boat, 0)
        p.alpha(turn, boat, 1, 0.56)
        p.move(turn, boat, -8 + 10 * sin(j), 1.61 * sin(j + 2), 207.6 - turn)
        with p.place(x, y, g=boat, z=464, layer=45, s=s):
            p.oval(0, 0, 65, 4, INK, 0)
            p.rect(0, 15, 22, 31, "e3662d", 1)
            p.rect(0, 14, 18, 26, GILT, 2)
            p.rect(0, 14, 12, 18, MILK, 3)
            p.rect(0, 30, 27, 2, INK, 4)
            p.rect(0, 3, 29, 2, INK, 4)
            p.glow(0, 19, 96, 92, "ff7927", 1, 0.75)
            for k in range(5):
                gem(p, 3 * cos(j + k), -3 - k * 4, 32 - 3 * k, 2.8, "ff8e2e", 4)
            p.glow(0, -9, 41, 49, "ff9134", 1, 0.45)
            gem(p, -11, 1, 76, 2.51, "ffb554", 5)


def coastline(p):
    """The closer shores slip outward as the rider descends."""
    for side in (-1, 1):
        dolly = p.group("voyage | island " + str(side))
        keys(
            p,
            dolly,
            [
                (188.25, side * 12, -12, 0),
                (193.5, side * 44, -14, 1),
                (199.96, side * 63, -17, 3),
                (206.8, side * 39, -9, 1),
            ],
        )
        with p.place(side * 12, -12, s=1.13 if side < 0 else 1.22, z=301, g=dolly, layer=45):
            lastshore.bank(p, side)


def journey(p):
    coastline(p)
    sanctuary(p)
    rear_view(p)
    skim(p)
    return_light(p)
    paperlight(p)
    flotilla(p)
