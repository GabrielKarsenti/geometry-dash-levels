"""The breathing waterline and the shafts of light below it."""

import itertools
from math import cos, radians, sin
from random import Random

from vectors import gem

from .art import plane
from .atelier import mist, streak

# Relative to the GD ground datum. Raise the ceiling pool with the high flights.
CEILING = (
    (0, 261),
    (9.35, 268),
    (10.89, 335),
    (12.3, 334),
    (13.3, 268),
    (16, 266),
    (18, 281),
    (21, 317),
    (23.85, 317),
    (24.61, 269),
    (28.3, 281),
    (29.6, 334),
    (39, 339),
    (40.4, 356),
    (46.62, 357),
    (47.67, 296),
    (54.5, 316),
    (57.3, 307),
    (60, 281),
    (63, 280),
    (64.6, 329),
    (79, 331),
    (80, 268),
    (83, 272),
    (84.4, 292),
    (86.6, 272),
    (88.9, 277),
    (90.32, 289),
    (92.3, 284),
    (94, 272),
    (95.3, 289),
    (96, 272),
    (99, 272),
    (101, 296),
    (104.3, 339),
    (111.7, 339),
    (113, 284),
    (120, 270),
    (123.4, 274),
    (125, 330),
    (126.25, 322),
    (128.35, 274),
    (131.45, 283),
    (132.56, 355),
    (135.7, 356),
    (137.6, 292),
    (140, 293),
    (142, 304),
    (144, 274),
    (145.8, 287),
    (147, 317),
    (148, 289),
    (149, 338),
    (154.6, 338),
    (156, 269),
    (160, 273),
    (162, 282),
    (164, 266),
    (170.7, 267),
    (172, 282),
    (175.4, 301),
    (176.5, 316),
    (177.3, 357),
)


def levels(p, tag, pairs, initial=0):
    grp = p.group(tag)
    p.alpha(0.024, grp, initial)
    last = 0
    for t, val, d in pairs:
        assert t >= last - 0.0001, (t, last)
        p.alpha(t, grp, val, d)
        last = t + d
    return grp


def sunrock(p, width, seed):
    """Faceted cells of light. Shared edges branch so no two rows read as a grid."""
    r = Random(seed)
    water = p.lights["foam"]
    n = 18
    knots = []
    for k in range(4):
        knots.append(
            [
                (
                    (-0.5 + (j + r.uniform(-0.38, 0.38)) / n) * width,
                    (-27 + k * 9.1) + r.uniform(-3.9, 4.2),
                )
                for j in range(n + 1)
            ]
        )
    for row in range(3):
        line = knots[row]
        for j, ((x, y), (u, v)) in enumerate(itertools.pairwise(line)):
            inlight = abs(x - 24) < 204
            size = r.uniform(0.7, 2.4) if row == 0 else r.uniform(1.2, 3.6)
            a, b = x + (u - x) * r.uniform(0.25, 0.7), (v + y) * 0.5 + r.uniform(-2.8, 2.8)
            c = water if inlight else "2481a3"
            streak(p, x, y, a, b, size, c, 12, hd=row == 0)
            streak(p, a, b, u, v, size * 1.42, c, 12, hd=row == 0)
            if row > 0:
                p.line(x, y, u, v, size * 0.35, c, 11, hd=True)
            if row > 0 and r.random() < 0.74:
                xx, yy = knots[row - 1][j]
                streak(p, x, y, xx, yy, 2.3, c, 12, hd=True)
                p.oval(xx, yy, r.uniform(3.1, 12.6), r.uniform(0.7, 2.1), c, 12, -6, hd=True)
            if inlight and row >= 1:
                p.glow(x, y, 42, 11, "4dbfee", 12, 0.38, hd=True)
                if j % 2:
                    gem(p, x, y, 26, 1.21, "fff3cb", 14, 8, hd=True)
    for j in range(85):
        x, y = r.uniform(-390, 390), r.uniform(-34, 30)
        w = r.uniform(2.6, 54)
        if j % 3 == 0:
            p.oval(x, y, w, 2.54, p.lights["upper"], 8, r.uniform(-14, 14), hd=True)
        else:
            gem(p, x, y, w, 0.62 if j % 2 else 1.24, water, 11, r.uniform(-8, 8), hd=True)


