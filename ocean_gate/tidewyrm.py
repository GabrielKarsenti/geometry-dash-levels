"""The tide wyrm: the koi that passed the gate, risen as a sea spirit.

guardian(p) draws an original Japanese water dragon in a double S, swimming to
the RIGHT like a wave gathering strength: cobalt marine shadow along the belly
plates, antique copper flanks and a pearly gold back set with scales, a flame
mane in vermilion and gold, flame-like wispy fins, two swept antlers, an alert
eye, a long muzzle with barbels and a beard, gilded gills, and a long tapered
tail curling up at the end. Woodblock planes with painted-glass colour.

Local bounds x -246..222, y -102..109 (everything is clamped inside them).
Head in full profile within about x 116..203, y 25..77.
Eye centre (160.5, 61.4). Nostril (197.5, 50.5); nose tip (203, 49).
Relative z 0..40. Static art only.
"""

import itertools
from math import atan2, cos, degrees, hypot, radians, sin

from vectors import bezier, gem

from .atelier import path, poly, taper

SPINE = (
    (118, 46),
    (96, 20),
    (78, -20),
    (48, -58),
    (6, -62),
    (-30, -30),
    (-56, 20),
    (-84, 62),
    (-124, 74),
    (-160, 48),
    (-182, 6),
    (-206, -30),
    (-228, -36),
    (-236, -14),
    (-222, 4),
)
WIDTH = (
    (0, 28),
    (0.08, 34),
    (0.22, 40),
    (0.38, 38),
    (0.5, 33),
    (0.62, 26),
    (0.74, 18),
    (0.84, 11),
    (0.92, 6),
    (1, 1.6),
)

RIM = "0f2350"
COBALT = "1d4683"
MARINE = "173a72"
BELLY = "6f9cbc"
SCUTE = "2d567f"
LEAD = "0c1d45"
COPPER = "8a5534"
COPPER_LIT = "a96c3e"
COPPER_DARK = "6e3f2a"
GOLD = "d7b46a"
PEARL = "f3dea6"
SCALE_A = "8f5634"
SCALE_B = "a26843"
SCALE_C = "d2a367"
VERM = "b8402a"
VERM_DEEP = "8e3020"
FLAME = "e2a246"
FLAME_LIT = "f2c873"
FAR_VERM = "5e2a2a"
FAR_GOLD = "8a6a38"
ANTLER = "d9c08c"
ANTLER_SHADE = "9a7e4e"
ANTLER_FAR = "8f7650"
IVORY = "e9d6a0"
INK = "0b1736"
SOCKET = "0d1a3a"
IRIS = "e9b04a"
JAW = "1a3b6c"
LIP = "c9b07c"
GILL = "d9a957"


def clamp(pts):
    return [(min(max(x, -244), 220), min(max(y, -100), 107)) for x, y in pts]


def polar(r, a):
    return r * cos(radians(a)), r * sin(radians(a))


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


def width(t):
    for (t0, w0), (t1, w1) in itertools.pairwise(WIDTH):
        if t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return WIDTH[-1][1]


def frames():
    """(x, y, tx, ty, nx, ny, w), head to tail. t points to the tail, n to the back."""
    pts = catmull(SPINE, 8)
    m = len(pts) - 1
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, m)]
        L = hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / L, (by - ay) / L
        out.append((x, y, tx, ty, ty, -tx, width(i / m)))
    return out


def side(fr, i, off):
    x, y, _, _, nx, ny, w = fr[i]
    return x + nx * off * w / 2, y + ny * off * w / 2


def band(p, fr, i0, i1, off, share, col, z, ends=False, **kw):
    """A strip along the body; offset and share are fractions of the half width."""
    pts, ws = [], []
    for j, i in enumerate(range(i0, i1 + 1)):
        u = j / max(1, i1 - i0)
        s = share * (max(0.0, sin(3.14159 * u)) ** 0.5 if ends else 1)
        pts.append(side(fr, i, off))
        ws.append(max(0.5, s * fr[i][6]))
    taper(p, pts, ws, col, z, **kw)


