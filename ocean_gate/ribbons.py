"""Two continuous sea creatures for tight gatherings of hazards.

Ink stops at the tethers of the source plates. The octopus swims above
its tentacles. A single bright ribbonfish carries the fox during the last
counter. Each body section still moves with exactly one physical parent.
"""

from itertools import pairwise
from math import cos, sin

from .emissaries import FOAM, GOLD, INK, SEAGLASS, STRAW, fan, thread

REEF = (1502, 1504, 1506, 1507, 1508, 1510, 1511)
RIBBON = (1717, 1718, 1719, 1721, 1722)
VIOLET = "443478"
PLUM = "6b408a"
BLUE = "133875"
CYAN = "29bece"
GARNET = "8e2853"
CORAL = "fc7f62"


def band(f, pts, heights, colors, level):
    for k, (p, q) in enumerate(pairwise(pts)):
        a = (p[0], p[1] - heights[k])
        b = (q[0], q[1] - heights[k + 1])
        f.tri(p, q, b, colors[k % len(colors)], level)
        f.tri(p, a, b, colors[(k + 1) % len(colors)], level)


def octopus(f, seed):
    # Fleshy coils, brighter along the inner curve, paired hooks beneath.
    for leg in range(6):
        k = leg - 2.5
        x = k * 0.246
        sign = 1 if x > 0 else -1
        dx = 0.117 * sin(seed + leg * 1.92)
        f.s.limb(1 if sign > 0 else -1)
        pts = [
            (x * 0.74, 0.05),
            (x, -0.25),
            (x * 1.55 + dx, -0.47),
            (x * 1.67 + dx, -0.76 + 0.15 * abs(k)),
            (x * 1.4 + dx, -1.07 + 0.152 * abs(k)),
            (0.83 * x, -1.16 + 0.216 * abs(k)),
        ]
        if leg in (0, 5):
            pts[-1] = (x * 1.93, -0.28)
        if leg in (1, 4):
            pts[-1] = (x * 1.55, -0.51)
        widths = (0.32, 0.25, 0.203, 0.16, 0.076)
        for j, (a, b) in enumerate(pairwise(pts)):
            f.seam(a, b, widths[j], PLUM if leg % 2 else VIOLET, 3)
            f.seam(a, b, widths[j] * 0.38, CORAL if leg % 2 else "cc77c6", 4)
        f.tri(pts[-1], pts[-2], (pts[-1][0] + 0.128 * sign, pts[-1][1] + 0.134), STRAW, 4)
    f.s.limb()
    # High rounded mantle and broad lashes, followed by two gold eyes.
    fan(
        f,
        (0, 0.32),
        [
            (-0.81, 0.06),
            (-0.75, 0.53),
            (-0.54, 0.98),
            (-0.29, 1.19),
            (0.07, 1.29),
            (0.52, 1.08),
            (0.74, 0.76),
            (0.86, 0.38),
            (0.76, -0.05),
            (0.25, -0.34),
            (-0.31, -0.34),
            (-0.81, 0.06),
        ],
        [VIOLET, PLUM, "a84d90", "e87673", CORAL, "be5579", PLUM, VIOLET],
        5,
    )
    for h in (-1, 1):
        x = h * 0.389
        f.tri((x - h * 0.23, 0.19), (x + 0.28 * h, 0.39), (x - 0.03 * h, -0.19), INK, 6)
        f.tri((x - h * 0.21, 0.15), (x + 0.19 * h, 0.244), (x - 0.03 * h, -0.088), STRAW, 7)
        f.seam((x, 0.183), (x, 0.007), 0.103, INK, 8)
        f.seam((x - 0.094, 0.164), (x - 0.068, 0.18), 0.053, FOAM, 9)
        thread(
            f,
            [(0.19 * h, 0.98), (0.365 * h, 0.79), (0.58 * h, 0.53), (0.80 * h, 0.42)],
            0.033,
            STRAW,
            7,
        )
        f.tri((x - 0.07, 0.645), (x, 0.813), (x + 0.071, 0.64), SEAGLASS, 8, True)
    f.tri((-0.095, -0.07), (0.094, -0.07), (0.01, -0.29), GOLD, 10)


