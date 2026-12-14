"""Homefire: the last close-up. A paper lantern with the ferry's red seal rides a folded
paper boat across the dark bay, and the water hands it back in broken gold."""

import math
from random import Random

from vectors import rot

from .atelier import path, poly, sparkle, taper

# Lantern wood and paper.
VERM = "d6452b"
VERM_DK = "9e2f25"
VERM_LT = "ffa35c"
PAPER_EDGE = "e8792f"
PAPER = "ffa04a"
GLOW1 = "ffc977"
GLOW2 = "ffe4ac"
CORE = "fff8e6"
SIDE_EDGE = "b9512a"
SIDE = "dc7436"
SIDE_LT = "f2a65c"
RIB = "e4833a"
INK = "7b2a22"
INK_DK = "4a1518"
SEAL_C = "c81f2b"
SEAL_MARK = "ffe0c4"

# Folded paper boat, lit from above by the lantern.
HULL_C = "3b2236"
HULL_DK = "24142a"
HULL_LIT = "5e3240"
END_L = "2f1b2f"
END_R = "34203a"
FLAP_C = "4f2c44"
CREASE = "1c1020"
RIM = "f2b56a"
INNER_C = "d98d4e"
POOL = "f6c27d"

# Reflection inks, brightest to deepest. Kept short so the palette stays small.
RG = ("fff0c2", "ffd27a", "f4a24c", "d2743a", "a8512f")
RM = ("7a2a33", "62212f", "4c1a2a", "3a1425", "2b0f1f")
SEAL_R = "a3242d"

# Shared silhouette. Both the lantern and its reflection are cut from these.
HULL = [(-36.5, 10), (-21, 0), (21, 0), (36.5, 10), (26, 6.5), (-26, 6.5)]
INNER = [(-36.5, 10), (-26, 6.5), (26, 6.5), (36.5, 10), (25, 9.4), (-25, 9.4)]
FRONT = [(-13, 13), (5, 13), (5, 44), (-13, 44)]
SIDE_FACE = [(5, 13), (12, 15), (12, 42.5), (5, 44)]
ROOF = [(-16.5, 44.6), (6.5, 44.6), (14.5, 42.6), (13.6, 45.0), (6, 48.4), (-12.5, 48.4)]
POSTS = [(-13, 6.6, 44.6, 1.3, VERM), (5, 6.6, 44.6, 1.3, VERM), (12, 8.4, 43.2, 1.0, VERM_DK)]
CORE_X, CORE_Y = -4, 29.5
EM_X, EM_Y, EM_S, EM_A = -4.2, 30.2, 0.9, -9
SEAL_X, SEAL_Y, SEAL_D, SEAL_A = 0.6, 18.2, 4.0, 4
FINIAL = (-3.5, 50.1, 1.8)
WING = [
    (0.0, 3.0),
    (0.9, 4.6),
    (1.6, 3.3),
    (3.2, 3.0),
    (5.2, 2.2),
    (6.8, 0.9),
    (7.8, -0.9),
    (6.2, -0.6),
    (4.2, -0.9),
    (2.4, -1.8),
    (1.1, -3.0),
    (0.0, -3.4),
]


def _em(x, y):
    """Place a point of the manta emblem on the broad face (brushed at a slight tilt)."""
    u, v = rot(x * EM_S, y * EM_S, EM_A)
    return EM_X + u, EM_Y + v


def _manta():
    half = WING + [(-x, y) for x, y in reversed(WING[1:-1])]
    return [_em(x, y) for x, y in half]


def _seal():
    r = SEAL_D * 0.5
    out = []
    for x, y in ((-r, -r), (r, -r), (r, r), (-r, r)):
        u, v = rot(x, y, SEAL_A)
        out.append((SEAL_X + u, SEAL_Y + v))
    return out


def _side_y(y):
    """Perspective height on the narrow face for a rib at height y on the broad face."""
    return 15 + (y - 13) * 27.5 / 31


def _scan(pts, y):
    """Horizontal spans of a simple polygon at height y."""
    xs = []
    for j in range(len(pts)):
        (x1, y1), (x2, y2) = pts[j], pts[(j + 1) % len(pts)]
        if y1 <= y < y2 or y2 <= y < y1:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return list(zip(xs[0::2], xs[1::2]))


def _boat(p):
    poly(p, INNER, INNER_C, 11)
    p.line(-25, 9.4, 25, 9.4, 0.4, "b06a3c", 12, hd=True)
    p.oval(-2, 8.1, 34, 2.4, POOL, 12)
    poly(p, HULL, HULL_C, 13)
    poly(p, [(-21, 0), (21, 0), (23.4, 1.6), (-23.4, 1.6)], HULL_DK, 14)
    poly(p, [(-25, 5.4), (25, 5.4), (26, 6.5), (-26, 6.5)], HULL_LIT, 14)
    poly(p, [(-36.5, 10), (-21, 0), (-26, 6.5)], END_L, 15)
    poly(p, [(36.5, 10), (26, 6.5), (21, 0)], END_R, 15)
    poly(p, [(-15, 6.5), (0, 1.3), (15, 6.5)], FLAP_C, 15)
    for a, b in (
        ((-21, 0), (-26, 6.5)),
        ((21, 0), (26, 6.5)),
        ((-15, 6.5), (0, 1.3)),
        ((0, 1.3), (15, 6.5)),
    ):
        p.line(*a, *b, 0.38, CREASE, 16, hd=True)
    path(p, [(-36.5, 10), (-26, 6.5), (26, 6.5), (36.5, 10)], 0.6, RIM, 16, hd=True)
    p.dot(-36.5, 10, 0.9, RIM, 16, hd=True)
    p.dot(36.5, 10, 0.9, RIM, 16, hd=True)


