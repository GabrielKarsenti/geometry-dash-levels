"""Last shore: two different near-shore islands framing the final sunset painting.

bank(p, -1) paints a fishing village stacked up a steep headland under a
five-roof pagoda (left). bank(p, +1) paints a wild rocky coast where one
windswept pine leans over an old sloping red roof (right). Local GD units,
y = 0 on the water line; the centre |x| < 72 stays open.
"""

import itertools
import math
from random import Random

from vectors import bezier, gem

from .atelier import mist, path, poly, sparkle, taper

# Dusk against a peach sky: plum silhouettes, jewel blues, warm lamps, gold rims.
HAZE = "84678f"
JEWEL_D = "1d2b58"
JEWEL = "28427a"
JEWEL_L = "3a6299"
JEWEL_HI = "6b93c4"
PLUM = "2b1a36"
PLUM_D = "1d1228"
PLUM_M = "3d2647"
INK = "140b1b"
STONE = "8a5d6a"
GOLD = "f0ae55"
GOLD_HI = "ffd98e"
LAMP = "ffcf73"
EMBER = "ff9d52"
PEACH = "f4a47e"
RED = "a8382f"
RED_L = "d4593c"
RED_D = "5b1d2a"
FOAM = "ffe0b0"


def _height(top, x):
    """Skyline height at x for a left-to-right list of points."""
    for (a, b), (c, d) in itertools.pairwise(top):
        if a <= x <= c:
            return b + (d - b) * (x - a) / (c - a)
    return top[-1][1] if x > top[-1][0] else top[0][1]


def _land(p, top, color, z, base=-1.2, **kw):
    """A silhouette from a left-to-right skyline, closed just under the water line."""
    poly(p, [*top, (top[-1][0], base), (top[0][0], base)], color, z, **kw)


def _mirror(p, top, z, squash=0.42):
    """A squashed dark reflection of a skyline in the water."""
    sub = list(top[::2])
    if sub[-1] != top[-1]:
        sub.append(top[-1])
    low = [(x, min(-0.3, -y * squash)) for x, y in sub]
    poly(p, [(top[0][0], 0.6), (top[-1][0], 0.6), *low[::-1]], (PLUM_D, 0.55), z)


def _shimmer(p, rng, x, w, depth, c, z, top=1.6, gap=4.4):
    """Broken vertical of luminous dashes under a light, never below y = -49."""
    depth = min(depth, 47)
    y = -top
    while y > -depth:
        t = -y / depth
        if rng.random() > 0.2:
            p.rect(
                x + rng.uniform(-1, 1) * (0.6 + 2.5 * t),
                y,
                w * rng.uniform(0.5, 1.1) * (1 - 0.55 * t),
                rng.uniform(0.8, 1.5),
                (c, 0.8 if t < 0.5 else 0.45),
                z,
                hd=True,
            )
        y -= gap * rng.uniform(0.7, 1.35)


def _ripples(p, rng, lo, hi, n, z):
    for i in range(n):
        y = -2.4 - i * 4.6 + rng.uniform(-0.8, 0.8)
        length = rng.uniform(12, 34) * (1 - 0.06 * i)
        x = rng.uniform(lo + length / 2, hi - length / 2)
        c = (GOLD, 0.55) if i % 3 == 0 else (JEWEL_HI, 0.4)
        p.rect(x, y, length, 0.6, c, z, hd=True)


def _rock(p, cx, h, w, z, sun):
    """A small jagged rock; the face toward the open centre catches the sun."""
    pts = [
        (cx + sun * 0.5 * w, -0.8),
        (cx + sun * 0.4 * w, 0.5 * h),
        (cx + sun * 0.16 * w, h),
        (cx - sun * 0.06 * w, 0.82 * h),
        (cx - sun * 0.3 * w, 0.55 * h),
        (cx - sun * 0.5 * w, -0.8),
    ]
    poly(p, pts, PLUM, z)
    poly(p, [pts[0], pts[1], pts[2], (cx + sun * 0.1 * w, -0.8)], JEWEL, z + 1)
    path(p, pts[1:4], 0.7, GOLD, z + 2, hd=True)
    p.rect(cx, 0.1, w * 1.1, 0.6, (FOAM, 0.6), z + 2, hd=True)


