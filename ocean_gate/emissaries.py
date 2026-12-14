"""A succession of three coast spirits above a single breaking tide.
The breakers run on the two real banks of the memory entrance. All paint
stays attached to one collider, so a lifting bank never drags its neighbour.
"""

from itertools import pairwise
from math import cos, pi, sin

FOAM = "fffae5"
SEAGLASS = "a6f8e8"
WATER = "3eb3bd"
AZURE = "197ea7"
INK = "091b3d"
WASH = "1f467c"
GOLD = "f4b14c"
STRAW = "ffe396"
CORAL = "ec6131"
EMBER = "992f26"
WAVES = (1678, 1679, 1680, 1682, 1683, 1685, 1687, 1688, 1691, 1692)


def fan(f, root, spine, colors, z, high=False):
    for j, (a, b) in enumerate(pairwise(spine)):
        f.tri(root, a, b, colors[j % len(colors)], z, high)


def thread(f, points, w, col, z, hd=False):
    for a, b in pairwise(points):
        f.seam(a, b, w, col, z, hd)


def breaker(f, seed):
    # Two neighbouring swell fronts. A seamless indigo undertow, then
    # unequal inward claws, warm veins and a spray of torn white foam.
    n = WAVES.index(seed)
    half = 1.094
    x0 = -half if n not in (0, 5) else -0.91
    x1 = half if n not in (4, 9) else 0.89

    def surface(x):
        v = x + n * 2 * half
        return 0.60 + 0.20 * sin(v * 1.23 - 0.5) + 0.117 * sin(v * 1.91 + 0.29)

    def current(x):
        v = x + n * 2 * half
        return -0.17 + 0.29 * sin(v * 1.16 - 1.3) + 0.092 * sin(v * 2.65 + 0.22)

    x = [x0, -0.54, -0.08, 0.47, x1]
    for i, (a, b) in enumerate(pairwise(x)):
        v = (a, current(a))
        w = (b, current(b))
        h = (a, surface(a))
        k = (b, surface(b))
        ba = (a, (-0.53, -0.91, -1.05, -0.86, -0.53)[i])
        bb = (b, (-0.53, -0.91, -1.05, -0.86, -0.53)[i + 1])
        f.tri(ba, v, w, WASH, 1)
        f.tri(ba, w, bb, WASH if n % 3 == 0 else INK, 1)
        f.tri(v, h, k, WATER if i > 1 else AZURE, 2)
        f.tri(v, k, w, AZURE, 2)
        f.seam(v, w, 0.052, SEAGLASS, 4)
        f.seam((a, v[1] - 0.16), (b, w[1] - 0.16), 0.034, GOLD, 4, hd=True)
        if (i + n) % 3:
            f.seam((a, v[1] - 0.24), (b, w[1] - 0.24), 0.022, WATER, 4, hd=True)
    if n in (1, 5, 8):
        fan(
            f,
            (0.66, -0.05),
            [
                (-0.95, 0.42),
                (-0.7, 0.98),
                (-0.27, 1.32),
                (0.27, 1.17),
                (0.57, 0.88),
                (0.87, 0.56),
                (1.08, 0.26),
            ],
            [WASH, AZURE, WATER, SEAGLASS, WATER, AZURE],
            4,
        )
        for i in range(3):
            q = i * 0.185
            thread(
                f,
                [
                    (0.81, 0.09 + q * 0.25),
                    (0.36, 0.26 + q),
                    (0.14, 0.58 + q),
                    (-0.045, 0.8 + q),
                    (-0.5, 0.92 + q * 0.47),
                ],
                0.048,
                (WATER, SEAGLASS, FOAM)[i],
                5,
            )
        fan(
            f,
            (-0.33, 0.87),
            [
                (0.37, 1.08),
                (-0.2, 1.36),
                (-0.63, 1.23),
                (-0.94, 0.91),
                (-1.1, 0.38),
                (-0.81, 0.74),
                (-0.85, 0.27),
                (-0.47, 0.63),
                (-0.48, 0.35),
                (-0.25, 0.65),
                (-0.05, 0.63),
            ],
            [FOAM, STRAW, FOAM, FOAM, SEAGLASS, FOAM, FOAM],
            7,
        )
        f.tri((-0.5, 0.57), (-0.13, 0.66), (-0.21, 0.24), FOAM, 7)
    elif n in (0, 3, 7, 9):
        # The backs roll downhill, and never leave a continuous flat lip.
        rise = 1 if n in (0, 7) else -1

        def bend(x, y):
            return (x * rise, y + 0.032 * sin(n * 7 + x))

        arc = [
            bend(-1.05, 0.27),
            bend(-0.78, 0.53),
            bend(-0.36, 0.6),
            bend(-0.04, 0.79),
            bend(0.17, 1.02),
            bend(0.46, 1.18),
            bend(0.74, 0.99),
            bend(0.98, 0.53),
        ]
        base = bend(0.07, -0.05)
        fan(f, base, arc, [WASH, AZURE, AZURE, WATER, SEAGLASS, AZURE, WASH], 4)
        for j in range(3):
            u = 0.177 * j
            line = [
                bend(-0.88, 0.18 + u),
                bend(-0.386, 0.23 + u),
                bend(-0.053, 0.38 + u),
                bend(0.21, 0.71 + u),
                bend(0.43, 0.83 + u),
            ]
            thread(f, line, 0.036 + j * 0.013, (AZURE, WATER, FOAM)[j], 6, j == 0)
        f.tri(bend(0.64, 0.976), bend(0.41, 1.19), bend(0.01, 1.13), FOAM, 7)
        f.tri(bend(0.45, 1.14), bend(0.38, 1.24), bend(0.3, 1.36), STRAW, 7)
    else:
        edge = (1.09, 0.55) if n not in (4, 9) else (1, 0.35)
        skew = 0.25 * sin(2.3 * n)
        peak = (skew, 1.04 + 0.29 * (n % 3 == 0))
        comb = [
            (x0, surface(x0)),
            (-0.675, 0.68),
            (-0.61, 0.93),
            (-0.45, 0.81),
            peak,
            (0.19 + skew, 0.81),
            (0.43, 1.01),
            (0.65, 0.66),
            edge,
        ]
        fan(f, (0.215, 0.19), comb, [WATER, SEAGLASS, WATER, AZURE, SEAGLASS, FOAM, WATER, WATER], 4)
        thread(f, comb[:6], 0.05, FOAM, 5)
        f.tri(peak, (-0.25 + skew, 0.84), (skew - 0.4, peak[1] - 0.11), FOAM, 6)
        f.seam((skew, 0.90), (-0.54, 0.42), 0.064, STRAW, 7)
    if n in (1, 3, 5, 8):
        # A partly open curl bending back into the ocean.
        a = (-0.53, 0.73)
        r = 0.473 if n != 3 else 0.387
        ring = [
            (a[0] + r * cos(pi * (0.1 + i * 0.135)), a[1] + r * sin(pi * (0.1 + i * 0.135)))
            for i in range(11)
        ]
        core = [
            (
                a[0] + 0.58 * r * cos(pi * (0.1 + i * 0.135)),
                a[1] + 0.59 * r * sin(pi * (0.1 + i * 0.135)),
            )
            for i in range(11)
        ]
        for i in range(8):
            f.tri(ring[i], core[i], core[i + 1], SEAGLASS, 8)
            f.tri(core[i + 1], ring[i], ring[i + 1], FOAM, 8)
        fan(f, a, core, [AZURE, WASH, INK, INK, WASH], 9)
        f.tri(core[8], ring[7], (-0.17, 0.52), FOAM, 10)
    for j in range(3):
        x = 0.72 * sin(seed + j * 1.03)
        y = 0.94 + 0.30 * sin(j + seed * 0.9)
        f.tri((x - 0.051, y), (x + 0.073, y + 0.11), (x + 0.031, y - 0.04), FOAM, 8, j == 1)


