"""Sumi rooflines, weathered sea cliffs, little schools of fish and suspended rope."""

import itertools
from math import atan2, cos, degrees, sin
from random import Random

from vectors import gem, mirrored, tri

from .art import bubbles, coral, kelp, plane
from .atelier import blade, center, mist, path, poly, streak
from .manta import PEAK
from .motifs import braid, mon, smallgate, tassel


def shrine(
    p, x, y, s=1, z=0, *, levels=3, lit=True, roof=None, wall=None, thin=False, hd=None, pinnacle=True
):
    # Upturned hip roof, honey windows and a narrow pagoda mast.
    col = roof or p.lights["ink"]
    timber = wall or "202441"
    with p.place(x, y, s=s, z=z, hd=hd):
        for floor in range(levels):
            height = 13.2 * floor
            w = 40 * (1 - 0.145 * floor)
            end = floor == levels - 1
            h = 12 if end else 7.9
            with p.place(0, height, z=floor * 9):
                p.rect(0, 5, w * 0.71, 12, col)
                p.rect(0, 4.5, w * 0.64, 8, timber, 1)
                p.rect(0, 1.25, w * 0.78, 1.7, col, 4)
                if not thin:
                    p.rect(0, 2.45, w * 0.81, 0.42, "765044", 5, hd=True)
                    for k in (-2, 0, 2):
                        p.rect(k * w * 0.15, 5.1, 1.32, 8.2, col, 2, hd=True)
                        if lit and (k + floor * 2) % 3:
                            a = k * w * 0.122
                            p.rect(a, 5.1, w * 0.055, 3.35, "a14d39", 2, hd=True)
                            if (k + floor) % 2 == 0:
                                p.rect(a, 5.1, 0.72, 2.59, "ffd676", 3, hd=True)
                            p.glow(a, 5.1, 13, 12, "ff852d", 5, 0.28, hd=True)
                if lit:
                    a = w * 0.107 * (-1) ** floor
                    p.rect(a, 5.1, 1.8, 3.4, "ffc36a", 3)
                    p.glow(a, 5.2, 10, 12, "ff5c26", 4, 0.45, hd=True)
                # The far ridge uses a single low-pitched roof and two
                # turned-up eaves. Reserve the carved profile for near towers.
                if thin:
                    p.rect(0, 10.8, w * 0.91, 4.68, col, 6)
                    blade(p, 0, 14 + h * 0.36, w * 0.938, h * 0.89, col, 6)
                    for side in (-1, 1):
                        blade(p, side * w * 0.458, 11.58, 0.216 * w, 4.3, col, 7, side * 28)
                for side in () if thin else (-1, 1):
                    with mirrored(p, horizontal=side == -1):
                        poly(
                            p,
                            [
                                (0, 8.4),
                                (w * 0.39, 8.7),
                                (w * 0.49, 10.7),
                                (w * 0.561, 15),
                                (w * 0.485, 13.4),
                                (w * 0.35, 13.9),
                                (w * 0.19, 10 + h),
                                (0, 10 + h),
                            ],
                            col,
                            6,
                        )
                        if not thin:
                            streak(p, 0.17 * w, 10 + h, w * 0.35, 13.62, 0.92, "3d4056", 7, hd=True)
                            streak(p, w * 0.35, 13.62, w * 0.57, 15.07, 0.85, "5b5361", 7, hd=True)
                            streak(p, 0, 9, w * 0.42, 10.19, 0.62, "89544a", 7, hd=True)
                if end:
                    p.rect(0, 10 + h, w * 0.51, 1.85, col, 7)
                    if pinnacle:
                        p.rect(0, 15 + h, 1.22, 10, col, 7)
                        gem(p, 0, 21 + h, 2.98, 9.3, col, 8)
                        p.rect(0, 16 + h, 6.6, 1.35, col, 8, hd=True)
                        p.dot(0, 19 + h, 3.3, col, 8, hd=True)
                else:
                    p.rect(0, 14, w * 0.72, 3, col, 7)


