"""Woodcut landscapes. Treat the near water as a stage behind the true edges."""

from functools import lru_cache
from math import sin

import numpy as np

from .atelier import path, poly, taper
from .clearwater import sweep
from .paper import tri
from .pier import biome


class Brush:
    def __init__(self, p, d=1, v=1):
        self.p, self.d, self.v = p, d, v

    def pt(self, a):
        return self.d * a[0], self.v * a[1]

    def shape(self, i, x, y, w, h, color, z, angle=0):
        self.p.shape(i, *self.pt((x, y)), w, h, color, z, self.d * self.v * angle)

    def oval(self, *a, **kw):
        self.shape(3621, *a, **kw)

    def rect(self, *a, **kw):
        self.shape(211, *a, **kw)

    def cut(self, a, b, c, col, z):
        tri(self.p, self.pt(a), self.pt(b), self.pt(c), col, z)

    def poly(self, ps, col, z):
        poly(self.p, [self.pt(a) for a in ps], col, z)

    def path(self, ps, w, col, z):
        path(self.p, [self.pt(a) for a in ps], w, col, z)

    def arc(self, ps, ws, col, z):
        taper(self.p, [self.pt(a) for a in ps], ws, col, z)

    def glow(self, x, y, w, h, color, z, alpha):
        self.p.glow(*self.pt((x, y)), w, h, color, z, alpha)


@lru_cache(maxsize=1)
def bearings():
    """Reserve pillars only outside the swept silhouettes of both routes.

    Each decorative foot moves with its contact. Empty water and passing
    shoulders are tested in the collider's local frame, never screen space.
    """
    from .wakes import roles

    bank = {}
    for idx, c in sweep().items():
        k = roles()[idx]
        if (
            k not in ("lance", "surf", "fan", "barb", "wake", "curl", "quill")
            or c.both
            or c.beat > 175.92
        ):
            continue
        x, y, rx, ry = c.body.T
        u = 1 if c.above else -1
        r = c.radius

        def safe(half, top, r=r, u=u, x=x, y=y, rx=rx, ry=ry):
            a = (u * y - ry)[abs(x) < half * r + rx + 4]
            return len(a) and np.min(a) > top * r + 6

        if not safe(0.65, 0.05):
            continue
        if u > 0 and c.y <= 136 and safe(1.96, -0.66) and safe(1.26, -0.31):
            bank[idx] = "ledge"
        elif u < 0 and c.y >= 104 and safe(0.37, -0.54) and (c.radius > 18 or c.beat < 8):
            bank[idx] = "cord"
        elif safe(1.15, -0.49) and u > 0 and c.y < 125:
            bank[idx] = "fin"
    for k in (1275, 1279, 1281, 1286, 1348, 1350, 1351, 1352, 1403, 1438, 1444, 1447, 1649):
        bank.pop(k, None)
    return bank


def colours(ch):
    if ch in ("ship", "furnace", "bay"):
        return ("110f26", "24162d", "40273b", "96504c", "e57344", "ffd887")
    if ch in ("koi", "whale", "memory"):
        return ("080f24", "111b38", "1f3354", "435983", "bb8dc8", "ffe7b4")
    if ch in ("dive", "manta", "glass"):
        return ("020d21", "061932", "0a304f", "105b73", "34acb4", "bdf8ed")
    return ("081528", "0b2333", "124054", "1d6670", "7fc3ad", "ffde95")