def crane(f, seed):
    shade = "293961"
    shadow = "14627e"
    wing = "78b0c3"
    pivot = (-0.22, -0.22)
    f.s.limb("wing")
    # Raised far wing, one ribbon tail and an elongated black leading edge.
    fan(
        f,
        (-0.06, -0.33),
        [
            (-0.87, -0.58),
            (-1.14, 0.09),
            (-1.1, 0.65),
            (-0.64, 1.14),
            (-0.13, 0.67),
            (0.59, 1.22),
            (0.81, 0.73),
            (0.31, 0.16),
            (1.11, 0.52),
            (0.62, -0.52),
            (0.34, -0.94),
            (-0.17, -1.06),
        ],
        [INK, shade, shadow, wing, shade, STRAW, shadow, shade, shadow, shade, INK],
        2,
    )
    for i, y in enumerate([-0.72, -0.54, -0.4]):
        f.tri((-0.44, 0.22), (0.14, -0.76), (1.22 - i * 0.13, y), GOLD if i == 0 else FOAM, 3 + i)
    for j in range(5):
        t = j / 4
        feather = (0.055 + 1.25 * t, 1.32 - 0.89 * t * t)
        a = (-0.42 + 0.12 * t, -0.12 - 0.19 * t)
        b = (0.38 + 0.25 * t, -0.27 - 0.09 * t)
        f.tri(a, feather, b, shadow, 4)
        vane = (feather[0] - 0.12, feather[1] - 0.26)
        f.tri(a, vane, b, FOAM if j % 2 == 0 else "cfddd4", 5)
        f.tri(vane, feather, (feather[0] + 0.085, feather[1] - 0.34), INK, 6)
        f.seam(feather, vane, 0.034, GOLD, 7, True)
    fan(
        f,
        pivot,
        [
            (0.48, -0.21),
            (0.73, -0.46),
            (0.15, -0.71),
            (-0.52, -0.73),
            (-0.89, -0.27),
            (-0.84, 0.18),
            (-0.47, 0.37),
            (-0.59, -0.17),
            (-0.14, -0.4),
        ],
        [FOAM, wing, FOAM, shade, INK, FOAM],
        6,
    )
    f.s.limb()
    # The S neck, vermilion crest and pointed solar beak.
    thread(
        f, [(-0.42, -0.4), (-0.69, -0.31), (-0.82, -0.08), (-0.57, 0.28), (-0.66, 0.54)], 0.196, FOAM, 7
    )
    thread(
        f, [(-0.34, -0.49), (-0.62, -0.39), (-0.74, -0.17), (-0.5, 0.25), (-0.6, 0.42)], 0.069, shade, 8
    )
    f.tri((-0.88, 0.42), (-0.52, 0.77), (-0.46, 0.39), FOAM, 8)
    f.tri((-0.82, 0.6), (-0.5, 0.83), (-0.56, 0.57), CORAL, 9)
    f.tri((-0.82, 0.53), (-1.38, 0.31), (-0.72, 0.39), GOLD, 9)
    f.tri((-0.86, 0.46), (-1.38, 0.31), (-0.73, 0.407), FOAM, 10)
    f.seam((-0.73, 0.53), (-0.63, 0.52), 0.082, INK, 10)
    f.seam((-0.725, 0.55), (-0.697, 0.553), 0.031, FOAM, 11)
    thread(f, [(-0.31, -0.43), (-0.67, -0.41), (-0.94, -0.08), (-0.61, 0.46)], 0.091, FOAM, 9)
    f.tri((-1.03, 0.51), (-0.67, 0.87), (-0.39, 0.39), FOAM, 9)
    f.tri((-0.92, 0.68), (-0.68, 0.96), (-0.51, 0.73), CORAL, 10)
    f.tri((-1.03, 0.64), (-0.84, 0.472), (-1.4, 0.31), STRAW, 10)
    f.tri((-0.97, 0.56), (-0.65, 0.695), (-0.73, 0.48), INK, 10)
    f.seam((-0.802, 0.584), (-0.772, 0.58), 0.053, FOAM, 11)
    thread(f, [(0.59, -0.59), (0.92, -0.504), (1.294, -0.49)], 0.055, STRAW, 10)
    thread(f, [(0.44, -0.67), (0.87, -0.65), (1.17, -0.75)], 0.037, STRAW, 10)