def _house(p, x, y, w, h, z, roof, lit, sun):
    """A small hipped house sunk into the slope. Returns its lit window or None."""
    p.rect(x, y + (h - 3) / 2, w, h + 3, PLUM_D, z)
    top = y + h
    rh = h * 0.72
    left, right = (x - w / 2 - 1.6, top - 0.3), (x + w / 2 + 1.6, top - 0.3)
    poly(p, [left, right, (x + w * 0.28, top + rh), (x - w * 0.28, top + rh)], roof, z + 1)
    p.line(*left, *right, 0.7, GOLD, z + 2, hd=True)
    p.line(x - w * 0.28, top + rh, x + w * 0.28, top + rh, 0.6, GOLD, z + 2, hd=True)
    p.line(
        x + sun * w * 0.28, top + rh, x + sun * (w / 2 + 1.6), top - 0.3, 0.7, GOLD_HI, z + 2, hd=True
    )
    if not lit:
        return None
    wx, wy = x + sun * w * 0.18, y + h * 0.42
    p.rect(wx, wy, w * 0.24, h * 0.4, LAMP, z + 2, hd=True)
    return wx, wy, w * 0.3


def _pagoda(p, cx, yb, z, sun):
    """Five jewel roofs with gold eaves; the spire ends exactly at y = 115."""
    p.rect(cx, yb + 1.2, 20, 3.4, PLUM_M, z)
    p.line(cx - 10, yb + 2.9, cx + 10, yb + 2.9, 0.6, GOLD, z + 1, hd=True)
    y = yb + 2.9
    lamps = []
    for i, w in enumerate((30, 26, 22.4, 19, 16)):
        bw = w * 0.5
        bh = 4.4 if i == 0 else 3.4
        p.rect(cx, y + bh / 2, bw, bh + 0.6, PLUM_D, z)
        p.line(cx + sun * bw / 2, y, cx + sun * bw / 2, y + bh, 0.6, GOLD, z + 1, hd=True)
        if i < 4:
            lx = cx + sun * bw * 0.15
            p.rect(lx, y + bh * 0.5, 2.2 if i == 0 else 1.5, bh * 0.55, LAMP, z + 1, hd=True)
            lamps.append((lx, y + bh * 0.5))
        y += bh
        half = w / 2
        rh = 2.7
        eave = [
            (cx - half - 1.4, y + 1.7),
            (cx - half * 0.66, y),
            (cx + half * 0.66, y),
            (cx + half + 1.4, y + 1.7),
        ]
        poly(p, [*eave, (cx + w * 0.2, y + rh), (cx - w * 0.2, y + rh)], JEWEL_D, z + 2)
        path(p, eave, 0.8, GOLD, z + 3, hd=True)
        p.line(
            cx + sun * w * 0.2, y + rh, cx + sun * (half + 1.4), y + 1.7, 0.7, GOLD_HI, z + 3, hd=True
        )
        if i < 2:
            for s in (-1, 1):
                p.dot(cx + s * (half + 1.1), y + 0.4, 1.2, LAMP, z + 3, hd=True)
        y += rh * 0.72
    p.line(cx, y, cx, 114.4, 0.9, GOLD, z + 3, hd=True)
    for k in range(4):
        p.rect(cx, y + 1.2 + k * 1.3, 2.6 - k * 0.4, 0.5, GOLD, z + 3, hd=True)
    gem(p, cx, 113.8, 1.1, 2.4, GOLD_HI, z + 3, hd=True)
    return lamps


def _umbrella(p, x, y, h, z, sun):
    """A small flat-topped pine with gold-rimmed pads."""
    tx, ty = x + sun * 2, y + h
    p.line(x, y, tx, ty, 1.3, PLUM_D, z)
    for px, py, w, hh in ((tx, ty, 15, 4.2), (tx - 5, ty - 2.8, 10, 3.2), (tx + 5.5, ty - 2, 9, 3)):
        p.oval(px + sun * 0.5, py + 0.8, w, hh, GOLD, z)
        p.oval(px, py, w, hh, PLUM_D, z + 1)


