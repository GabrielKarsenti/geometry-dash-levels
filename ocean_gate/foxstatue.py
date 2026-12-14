"""The fox sentinel: an ancient carved kitsune guarding the memory gate.

sentinel(p, lit=False) draws a seated stone fox on a plinth, in right-facing
three-quarter profile: upright twin ears, a narrow closed eye, a tall flame curl
of tail rising behind the back, a cinnabar bib with a gold flame-jewel crest,
a gilded collar and a straw rope. Submerged dark carved stone in large planes
of cool blue, turquoise and patina, streaked with moss and old gold.
lit=True wakes it: a warm line along the eye, a bright gilt line on the collar
and crest, and reflected orange light on the muzzle. No glows.

Bounds x -69..72, y 0..178, plinth at the bottom centre. Relative z 0..45.
Mirror freely for the flanking pair. Static art only.
"""

import itertools
from math import hypot, sin

from vectors import bezier, gem

from .atelier import blade, path, poly, taper

DEEP = "0d1820"
SHADOW = "16242e"
STONE = "24404a"
STONE_MID = "2f525a"
STONE_LIT = "3a6268"
PATINA = "4f8a7e"
PATINA_LIT = "6aa596"
MOSS = "4c7a52"
MOSS_LIT = "6a9a62"
GROOVE = "1a2c34"
GOLD_OLD = "a08546"
GOLD_LIT = "e0b25a"
GOLD_WARM = "f2c060"
CINNABAR = "a3402e"
CINNABAR_DARK = "70281f"
CINNABAR_LIT = "c4583a"
CINNABAR_WORN = "8a4a3a"
ROPE = "8c7a56"
ROPE_DARK = "5e5038"
ROPE_LIT = "b09c6c"
EMBER = "f5a54a"
EMBER_STONE = "8f5a3a"
EMBER_EDGE = "d9833f"

TAIL = ((-25, 44), (-43, 58), (-50, 80), (-49, 104), (-39, 124), (-23, 134), (-11, 128), (-15, 118))
TAIL_WIDTH = ((0, 14), (0.2, 22), (0.45, 25), (0.65, 21), (0.8, 14), (0.92, 7), (1, 2.5))

BODY = [
    (14, 128),
    (6, 118),
    (-6, 104),
    (-20, 92),
    (-32, 80),
    (-40, 66),
    (-44, 52),
    (-42, 40),
    (-36, 36),
    (-4, 36),
    (4, 44),
    (14, 60),
    (24, 70),
    (40, 64),
    (42, 82),
    (46, 100),
    (48, 114),
    (44, 124),
    (30, 124),
]
HEAD = [
    (14, 126),
    (12, 140),
    (18, 152),
    (28, 159),
    (40, 159),
    (50, 154),
    (58, 147),
    (66, 141),
    (71, 138),
    (70, 134),
    (64, 132),
    (54, 130),
    (44, 124),
    (30, 121),
]


def catmull(pts, n):
    ext = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = ext[i : i + 4]
        for k in range(n):
            t = k / n
            out.append(
                tuple(
                    0.5
                    * (
                        2 * q
                        + (-o + r) * t
                        + (2 * o - 5 * q + 4 * r - s) * t * t
                        + (-o + 3 * q - 3 * r + s) * t**3
                    )
                    for o, q, r, s in zip(a, b, c, d)
                )
            )
    out.append(pts[-1])
    return out


def tail_width(t):
    for (t0, w0), (t1, w1) in itertools.pairwise(TAIL_WIDTH):
        if t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return TAIL_WIDTH[-1][1]


def tail_frames():
    pts = catmull(TAIL, 6)
    m = len(pts) - 1
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, m)]
        L = hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / L, (by - ay) / L
        out.append((x, y, ty, -tx, tail_width(i / m)))
    return out


def strip(p, fr, i0, i1, off, share, col, z, ends=False, **kw):
    pts, ws = [], []
    for j, i in enumerate(range(i0, i1 + 1)):
        x, y, nx, ny, w = fr[i]
        u = j / max(1, i1 - i0)
        s = share * (max(0.0, sin(3.14159 * u)) ** 0.5 if ends else 1)
        pts.append((x + nx * off * w / 2, y + ny * off * w / 2))
        ws.append(max(0.5, s * w))
    taper(p, pts, ws, col, z, **kw)