def turtle(f, seed):
    # Swimming downstream on an oblique plane, the two great front
    # flippers taper to bone edges, each scute has a different reflection.
    dark = "0b3449"
    moss = "11665d"
    green = "3ab58a"
    spring = "a0da86"
    for k in (-1, 1):
        f.s.limb(k)
        upper = k > 0
        root = (-0.28, 0.37 * k)
        elbow = (-0.71, 1 * k)
        tip = (-0.16 if upper else -0.57, 1.38 * k)
        fan(
            f,
            root,
            [(-1.04, 0.17 * k), (-0.96, 0.6 * k), elbow, tip, (-0.29, 0.81 * k), (0.12, 0.65 * k)],
            [dark, moss, green, spring, moss],
            3,
        )
        f.seam(elbow, tip, 0.065, STRAW, 5)
        f.tri((-0.95, 0.44 * k), (-0.46, 0.73 * k), tip, green, 4)
        f.tri((-0.902, 0.542 * k), elbow, tip, spring, 4)
        for i in range(3):
            h = 0.603 + 0.129 * i
            f.seam((-0.793 + 0.038 * i, h * k), (-0.69 + 0.034 * i, (h + 0.085) * k), 0.069, dark, 5)
        f.tri((0.54, 0.76 * k), (0.744, 1.08 * k), (0.901, 0.59 * k), STRAW, 5)
        f.tri((0.39, 0.33 * k), (0.74, 0.92 * k), (1.19, 0.71 * k), green, 3)
        f.tri((0.53, 0.34 * k), (1.19, 0.71 * k), (0.99, 0.29 * k), dark, 4)
        f.seam((0.73, 0.9 * k), (1.17, 0.71 * k), 0.045, STRAW, 5)
    f.s.limb()
    center = (0.134, 0.07)
    corners = [(0.15 + 0.91 * cos(j * pi / 4), 0.03 + 0.89 * sin(j * pi / 4)) for j in range(8)]
    corners.append(corners[0])
    fan(f, center, corners, [moss, green, spring, green, moss, dark, moss, green], 5)
    inner = [(0.12 + 0.43 * cos(j * pi / 3), 0.052 + 0.476 * sin(j * pi / 3)) for j in range(7)]
    fan(f, center, inner, [spring, green, green, moss, dark, green], 6)
    thread(f, inner, 0.043, STRAW, 7)
    for i, (x, y) in enumerate(inner[:-1]):
        f.seam((x, y), corners[round(i * 8 / 6)], 0.036, GOLD, 7)
    thread(f, corners, 0.048, GOLD, 7)
    for i, (a, b) in enumerate(pairwise(corners)):
        q = (0.8 * a[0] + 0.2 * b[0], 0.8 * a[1] + 0.2 * b[1])
        v = (0.49 * a[0] + 0.51 * b[0], 0.49 * a[1] + 0.51 * b[1])
        f.tri(
            q,
            (v[0] * 0.891, v[1] * 0.891),
            (0.71 * q[0], 0.71 * q[1]),
            spring if i < 4 else green,
            8,
            hd=True,
        )
        f.seam((0.65 * q[0], 0.65 * q[1]), (0.68 * v[0], 0.68 * v[1]), 0.036, STRAW, 8, hd=True)
    f.tri((0.14, -0.19), (-0.048, 0.08), (0.22, 0.31), STRAW, 8)
    f.tri((0.14, -0.19), (0.34, 0.047), (0.22, 0.31), GOLD, 8)
    # Triangular beak, pale lower jaw and watchful eye.
    fan(
        f,
        (-0.79, -0.11),
        [
            (-0.47, -0.23),
            (-0.9, -0.42),
            (-1.15, -0.26),
            (-1.386, 0.02),
            (-1.04, 0.32),
            (-0.58, 0.32),
            (-0.47, -0.23),
        ],
        [moss, STRAW, FOAM, green, spring, moss],
        8,
    )
    f.tri((-1.253, 0.021), (-0.82, -0.02), (-1.04, 0.18), dark, 9)
    f.seam((-1.1, 0.072), (-0.99, 0.089), 0.08, FOAM, 10)
    f.seam((-1.04, 0.08), (-1.055, 0.1), 0.054, INK, 11)
    f.tri((-1.35, 0.04), (-1.127, -0.245), (-0.9, -0.213), STRAW, 10)
    thread(f, [(-0.713, 0.165), (-0.891, 0.256), (-1.04, 0.32), (-1.31, 0.09)], 0.044, STRAW, 10)
    f.seam((-0.91, 0.048), (-1.038, 0.113), 0.064, FOAM, 11)