def hillside(p, idx):
    c = sweep()[idx]
    ch = biome(c.beat)
    ink, deep, tone, edge, foam, leaf = colours(ch)
    w = c.radius
    seed = c.serial % 5
    u = -1 if seed % 2 else 1
    kind = bearings()[idx]
    # The first inch moves with the visible wave. Past this the broken
    # basalt faces are submerged, staggered in the darker water.
    if kind == "fin":
        with p.place(0, -0.61 * w, s=w):
            s = Brush(p, u)
            s.poly(
                [
                    (-0.93, 0.11),
                    (0.86, 0),
                    (0.78, -0.65),
                    (0.4, -1.1),
                    (-0.41, -1.85),
                    (-0.29, -0.85),
                    (-0.62, -0.93),
                ],
                ink,
                1,
            )
            s.cut((0.71, -0.09), (0.42, -1), (-0.29, -1.65), tone, 2)
            s.cut((-0.67, -0.03), (-0.21, -0.67), (-0.04, -1.26), edge, 3)
        return
    with p.place(0, -w * 0.58, s=w):
        s = Brush(p, u)
        h = max(1.4, min(7.1, (c.y + 25) / w))
        shift = 0.26 * sin(seed + 1)
        # Five large strokes give the cliff its broken silhouette. Only
        # the turns at the waterline pick up enough light for a fine edge.
        s.shape(3628, 0, -0.39 - h * 0.5, 2.34, -h, (ink, 0.79), 1)
        s.cut((-1.31, -0.58), (-0.03, -0.83), (-0.89, -h * 0.87), (ink, 0.73), 1)
        s.cut((1.39, -0.66), (-0.25, -0.58), (0.49 + shift, -h * 0.93), (ink, 0.74), 1)
        s.cut((-1.76, -0.68), (-0.44, 0.27), (0.77, -0.68), deep, 3)
        s.cut((-0.48, 0.06), (1.84, -0.78), (-0.28, -1.29), deep, 3)
        s.cut((0.49, 0.03), (1.51, -0.37), (1.85, -0.78), tone, 4)
        s.cut((-1.69, -0.64), (-1.33, -0.29), (-0.28, -0.17), tone, 4)
        s.cut((1.19, -0.42), (0.65, -0.44), (0.49 + shift, -h * 0.89), (tone, 0.56), 4)
        s.cut((-0.48, -0.46), (-0.96, -0.62), (-0.87, -h * 0.8), (tone, 0.44), 4)
        s.oval(-0.92, -0.34, 1.46, 0.076, edge, 5, 6)
        s.oval(-0.26, -0.48, 1.17, 0.049, foam, 5, -13)
        s.cut((0.44, -0.15), (1.59, -0.4), (1.14, -0.23), edge, 5)
    y = -min(c.y + 6, w * (1.37 + seed * 0.22))
    with p.place(0, y, s=w, hd=True):
        s = Brush(p, u)
        s.oval(0.03, 0, 3.73, 0.21, (tone, 0.55), 7)
        s.oval(0.43, -0.04, 1.83, 0.078, (edge, 0.73), 8)
        s.oval(-1.12, 0.1, 0.86, 0.056, (foam, 0.53), 9)
        s.oval(-0.67, -0.18, 0.71, 0.034, (leaf, 0.49), 10)


def cord(p, c):
    """Knotted bell strings. No wide ceiling or foreground mast."""
    ch = biome(c.beat)
    ink, deep, _tone, edge, _foam, leaf = colours(ch)
    w = c.radius
    height = max(96, 470 - c.y)
    p.rect(0, w * 0.58 + height * 0.5, 1.35, height, (ink, 0.72), 1)
    p.rect(0.52, w * 0.59 + height * 0.5, 0.47, height, (edge, 0.66), 2)
    with p.place(0, w * 0.93, s=w):
        s = Brush(p)
        s.rect(0, 0.02, 0.48, 0.18, ink, 3)
        s.rect(0, 0.112, 0.43, 0.042, leaf, 4)
        s.cut((-0.19, 0.124), (0.19, 0.124), (0, 0.36), deep, 4)
        s.oval(0, 0.27, 0.14, 0.14, leaf, 5)
        s.oval(0, 0.27, 0.069, 0.069, ink, 6)
        s.rect(0, 0.48, 0.12, 0.17, edge, 3)
        s.rect(0, 0.51, 0.13, 0.036, leaf, 4)


def foot(p, idx):
    k = bearings().get(idx)
    if not k:
        return
    with p.place(z=-138, layer=26):
        if k == "cord":
            cord(p, sweep()[idx])
        else:
            hillside(p, idx)