def _paper(p):
    # Narrow face, turned from the light.
    poly(p, SIDE_FACE, SIDE_EDGE, 17)
    poly(p, [(6.2, 14.8), (10.9, 16.2), (10.9, 41.4), (6.2, 42.6)], SIDE, 18)
    p.oval(8.5, 29, 3.4, 19, SIDE_LT, 19)
    # Broad face: white-gold heart diffusing through orange paper.
    poly(p, FRONT, PAPER_EDGE, 17)
    poly(p, [(-11.6, 14.4), (3.6, 14.4), (3.6, 42.6), (-11.6, 42.6)], PAPER, 18)
    p.oval(CORE_X, CORE_Y, 15, 27, GLOW1, 19)
    p.oval(CORE_X, CORE_Y, 10.5, 19, GLOW2, 20)
    p.oval(CORE_X, CORE_Y, 5.6, 10, CORE, 21)
    for y in (17, 21.5, 26, 33.5, 38, 41.5):
        p.line(-12.4, y, 4.4, y, 0.32, RIB, 22, hd=True)
        p.line(5.5, _side_y(y), 11.5, _side_y(y), 0.3, SIDE_EDGE, 22, hd=True)


def _emblem(p):
    # The manta in one loaded brush: soft wash, then the sweep of each leading edge.
    poly(p, _manta(), INK, 23)
    lead = WING[2:7]
    widths = [0.25, 0.7, 0.85, 0.6, 0.12]
    taper(p, [_em(x, y) for x, y in lead], widths, INK_DK, 24, hd=True)
    taper(p, [_em(-x, y) for x, y in lead], widths, INK_DK, 24, hd=True)
    taper(
        p,
        [_em(0, -3.2), _em(0.5, -5.0), _em(1.6, -6.8), _em(3.0, -7.8)],
        [0.7, 0.5, 0.3, 0.08],
        INK_DK,
        24,
        hd=True,
    )
    for x, y in ((-1.4, 0.4), (1.5, 0.8), (0.1, -1.2)):
        p.dot(*_em(x, y), 0.7, GLOW1, 25, hd=True)


def _stamp(p):
    # The ferry's red seal, pressed low on the broad face.
    p.rect(SEAL_X, SEAL_Y, SEAL_D, SEAL_D, SEAL_C, 25, SEAL_A)
    for a, b in (((-0.6, 19.2), (1.8, 19.4)), ((0.6, 19.7), (0.7, 16.8)), ((-0.5, 17.3), (1.7, 17.6))):
        p.line(*a, *b, 0.38, SEAL_MARK, 26, hd=True)


def _frame(p):
    for x, y0, y1, w, c in POSTS:
        p.line(x, y0, x, y1, w, c, 26)
    p.line(-13, 9.8, 5, 9.8, 0.8, VERM_DK, 25)
    p.line(-13.6, 13, 5.6, 13, 1.4, VERM, 26)
    p.line(5, 13, 12, 15, 1.1, VERM_DK, 26)
    p.line(-13.6, 44, 5.6, 44, 1.4, VERM, 26)
    p.line(5, 44, 12, 42.5, 1.1, VERM_DK, 26)
    p.line(-12.3, 14.2, -12.3, 43, 0.3, VERM_LT, 27, hd=True)
    for x, y in ((-13, 44), (5, 44), (12, 42.5)):
        p.dot(x, y, 1.8, VERM, 27)


def _roof(p):
    poly(p, [(-16.5, 44.6), (6.5, 44.6), (6, 48.4), (-12.5, 48.4)], VERM, 27)
    poly(p, [(6.5, 44.6), (14.5, 42.6), (13.6, 45.0), (6, 48.4)], VERM_DK, 27)
    p.line(-16.2, 44.9, 6.4, 44.9, 0.5, VERM_LT, 28, hd=True)
    p.line(-13, 48.4, 6.5, 48.4, 1.0, VERM_DK, 28)
    p.line(-16.5, 44.6, -17.8, 45.9, 0.9, VERM, 28)
    p.line(14.5, 42.6, 15.6, 43.9, 0.8, VERM_DK, 28)
    x, y, d = FINIAL
    p.line(x, 48.4, x, 49.8, 0.7, VERM_DK, 28)
    p.dot(x, y, d, VERM, 28)
    # Two silk tassels from the upturned eaves.
    for tx, ty, c in ((-17.8, 45.9, VERM), (15.6, 43.9, VERM_DK)):
        p.line(tx, ty, tx, ty - 4.6, 0.32, c, 28, hd=True)
        p.dot(tx, ty - 4.9, 1.0, SEAL_C, 28, hd=True)