def arm(f, seed):
    # One lavender tentacle folds back on itself at the two ends.
    k = REEF.index(seed)
    step = (38.25, 38.25, 38.25, 38.25, 38.25, 35.1, 32)[k]
    d = step * 0.511 / f.r
    half = min(1.21, d)
    xs = [-half, -half * 0.43, 0.14, half * 0.57, half]
    if k in (0, 6):
        xs[0 if k == 0 else -1] = -0.91 if k == 0 else 0.90
    crest = [(x, (12.6 + 4.5 * sin((k + x / (2 * half)) * 1.75)) / f.r) for x in xs]
    under = [(x, y - 11 / f.r) for x, y in crest]
    band(f, crest, [11.6 / f.r] * 5, [PLUM, "ab5082", VIOLET, PLUM], 3)
    bed = [(x, -0.81 - 0.041 * cos(k + x)) for x in xs]
    band(
        f,
        under,
        [y - h + 0.024 for (_, y), (_, h) in zip(under, bed, strict=True)],
        ["241040", "291852"],
        2,
    )
    thread(f, bed, 0.066, "473477", 3)
    for i in (1, 3):
        x, y = bed[i]
        f.tri((x - 0.26, y + 0.01), (x + 0.26, y), (x + 0.03, y - 0.23), PLUM, 4)
    thread(f, crest, 0.065, CORAL, 5)
    thread(f, under, 0.087, "e68d83", 6)
    for j in (1, 2, 3):
        x, y = under[j]
        f.tri((x - 0.162, y - 0.03), (x + 0.163, y - 0.05), (x - 0.04, y - 0.227), STRAW, 7)
    for j in range(2):
        x, y = crest[1 + j * 2]
        f.tri((x - 0.131, y - 0.24), (x + 0.16, y - 0.15), (x + 0.06, y - 0.365), "f583a3", 4, True)
    if k in (0, 3, 6):
        fx = -1 if k == 0 else 1
        f.s.limb("curl")
        thread(
            f,
            [
                (-0.41 * fx, 0.51),
                (-0.62 * fx, 0.63),
                (-0.58 * fx, 0.94),
                (-0.27 * fx, 1.19),
                (0.08 * fx, 1.15),
                (0.29 * fx, 0.95),
                (0.07 * fx, 0.83),
            ],
            0.218,
            PLUM,
            7,
        )
        thread(
            f,
            [(-0.51 * fx, 0.86), (-0.31 * fx, 1.09), (0.076 * fx, 1.04), (0.19 * fx, 0.96)],
            0.051,
            STRAW,
            8,
        )


def ribbon(f, seed):
    # A silver oarfish. Dark blue along the belly, copper streamers
    # above a continuous lateral line, wide tail flick on the last section.
    k = RIBBON.index(seed)
    xs = [-1.087, -0.62, -0.08, 0.59, 1.087]
    if k == 0:
        xs[0] = -1.02
    if k == 4:
        xs[-1] = 0.93

    def law(v):
        return 0.132 * sin(1.8 * v - 0.61)

    spine = [(x, law(k + x / 2.16)) for x in xs]
    hi = [(x, y + 0.67 - 0.064 * (k + x / 2.16)) for x, y in spine]
    if k == 0:
        hi[0] = (-1.04, 0.14)
    if k == 4:
        hi[-1] = (0.91, 0.19)
    band(f, hi, [0.65 - 0.058 * (k + x / 2.16) for x in xs], [CYAN, "1d85ac", "30a4b5"], 3)
    base = [(x, -0.88 + 0.088 * cos(k + x * 0.45)) for x in xs]
    band(
        f,
        spine,
        [y - h + 0.03 for (_, y), (_, h) in zip(spine, base, strict=True)],
        [BLUE, "0f2953"],
        2,
    )
    thread(f, base, 0.04, "195480", 4)
    thread(f, hi, 0.056, STRAW, 6)
    thread(f, spine, 0.072, SEAGLASS, 6)
    if k == 0:
        fan(
            f,
            (-0.46, 0.21),
            [
                (-1.29, 0.09),
                (-0.68, 0.66),
                (-0.11, 0.88),
                (0.36, 0.68),
                (0.53, 0.14),
                (0.13, -0.59),
                (-0.57, -0.45),
                (-1.29, 0.09),
            ],
            [BLUE, CYAN, SEAGLASS, "195480"],
            6,
        )
        f.tri((-0.86, 0.05), (-0.22, 0.35), (-0.46, -0.15), INK, 8)
        f.tri((-0.78, 0.06), (-0.32, 0.27), (-0.48, -0.07), GOLD, 9)
        f.seam((-0.52, 0.11), (-0.51, 0.06), 0.118, INK, 10)
        thread(f, [(-1.14, 0.02), (-0.79, -0.15), (-0.49, -0.25)], 0.049, FOAM, 9)
        f.s.limb("plume")
        for j in range(3):
            x = -0.59 + 0.21 * j
            f.tri(
                (x, 0.50),
                (x + 0.36, 0.61),
                (0.27 + 0.32 * j, 1.27 - 0.16 * j),
                CORAL if j else STRAW,
                9,
            )
    elif k == 4:
        f.s.limb("tail")
        fan(
            f,
            (-0.25, 0.10),
            [
                (0.14, 0.66),
                (0.68, 1.06),
                (1.29, 0.55),
                (0.69, 0.06),
                (1.22, -0.66),
                (0.48, -0.72),
                (-0.05, -0.42),
            ],
            [BLUE, CYAN, STRAW, "197ea7", SEAGLASS, BLUE],
            6,
        )
        for x, y in ((0.64, 0.96), (1.14, 0.55), (0.91, -0.41)):
            f.seam((-0.13, 0.13), (x, y), 0.047, STRAW, 7)
    else:
        f.s.limb("plume")
        for j, (x, y) in enumerate(hi[:-1]):
            f.tri(
                (x, y - 0.07),
                hi[j + 1],
                (x + 0.71, y + 0.28 + 0.16 * sin(k * 5 + j)),
                CORAL if j % 2 else GARNET,
                5,
            )
        f.s.limb()
        for j, (x, y) in enumerate(spine[1:4]):
            thread(
                f, [(x - 0.09, y + 0.22), (x + 0.09, y), (x + 0.025, y - 0.21)], 0.03, FOAM, 7, j > 1
            )


PENS = {"octopus": octopus, "tentacle": arm, "ribbonfish": ribbon}