def plinth(p):
    p.rect(0, 6, 128, 12, SHADOW, 0)
    p.rect(0, 11.3, 128, 1.4, STONE, 1)
    p.rect(0, 20, 112, 16, STONE, 1)
    p.rect(0, 20, 92, 9, SHADOW, 2)
    p.rect(0, 15.9, 92, 0.8, STONE_LIT, 3, hd=True)
    for x in (-44, 44):
        p.rect(x, 20, 1.2, 12, STONE_LIT if x > 0 else DEEP, 3)
    path(p, bezier((-40, 19), (-24, 25), (-12, 15), (0, 20), 8), 0.8, PATINA, 3, hd=True)
    path(p, bezier((0, 20), (12, 25), (24, 15), (40, 19), 8), 0.8, PATINA, 3, hd=True)
    p.rect(0, 32, 122, 8, STONE_MID, 4)
    p.rect(0, 35.2, 120, 1.6, STONE_LIT, 5)
    p.rect(0, 28.6, 118, 1.2, DEEP, 5)
    p.rect(52, 32, 18, 8, STONE_LIT, 5)
    gem(p, 4, 36.4, 96, 2.6, SHADOW, 6)
    p.rect(0, 25.2, 100, 0.7, GOLD_OLD, 4, hd=True)
    for x, y, h in ((-50, 24, 9), (-21, 23, 7), (18, 24, 10), (47, 22, 6), (-58, 8, 6), (36, 8, 5)):
        gem(p, x, y, 1.5, h, MOSS, 6)
        gem(p, x + 0.4, y + h * 0.25, 0.7, h * 0.5, MOSS_LIT, 7, hd=True)
    for x in (-36, -6, 30):
        gem(p, x, 36.3, 14, 1.6, MOSS, 7)
    for x, y in ((-60, 2), (61, 30), (-58, 30)):
        p.shape(693, x, y, 3 if x > 0 else -3, 3, DEEP, 7, hd=True)


def tail(p):
    fr = tail_frames()
    m = len(fr) - 1
    strip(p, fr, 0, m, 0, 1, STONE, 9)
    strip(p, fr, 0, m - 2, -0.5, 0.42, SHADOW, 10)
    strip(p, fr, 1, m - 3, 0.45, 0.34, STONE_LIT, 10)
    strip(p, fr, round(0.72 * m), m, 0.05, 0.8, PATINA, 11, ends=True)
    strip(p, fr, round(0.76 * m), m - 1, 0.3, 0.3, PATINA_LIT, 12, ends=True, hd=True)
    for off in (-0.15, 0.18):
        path(
            p,
            [
                (x + nx * off * w / 2, y + ny * off * w / 2)
                for x, y, nx, ny, w in fr[2 : round(0.8 * m)]
            ],
            0.8,
            GROOVE,
            12,
            hd=True,
        )
    gem(p, -50, 92, 1.4, 12, MOSS, 12, 4)


def body(p):
    poly(p, [(12, 36), (26, 36), (26, 76), (16, 78), (13, 60)], SHADOW, 14)
    poly(p, [(12, 36), (26, 36), (26, 40), (14, 40)], DEEP, 14)
    poly(p, BODY, STONE, 15)
    poly(
        p,
        [
            (6, 118),
            (-6, 104),
            (-20, 92),
            (-32, 80),
            (-40, 66),
            (-44, 52),
            (-42, 40),
            (-30, 42),
            (-26, 60),
            (-14, 80),
            (0, 98),
            (12, 112),
        ],
        SHADOW,
        16,
    )
    poly(
        p,
        [
            (30, 124),
            (44, 124),
            (48, 114),
            (46, 100),
            (42, 82),
            (40, 66),
            (34, 72),
            (36, 90),
            (38, 108),
            (34, 120),
        ],
        STONE_LIT,
        16,
    )
    # Carved fur on the chest.
    for k in range(4):
        y = 76 + 9 * k
        path(p, [(30, y), (36, y + 3), (42, y + 1)], 0.7, GROOVE, 17, hd=True)
    # The haunch and hind paw.
    p.oval(-20, 58, 46, 42, STONE, 18, 20)
    p.oval(-14, 64, 30, 26, STONE_MID, 19, 20)
    p.oval(-10, 69, 14, 9, STONE_LIT, 19, 30, hd=True)
    path(p, bezier((-2, 42), (4, 58), (2, 72), (-8, 82), 8), 1.2, DEEP, 19)
    poly(p, [(-18, 36), (6, 36), (10, 40), (2, 44), (-14, 43)], STONE, 20)
    for x in (-6, 0):
        p.line(x, 36, x + 1, 41, 0.6, GROOVE, 20, hd=True)
    # Near foreleg and paw.
    poly(p, [(26, 36), (42, 36), (42, 44), (40, 62), (38, 80), (28, 84), (27, 60)], STONE, 21)
    poly(p, [(36, 40), (42, 40), (40, 62), (38, 78), (34, 78), (36, 60)], STONE_LIT, 22)
    poly(p, [(24, 36), (44, 36), (46, 40), (40, 43), (26, 42)], STONE_MID, 23)
    for x in (34, 39):
        p.line(x, 36, x, 41, 0.6, GROOVE, 24, hd=True)
    # Moss streaks on the back, haunch and shoulder.
    for x, y, h, a in (
        (-24, 86, 12, -30),
        (-36, 64, 10, -10),
        (-12, 98, 9, -40),
        (6, 50, 8, 0),
        (40, 52, 9, 4),
    ):
        gem(p, x, y, 1.6, h, MOSS, 24, a)
        gem(p, x, y + h * 0.2, 0.7, h * 0.5, MOSS_LIT, 25, a, hd=True)


