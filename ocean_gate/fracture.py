"""The burst spills out of the globe. Fragments and a pair of tidal ribbons."""

from random import Random

from vectors import mirrored, tri

from .art import bubbles, plane
from .atelier import mist, path, pivot, poly, streak, taper
from .islands import shoal
from .koi import ripple
from .manta import stroke
from .motifs import mon


def shard(p, x, y, w, h, angle, z, b, hd):
    """Different water values pass through each edge of an irregular prism."""
    with p.place(x, y, z=z, hd=hd):
        a = pivot(p)
        group = p.group()
        p.rotate(b, group, a, angle, b / 36, ease=3)
        p.rotate(b + b / 36 + 0.035, group, a, -angle * 0.61, 4.37, ease=1)
        with p.place(g=group):
            pts = [
                (-w * 0.42, -h * 0.51),
                (-w * 0.24, h * 0.18),
                (0.37 * w, h * 0.52),
                (0.52 * w, -0.075 * h),
            ]
            poly(p, pts, ("1c5e8a", 0.59))
            tri(p, pts[0], pts[2], pts[3], ("25618d", 0.5), 1)
            tri(p, pts[0], pts[1], (-0.05 * w, 0.25 * h), "203957", 2)
            streak(p, *pts[0], *pts[2], 1.38, "3bacbc", 4)
            path(p, pts, 1.2, "398ba4", 3)
            streak(p, *pts[0], *pts[1], 1.51, "eb9355", 4, hd=True)
            streak(p, *pts[1], *pts[2], 2, "7cfdea", 4, hd=True)
            p.glow(*pts[2], 30, 34, "80cde5", 5, 0.38, hd=True)
            # The crack catches a band of gold as the panel turns. Branch
            # angles follow the fragment, never the edge of the screen.
            flash = p.group()
            shine = b + 0.39 + 0.44 * (y > 0)
            p.alpha(b - 4, flash, 0)
            p.alpha(shine, flash, 0.87, 0.34)
            p.alpha(shine + 0.38, flash, 0, 1.23)
            with p.place(g=flash, z=6):
                seam = [
                    pts[0],
                    (-0.23 * w, -0.23 * h),
                    (0.112 * w, 0.078 * h),
                    (0.045 * w, 0.153 * h),
                    (0.26 * w, 0.279 * h),
                    pts[2],
                ]
                path(p, seam, 1.36, "ffb050", 0)
                path(p, [seam[2], (w * 0.31, 0.013 * h), pts[3]], 0.84, "ffd692", 1, hd=True)
                streak(p, *seam[2], *seam[4], 1.13, "fff1c9", 1, hd=True)
                p.glow(*seam[2], 27, 37, "fb8324", 2, 0.51)
                p.glow(*pts[2], 68, 71, "6cfff1", 2, 0.53, hd=True)