def daybreak(p):
    """Set the light above the blue wash, in front of the distant islands.
    The same sun disappears under the water and rises free in the ending.
    """
    from vectors import arc, gem

    from .art import plane
    from .bay import swallows

    with plane(
        p,
        "paint | sun on the spray",
        0.012,
        10.35,
        0.4,
        cx=91,
        y=128,
        speed=4.9,
        fade=4.15,
        z=-113,
        layer=26,
    ):
        falling = p.group("paint | sun descends")
        p.move(0.1, falling, 0, -7.3, 6.15, ease=1)
        with p.place(g=falling):
            for i, (w, h, col, alpha) in enumerate(
                [
                    (358, 239, "ea6a31", 0.22),
                    (226, 176, "fe8836", 0.36),
                    (143, 114, "ff9236", 0.55),
                    (97, 92, "ffc04c", 0.83),
                ]
            ):
                p.shape(1888, 0, -6, w, h, (col, alpha), i)
            p.dot(0, 0, 66, "ffeaba", 4)
            p.dot(0, 0, 64.7, "ffa939", 5)
            p.dot(0, 0.61, 60.4, "ffd96d", 6)
            p.shape(1888, 0, 8, 73, 67, ("fff8c0", 0.83), 7)
            shadow = p.group("paint | crescent")
            p.alpha(0.003, shadow, 0)
            p.alpha(0.77, shadow, 1, 4.8)
            # Keep the eclipse outside the camera until its alpha has initialized.
            p.dot(3.5, 484, 57.3, ("3b2b4a", 0.74), 8, g=shadow)
            p.move(0.26, shadow, 0, -480, 0.26, ease=1)
            p.shape(1888, 0, -32, 138, 40, ("ff8739", 0.66), 9)
            arc(p, 0, 0, 32.6, 190, 305, 1.1, "fffbda", 9, n=12)
            for k in range(6):
                x = -6 + 5 * sin(k * 1.37)
                y = -7 - k * 4.55
                gem(
                    p,
                    x,
                    y,
                    56 - 0.62 * k * k,
                    1.06 + 0.72 * sin(k * 0.91),
                    ("fffac5", 0.9),
                    10,
                    hd=True,
                )
            p.shape(1888, -9, -31, 71, 17, ("ffe271", 0.79), 10)
            gem(p, -8, -31, 83, 0.68, "ffe0a0", 10)
    with plane(
        p, "paint | first catch", 0.012, 8.8, 0.4, cx=91, y=81, speed=4.9, fade=3.45, z=-116, layer=26
    ):
        for k in range(17):
            u = k / 17
            x = sin(k * 4.211) * 13
            gem(
                p,
                x,
                -k * 6.6,
                (84 - 39 * u) * (0.69 + 0.3 * sin(k * 1.72)),
                0.75 + 1.38 * u,
                ("ffca84", 0.79 - 0.67 * u),
                8,
                hd=True,
            )
            if k % 2 == 0:
                p.shape(1888, x, -k * 6.6, 118 - u * 68, 7 + u * 11, ("ff9939", 0.59 - u * 0.46), 7)
    with plane(
        p,
        "paint | swifts at sea",
        0.012,
        8,
        0.42,
        cx=-31,
        y=194,
        speed=14,
        fade=2.43,
        z=-119,
        layer=26,
        bob=12,
    ):
        swallows(p, 0, 0, 64, 22, 6, 1.07, 2013, "101a33", 1)


