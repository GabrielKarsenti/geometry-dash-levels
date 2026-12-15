"""Pools and refractions high in the water column.

Two fine nets drift in opposite directions. Knots on the nearer one feed
beams of light down to the story art. Each sheet fades at the horizon.
There are no masks in front of the ship or the input symbols.
"""

from math import cos, radians, sin
from random import Random

from vectors import bezier, gem

from .art import plane
from .atelier import streak, taper
from .coast import runner


def refraction(p, w, seed):
    rnd = Random(seed)
    # The paired membranes meet at staggered rows of varying focus.
    for k in (0, 1):
        z = 2 + 3 * k
        layers = []
        for j in range(5):
            depth = j / 4
            pts = []
            for i in range(19):
                x = w * ((i - 0.28 * (j % 2)) / 18) + rnd.uniform(-19, 19)
                y = (
                    (j**1.42) * 10.6
                    + 8 * k
                    + 6.2 * sin(x * 0.014)
                    + rnd.uniform(-6, 4) * (0.45 + depth)
                )
                pts.append((x, y))
            layers.append(pts)
        with p.place(z=z, hd=bool(k)):
            for j in range(4):
                for i in range(1, 18):
                    x, y = layers[j][i]
                    u, v = layers[j][i + 1]
                    col = ("87f2f5", 0.52, True) if not k else ("299abf", 0.35, True)
                    if rnd.random() < 0.62:
                        mid = (u - x) * 0.41
                        ps = bezier(
                            (x, y), (x + mid, y + 8 * j - 6), (u - mid * 0.67, v - 8), (u, v), 6
                        )
                        cap = (0.67 + 0.28 * j) * rnd.uniform(1, 2.37)
                        taper(
                            p,
                            ps,
                            [0.15, cap * 0.57, cap, cap * 1.15, cap * 0.51, cap * 0.34, 0.26],
                            col,
                            0,
                        )
                        if not k and j and i % 3 == 1:
                            streak(p, *ps[1], *ps[4], cap * 1.41, ("cfffea", 0.51, True), 1, hd=True)
                    if i % 2 == 0 or j % 2 == 1 and i % 3 == 1:
                        a, b = layers[j + 1][i + (j % 2)]
                        e = rnd.uniform(-24, 24)
                        ps = bezier((x, y), (x + e, y - 2.2), (a + e, b - 6), (a, b), 5)
                        taper(p, ps, [0.24, 1.51, 2.05, 1.53, 0.81, 0.21], col, 1, hd=True)
                    if i % 3 == 0 and j > 0:
                        p.glow(x, y, 113, 33, "5dfff4", 2, 0.25)
                        gem(p, x, y, 44, 1.82, ("c1e6fa", 0.48, True), 2, hd=True)
    for j in range(20):
        x = w * (j + 0.52) / 20
        y = rnd.uniform(-3, 29)
        p.glow(x, y + 22, rnd.uniform(71, 220), rnd.uniform(85, 169), "2ebaff", 0, 0.34)
        if j % 3 == 2:
            p.glow(x, y + 13, 77, 54, "68e8f1", 1, 0.37, hd=True)


