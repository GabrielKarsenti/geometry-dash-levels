"""An inhabited shore across the ferry channel. Local zero is the waterline."""

from math import pi, sin
from random import Random

from vectors import gem

from .atelier import poly, taper

DEEP = "12344a"
WOOD = "173e50"
EDGE = "47818a"
WICK = "f5b06a"


def tower(p, x, width, height, count, tint, z, seed):
    rng = Random(seed)
    with p.place(x, 0, z=z):
        storey = height / count
        p.rect(0, height * 0.45, width * 0.42, height * 0.91, tint, 1)
        for k in range(count):
            w = width * (0.58 - k * 0.057)
            y = (k + 0.76) * storey
            p.rect(0, y - storey * 0.36, w * 1.2, storey * 0.79, tint, 2)
            # A clear concave silhouette in place of repeated triangular peaks.
            poly(
                p,
                [
                    (-w, y + 4),
                    (-0.74 * w, y + 2),
                    (-w * 0.32, y + 5),
                    (0, y + storey * 0.42),
                    (0.33 * w, y + 5),
                    (0.7 * w, y + 2),
                    (w, y + 4),
                    (0.85 * w, y - 2),
                    (-0.8 * w, y - 2),
                ],
                tint,
                4,
            )
            taper(
                p,
                [(-w, y + 4.52), (-0.7 * w, y + 2.2), (0, y + 1), (0.72 * w, y + 2.2), (w, y + 4.52)],
                [1.05, 1.05],
                EDGE,
                5,
                hd=True,
            )
            p.rect(0, y - 3, w * 1.53, 1.65, DEEP, 3)
            for j in range(-2, 3):
                if rng.random() < 0.41:
                    continue
                a = j * w * 0.211
                p.rect(a, y - 7.1, 1.7, 3.71, (WICK, rng.choice((0.36, 0.54, 0.71))), 3)
                if j == 0 or rng.random() < 0.3:
                    p.glow(a, y - 7.1, 23, 18, "ff8c53", 4, 0.35, hd=True)
        p.rect(0, height + 2, 1.45, 14, tint, 2)
        gem(p, 0, height + 11, 2.6, 6.83, tint, 3)
        # Broken reflections tied to this single building.
        for j in range(8):
            gem(
                p,
                rng.uniform(-6, 6),
                -4 - j * 4.13,
                rng.uniform(4, 18),
                0.82,
                ("ffba68", 0.35),
                2,
                hd=True,
            )


def bridge(p, a, b):
    n = 18
    pts = [(a + (b - a) * i / n, 4 + 19 * sin(i * pi / n)) for i in range(n + 1)]
    taper(p, pts, [5.5, 5.5], DEEP, 5)
    taper(p, [(x, y + 4.8) for x, y in pts], [1.15, 1.15], WOOD, 5)
    for i, (x, y) in enumerate(pts):
        if i % 2:
            continue
        p.rect(x, y + 3.3, 1.34, 8.7, DEEP, 6)
        if i % 6 == 0:
            p.rect(x, y + 8.6, 2.43, 3.55, "d88b59", 7)
            p.glow(x, y + 9, 21, 20, "ff9c61", 8, 0.36)
    for s in (a, b):
        p.rect(s, 0, 12, 9, DEEP, 4)


def harbor(p):
    from .sea_rooms import plane_in

    rng = Random(290)
    # Quiet middle water keeps the silhouette of the moving ferry intact.
    with plane_in(p, "fishing port", -580, x=88, y=103, drift=1.55):
        p.rect(0, 1, 1340, 3, "376d76", 0)
        for a, b in [(-591, -255), (-127, -74), (130, 193), (309, 532)]:
            p.rect((a + b) / 2, 3, b - a, 8, WOOD, 0)
            x = a + 13
            while x < b - 13:
                w = rng.uniform(20, 36)
                h = rng.uniform(15, 31)
                p.rect(x, h / 2, w, h, "275467", 1)
                poly(
                    p,
                    [
                        (x - w * 0.68, h + 1),
                        (x - w * 0.52, h + 1),
                        (x - w * 0.22, h + 8),
                        (x + w * 0.23, h + 8),
                        (x + w * 0.59, h + 1),
                        (x + w * 0.71, h + 2),
                        (x + w * 0.56, h - 2),
                        (x - w * 0.58, h - 2),
                    ],
                    WOOD,
                    2,
                )
                for k in range(3):
                    p.rect(x + (k - 1) * 6, h - 6, 3.23, 4.84, (WICK, 0.37), 3)
                x += w + 1
    with plane_in(p, "bridge lanterns", -529, x=106, y=103, drift=2.4):
        bridge(p, -281, -128)
        bridge(p, 172, 307)
        tower(p, -321, 115, 116, 4, WOOD, 10, 451)
        tower(p, -131, 58, 56, 2, DEEP, 9, 28)
        tower(p, 158, 56, 46, 2, WOOD, 8, 489)
        tower(p, 327, 99, 93, 3, DEEP, 9, 202)
        for x in (-363, -307, -123, -117, 151, 335):
            p.rect(x, 3, 54, 6, DEEP, 10)
            p.shape(1888, x, 12, 138, 49, ("80d0ce", 0.14), 20)
            gem(p, x, 1.5, 71, 1.45, ("f8cb9a", 0.54), 22, hd=True)