def _village(p):
    rng = Random(4471)
    sun = 1
    haze = [
        (-312, 103),
        (-298, 108),
        (-284, 104),
        (-266, 99),
        (-248, 101),
        (-230, 95),
        (-212, 86),
        (-194, 74),
        (-176, 61),
        (-158, 47),
        (-140, 35),
        (-124, 25),
        (-110, 16),
        (-98, 9),
        (-87, 4.5),
        (-78, 1.6),
    ]
    _land(p, haze, HAZE, 0)
    path(p, haze[6:14], 0.9, (PEACH, 0.7), 1, hd=True)
    ridge = [
        (-312, 92),
        (-300, 96),
        (-288, 93),
        (-274, 86),
        (-260, 88),
        (-246, 83),
        (-230, 80),
        (-214, 72),
        (-200, 63),
        (-186, 54),
        (-172, 45),
        (-158, 36),
        (-144, 27),
        (-130, 19),
        (-117, 12),
        (-105, 7),
        (-94, 3.5),
        (-84, 1.2),
    ]
    _land(p, ridge, JEWEL, 3)
    taper(p, [(x, y - 2.2) for x, y in ridge[6:12]], [3.4, 0.8], JEWEL_L, 4)
    path(p, ridge[5:16], 1.0, GOLD, 4, hd=True)
    mist(p, -178, 34, 196, 18, (PEACH, 0.3), 5)

    head = [
        (-312, 64),
        (-302, 67),
        (-290, 70),
        (-276, 72),
        (-262, 74),
        (-250, 76),
        (-238, 77),
        (-226, 77),
        (-218, 74),
        (-213, 66),
        (-209, 58),
        (-203, 52),
        (-196, 50),
        (-190, 44),
        (-184, 40),
        (-176, 38),
        (-170, 32),
        (-163, 28),
        (-155, 26),
        (-149, 20),
        (-141, 17),
        (-133, 12),
        (-124, 10),
        (-116, 6),
        (-106, 4),
        (-97, 1.6),
        (-90, 0.4),
    ]
    _mirror(p, head, 6)
    _land(p, head, PLUM, 8)
    path(p, head[7:25], 1.0, GOLD, 9, hd=True)
    for i, x in enumerate((-306, -284, -262, -244, -215, -210, -205)):
        t = _height(head, x)
        path(
            p,
            [(x, t - 2.5), (x + 1.4, t - 10), (x - 0.6, t - 19)],
            1.3,
            JEWEL_D if i % 2 else PLUM_M,
            9,
        )

    # A stone stair zigzags from the quay to the pagoda, lamps along the way.
    stairs = [
        (-94, 0.6),
        (-110, 4.2),
        (-122, 8.5),
        (-138, 13.5),
        (-146, 16.5),
        (-158, 24),
        (-168, 29.5),
        (-180, 36.5),
        (-194, 45.5),
        (-205, 50.5),
        (-212, 60),
        (-219, 71),
        (-226, 76),
    ]
    path(p, stairs, 0.8, STONE, 9, hd=True)
    lights = []
    for x, y in stairs[1::3]:
        p.dot(x, y + 1.4, 1.3, LAMP, 11, hd=True)
        lights.append((x, y + 1.4, 1.6))

    _umbrella(p, -294, 69, 14, 9, sun)
    _umbrella(p, -303, 65, 10, 9, sun)

    # Houses stack up the terraces: a rear row at z 10, a front row at z 13.
    homes = [
        (-301, 0.5, 10, 5.5, JEWEL_D, True, 10),
        (-287, 0.3, 12, 6.2, JEWEL, False, 10),
        (-272, 0.2, 10, 5.8, JEWEL_D, True, 10),
        (-258, 0.0, 9, 5.2, PLUM_M, True, 10),
        (-206, 1.5, 9, 5.0, JEWEL_D, False, 10),
        (-188, 1.0, 9, 5.0, JEWEL, True, 10),
        (-168, 1.0, 9, 4.8, JEWEL_D, False, 10),
        (-151, 1.0, 8.5, 4.6, JEWEL, True, 10),
        (-137, 0.5, 8, 4.4, PLUM_M, False, 10),
        (-120, 0.5, 8, 4.2, JEWEL_D, False, 10),
        (-199, 0.5, 10, 5.6, JEWEL, True, 13),
        (-180, 0.0, 11, 6.0, JEWEL_D, True, 13),
        (-159, 0.0, 10, 5.5, PLUM_M, True, 13),
        (-144, 0.0, 9, 5.0, JEWEL, False, 13),
        (-127, 0.0, 10, 5.4, JEWEL_D, True, 13),
        (-110, 0.0, 9, 5.0, JEWEL, True, 13),
    ]
    for x, dy, w, h, roof, lit, z in homes:
        win = _house(p, x, _height(head, x) + dy, w, h, z, roof, lit, sun)
        if win:
            lights.append(win)
    for x, y in ((-180, 44), (-127, 16), (-272, 78)):
        p.glow(x, y, 26, 16, EMBER, 15, 0.3)

    p.glow(-224, 94, 50, 44, EMBER, 15, 0.2)
    lamps = _pagoda(p, -230, 77, 16, sun)

    # Quay along the toe of the headland, then rocks thinning toward the centre.
    p.rect(-150, 0.9, 90, 2.4, PLUM_M, 20)
    p.line(-195, 2.1, -105, 2.1, 0.5, (GOLD, 0.7), 21, hd=True)
    for x in (-176, -132):
        p.dot(x, 3.6, 1.4, LAMP, 21, hd=True)
        lights.append((x, 3.6, 1.8))
    for cx, h, w in ((-100, 4.6, 9), (-88, 2.8, 6), (-78, 1.6, 4.2)):
        _rock(p, cx, h, w, 28, sun)

    _shimmer(p, rng, -230, 8, 47, GOLD, 26)
    for x, _ in lamps[:2]:
        _shimmer(p, rng, x, 2.4, 40, LAMP, 26, top=3)
    for x, y, w in lights:
        _shimmer(p, rng, x, max(w * 1.6, 2), 12 + y * 0.3, LAMP, 26)
    _ripples(p, rng, -300, -82, 9, 25)
    mist(p, -190, 1.5, 230, 7, (PEACH, 0.18), 32)