def blueglass(p):
    # In the still passages there is a world fixed waterline. It can rise
    # into view when the real camera rises. A few amber sweeps break the blue.
    intervals = (
        (5.24, 14.89, 0.81, 280),
        (26.01, 38.66, 0.44, 295),
        (41.11, 55.66, 0.78, 311),
        (58.4, 64.01, 0.36, 275),
        (78.63, 96.18, 0.69, 255),
        (98.64, 106.78, 0.47, 282),
        (126.6, 143.75, 0.72, 302),
        (155.34, 166.55, 0.43, 265),
    )
    with p.place(y=intervals[0][3]):
        drift = runner(
            p, "water | overglass", 1182, tuple(r[:3] for r in intervals), 803, -486, 14, refraction
        )
    prev = intervals[0][3]
    for j, (a, b, alpha, y) in enumerate(intervals):
        if j:
            p.move(a - 1.41, drift, 0, y - prev, 0.99)
        prev = y
        with plane(
            p,
            f"deep light | {j}",
            a - 0.93,
            b + 0.92,
            (a + b) * 0.5,
            y=y + 21,
            cx=131,
            speed=5.76,
            z=-503,
            layer=16,
            fade=1.85,
        ):
            tint = ("2a8abc", "7749bd", "1194cc", "6336ca", "0c84c2", "47b3cb", "176bd3", "c85c56")[j]
            center = ("49d9f8", "ae8af9", "6cfff6", "ab88ff", "5dfcfa", "91f2e9", "55e3ff", "ffae68")[j]
            p.glow(0, -42, 670, 387, tint, 0, 0.71 * alpha)
            p.glow(-36, -23, 497, 168, center, 1, 0.51 * alpha)
            p.glow(161, -18, 189, 90, tint, 3, 0.47 * alpha)
            g = p.group()
            p.move(a, g, -76, 3, 0.54 * (b - a), ease=1)
            p.move(a + 0.55 * (b - a), g, 54, -3, 0.43 * (b - a), ease=1)
            rng = Random(980 + j)
            # Stagger vanishing points and use narrow doublets, not evenly
            # spaced columns. They blend away long before the landing lip.
            for n in range(4):
                dx = (-164, -86, 56, 185)[n] + rng.uniform(-14, 14)
                tilt = dx * (-0.091) + rng.uniform(-5, 1) - 12
                if j in (1, 5, 7):
                    tilt += 21
                for k in range(3):
                    x = dx + rng.uniform(-18, 18)
                    h = (245 if k == 1 else 156) * rng.uniform(0.83, 1.32)
                    a1 = tilt + rng.uniform(-1.63, 1.41)
                    u = x + 0.5 * h * sin(radians(a1))
                    v = 0.5 * h * cos(radians(a1))
                    # A soft diamond and a reflection share their central ray.
                    p.glow(
                        u,
                        -v + 6,
                        64 if k % 2 else 16,
                        h * 1.91,
                        center,
                        3,
                        0.21 if k % 2 else 0.24,
                        a1,
                        g=g,
                        hd=k != 1,
                    )
                    gem(
                        p,
                        u,
                        -v + 48,
                        10 if k == 1 else 3.2,
                        h * 1.49,
                        (center, 0.071, True),
                        4,
                        a1,
                        g=g,
                        hd=True,
                    )


def pollen(p):
    """Sparse, slow flecks of reflected light between the two depth planes."""
    rng = Random(448)
    for j, (a, b, x, y, sg) in enumerate(
        (
            (1.08, 8.84, 101, 113, -1),
            (8.86, 17.65, 82, 171, 1),
            (16.9, 27.81, 131, 163, -1),
            (28, 40.41, 124, 134, 1),
            (40, 55.32, 89, 194, 1),
            (54.93, 64.64, 96, 135, -1),
            (72, 81.64, 105, 168, 1),
            (80, 96.41, 91, 118, -1),
            (97, 109.86, 121, 97, 1),
            (112, 127.96, 120, 115, -1),
            (127.64, 143.86, 143, 166, 1),
            (151.54, 164.12, 95, 97, -1),
            (165.08, 175.21, 120, 152, 1),
        )
    ):
        warm = j in (0, 2, 9, 11, 12)
        c = "ffd384" if warm else "8eeafa"
        with plane(
            p,
            f"light | sparks {j}",
            a,
            b,
            (a + b) * 0.5,
            cx=x,
            y=y,
            speed=9.8,
            fade=1.35,
            z=-147,
            layer=23,
            ld=True,
        ):
            for k in range(2):
                motion = p.group()
                speed = 0.7 + rng.random() * 0.9
                p.move(a, motion, sg * (42 - 29 * k), speed * (55 + 12 * k), b - a - 0.05, ease=1)
                flash = p.group()
                p.alpha(a - 1, flash, 0.28)
                for s in range(3):
                    at = a + (0.15 + 0.07 * k + 0.18 * s) * (b - a)
                    p.alpha(at, flash, 0.6, 0.46)
                    p.alpha(at + 0.34, flash, 0.22, 0.92)
                with p.place(g=[motion, flash]):
                    for q in range(7):
                        u = (rng.random() - 0.5) * 759
                        v = (rng.random() - 0.5) * 339 - 63
                        m = rng.uniform(0.76, 2.3)
                        p.oval(u, v, 0.71 * m, m, c, 1, sg * 15)
                        if q % 4 == 1:
                            p.glow(u, v, m * 9, m * 9, c, 2, 0.47)
                        if q % 9 == 3:
                            gem(p, u, v, 5.2 * m, 0.66, c, 2)
                            gem(p, u, v, 0.77, 4.3 * m, c, 2)