def wisp(p, root, ang, L, curl, w, col, z, hd=None):
    """A flame-like tapered stroke that bends as it trails."""
    x, y = root
    pts = [root]
    for f, da in ((0.38, -0.3), (0.72, 0.35), (1, 1)):
        u, v = polar(L * f, ang + curl * da)
        pts.append((x + u, y + v))
    taper(p, clamp(bezier(*pts, 7)), [w, 0.5], col, z, hd=hd)


def heading(fr, i, sign=1):
    _, _, _, _, nx, ny, _ = fr[i]
    return degrees(atan2(sign * ny, sign * nx))


def dorsal_flames(p, fr, start=0, stop=500):
    m = len(fr) - 1
    for k, i in enumerate(range(3, int(0.82 * m), 4)):
        if not start <= i < stop:
            continue
        root = side(fr, i, 0.8)
        L = 17 * (1 - 0.65 * i / m) + 4
        a = heading(fr, i) + 55
        wisp(p, root, a, L, 28, 3.6 * (1 - 0.5 * i / m) + 1, VERM if k % 2 else FLAME, 5)
        if k % 2 == 0:
            wisp(p, root, a + 6, L * 0.7, 30, 1.2, FLAME_LIT, 6, hd=True)


def fin_cluster(p, fr, t, L, near):
    m = len(fr) - 1
    i = round(t * m)
    root = side(fr, i, -0.7)
    if not near:
        _x, _y, tx, ty, *_ = fr[i]
        root = (root[0] - tx * 6, root[1] - ty * 6)
    base = heading(fr, i, -1) - (40 if near else 20)
    for k, (da, lf, wf) in enumerate(((-12, 1, 5), (8, 0.84, 4.2), (28, 0.66, 3.4), (46, 0.46, 2.6))):
        if near:
            col = (VERM, FLAME, VERM_DEEP, FLAME)[k]
        else:
            col = FAR_VERM if k % 2 == 0 else FAR_GOLD
        wisp(p, root, base - da, L * lf, -28, wf * 1.2, col, 19 if near else 1)
        if near and k < 2:
            wisp(p, root, base - da - 4, L * lf * 0.7, -30, 1.1, FLAME_LIT, 20, hd=True)


def tail_tuft(p, fr):
    m = len(fr) - 1
    for k, (i, sign, L) in enumerate(
        ((m - 12, 1, 22), (m - 9, -1, 20), (m - 6, 1, 16), (m - 4, -1, 13), (m - 2, 1, 10))
    ):
        root = side(fr, i, 0.6 * sign)
        a = heading(fr, i, sign) + 50 * sign
        wisp(p, root, a, L, 30 * sign, 2.8, (FLAME, VERM, FLAME_LIT, VERM, FLAME)[k], 5)


def body(p, fr, first=0, stop=None):
    m = len(fr) - 1
    last = m if stop is None else stop

    def stripe(p, fr, start, end, *args, **kw):
        a, b = max(first, start), min(last, end)
        if a < b:
            band(p, fr, a, b, *args, **kw)

    stripe(p, fr, 0, m, 0, 1, RIM, 10)
    stripe(p, fr, 0, m, 0, 0.9, COBALT, 11)
    stripe(p, fr, 0, m - 4, -0.2, 0.35, MARINE, 12)
    stripe(p, fr, 0, m - 6, -0.58, 0.34, BELLY, 13)
    stripe(p, fr, 0, m - 2, 0.28, 0.34, "365a76", 13)
    stripe(p, fr, 0, m - 6, 0.4, 0.21, "986044", 14)
    stripe(p, fr, 0, m - 4, 0.74, 0.138, "ba8753", 15)
    stripe(p, fr, 2, m - 10, 0.8, 0.04, "d6ad6b", 16, ends=True)
    # Lead lines between the glass planes and the belly scutes.
    for off in (-0.24, 0.36):
        path(p, [side(fr, i, off) for i in range(first, min(last + 1, m - 6))], 0.7, LEAD, 16, hd=True)
    for i in range(max(2, first + (first % 2)), min(m - 10, last), 2):
        p.line(*side(fr, i, -0.9), *side(fr, i, -0.3), 0.6, SCUTE, 17, hd=True)
    # Scales: antique copper lower, pearly gold along the back.
    for i in range(max(2, first), min(m - 14, last)):
        _x, _y, tx, ty, _nx, _ny, w = fr[i]
        a = degrees(atan2(ty, tx)) - 90
        gw = min(4.2, w * 0.12 + 0.8)
        for col, c in enumerate((SCALE_A, SCALE_B, SCALE_C)):
            o = 0.05 + 0.2 * col + (0.1 if i % 2 else 0)
            gem(p, *side(fr, i, o), gw, gw * 1.3, c, 17, a, hd=True)