def _wild(p):
    rng = Random(9203)
    sun = -1
    far = [
        (96, 0.8),
        (112, 7),
        (130, 15),
        (150, 25),
        (170, 35),
        (190, 44),
        (210, 50),
        (228, 54),
        (244, 57),
        (260, 55),
        (278, 59),
        (296, 56),
        (312, 58),
    ]
    _land(p, far, HAZE, 0)
    path(p, far[1:8], 0.9, (PEACH, 0.7), 1, hd=True)
    cliff = [
        (150, 0.8),
        (166, 9),
        (180, 18),
        (194, 28),
        (206, 40),
        (216, 52),
        (224, 62),
        (232, 70),
        (242, 76),
        (254, 80),
        (266, 86),
        (278, 84),
        (290, 89),
        (302, 86),
        (312, 88),
    ]
    _land(p, cliff, JEWEL, 3)
    for x in (214, 236, 258, 280, 300):
        t = _height(cliff, x)
        poly(p, [(x, t - 1.5), (x + 3.5, t - 3), (x + 4.5, t - 22), (x + 0.5, t - 17)], JEWEL_L, 4)
    path(p, cliff[2:10], 1.0, GOLD, 4, hd=True)
    mist(p, 200, 46, 170, 18, (PEACH, 0.26), 5)

    front = [
        (98, 0.4),
        (112, 2.6),
        (126, 5),
        (140, 8.5),
        (152, 13),
        (160, 16),
        (168, 19),
        (176, 20.6),
        (196, 21),
        (214, 21.2),
        (220, 25),
        (226, 33),
        (232, 41),
        (238, 48),
        (244, 53),
        (252, 56),
        (262, 55),
        (272, 60),
        (284, 64),
        (296, 62),
        (312, 66),
    ]
    _mirror(p, front, 6)
    _land(p, front, PLUM, 8)
    path(p, front[:8], 1.0, GOLD, 9, hd=True)
    path(p, front[9:16], 1.0, GOLD, 9, hd=True)
    for x in (230, 244, 266, 290):
        t = _height(front, x)
        path(p, [(x, t - 2), (x + 1.4, t - 9), (x - 0.4, t - 17)], 1.2, JEWEL_D, 9)

    # The old house on the ledge: dark walls, two warm shoji, a long red roof.
    lights = []
    p.glow(193, 26, 44, 20, EMBER, 11, 0.3)
    p.rect(194, 25.6, 36, 9.6, PLUM_D, 12)
    for x in (178, 192, 209):
        p.line(x, 21, x, 30, 0.8, RED_D, 13, hd=True)
    for x, w in ((185, 7), (201, 6)):
        p.rect(x, 25.8, w, 5, LAMP, 13, hd=True)
        p.line(x, 23.3, x, 28.3, 0.35, INK, 14, hd=True)
        p.line(x - w / 2, 25.8, x + w / 2, 25.8, 0.35, INK, 14, hd=True)
        lights.append((x, 25.8, w * 0.7))
    p.line(174, 21.4, 214, 21.4, 1.0, PLUM_M, 13)
    p.line(168, 29.4, 219, 29.8, 1.3, RED_D, 13)
    eave = [(167.5, 31.4), (172, 30.0), (194, 29.6), (214, 30.4), (219.5, 32.2)]
    poly(p, [*eave, (208, 44.5), (181, 43.8)], RED, 14)
    poly(p, [(167.5, 31.4), (178, 29.9), (186, 43.9), (181, 43.8)], RED_L, 15)
    for k in range(6):
        u = (k + 0.5) / 6
        p.line(186 + 22 * u, 43.6, 178 + 35 * u, 30.4, 0.45, RED_D, 15, hd=True)
    p.oval(201, 35.5, 8, 2.4, (RED_D, 0.6), 15, 8, hd=True)
    poly(p, [(185, 38), (204, 38.4), (194.5, 44.2)], RED_D, 16)
    p.line(185, 38, 204, 38.4, 0.6, GOLD, 17, hd=True)
    p.line(179.5, 44.4, 209.5, 45.0, 2.0, INK, 16)
    p.oval(179.5, 45.4, 2.4, 3.2, INK, 16, 20)
    p.oval(209.5, 46.0, 2.4, 3.2, INK, 16, -20)
    p.line(180, 45.6, 209, 46.2, 0.6, GOLD_HI, 17, hd=True)
    path(p, [(167.5, 31.4), (181, 43.8)], 0.9, GOLD_HI, 17, hd=True)
    path(p, eave, 0.6, GOLD, 17, hd=True)

    # Stone lantern on the ledge toward the open water.
    ly = _height(front, 164)
    p.rect(164, ly + 0.8, 4.6, 1.6, PLUM_M, 18)
    p.rect(164, ly + 3.5, 1.6, 4, PLUM_M, 18)
    p.rect(164, ly + 6.9, 3.4, 2.8, PLUM_M, 18)
    p.rect(164, ly + 6.9, 1.8, 1.8, LAMP, 19, hd=True)
    poly(p, [(160.6, ly + 8.3), (167.4, ly + 8.3), (165, ly + 10.5), (163, ly + 10.5)], PLUM_M, 18)
    p.line(160.6, ly + 8.3, 167.4, ly + 8.3, 0.5, GOLD, 19, hd=True)
    gem(p, 164, ly + 11.4, 1.4, 2, PLUM_M, 18)
    p.glow(164, ly + 6.9, 14, 14, EMBER, 19, 0.35)
    lights.append((164, ly + 6.9, 2.4))

    # The windswept pine leans from the promontory over the roof toward the sun.
    trunk = bezier((254, 55), (250, 77), (238, 94), (204, 101.5), 7)
    widths = [7.5 - 5.9 * i / 7 for i in range(8)]
    p.oval(254, 56, 12, 4, PLUM_D, 20)
    taper(p, trunk, widths, PLUM_D, 21)
    for pts, w in (
        ([(241, 84), (238, 97), (232, 107)], 2.2),
        ([(249, 70.5), (258, 85), (266, 96)], 1.8),
        ([(206, 101.5), (190, 103), (174, 100.5), (160, 97)], 1.6),
    ):
        path(p, pts, w, PLUM_D, 21)
    rim = []
    for i, (x, y) in enumerate(trunk):
        a, b = trunk[max(i - 1, 0)]
        c, d = trunk[min(i + 1, len(trunk) - 1)]
        span = math.hypot(c - a, d - b) or 1
        nx, ny = -(d - b) / span, (c - a) / span
        if nx * -0.6 + ny * 0.8 < 0:
            nx, ny = -nx, -ny
        rim.append((x + nx * widths[i] * 0.4, y + ny * widths[i] * 0.4))
    path(p, rim, 0.8, GOLD, 22, hd=True)
    pads = [
        (232, 109.5, 28, 7),
        (206, 104, 32, 7),
        (182, 101.5, 24, 6),
        (160, 97.5, 18, 5),
        (258, 104, 20, 5.5),
        (270, 98.5, 14, 4.5),
        (222, 97, 22, 5),
        (246, 95, 16, 4.5),
    ]
    for x, y, w, h in pads:
        p.oval(x - 0.6, y + 1.0, w + 0.4, h, GOLD, 23)
        p.oval(x, y, w, h, PLUM_D, 24)
        p.oval(x - 0.8, y + 0.9, w * 0.7, h * 0.45, JEWEL_D, 25, hd=True)
        for k in range(4):
            xx = x - w * 0.38 + k * w * 0.25
            p.line(xx, y - h * 0.3, xx - 1.2, y - h * 0.5 - 1.8, 0.7, PLUM_D, 24, hd=True)
    p.glow(214, 104, 60, 22, GOLD, 22, 0.18)

    for cx, h, w in (
        (172, 9, 13),
        (138, 11, 15),
        (120, 7.5, 11),
        (104, 5, 8),
        (90, 3.2, 6),
        (80, 1.8, 4.4),
    ):
        _rock(p, cx, h, w, 28, sun)
        if h > 4:
            _shimmer(p, rng, cx + sun * 0.3 * w, 2.4, 10, GOLD, 26, top=1.2, gap=3.6)
    for x, y in ((112, -5), (96, -11), (148, -8)):
        sparkle(p, x, y, 3.2, GOLD_HI, 27, hd=True)

    _shimmer(p, rng, 194, 12, 47, GOLD, 26)
    _shimmer(p, rng, 214, 9, 40, GOLD, 26, top=4)
    for x, y, w in lights:
        _shimmer(p, rng, x, max(w * 1.4, 2), 16 + y * 0.4, LAMP, 26)
    _ripples(p, rng, 84, 300, 9, 25)
    mist(p, 190, 1.5, 230, 7, (PEACH, 0.18), 32)