def regalia(p, lit):
    bib = [
        (10, 114),
        (20, 111),
        (30, 110),
        (40, 111),
        (45, 114),
        (44, 104),
        (40, 94),
        (32, 84),
        (24, 90),
        (16, 101),
    ]
    poly(p, bib, CINNABAR, 26)
    poly(
        p,
        [(10, 114), (20, 111), (26, 110), (24, 101), (28, 89), (32, 84), (24, 90), (16, 101)],
        CINNABAR_DARK,
        27,
    )
    poly(p, [(37, 111), (45, 114), (44, 104), (40, 94), (36, 98), (39, 106)], CINNABAR_LIT, 27)
    path(p, bib[4:] + bib[:1], 0.8, GOLD_OLD, 28, hd=True)
    for x, y in ((20, 104), (38, 100), (27, 92)):
        gem(p, x, y, 3, 2, CINNABAR_WORN, 28, 20, hd=True)
    # Gold flame-jewel crest.
    gold = GOLD_LIT if lit else GOLD_OLD
    gem(p, 30, 99, 8, 9, gold, 29)
    blade(p, 30, 105.5, 4, 6, gold, 29)
    gem(p, 29.4, 99.6, 3, 4.6, GOLD_WARM if lit else "c9a25a", 30, hd=not lit)
    # Gilded collar and the straw rope.
    collar = bezier((8, 116), (20, 112), (34, 113), (45, 117), 8)
    taper(p, collar, [3.2, 3.2], GOLD_OLD, 31)
    path(
        p,
        [(x, y + 0.7) for x, y in collar],
        0.9 if lit else 0.6,
        GOLD_WARM if lit else GOLD_LIT,
        32,
        hd=not lit,
    )
    rope = bezier((6, 120), (20, 116), (34, 117), (46, 121), 10)
    taper(p, rope, [5, 4.4], ROPE, 33)
    path(p, [(x, y + 1.2) for x, y in rope[1:-1]], 0.7, ROPE_LIT, 34, hd=True)
    for x, y in rope[1:-1]:
        p.line(x - 1.2, y - 1.8, x + 1.2, y + 1.8, 0.6, ROPE_DARK, 34, hd=True)
    taper(p, bezier((8, 119), (5, 114), (4, 110), (2, 106), 5), [2.4, 1], ROPE, 34)
    taper(p, bezier((10, 118), (10, 113), (9, 109), (8, 104), 5), [2.2, 0.9], ROPE_DARK, 34)


def head(p, lit):
    poly(p, [(12, 148), (26, 155), (16, 174)], SHADOW, 35)
    poly(p, [(15, 152), (23, 155), (17, 168)], DEEP, 36, hd=True)
    poly(p, HEAD, STONE, 36)
    poly(
        p,
        [
            (30, 157),
            (42, 158),
            (50, 153),
            (58, 146),
            (66, 140),
            (70, 138),
            (62, 139),
            (52, 143),
            (40, 150),
            (28, 152),
        ],
        STONE_LIT,
        37,
    )
    poly(p, [(16, 128), (30, 122), (44, 125), (54, 131), (44, 132), (30, 130), (20, 134)], SHADOW, 37)
    gem(p, 36, 154, 1.4, 8, PATINA, 38, -70, hd=True)
    gem(p, 22, 146, 1.4, 9, MOSS, 38, 10)
    # Cheek ruff carved back towards the neck.
    for ctrl, w, col in (
        (((18, 138), (10, 132), (6, 126), (2, 118)), 5, STONE),
        (((20, 130), (12, 124), (8, 120), (6, 112)), 4, STONE_MID),
    ):
        taper(p, bezier(*ctrl, 6), [w, 0.8], col, 35)
    # Near ear.
    poly(p, [(26, 155), (42, 157), (34, 177)], STONE, 39)
    poly(p, [(30, 157), (39, 158), (34, 171)], "1b2f38", 40)
    path(p, [(42, 157), (34, 177)], 1.2, STONE_LIT, 40)
    gem(p, 34.4, 173.5, 1.6, 5, PATINA, 41, -20, hd=True)
    # Muzzle, nose and mouth.
    if lit:
        poly(p, [(50, 130), (60, 131.5), (68, 133), (70, 135.5), (62, 135), (52, 133)], EMBER_STONE, 41)
        path(p, bezier((52, 129.6), (60, 131), (66, 132.4), (70, 135), 6), 0.8, EMBER_EDGE, 42)
    gem(p, 69.4, 137.4, 3.2, 2.6, DEEP, 42, 20)
    path(p, bezier((68, 133.6), (62, 132), (56, 131.6), (50, 129.2), 6), 0.8, DEEP, 42)
    # The narrow closed eye under a carved brow.
    path(p, bezier((38, 148.6), (44, 149.2), (50, 149.2), (56, 150.6), 6), 0.8, STONE_LIT, 42, hd=True)
    eye = bezier((40, 145.6), (44, 144.2), (50, 145), (55, 147.6), 6)
    taper(p, eye, [0.8, 1.6], DEEP, 43)
    if lit:
        taper(p, [(x, y + 0.35) for x, y in eye[1:]], [0.5, 1], EMBER, 44)


def sentinel(p, lit=False):
    plinth(p)
    tail(p)
    body(p)
    regalia(p, lit)
    head(p, lit)