MANE = (
    (((126, 74), (108, 86), (90, 84), (74, 94)), 9, VERM),
    (((120, 66), (100, 72), (84, 64), (66, 74)), 10, FLAME),
    (((118, 56), (98, 58), (84, 46), (64, 52)), 10, VERM_DEEP),
    (((118, 46), (100, 42), (88, 30), (70, 32)), 9, VERM),
    (((120, 36), (106, 28), (98, 16), (80, 14)), 8, FLAME),
    (((126, 30), (118, 18), (112, 8), (98, 2)), 7, VERM_DEEP),
)
BEARD = (
    (((150, 27), (146, 16), (136, 10), (126, 4)), 5, FLAME),
    (((162, 29), (160, 16), (150, 8), (140, 0)), 5, VERM),
    (((174, 32), (174, 20), (166, 10), (158, 4)), 4, FLAME),
)


def mane(p):
    for k, (ctrl, w, col) in enumerate(MANE):
        pts = clamp(bezier(*ctrl, 8))
        taper(p, pts, [w, 0.6], col, 21 + k % 2)
        taper(p, pts[1:], [w * 0.35, 0.4], FLAME_LIT if col != FLAME else VERM, 23, hd=True)


def antlers(p, near):
    if near:
        shaft = bezier((148, 73), (140, 90), (124, 100), (104, 105), 8)
        taper(p, shaft, [5.2, 1.4], ANTLER, 37)
        path(p, [(x, y - 1.2) for x, y in shaft[1:-1]], 0.8, ANTLER_SHADE, 38, hd=True)
        for ctrl in (
            ((139, 88), (144, 96), (146, 101), (144, 106)),
            ((124, 99), (122, 104), (118, 106), (114, 108)),
        ):
            taper(p, bezier(*ctrl, 4), [2.6, 0.8], ANTLER, 37)
        gem(p, 148, 73, 5, 3, ANTLER_SHADE, 38, 30)
    else:
        taper(p, bezier((138, 73), (128, 86), (112, 93), (92, 97), 8), [4.2, 1.2], ANTLER_FAR, 2)
        taper(p, bezier((126, 86), (128, 94), (126, 99), (122, 102), 4), [2, 0.7], ANTLER_FAR, 2)


def barbels(p, near):
    if near:
        taper(p, clamp(bezier((194, 42), (210, 32), (204, 8), (178, 2), 12)), [1.8, 0.5], IVORY, 39)
        taper(p, clamp(bezier((198, 52), (216, 66), (206, 92), (176, 98), 12)), [1.6, 0.5], IVORY, 39)
    else:
        taper(p, bezier((190, 44), (200, 26), (186, 10), (166, 12), 10), [1.4, 0.4], FAR_GOLD, 0)