def wall(p, points, c, z=0, *, rim=None, shade=None, columns=12, seed=17, miny=-66, hd=None):
    """Broken rocks with pencil marks along the crest. All panels share a black foot."""
    rng = Random(seed)
    with p.place(z=z, hd=hd):
        poly(p, [(points[0][0], miny), *points, (points[-1][0], miny)], c)
        if shade:
            for (x, y), (u, v) in itertools.pairwise(points):
                down = rng.uniform(0.18, 0.72) * (min(y, v) - miny)
                if down < 3 or u <= x:
                    continue
                t = rng.uniform(0.30, 0.97)
                tri(
                    p,
                    (x, y),
                    (x + t * (u - x), y + t * (v - y)),
                    (x + (u - x) * rng.uniform(-0.24, 1.13), y - down),
                    shade,
                    1,
                    hd=True,
                )
        if rim:
            path(p, points, 1.21, rim, 2, hd=True)
            for _ in range(columns):
                i = rng.randrange(len(points) - 1)
                (x, y), (u, v) = points[i : i + 2]
                t = rng.random()
                a = x + t * (u - x)
                b = y + t * (v - y)
                p.oval(a, b, rng.uniform(1, 6), rng.uniform(0.75, 2.12), rim, 3, hd=True)
                streak(p, a, b, a - 4, b - rng.uniform(5, 32), rng.uniform(0.45, 1.29), rim, 3, hd=True)


def terrace(p, x, y, dx, dy, steps, c, z=0, *, hd=True):
    with p.place(x, y, z=z, hd=hd):
        p.line(0, 0, dx, dy, 2.6, c)
        p.line(0, 6.3, dx, dy + 6.3, 1.15, c, 1)
        for i in range(steps + 1):
            u, v = dx * i / steps, dy * i / steps
            p.rect(u, v + 3, 1.53, 8.4, c, 1)
            if i % 4 == 2:
                p.dot(u, v + 7.6, 1.85, "f98237", 2)
                p.glow(u, v + 7.6, 11, 10, "fa7434", 3, 0.55)


def shoal(p, x, y, w, n, seed, c, z=0, *, h=17, rise=0, direction=1, scale=1, hd=True):
    """Fish follow a loose pair of S curves, with a few pale glints on their backs."""
    from .silverside import lanes

    n = min(n, max(6, round(n * 0.58)))
    groups = lanes(p, seed, direction, n)
    rng = Random(seed)
    with p.place(x, y, z=z, hd=hd):
        for j in range(n):
            t = (j + rng.random()) / n
            a = w * (t - 0.5)
            b = rise * (t - 0.5) + sin((t + 0.084) * 6.28) * h * 0.58 + rng.gauss(0, 0.4) * h
            s = rng.uniform(3.18, 8.34) * (1.35 - abs(t - 0.5)) * scale
            tilt = degrees(atan2(rise + 3.64 * h * cos((t + 0.084) * 6.28), w))
            r, q = center(-s * 0.52 * direction, tilt)
            first = len(p.ob)
            p.oval(a, b, s, s * 0.282, c, 0, tilt)
            blade(p, a + r, b + q, s * 0.352, s * 0.343, c, 0, -90 * direction + tilt)
            if j % 6 == 1:
                u, v = center(0.32 * s * direction, tilt)
                streak(
                    p,
                    a + u,
                    b + v + s * 0.088,
                    a - u,
                    b - v + s * 0.146,
                    0.092 * s,
                    "e38b5d" if j % 2 else "5ea5b4",
                    1,
                )
            if j % 11 == 2:
                p.oval(
                    a + 0.2 * s * direction, b + 0.2 * s, s * 0.28, s * 0.1, c, 1, tilt - 19 * direction
                )
            g = groups[min(len(groups) - 1, int((t if direction < 0 else 1 - t) * len(groups)))]
            if g:
                from .schools import bind

                for q1 in p.ob[first:]:
                    bind(q1, g)


