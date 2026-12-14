"""The koi has passed through the gate and returns in a different form.

A freely animated spine carries the glass drawing. Solve for each bone's
root in its own parent space, departing from the same master centerline as
the artwork. Translation and rotation are native editor triggers.
"""

import itertools
from math import cos, pi, radians, sin
from random import Random

from vectors import bezier, gem

from . import tidewyrm as art
from .art import plane
from .atelier import pivot, taper

ROOTS = (0, 15, 30, 43, 56, 69, 82, 97, 112)
BEGIN = 109.78
KEYS = 31
DT = 0.404


def pose(fr, index):
    """Compute an unbroken wave from nape to tail tip with a slight phase lag."""
    dist = (0, 0)
    knots = []
    for k, (i, j) in enumerate(itertools.pairwise(ROOTS)):
        a, b = fr[i][:2]
        x, y = fr[j][:2]
        t = index * DT
        theta = (3.4 + 8 * (k / 7) ** 2) * sin(t * 2 * pi / 4.04 - k * 0.92) * min(1, index / 3)
        knots.append((*dist, theta))
        cs, sn = cos(radians(theta)), sin(radians(theta))
        dist = (
            dist[0] + (cs - 1) * (x - a) - sn * (y - b),
            dist[1] + sn * (x - a) + (cs - 1) * (y - b),
        )
    return knots


def breathe(p):
    glow = p.group("tide | waking dragon")
    p.alpha(96, glow, 0.22)
    for t in (112.32, 116.14, 119.66):
        p.alpha(t, glow, 1, 0.46)
        p.alpha(t + 0.48, glow, 0.21, 1.02)
    with p.place(g=glow, z=42):
        p.glow(160.5, 61.4, 33, 22, "ff8b23", 0, 0.84)
        p.oval(161, 61.33, 2.57, 1.72, "fff9ba", 1)
        p.glow(198, 49, 61, 55, "ff8a23", 0, 0.45)
    # A pair of currents is pulled ahead from the whiskers.
    for j, b in enumerate((112.11, 116.02, 119.14)):
        g = p.group()
        p.alpha(99, g, 0)
        p.alpha(b, g, 0.87, 0.33)
        p.move(b, g, 45, 15, 1.81, ease=3)
        p.alpha(b + 0.4, g, 0, 1.37)
        with p.place(200, 49, g=g, z=39, hd=True):
            for k in range(3):
                stroke = bezier((0, -4 + 2 * k), (56, 1 - 7 * k), (56, 32 - 7 * k), (99, 21 - 3 * k), 8)
                taper(p, stroke, [1.72, 0.11], ("fbab63", 0.75, True), 0)
                p.glow(42, k * 4, 116, 19, "ff8637", 0, 0.39, 19)


def swim(p):
    from .goldleaf import face
    from .lacquerdragon import scale_light, whisker

    fr = art.frames()
    assert len(fr) == ROOTS[-1] + 1
    poses = [pose(fr, n) for n in range(KEYS)]
    p.serpent = []
    for k, (i, j) in enumerate(itertools.pairwise(ROOTS)):
        travel = p.group(f"tide | drift {k}")
        flex = p.group(f"tide | bend {k}")
        with p.place(g=travel):
            axis = pivot(p, *fr[i][:2])
            p.serpent.append((travel, flex, axis))
            for index, (now, nxt) in enumerate(itertools.pairwise(poses)):
                dx, dy, da = [v - u for u, v in zip(now[k], nxt[k])]
                start = BEGIN + index * DT
                if k:
                    p.move(start, travel, dx * p.s, dy * p.s, DT - 0.003)
                p.rotate(start, flex, axis, -da, DT - 0.003)
            with p.place(g=flex):
                art.dorsal_flames(p, fr, i, j)
                art.body(p, fr, max(0, i - 1), min(j + 1, ROOTS[-1]))
                scale_light(p, fr, i, j)
                if k == 0:
                    art.barbels(p, False)
                    art.antlers(p, False)
                    art.mane(p)
                    art.head(p)
                    whisker(p)
                    art.beard(p)
                    face(p)
                    art.antlers(p, True)
                    art.barbels(p, True)
                    breathe(p)
                for t, length in ((0.2, 34), (0.58, 26)):
                    if i <= round(t * 112) < j:
                        for near in (True, False):
                            art.fin_cluster(p, fr, t, length, near)
                if k == 7:
                    art.tail_tuft(p, fr)
                # A shallow translucent ridge ties the facets together.
                for n in range(i, j, 4):
                    a, b = art.side(fr, n, 0.71)
                    p.glow(a, b, 42, 25, "ffa751", 24, 0.10, hd=True)
                    if (n + k) % 5 == 1:
                        p.oval(a, b, 1.85, 1, "ffe3b6", 25, hd=True)


def sea_spirit(p):
    with plane(
        p,
        "tide | dragon",
        110.05,
        122.29,
        116.05,
        cx=54,
        y=174,
        speed=-19.5,
        z=-305,
        layer=17,
        scale=0.658,
        fade=1.38,
    ):
        p.glow(0, 12, 694, 330, "1256a9", -11, 0.45)
        p.glow(38, 20, 518, 271, "0c74bc", -10, 0.37)
        ride = p.group("tide | bounding")
        for t, h, n in (
            (101.9, 25, 1.87),
            (103.91, -18, 1.33),
            (105.26, 13, 1.76),
            (107.05, -12, 0.92),
            (108, 7, 0.9),
            (108.93, -6, 0.84),
            (109.86, 24, 2.4),
        ):
            p.move(t + 8.2, ride, 0, h * 0.82, n, ease=1)
        with p.place(g=ride):
            p.glow(111, 44, 300, 210, "2d86c0", -4, 0.33)
            p.glow(134, 73, 189, 106, "ff9635", -3, 0.18)
            p.glow(-116, 43, 388, 217, "a35250", -4, 0.39)
            swim(p)
            # Gilt sediment becomes the palace embers after the dual.
            rng = Random(814)
            for k in range(4):
                g = p.group()
                b = 111.02 + k * 2.2
                p.alpha(100, g, 0)
                p.alpha(b, g, 0.88, 0.44)
                p.move(b, g, -121, 31, 2.73, ease=1)
                p.alpha(b + 1.36, g, 0, 1.27)
                with p.place(g=g, z=47, hd=True):
                    for j in range(26):
                        x = rng.uniform(-117, 96)
                        y = 48 + 31 * sin(x * 0.046) + rng.uniform(-19, 29)
                        gem(p, x, y, rng.uniform(2.5, 7), 1.31, "ffb956", 0, rng.uniform(-38, 27))
                        if j % 3 == 0:
                            p.glow(x, y, 21, 15, "ff9428", 1, 0.44)
        p.glow(204, 60, 166, 167, "ff9740", 52, 0.18)