def head(p):
    poly(
        p,
        [
            (124, 39),
            (138, 39),
            (154, 41),
            (170, 42),
            (184, 41),
            (191, 39),
            (187, 33),
            (172, 29),
            (152, 26),
            (134, 25),
            (121, 29),
        ],
        JAW,
        26,
    )
    poly(
        p,
        [(134, 26.5), (152, 27.5), (172, 31), (186, 35), (172, 33.5), (152, 30.5), (136, 29.5)],
        BELLY,
        27,
    )
    upper = [
        (116, 44),
        (118, 60),
        (128, 72),
        (142, 77),
        (156, 74),
        (164, 70),
        (176, 63),
        (188, 58),
        (196, 56),
        (201, 50),
        (200, 44),
        (194, 41),
        (184, 41),
        (170, 42),
        (154, 41),
        (138, 39),
        (124, 39),
    ]
    poly(p, upper, COBALT, 27)
    poly(p, [(120, 44), (122, 58), (134, 61), (146, 54), (150, 44), (136, 41)], COPPER_DARK, 28)
    poly(p, [(126, 69), (142, 75), (156, 72), (163, 68), (150, 64.5), (134, 63)], COPPER, 28)
    poly(p, [(165, 68), (176, 62), (188, 57), (195, 55), (193, 52), (180, 55), (168, 61)], GOLD, 28)
    poly(
        p,
        [
            (152, 42),
            (170, 43),
            (186, 42),
            (195, 42),
            (199, 45),
            (193, 46),
            (178, 47),
            (163, 47.5),
            (152, 45.5),
        ],
        LIP,
        28,
    )
    poly(p, [(188, 53), (194, 58), (200, 56), (203, 51), (202, 45), (197, 43), (191, 46)], GOLD, 29)
    path(p, [(166, 64), (178, 59), (190, 55)], 0.8, PEARL, 30, hd=True)
    # Gilded gills behind the cheek.
    for k, x in enumerate((126, 131, 136)):
        s = 1 - 0.15 * k
        ctrl = ((x, 62 * s + 44 * (1 - s) + 0), (x - 5 * s, 55), (x - 5 * s, 48), (x - 1, 42 + 2 * k))
        path(p, bezier(*ctrl, 6), 1.1, GILL, 30)
    # Mouth, a gentle corner curl and one small fang.
    path(p, bezier((150, 40.5), (168, 41.5), (184, 41.5), (194, 41), 8), 1, INK, 31)
    taper(p, bezier((152, 40.5), (146, 41.5), (144, 45), (147, 47), 5), [1.4, 0.5], INK, 31)
    p.shape(3628, 184, 38.4, 2.2, -4, "eee0bc", 31)
    taper(p, bezier((194, 50.5), (198, 53.5), (201, 51.5), (199, 48.5), 5), [1.6, 0.6], SOCKET, 31)
    # The alert eye under a gilded brow.
    poly(
        p,
        [(151, 60.5), (155.5, 64.8), (163, 65.5), (168.5, 62.5), (164.5, 58.6), (157, 58)],
        SOCKET,
        32,
    )
    p.oval(160.5, 61.4, 6.8, 5, IRIS, 33, 6)
    p.oval(159.8, 62.2, 3.4, 2.4, FLAME_LIT, 34, 6, hd=True)
    gem(p, 161.2, 61.4, 1.5, 4.4, "0a0f22", 35)
    taper(p, bezier((150.5, 61), (155, 66.2), (163, 66.8), (169.5, 63), 6), [0.6, 1.8], INK, 35)
    path(p, bezier((153, 59.4), (157, 57.8), (163, 58.2), (167.5, 61), 5), 0.6, GILL, 35, hd=True)
    taper(p, bezier((173, 65), (164, 71.5), (152, 73.5), (138, 75.5), 7), [3.6, 1], GOLD, 33)
    wisp(p, (160, 72), 150, 22, 30, 3.2, VERM, 34)
    wisp(p, (150, 74), 145, 18, 28, 2.6, FLAME, 34)


def beard(p):
    for ctrl, w, col in BEARD:
        taper(p, clamp(bezier(*ctrl, 7)), [w, 0.5], col, 30)


def guardian(p):
    fr = frames()
    barbels(p, False)
    fin_cluster(p, fr, 0.2, 34, False)
    fin_cluster(p, fr, 0.58, 26, False)
    antlers(p, False)
    dorsal_flames(p, fr)
    tail_tuft(p, fr)
    body(p, fr)
    fin_cluster(p, fr, 0.2, 34, True)
    fin_cluster(p, fr, 0.58, 26, True)
    mane(p)
    head(p)
    beard(p)
    antlers(p, True)
    barbels(p, True)