def pelagic(p):
    # Stagger the water layers around the ray, with the lower sides of the
    # red pillars sinking into a V-shaped trench in front of the gate.
    with plane(
        p,
        "sanctum | distant mountains",
        77.8,
        102.2,
        PEAK,
        cx=0,
        speed=7.8,
        z=-537,
        layer=15,
        fade=1.72,
    ):
        wall(
            p,
            [
                (-470, 209),
                (-320, 278),
                (-247, 235),
                (-223, 254),
                (-156, 195),
                (-96, 155),
                (-41, 137),
                (8, 117),
                (87, 89),
                (183, 50),
                (270, 95),
                (356, 159),
                (422, 151),
                (488, 236),
                (617, 176),
                (744, 202),
            ],
            "112d4a",
            rim="183b54",
            shade="122842",
            columns=14,
        )
        for i, (x, y, s) in enumerate(
            [
                (-286, 235, 0.84),
                (-163, 176, 1.16),
                (-120, 148, 0.72),
                (-56, 138, 0.68),
                (303, 113, 1),
                (390, 199, 0.85),
                (436, 177, 1.13),
                (537, 195, 0.73),
            ]
        ):
            shrine(
                p, x, y, s, 3, roof="0e253e", wall="15304a", thin=True, hd=bool(i % 2), lit=i % 3 != 0
            )
        # Screens of tall rock behind the distant roofs.
        for j in range(7):
            x = (-224 if j < 4 else 404) + 17 * j
            h = (63, 35, 74, 41, 95, 32, 63)[j]
            p.oval(x, 196, 15, h, "0e253e", 1, -8, hd=True)
            blade(p, x + 6, 196 + h / 2, 14, h * 0.72, "0e253e", 2, -8, hd=True)
        mist(p, 64, 84, 1037, 236, ("08213c", 0.84), 44)
    with plane(
        p, "sanctum | temple island", 78.5, 100.32, PEAK, cx=0, speed=16.8, z=-326, layer=18, fade=1.84
    ):
        wall(
            p,
            [
                (-457, 242),
                (-354, 210),
                (-269, 170),
                (-203, 163),
                (-152, 158),
                (-103, 145),
                (-87, 141),
                (-47, 131),
                (-3, 113),
                (21, 106),
                (41, 80),
                (87, 62),
                (123, 50),
                (163, 36),
                (209, 49),
                (245, 65),
                (278, 103),
                (314, 117),
                (336, 138),
                (364, 157),
                (413, 186),
                (503, 235),
                (576, 196),
                (641, 212),
                (774, 233),
            ],
            "0b2038",
            rim="193349",
            shade="091a30",
            columns=27,
        )
        # Towers in three scales on the descending causeway.
        shrine(p, -143, 158, 1.354, 3, roof="09182b", wall="221c32")
        shrine(p, -175, 164, 0.65, 2, levels=2, roof="08182b", wall="182243", thin=True)
        smallgate(p, -72, 137, 0.82, 26, col="341e2f", rim="503342", ink="07192b")
        shrine(p, -44, 130, 0.54, 20, levels=2, roof="091728", wall="1a2135", thin=True)
        shrine(p, 320, 142, 1.10, 2, levels=3, roof="0a1b32", wall="141d35")
        shrine(p, 363, 160, 0.45, 2, levels=2, thin=True)
        shrine(p, -299, 183, 1.45, 2, levels=3, thin=True)
        terrace(p, -108, 147, 117, -40, 13, "061729", 28)
        terrace(p, 230, 60, 85, 65, 11, "091a2e", 28)
        mist(p, 0, 35, 1035, 243, ("102d4c", 0.58), 35)
        p.glow(-131, 171, 116, 40, "ff6322", 37, 0.12)
        p.glow(183, 69, 130, 189, "2578a4", 37, 0.22)
    with plane(
        p, "sanctum | setting reef", 78.5, 101, PEAK, cx=0, speed=27.2, z=-185, layer=24, fade=1.83
    ):
        wall(
            p,
            [
                (-580, 212),
                (-388, 194),
                (-315, 145),
                (-238, 158),
                (-177, 133),
                (-135, 124),
                (-117, 102),
                (-90, 90),
                (-54, 66),
                (-2, 49),
                (41, 33),
                (80, 7),
                (196, 5),
                (242, 35),
                (278, 51),
                (308, 77),
                (327, 122),
                (363, 139),
                (379, 167),
                (435, 198),
                (460, 207),
                (551, 147),
                (586, 130),
                (636, 158),
                (710, 111),
                (773, 99),
            ],
            "091d32",
            rim="26344c",
            shade="131e35",
            columns=31,
        )
        mist(p, 56, 6, 1016, 161, ("1a445e", 0.67), 6)
        for j, (x, y, h) in enumerate(
            [
                (-422, 151, 86),
                (-365, 90, 69),
                (-250, 74, 47),
                (-205, 13, 106),
                (-164, 6, 45),
                (-152, 7, 38),
                (-123, 80, 44),
                (-72, 7, 25),
                (19, 13, 58),
                (41, 20, 31),
                (201, 3, 55),
                (229, 9, 76),
                (269, 24, 62),
                (287, 47, 53),
                (307, 43, 77),
                (310, 121, 17),
                (330, 100, 36),
                (395, 131, 48),
                (476, 184, 32),
            ]
        ):
            a = "72263b" if j % 3 == 0 else "47243a" if j % 3 == 1 else "34314a"
            tip = "bd4d4a" if j % 2 else "a9454a"
            if j in (3, 14):
                a, tip = "ac3835", "fd6842"
            if j in (15, 16):
                a, tip = "586779", "9ea4a2"
            coral(
                p,
                x,
                y,
                h,
                a,
                tip,
                9,
                seed=541 + j,
                n=7 if j in (14, 3) else 4,
                sg=1 if j % 3 else -1,
                hd=j not in (3, 14, 8),
            )
        for j in range(18):
            kelp(p, -397 + j * 49, 0, 27 + j % 4 * 9, "081f38", "255569", 12, seed=555 + j, n=4)
        mist(p, 38, 8, 1141, 70, ("051432", 0.62), 14)
        p.glow(95, 28, 662, 129, "2985a6", 15, 0.28)
    with plane(
        p,
        "sanctum | silver shoal",
        82.24,
        99.5,
        PEAK,
        cx=0,
        speed=24.5,
        z=-278,
        layer=19,
        fade=2.6,
        ld=True,
    ):
        shoal(p, -106, 213, 142, 27, 151, "29516b", 0, h=11, rise=-39, direction=-1, scale=1.13)
        shoal(p, 89, 82, 105, 18, 229, "1b405a", 0, h=3, rise=-40, direction=-1)
        shoal(p, 209, 114, 85, 15, 87, "28526c", 0, h=8, rise=13, scale=1.04)
        shoal(p, 323, 191, 108, 19, 377, "24506a", 0, h=10, rise=43)
        shoal(p, -22, 108, 82, 14, 42, "1f4359", 0, h=5, rise=25)
        shoal(p, 160, 135, 39, 10, 49, "98624c", 1, h=2, rise=-9, scale=0.74, direction=-1)
        for i in range(7):
            bubbles(
                p,
                -203 + i * 93,
                27 + (i % 3) * 41,
                1.32,
                451 + i,
                13,
                1,
                dx=-22,
                height=112,
                c="e5be7a",
            )
    with plane(
        p, "sanctum | shrine rope", 84.48, 95.45, PEAK, cx=0, speed=32, z=-153, layer=24, fade=0.94
    ):
        for x, y, u, v, sag in [
            (-241, 298, -171, 269, 16),
            (-171, 269, -97, 303, 23),
            (-97, 303, -37, 282, 23),
            (-37, 282, 11, 341, 25),
        ]:
            braid(p, x, y, u, v, sag, 3.61, 1, steps=9, gold="b36f40", twist=True)
            tassel(p, x, y, 1.53, 6)
            mon(p, x, y, 3.8, 8, small=True, hd=True)
        braid(p, -371, 239, -133, 331, 55, 3.6, 0, gold="654733", steps=15, hd=True)