def glass(p):
    with plane(
        p,
        "breach | cut crystal",
        97.06,
        107.55,
        102.12,
        cx=92,
        y=148,
        speed=61.8,
        z=-391,
        layer=17,
        fade=1.75,
    ):
        rng = Random(956)
        stagger = (105, 43, -64, -23, 81, -54)
        for j in range(20):
            x = -585 + j * 59
            y = stagger[j % 6] + rng.uniform(-24, 28)
            w = rng.uniform(19, 63)
            sh = 67 + j * 1.8 if j % 2 else -51 - j * 1.6
            shard(p, x, y, w, w * rng.uniform(1.9, 4.72), sh, 1, 97 + j * 0.28, hd=j % 3 == 0)
            if j % 3 == 0:
                bubbles(p, x, y - 52, 2, 941 + j, 12, 9, dx=38)
        mist(p, 0, -108, 1617, 399, ("09152f", 0.71), 17)
        mist(p, 0, 188, 1617, -283, ("0b243e", 0.41), 18)
    with plane(
        p,
        "breach | caustics",
        96.74,
        105.63,
        101.2,
        cx=125,
        y=135,
        speed=8.92,
        z=-483,
        layer=16,
        fade=1.36,
    ):
        axis = pivot(p)
        for j in range(6):
            start = 97.13 + j
            g = p.group()
            p.alpha(95, g, 0)
            p.alpha(start, g, 0.77, 0.13)
            p.scale(start, g, axis, 3.6, 3.24, ease=3)
            p.alpha(start + 0.16, g, 0, 3.1)
            with p.place(g=g):
                ripple(p, 0, 0, 91, 0, "396383")
                ripple(p, 0, 0, 87.8, 1, "bb785b", hd=True)
        p.glow(0, 0, 505, 298, "2d9bcb", 2, 0.33)
        p.glow(0, 0, 685, 26, "6bfff4", 2, 0.42, hd=True)
        p.dot(0, 0, 55, "143154")
        mon(p, 0, 0, 15, 3, dark=True)
    with plane(
        p,
        "breach | current lines",
        98,
        109,
        103.4,
        cx=91,
        y=165,
        speed=52,
        z=-215,
        layer=20,
        fade=1.23,
        ld=True,
    ):
        rng = Random(441)
        for i in range(45):
            x = rng.uniform(-550, 563)
            y = rng.uniform(-147, 175)
            d = rng.uniform(5, 83)
            streak(p, x, y, x + d, y + 0.095 * d, rng.uniform(0.6, 1.53), ("9df1e4", 0.33), 0)
            if i % 3 == 0:
                p.dot(x, y, 1.73, "98d3d9", 1)
        shoal(p, 72, 1, 425, 47, 91, "2f5c82", 3, h=7, rise=113)


def hem(p, upper):
    edge = "c08163" if upper else "66b3c6"
    ink = "492038" if upper else "14294a"
    fill = "6a283f" if upper else "244365"
    pts = stroke(
        (-641, 121),
        (-386, -74),
        (-189, 173),
        (-38, 57),
        (119, -64),
        (253, 121),
        (388, 21),
        (515, -66),
        (597, -41),
        (712, 58),
        n=9,
    )
    taper(
        p,
        pts,
        [
            13,
            16,
            20,
            32,
            26,
            24,
            21,
            17,
            19,
            26,
            32,
            39,
            44,
            48,
            52,
            44,
            33,
            22,
            16,
            26,
            37,
            46,
            53,
            54,
            46,
            41,
            29,
            8,
        ],
        ink,
        1,
    )
    taper(
        p,
        pts,
        [
            6,
            7,
            10,
            13,
            15,
            12,
            9,
            5,
            9,
            11,
            14,
            18,
            22,
            28,
            34,
            29,
            20,
            13,
            8,
            12,
            21,
            29,
            32,
            27,
            22,
            16,
            11,
            4,
        ],
        fill,
        2,
    )
    path(p, pts, 0.94, edge, 3)
    for j in range(1, len(pts) - 1):
        x, y = pts[j]
        u, v = pts[j + 1]
        if j % 2:
            streak(p, x, y + 3, u, v + 3, 1.5, edge, 4, hd=True)
        if j % 4 == 1:
            p.dot(x, y, 5, ink, 4)
            p.dot(x, y, 3.2, edge, 5, hd=True)
        if j % 3 == 0:
            p.glow(x, y, 140, 82, edge, 6, 0.23, hd=True)


def twinflow(p):
    with plane(
        p,
        "crossing | two currents",
        102.2,
        113.95,
        107.6,
        cx=133,
        y=151,
        speed=72,
        z=-366,
        layer=16,
        fade=1.06,
    ):
        for j in range(2):
            g = p.group()
            t = 1 if j == 0 else -1
            p.move(103.1, g, 0, 22 * t, 1.78, ease=1)
            p.move(104.93, g, 0, -38 * t, 3.02, ease=1)
            p.move(107.98, g, 0, 26 * t, 3.13, ease=1)
            with p.place(g=g, z=j * 7), mirrored(p, horizontal=j > 0, vertical=j > 0):
                hem(p, not j)
        mist(p, 0, -108, 1534, 507, ("0a1132", 0.65), 18)
        mist(p, 0, 89, 1512, -410, ("071a3a", 0.48), 18)
        # The twin currents reflect a cooler blue behind the dragon.

        mist(p, 0, 54, 1266, 527, ("031d32", 0.59), 25)
