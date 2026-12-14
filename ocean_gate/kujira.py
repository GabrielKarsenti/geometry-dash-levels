"""Kujira: a violent crest of seawater boiling upward.

carve(g, j, tip) paints with a flowerbed._Frame only (g.at, g.cut, g.seam).
An undertow sweeps across the foot and breaks into ivory curls in both
corners, then twists up into a banded teal column that turns milky white,
throws a clawed foam lip to one side and ends in a warm ivory barb at the
apex. Gold spray is flung off in one angular group. Every z is 1..7.
"""

import math

_DEEP = "0b3a46"
_TEAL = "11707a"
_TURQ = "1fb3b0"
_AQUA = "5fe0d0"
_FOAM = "c9f4ec"
_MILK = "f3f7ef"
_IVORY = "fff4d6"
_BARB = "fff1b8"
_GOLD = "ffc23d"
_AMBER = "e8902a"
_INK = "06222c"


def _mix(p, q, f):
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)


def carve(g, j, tip):
    j = int(j)
    k = 1 if j % 2 == 0 else -1
    jit = ((j * 5) % 7 - 3) * 0.012
    lean = ((j * 3) % 5 - 2) * 0.02
    curl = 0.02 * math.sin(j * 1.7)

    def P(x, t):
        return g.at(k * x, t)

    # Undertow: two dark sweeps and two lit swells hugging the foot.
    g.cut(P(0.99, 0.005), P(-0.2, 0.005), P(0.55, 0.17), _TEAL, 1)
    g.cut(P(0.3, 0.0), P(-0.99, 0.005), P(-0.6, 0.21), _DEEP, 1)
    g.cut(P(0.95, 0.02), P(0.1, 0.06), P(0.75, 0.2), _TURQ, 2)
    g.cut(P(-0.95, 0.02), P(-0.2, 0.05), P(-0.8, 0.26 + curl), _TEAL, 2)
    g.seam(P(0.9, 0.06), P(-0.3, 0.09), 0.9, _FOAM, 3)
    g.seam(P(0.6, 0.13), P(-0.1, 0.07), 0.6, _MILK, 3)

    # Breaking ivory curls in both corners.
    g.cut(P(0.98, 0.01), P(0.62, 0.2), P(0.9, 0.3), _MILK, 4)
    g.cut(P(0.9, 0.3), P(0.62, 0.2), P(0.55, 0.33 + curl), _FOAM, 4)
    g.seam(P(0.96, 0.04), P(0.78, 0.26), 1.1, _IVORY, 5)
    g.cut(P(-0.99, 0.01), P(-0.55, 0.08), P(-0.92, 0.22), _MILK, 4)
    g.cut(P(-0.92, 0.22), P(-0.6, 0.12), P(-0.58, 0.3 - curl), _FOAM, 4)
    g.seam(P(-0.97, 0.03), P(-0.7, 0.18), 1.0, _IVORY, 5)

    # The rising column: banded planes turning from teal to milk.
    ts = (0.06, 0.2, 0.34, 0.48, 0.62, 0.76, 0.9)
    xs = (-0.42, -0.08 + jit, 0.24, 0.3 + lean, 0.1 + lean, -0.06 + jit, 0.0)
    wd = (0.34, 0.32, 0.3, 0.28, 0.27, 0.3, 0.3)
    spine = [P(xs[i], ts[i]) for i in range(7)]
    left = [P(xs[i] - wd[i], ts[i]) for i in range(7)]
    right = [P(xs[i] + wd[i], ts[i]) for i in range(7)]
    shade = (_DEEP, _TEAL, _TEAL, _TURQ, _AQUA, _FOAM)
    lit = (_TEAL, _TURQ, _AQUA, _FOAM, _MILK, _MILK)
    for i in range(6):
        g.cut(left[i], right[i], left[i + 1], shade[i], 3)
        g.cut(right[i], right[i + 1], left[i + 1], lit[i], 3)

    # Milky rim on the lit edge and a white jet up the core.
    for i in range(1, 5):
        g.seam(right[i], right[i + 1], 0.8, _MILK, 5)
    g.seam(spine[2], spine[3], 1.2, _FOAM, 5)
    g.seam(spine[3], spine[5], 1.6, _MILK, 6)
    g.seam(spine[5], spine[6], 1.3, _IVORY, 6)

    # Woodblock contour on the shadow side.
    g.seam(left[0], left[2], 0.5, _INK, 4)

    # Foam lip thrown sideways, a dark hollow beneath it, clawed fingers.
    g.cut(P(-0.15, 0.56), P(-0.75 + jit, 0.5), P(-0.35, 0.44), _DEEP, 4)
    g.cut(P(0.05, 0.74), P(-0.2, 0.58), P(-0.8 + jit, 0.52), _MILK, 5)
    g.seam(P(-0.2, 0.575), P(-0.72 + jit, 0.52), 0.45, _INK, 5)
    for n in range(3):
        x0 = -0.3 - 0.17 * n
        tu = 0.57 - 0.017 * n
        g.cut(P(x0 + 0.04, tu + 0.01), P(x0 - 0.1, tu + 0.005), P(x0 - 0.06, tu - 0.09), _IVORY, 6)

    # Gold spray flung off the lit side in one angular group.
    flecks = ((0.62, 0.42), (0.78, 0.48), (0.52, 0.53), (0.72, 0.57), (0.5, 0.64))
    for n, (x, t) in enumerate(flecks):
        g.cut(
            P(x, t), P(x + 0.16, t + 0.025), P(x + 0.03, t + 0.055), _GOLD if n % 2 == 0 else _AMBER, 6
        )
    if (j // 2) % 2:
        g.cut(P(-0.45, 0.36), P(-0.3, 0.38), P(-0.42, 0.42), _GOLD, 6)
    if j % 3 == 0:
        g.cut(P(0.7, 0.34), P(0.86, 0.36), P(0.74, 0.41), _FOAM, 6)

    # Defensive warm ivory barb at the apex.
    crest = g.at(0, 0.995)
    g.cut(crest, P(-0.42, 0.8), P(0.38, 0.82), _BARB, 7)
    g.seam(P(0.0, 0.78), g.at(0, 0.99), 0.9, tip, 7)
    g.cut(g.at(0, 0.99), _mix(P(-0.42, 0.8), crest, 0.5), _mix(P(0.38, 0.82), crest, 0.5), tip, 7)