def _cape(p, side):
    """Extend the three silhouettes past the outer edge on panoramic screens.

    The two islands have different contours and their own dolly moves. Keep
    the foot of each mountain and its reflection with the same moving shore.
    """
    if side < 0:
        mist_line = [
            (311.7, 103),
            (332, 96),
            (357, 101),
            (389, 129),
            (405, 126),
            (446, 152),
            (570, 161),
        ]
        blue = [(311.7, 92), (325, 80), (342, 79), (384, 110), (405, 111), (441, 136), (570, 147)]
        near = [
            (311.7, 64),
            (325, 58),
            (350, 61),
            (373, 76),
            (401, 79),
            (427, 99),
            (481, 92),
            (570, 131),
        ]
    else:
        mist_line = [(311.7, 58), (329, 61), (349, 73), (388, 90), (410, 88), (471, 148), (570, 113)]
        blue = [(311.7, 88), (334, 93), (354, 89), (380, 108), (399, 100), (437, 113), (570, 109)]
        near = [
            (311.7, 66),
            (334, 81),
            (346, 82),
            (355, 78),
            (372, 91),
            (393, 85),
            (428, 96),
            (570, 110),
        ]

    # Beyond the last house, three short terraces become open headlands.
    mist_line.extend(((640, 153), (840, 147)))
    blue.extend(((590, 116), (630, 134), (674, 128), (840, 157)))
    near.extend(((614, 101), (655, 111), (677, 109), (750, 139), (840, 127)))

    def bank(points):
        return sorted((x * side, y) for x, y in points)

    start = len(p.ob)
    _land(p, bank(mist_line), HAZE, 0)
    _land(p, bank(blue), JEWEL, 3)
    _mirror(p, bank(near), 6)
    _land(p, bank(near), PLUM, 8)
    taper(p, [(side * x, y - 1) for x, y in blue[1:4]], [2.2, 0.34], JEWEL_L, 4)
    # The bright bank has one last tree. The opposite shore recedes into mist.
    if side > 0:
        _umbrella(p, 334, 80, 8, 10, -1)
    else:
        for x in [-335, -352]:
            _umbrella(p, x, _height(bank(near), x) - 1, 10 + (x + 352) * 0.3, 10, 1)
    for x, y, w in ((320, -4, 17), (336, -15, 31), (378, -10, 46), (402, -25, 25), (367, -35, 11)):
        gem(p, x * side, y, w, 0.86, JEWEL_D, 24, hd=True)
    p.panoramic_rows.update(range(start, len(p.ob)))


def bank(p, side):
    """Paint the left (side=-1) village headland or the right (side=+1) wild pine coast."""
    assert side in (-1, 1), side
    if side < 0:
        _village(p)
    else:
        _wild(p)
    _cape(p, side)