def fox(f, seed):
    """Ivory and indigo ceremonial fox. The gold ribbon follows the ear."""
    violet = "493879"
    midnight = "161d48"
    purple = "8573b7"
    pearl = "eac7b3"
    for side in (-1, 1):

        def p(x, y, side=side):
            return x * side, y

        e = p(0.93, 1.045)
        fan(
            f,
            p(0.25, 0.24),
            [
                (0, 1.025),
                p(0.55, 0.78),
                e,
                p(0.95, 0.5),
                p(1.04, 0.13),
                p(0.84, -0.62),
                p(0.48, -0.9),
                (0, -1.21),
                (0, 0.97),
            ],
            [violet, STRAW, purple, FOAM, pearl, violet, midnight, pearl],
            2,
        )
        f.tri(p(0.4, 0.35), e, p(0.73, 0.18), midnight, 3)
        f.tri(p(0.53, 0.32), p(0.86, 0.87), p(0.72, 0.27), GOLD, 4)
        fan(
            f,
            p(0.33, -0.14),
            [(0, 0.77), p(0.6, 0.44), p(1, 0.035), p(0.68, -0.46), (0, -0.95), (0, 0.76)],
            [FOAM, pearl, FOAM, pearl, FOAM],
            5,
        )
        f.tri(p(0.056, -0.19), p(0.754, 0.126), p(0.43, -0.352), midnight, 7)
        f.tri(p(0.24, -0.189), p(0.605, 0.01), p(0.38, -0.25), GOLD, 8)
        for j in range(3):
            f.tri(
                p(0.26, -0.32 - j * 0.142),
                p(0.98 + 0.083 * j, -0.15 - j * 0.19),
                p(0.71, -0.355 - j * 0.14),
                purple if j == 1 else violet,
                8,
            )
        thread(f, [p(0.04, 0.1), p(0.38, 0.44), p(0.56, 0.41)], 0.061, violet, 8)
        f.seam(p(0.4, 0.254), p(0.63, 0.31), 0.047, GOLD, 8)
    f.tri((0, 0.94), (-0.135, 0.51), (0.135, 0.51), STRAW, 9)
    f.tri((0, 0.13), (-0.135, 0.51), (0.135, 0.51), GOLD, 9)
    f.tri((0, -0.78), (-0.18, -0.55), (0.18, -0.55), midnight, 10)


PENS = {"surge": breaker, "crane": crane, "turtle": turtle, "spirit": fox}