def lantern(p):
    """Paper lantern on a folded paper boat. Local (0, 0) is the water line; z 10..32."""
    with p.place(0, 0, 1, 0):
        p.glow(-1, 29, 58, 58, "ff8a3a", 10, 0.3)
        _boat(p)
        _paper(p)
        _emblem(p)
        _stamp(p)
        _frame(p)
        _roof(p)
        p.glow(CORE_X, CORE_Y, 20, 30, GLOW2, 29, 0.35)
        for x, y, h in ((-23, 38, 2.6), (19, 32, 2.0), (-18, 20, 1.6)):
            sparkle(p, x, y, h, GLOW2, 30, hd=True)
        p.glow(-3, 30, 30, 40, "ffd27a", 31, 0.22)
        p.glow(-2, 8, 40, 8, "ffb04a", 32, 0.25)


def _tone(kind, b, tier):
    shade = round((1 - b) * 2)
    if kind == "hull":
        return RM[min(4, 2 + tier)]
    if kind == "inner":
        return RG[min(4, 2 + tier)]
    if kind == "front":
        return RG[min(4, 1 + shade + tier)]
    if kind == "side":
        return RG[min(4, 2 + shade + tier)]
    if kind == "ink":
        return RM[min(4, 1 + tier)]
    if kind == "seal":
        return SEAL_R
    return RM[tier]


def _slab(p, x0, x1, y, h, c, z, cut=None, gap=0.6, **kw):
    """One reflected slice, optionally broken by a thin wave with its far side dropped."""
    if x1 - x0 < 0.2:
        return
    if cut is None or not x0 + 0.8 < cut < x1 - 0.8:
        p.rect((x0 + x1) * 0.5, y, x1 - x0, h, c, z, **kw)
        return
    a, b = cut - gap * 0.5, cut + gap * 0.5
    p.rect((x0 + a) * 0.5, y, a - x0, h, c, z, **kw)
    p.rect((b + x1) * 0.5, y - 0.28, x1 - b, h * 0.9, c, z, **kw)


def reflection(p):
    """Inverted gold and maroon reflection below the water line, y 0..-44; z 0..8."""
    rng = Random(5107)
    k = 44 / 51
    shapes = [
        (HULL, "hull", 1),
        (INNER, "inner", 2),
        (SIDE_FACE, "side", 3),
        (FRONT, "front", 3),
        (ROOF, "roof", 5),
        (_manta(), "ink", 6),
        (_seal(), "seal", 6),
    ]
    with p.place(0, 0, 1, 0):
        p.glow(-2, -21, 36, 42, "ff8a3a", 0, 0.18)
        top, i = -0.25, 0
        while top > -43.4:
            t = -top / 44
            h = min(0.95 + 1.1 * t, top + 44)
            yc = top - h * 0.5
            ys = -yc / k
            tier = min(2, int(t * 3))
            b = math.exp(-(((ys - CORE_Y) / 10) ** 2))
            dx = (0.4 + 2.0 * t) * math.sin(i * 2.39 + 0.7) + rng.uniform(-0.25, 0.25)
            cut = dx + rng.uniform(-11, 9) if i % 2 else None
            gap = 0.5 + 0.4 * t
            for pts, kind, z in shapes:
                for x0, x1 in _scan(pts, ys):
                    fine = kind in ("ink", "seal")
                    _slab(p, x0 + dx, x1 + dx, yc, h, _tone(kind, b, tier), z, cut, gap, hd=fine)
            dy = (ys - CORE_Y) / 9
            if abs(dy) < 1:
                r = 6 * math.sqrt(1 - dy * dy)
                _slab(p, CORE_X + dx - r, CORE_X + dx + r, yc, h, RG[tier], 4, cut, gap)
            for x, y0, y1, w, _ in POSTS:
                if y0 <= ys <= y1:
                    _slab(p, x + dx - w * 0.55, x + dx + w * 0.55, yc, h, RM[tier], 5, hd=True)
            fx, fy, fd = FINIAL
            if abs(ys - fy) < fd:
                p.dot(fx + dx, yc, min(fd, h), RM[tier], 5, hd=True)
            top -= h + 0.32 + 0.4 * t
            i += 1
        # Meniscus where the paper hull meets the water, itself broken.
        for x0, x1 in ((-22, -9), (-6.5, 7), (9, 22.5)):
            p.line(x0, -0.2, x1, -0.2, 0.4, RG[1], 8, hd=True)
        sparkle(p, CORE_X + 0.6, -25.5, 3, RG[0], 7, hd=True)
        # A few short ripple ticks catching the light beside the reflection.
        for j in range(8):
            y = -rng.uniform(2, 30)
            side = 1 if j % 2 else -1
            x = side * rng.uniform(24, 33) * (1 - 0.25 * (-y / 44))
            n = rng.uniform(2, 4.5)
            p.line(x - n * 0.5, y, x + n * 0.5, y, 0.3, RG[2], 8, hd=True)
