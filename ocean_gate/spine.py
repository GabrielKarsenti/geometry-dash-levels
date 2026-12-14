"""A long indigo sea dragon crossing the hot shrine in two banks.

Each fold is clipped to its own moving part. Where the plates meet, the
copper belly stripe and dorsal spines describe one animal on the tide.
"""

import itertools
from math import sin

from .garnet import _Sheet

PEACOCK = "0a786f"
PATINA = "42ad94"
MINT = "91dbad"
DEEP = "073647"
INDIGO = "0d1c3a"
JADE = "10566b"
RUST = "b54423"
GOLD = "f3a837"
GILT = "ffe192"
MILK = "fff5da"
DARK = "120d20"
PARTS = ((1618, 1620, 1621, 1622, 1623, 1625, 1627), (1634, 1635, 1637, 1639))


def relief(s, d, c, tip):
    strand = next(track for track in PARTS if s.source in track)
    index = strand.index(s.source)
    n = len(strand)
    f = _Sheet(s, d, 1, relief=True)

    def pt(x, y):
        return (d.width * x, (d.top if y >= 0 else d.foot) * y)

    def flare(coordinates, inks, z, hd=False):
        origin, *outline = coordinates
        for i, (a, b) in enumerate(itertools.pairwise(outline)):
            f.tri(pt(*origin), pt(*a), pt(*b), inks[i % len(inks)], z, hd)

    def path(coords, w, col, z, hd=False):
        for a, b in itertools.pairwise(coords):
            f.seam(pt(*a), pt(*b), w, col, z, hd)

    def spine(x):
        a = index + (x + 1) * 0.5
        return 0.22 * sin(a * 1.81 + 0.3)

    # Continuous, shallow S. Warm light on the underside, bright fluted scales
    # on top. No extra tail art in the open water between hit volumes.
    for a, b in [(-1, 0), (0, 1)]:
        h, k = spine(a), spine(b)
        flare(
            [(a, h - 0.42), (a, h + 0.39), (b, k + 0.39), (b, k - 0.42), (a, h - 0.42)], [JADE, DEEP], 2
        )
        flare([(a, h - 0.28), (a, h - 0.53), (b, k - 0.53), (b, k - 0.28)], [RUST, GOLD], 3)
        path([(a, h - 0.42), (b, k - 0.42)], 1.45, GILT, 4)
        path([(a, h + 0.33), (b, k + 0.33)], 1.88, MINT, 5)
    horn = (0, 0.997)
    if index == 0:
        # Profile. A hooked snout, gold brow, open jaws and a swept horn.
        flare(
            [
                (-0.21, 0.12),
                (-0.99, 0.3),
                (-0.81, -0.31),
                (-0.42, -0.75),
                (0.12, -0.46),
                (0.97, -0.22),
                (0.66, 0.58),
                (-0.3, 0.66),
                (-0.99, 0.3),
            ],
            [PEACOCK, PATINA, DEEP, JADE, PEACOCK, PATINA, JADE],
            5,
        )
        flare(
            [(-0.27, 0.28), (-0.74, 0.64), horn, (0.24, 0.47), (0.84, 0.59), (0.28, 0.12)],
            [GOLD, GILT, RUST, GOLD],
            6,
        )
        flare(
            [
                (-0.55, -0.48),
                (-0.91, -0.17),
                (0.17, -0.23),
                (-0.06, -0.53),
                (-0.67, -0.64),
                (-0.91, -0.17),
            ],
            [DARK],
            7,
        )
        for x in (-0.72, -0.42, -0.13):
            flare([(x, -0.2), (x + 0.18, -0.21), (x + 0.07, -0.46)], [MILK], 8)
        path([(-0.93, -0.22), (-0.69, -0.06), (-0.12, -0.14), (0.25, -0.33)], 2.3, GILT, 8)
        flare(
            [(-0.32, 0.14), (-0.66, 0.31), (0.38, 0.54), (0.17, 0.17), (-0.32, 0.14)], [DARK, INDIGO], 9
        )
        flare(
            [(-0.35, 0.21), (-0.46, 0.29), (0.19, 0.39), (-0.05, 0.2), (-0.35, 0.21)], [MILK, GOLD], 10
        )
        path([(-0.16, 0.33), (-0.15, 0.2)], 2.4, DARK, 11)
        path([(-0.6, 0.36), (0.2, 0.51), (0.78, 0.78)], 1.4, tip, 11)
        path([(-0.92, 0.11), (-0.58, 0.13)], 1.3, INDIGO, 10)
    else:
        # Each crest grows in a different direction. The last one turns back.
        u = 1 if index != n - 1 else -1
        h = spine(0)
        flare(
            [
                (0, h),
                (-0.8 * u, h + 0.2),
                (-0.46 * u, 0.62),
                horn,
                (0.18 * u, 0.32),
                (0.84 * u, 0.54),
                (0.72 * u, h - 0.06),
            ],
            [PEACOCK, PATINA, MINT, JADE, PEACOCK],
            6,
        )
        flare([(-0.21 * u, 0.4), (-0.39 * u, 0.61), horn, (0.02, 0.53)], [RUST, GOLD], 7)
        path([(-0.54 * u, 0.4), horn], 1.92, GILT, 8)
        path([(-0.15 * u, 0.82), horn], 1.79, tip, 9)
        for i in range(3):
            x = -0.63 + i * 0.57
            y = spine(x) + 0.03
            v = 1 if index % 2 else 0.77
            fan = [
                (x - 0.29, y + 0.08),
                (x - 0.07, y + 0.28 * v),
                (x + 0.26, y + 0.17),
                (x + 0.09, y - 0.16),
                (x - 0.2, y - 0.22),
            ]
            flare([(x, y), *fan, fan[0]], [PATINA, MINT, PEACOCK, DEEP, JADE], 8)
            path(fan[:3], 0.89, GILT if (index + i) % 3 == 0 else PATINA, 9, hd=i == 1)
            path(fan[2:], 0.72, INDIGO, 10, True)
        if index % 2:
            flare(
                [
                    (-0.49, -0.37),
                    (0.57, -0.43),
                    (0.64, -0.68),
                    (0.17, -0.94),
                    (0.13, -0.59),
                    (-0.23, -0.84),
                ],
                [GOLD, RUST, GILT, PEACOCK],
                9,
            )
            path([(0.13, -0.62), (0.25, -0.91)], 1.1, MILK, 10)
        else:
            for x in (-0.48, 0, 0.48):
                path([(x, spine(x) - 0.3), (x + 0.13, spine(x) - 0.55)], 1.6, DEEP, 10)