def shelves(p):
    """Where a path ends in a row of bare spines, show one continuous reef.

    All joins require a shared parent transform and the same basal plane.
    Nothing crosses a change of group. Do not bridge a real gap or a warp.
    """
    from layout import X
    from layout_groups import tags
    from layout_motion import translate

    from .atelier import simulation
    from .riptide import guardrails

    m, sw, _ = simulation()
    free = []
    for j, q in enumerate(m.p.ob):
        if q[1] != 144:
            continue
        idx = m.p.slots[j]
        if idx in guardrails():
            continue
        u = -1 if q.get(6, 0) == 180 else 1
        r = 15 * q.get(32, 1)
        base = q[3] - u * r
        x = q[2]
        if X.beat(x) > 176:
            continue
        if any(
            o[1] == 207
            and abs(o[2] - x) <= o.get(128, 1) * 15 + 1
            and abs((o[3] + u * o.get(129, 1) * 15) - base) < 1.25
            for o in p.builtins
        ):
            continue
        track = next((m.relx[g] for g in tags(q) if g in m.relx), m.x)
        start, stop = np.searchsorted(track, [x - r - 34, x + r + 34])
        sl = slice(start, stop)
        y = np.full_like(track[sl], base)
        for g in tags(q):
            assert g not in sw.open
            for t, d in m.moving.get(g, ()):
                y += translate(d, t, m.b[sl])
        safe = True
        for lane in (0, 1):
            yy = m.ys[lane, sl]
            rr = m.rad[lane, sl]
            close = np.isfinite(yy) & (abs(track[sl] - x) < r + rr + 7) & (rr > 0)
            if close.any() and (
                np.any(m.warp[lane, sl][close]) or np.min(((yy - y) * u - rr)[close]) < 7
            ):
                safe = False
        if safe:
            free.append((x - r, x + r, base, u, tuple(p.companions(p.builtins[idx])), idx))
    runs = []
    for x1, x2, y, u, gs, idx in sorted(free):
        if (
            runs
            and abs(x1 - runs[-1][1]) < 2.2
            and abs(y - runs[-1][2]) < 0.42
            and (u, gs) == runs[-1][3:5]
        ):
            a = runs[-1]
            runs[-1] = (a[0], x2, y, u, gs, a[5] + [idx])
        else:
            runs.append((x1, x2, y, u, gs, [idx]))
    p.shelves = runs
    for l, r, y, u, gs, items in runs:
        mid = (l + r) / 2
        w = r - l
        ch = biome(X.beat(mid))
        ink, deep, tone, edge, foam, leaf = colours(ch)
        # Curved profile dissolves into the sea. The only lit contour on
        # these rocks is the dangerous one, never a walkable second edge.
        with p.place(mid, y, z=-132, layer=26, g=gs):
            s = Brush(p, 1 if items[0] % 3 else -1, u)
            a = w * 0.5
            d = min(120, w * 0.47 + 14)
            s.poly(
                [
                    (-a, 1),
                    (a, 1),
                    (0.93 * a, -d * 0.22),
                    (0.7 * a, -d * 0.32),
                    (0.43 * a, -0.76 * d),
                    (-0.02 * a, -d),
                    (-0.2 * a, -0.74 * d),
                    (-0.52 * a, -0.68 * d),
                    (-0.65 * a, -0.37 * d),
                    (-0.91 * a, -0.27 * d),
                ],
                ink,
                1,
            )
            s.poly(
                [
                    (-a, 1),
                    (a, 1),
                    (0.9 * a, -0.18 * d),
                    (0.22 * a, -0.29 * d),
                    (-0.32 * a, -0.24 * d),
                    (-0.96 * a, -0.13 * d),
                ],
                deep,
                2,
            )
            s.cut((-0.99 * a, 1), (0.85 * a, 0.2), (-0.3 * a, -0.14 * d), tone, 3)
            s.cut((a, 1), (0.17 * a, -0.28 * d), (0.83 * a, -0.14 * d), edge, 3)
            s.cut((-0.86 * a, -0.13 * d), (-0.42 * a, -0.235 * d), (-0.55 * a, -0.57 * d), tone, 4)
            s.cut((0.56 * a, -0.32 * d), (-0.05 * a, -0.844 * d), (0.24 * a, -0.38 * d), deep, 4)
            if w > 41:
                s.arc(
                    [
                        (-0.97 * a, -1),
                        (-0.62 * a, -3.5),
                        (-0.21 * a, -4.2),
                        (0.35 * a, -2.4),
                        (0.9 * a, -3),
                    ],
                    [0.24, 1.2, 1.5, 0.93, 0.2],
                    foam,
                    5,
                )
                s.arc(
                    [(-0.58 * a, -6), (-0.19 * a, -6.9), (0.15 * a, -5.7), (0.57 * a, -4.4)],
                    [0.3, 0.8, 0.66, 0.12],
                    edge,
                    6,
                )
                s.oval(-0.59 * a, -2.8, 4.6, 1.37, leaf, 6)
                s.oval(0.38 * a, -2.56, 1.9, 0.72, leaf, 6)
                s.glow(-0.17 * a, -2, w, 15, foam, 7, 0.32)
            else:
                s.oval(-0.13 * a, -2, w * 0.55, 1.3, foam, 6, 6)