def beams(p):
    body = p.group("surface | vertical motion")
    for (t, y), (u, v) in itertools.pairwise(CEILING):
        if y != v:
            p.move(max(t, 0.025), body, 0, v - y, u - t, ease=1)
    veil = levels(
        p,
        "surface | submerge",
        [
            (5.5, 0.64, 3.53),
            (14, 1, 2),
            (24, 0.5, 3),
            (33, 0.26, 4),
            (38, 0.94, 2),
            (45.15, 0.33, 2.01),
            (47.61, 1, 0.44),
            (52, 0.62, 4),
            (59, 0.18, 4),
            (64, 0.58, 3.6),
            (74, 0.83, 3.76),
            (78.1, 0.24, 2.55),
            (83.1, 0.67, 3.44),
            (87, 1, 2),
            (93.54, 0.36, 2.1),
            (95.8, 1, 0.3),
            (99, 0.62, 3.84),
            (105, 0.19, 5.8),
            (112, 0.52, 0.87),
            (120, 0.73, 1),
            (125.4, 0.1, 2.33),
            (128, 0.98, 0.6),
            (134.88, 0.74, 2.54),
            (141, 0.18, 2.65),
            (146, 0.66, 2.38),
            (152, 0.79, 0.23),
            (158, 0.34, 2.7),
            (163, 0.18, 3),
            (167, 0, 3.6),
        ],
    )
    # A soft, gradual reveal of the sun at the surface. The world's colors
    # are shared by the texture, its reflected caustics, and the light shafts.
    with (
        plane(
            p,
            "surface | overhead",
            0.012,
            192,
            0,
            cx=92,
            y=CEILING[0][1] + 21,
            speed=0,
            z=-642,
            layer=12,
        ),
        p.place(g=[body, veil]),
    ):
        mist(p, 0, -2, 1030, -168, ("090f2b", 0.39), 1)
        mist(p, 0, -48, 951, -166, p.lights["upper"], 2)
        mist(p, 0, -68, 998, -212, ("041128", 0.51), 3)
        p.shape(1888, 56, -21, 633, 93, p.lights["ray"], 4)
        mist(p, 0, 88, 1020, -199, ("0c2b46", 0.34), 10)
        p.glow(50, -24, 535, 38, "39dff2", 8, 0.37, hd=True)
        p.glow(74, -17, 192, 64, "ffe7c5", 14, 0.4)
        p.glow(53, -22, 327, 26, "ffb65e", 14, 0.18, hd=True)
        drift = p.group()
        for j in range(14):
            p.move(0.035 + 14 * j, drift, (-1) ** j * 49, 0, 13.93, ease=1)
        with p.place(g=drift):
            sunrock(p, 842, 134)
        sway = p.group()
        for j in range(23):
            p.move(0.027 + 8 * j, sway, -21 * (-1) ** j, 0, 7.95, ease=1)
        rand = Random(201)
        with p.place(g=sway):
            for j in range(29):
                x = rand.uniform(-265, 286)
                dx = (x - 50) * rand.uniform(0.19, 0.34) - 15
                ang = dx * 0.74
                w = rand.uniform(4.66, 25.6)
                h = rand.uniform(109, 249)
                a = sin(radians(ang))
                b = cos(radians(ang))
                color = "50c3f0" if j % 4 else "8ae4ee"
                if j % 7 == 1:
                    color = "ffb977"
                mist(
                    p,
                    x + a * h * 0.5,
                    -20 - b * h * 0.5,
                    w,
                    -h,
                    (color, 0.106, True),
                    4,
                    ang,
                    hd=bool(j % 3),
                )
                p.glow(
                    x + a * h * 0.35,
                    -20 - b * h * 0.35,
                    h,
                    w * 2.9,
                    color,
                    5,
                    0.116,
                    ang - 90,
                    hd=bool(j % 3),
                )
                if j % 3 == 1:
                    streak(
                        p,
                        x,
                        -16,
                        x + a * h,
                        -16 - b * h,
                        w * 0.18,
                        (color, 0.117, True),
                        6,
                        hd=True,
                    )
        p.glow(9, -56, 340, 160, "1c89ce", 8, 0.18, hd=True)
        mist(p, 0, 87, 1000, -210, ("051331", 0.7), 15)


def plankton(p):
    # Keep very small particles off the path. Two broad currents instead of
    # hundreds of per-spark triggers.
    with plane(p, "particles | eider", 0.02, 191, 0, cx=95, y=0, speed=0, z=-144, layer=20, ld=True):
        for k in range(2):
            g = p.group()
            for j in range(12):
                dx = (1 if j % 2 else -1) * (72 + 21 * k)
                p.move(0.04 + j * 16, g, dx, (19 + 13 * k) * (-1) ** j, 15.9, ease=1)
            rnd = Random(116 + k)
            with p.place(g=g):
                for i in range(88):
                    u = rnd.uniform(-389, 391)
                    y = rnd.uniform(18, 343)
                    if 65 < y < 161 and abs(u + 92) < 61:
                        continue
                    d = rnd.uniform(0.43, 1.35)
                    c = "ffc274" if i % 3 else "7de8ff"
                    p.dot(u, y, d, (c, 0.49), 0)
                    if i % 5 == 1:
                        p.glow(u, y, 6.33, 6.33, c, 1, 0.46)