def settings(p):
    from . import w13_garden, w13_pier, w13_saltpine, w13_surf
    from .art import plane

    forms = {"pine": w13_saltpine, "wave": w13_surf, "garden": w13_garden, "pier": w13_pier}
    # Every excursion occurs only once per surrounding landscape. Let two
    # successive waves overlap in time only on different sides of the frame.
    cues = [
        # motif, start, stop, focus, centre, waterline, scale, direction, advance
        ("pine", 0.012, 6.7, 0.045, -94, 67, 1.39, 1, 38),
        ("wave", 0.012, 8.3, 1.3, 273, -34, 1.35, 1, 42),
        ("garden", 6.7, 19.4, 13.8, 77, -43, 1.37, -1, 58),
        ("pine", 23.8, 34.7, 27, 257, -19, 1.09, -1, 53),
        ("garden", 37.2, 50.5, 43.15, 47, -35, 1.6, 1, 64),
        ("garden", 54.2, 65, 60.3, 235, -73, 1.63, 1, 73),
        ("garden", 84.3, 96.3, 89.92, 64, -66, 1.06, -1, 69),
        ("pier", 110.9, 121.8, 116.75, -11, -51, 1.3, 1, 64),
        ("pine", 161.7, 175.1, 169.4, 8, -36, 1.16, 1, 65),
    ]
    for i, (form, a, b, t, x, y, size, side, speed) in enumerate(cues):
        warm = 110 < t < 128 or t > 165
        ink, deep, tone, edge, foam, leaf = colours(biome(t))
        palette = (
            ink,
            deep,
            tone,
            edge,
            "c25a49" if not warm else "cc5444",
            "e39b59",
            "ffe8b8",
            "4ca2a6" if not warm else "ffc788",
        )
        if form == "wave":
            palette = (ink, deep, tone, edge, foam, "e5af73", leaf, "88cbcc" if not warm else "f1a46b")
        if form == "garden":
            palette = ("040f22", "09203b", "153653", "28657e", "983846", "ec7353", "ffcea1", "60ab9d")
        with plane(
            p,
            f"paint | {i} {form}",
            a,
            b,
            t,
            y=y,
            cx=x,
            speed=speed,
            fade=2.35,
            z=-146,
            layer=26,
            scale=size,
            bob=6 if form != "wave" else 13.5,
        ):
            s = Brush(p, side)
            # The bank under the far brushstroke continues down into water
            # with a ragged shadow rather than an exposed horizontal cut.
            w = 86 if form == "wave" else 74
            s.poly(
                [
                    (-1.78 * w, -21),
                    (-1.13 * w, -12),
                    (-0.55 * w, 1),
                    (-6, 8),
                    (0.41 * w, 2),
                    (0.71 * w, -2),
                    (1.21 * w, -12),
                    (2.06 * w, -33),
                    (0.87 * w, -29),
                    (0.54 * w, -52),
                    (-0.08 * w, -58),
                    (-0.96 * w, -33),
                ],
                ink,
                0,
            )
            forms[form].paint(s, palette)
            if form != "garden":
                s.oval(0, -8.8, 2.75 * w, 4.95, ink, 40)
                for k in range(8):
                    wid = (0.8 + 0.37 * sin(k * 1.13)) * w
                    x0 = sin(k * 2.71) * w * 0.76
                    dep = -7.85 - 2.14 * k
                    s.oval(x0, dep, wid, 0.93, (edge, 0.7), 41)
                    s.oval(x0 - 4, dep + 0.21, wid * 0.67, 0.56, (foam, 0.63), 42)
                    if k % 3 == 1:
                        s.oval(x0 + 13, dep + 0.25, wid * 0.32, 0.71, (leaf, 0.83), 42)
                p.shape(1888, 0, -26, 4.45 * w, 82, (ink, 0.38), 43)
            else:
                p.shape(1888, 0, -14, 5.01 * w, 85, (ink, 0.64), 43)
