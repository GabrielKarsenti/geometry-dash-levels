"""A small vocabulary for loose leaves of the tide, printed in hazard coordinates."""

from functools import lru_cache
from math import cos, radians, sin

from .clearwater import sweep


@lru_cache(maxsize=1)
def clusters():
    """Look for interlocking profiles at the score's final approach."""
    import numpy as np

    from layout import X
    from layout_groups import tags
    from layout_motion import translate

    from .atelier import simulation
    from .wakes import roles

    m, _, _ = simulation()
    union = {}
    for q in m.p.ob:
        if q[1] != 144:
            continue
        x = q[2]
        b = X.beat(x)
        y = q[3]
        for g in tags(q):
            for t, d in m.moving.get(g, ()):
                y += float(translate(d, t, np.array([b]))[0])
        u = 1 if q.get(6, 0) != 180 else -1
        r = 15 * q.get(32, 1)
        for j, c in sweep().items():
            if roles()[j] not in ("barb", "curl", "lance", "surf", "fan", "quill", "wake"):
                continue
            if abs(c.x - x) > r + c.radius + 6 or abs(c.y - y) > r + c.radius + 7:
                continue
            union[j] = u
    return union


def shoal(s, colors):
    """Crests among spines. One bright outer ripple over the dark, shared ledge."""
    ink, base, wash, gold, foam = colors
    s.rect(0, -0.16, 1.95, 1.05, ink, 0)
    s.cut((-0.93, -0.69), (0.83, -0.84), (-0.14, -1.18), ink, 0)
    s.cut((-1.16, 0.2), (0.15, 1.28), (0.96, 0.22), ink, 0)
    s.cut((-0.96, -0.34), (-1.16, 0.2), (-0.59, 0.56), ink, 0)
    s.cut((0.06, 1.21), (-1.01, 0.12), (0.21, -0.71), base, 1)
    s.cut((0.06, 1.21), (0.94, 0.22), (0.13, -0.64), base, 1)
    s.cut((0.06, 1.21), (-0.87, 0.21), (-0.48, -0.14), wash, 2)
    s.cut((0.49, 0.75), (0.06, 1.21), (0.44, -0.53), wash, 2)
    s.cut((0.06, 1.21), (-0.32, 0.47), (0.36, 0.01), ink, 2)
    s.cut((0.11, 1.22), (-0.48, 0.58), (0.53, 0.59), gold, 3)
    s.cut((0.11, 1.22), (-0.36, 0.66), (0.05, 0.59), foam, 4)
    s.cut((-0.33, 0.54), (0.07, 0.77), (0.44, 0.58), ink, 4)
    s.cut((-0.84, 0.31), (-0.72, 0.41), (-0.49, -0.05), gold, 3)
    s.arc(
        [(-0.89, -0.26), (-0.54, -0.29), (-0.04, -0.42), (0.45, -0.54), (0.85, -0.53)],
        [0.05, 0.09, 0.09, 0.05, 0.03],
        base,
        5,
    )
    s.oval(0.04, -0.61, 0.81, 0.063, wash, 6, -15)


def current(s, colors):
    """A carved crest with a raked lip and a curling line of white water."""
    ink, base, wash, gold, foam = colors
    a = (0.84, 1.18)
    s.cut((-0.63, 0.68), a, (0.89, -0.46), ink, 0)
    s.cut((-0.69, -0.61), (-1.16, 0.53), (0.13, 0.26), ink, 0)
    s.cut((0.47, -0.73), (-0.42, -1.23), (-0.88, -0.19), ink, 0)
    s.oval(0, 0.03, 1.73, 1.87, base, 1, -27)
    s.cut((-0.63, 0.69), a, (0.54, -0.69), base, 2)
    s.oval(0.02, -0.12, 1.24, 1.57, ink, 3, -40)
    s.oval(0.15, 0.08, 1.28, 0.58, wash, 4, 36)
    s.oval(0.21, 0.19, 1.39, 0.54, ink, 5, 29)
    s.oval(-0.46, -0.28, 0.53, 0.48, base, 6, 4)
    s.oval(-0.37, -0.20, 0.19, 0.15, wash, 7)
    s.arc([(-0.95, 0.31), (-0.59, 0.77), (0.02, 0.92), (0.81, 1.15)], [0.08, 0.2, 0.18, 0.025], wash, 5)
    s.arc([(-0.84, 0.39), (-0.45, 0.69), (0.14, 0.86), (0.72, 1.1)], [0.02, 0.05, 0.057, 0.02], gold, 6)
    s.cut((0.84, 1.18), (0.26, 0.94), (0.68, 0.59), gold, 6)
    s.cut((0.84, 1.18), (0.67, 0.77), (0.39, 0.98), foam, 7)
    s.cut((-0.76, 0.34), (-1.15, 0.52), (-0.91, -0.15), gold, 5)
    s.cut((-0.51, -0.66), (-0.42, -1.22), (0.04, -0.98), wash, 6)
    s.cut((-0.42, -1.21), (-0.4, -0.91), (-0.13, -0.97), foam, 7)
    s.oval(0.63, -0.48, 0.65, 0.043, gold, 6, 34)
    s.oval(0.02, -0.355, 0.83, 0.184, base, 6, 27)
    s.oval(-0.044, -0.354, 0.726, 0.097, gold, 7, 29)
    s.oval(0.45, 0.34, 0.22, 0.086, foam, 6, 67)
    s.cut((0.745, -0.17), (1.14, 0.47), (0.78, 0.23), base, 1)
    s.cut((0.954, -0.057), (1.14, 0.47), (0.87, 0.33), wash, 2)


def lotus(s, colors, scarlet):
    """The repeated emblem of the shrine unfurls into pointed petals."""
    ink, base, wash, gold, foam = colors
    if scarlet:
        base, wash, gold = "812539", "ce4836", "ffa851"
    for i in range(5):
        a = radians(72 * i + 9)
        reach = (1.39, 1.14, 1.31, 1.24, 1.28)[i]
        x, y = sin(a), cos(a)
        nx, ny = -y, x
        tip = (x * reach, y * reach)
        left = (x * 0.73 - 0.56 * nx, y * 0.73 - 0.56 * ny)
        right = (x * 0.73 + 0.56 * nx, y * 0.73 + 0.56 * ny)
        s.cut(left, tip, right, ink, 0)
        s.oval(0.51 * x, 0.51 * y, 0.71, 1.11, base, 1, -72 * i - 9)
        s.cut((0.36 * x, 0.36 * y), tip, (0.7 * x + 0.32 * nx, 0.7 * y + 0.32 * ny), wash, 2)
        s.cut(
            (0.9 * x - 0.18 * nx, 0.9 * y - 0.18 * ny),
            tip,
            (0.91 * x + 0.12 * nx, 0.91 * y + 0.12 * ny),
            gold,
            3,
        )
        s.cut((0.95 * x, 0.95 * y), tip, (1.03 * x + 0.075 * nx, 1.03 * y + 0.075 * ny), foam, 4)
    s.oval(0, 0, 0.49, 0.49, ink, 4)
    s.oval(0, 0, 0.3, 0.3, gold, 5)
    s.oval(-0.023, 0.02, 0.15, 0.15, foam, 6)


def feather(s, colors):
    """Long, narrow silver-blue pangs thrown up from the carp's tail."""
    ink, base, wash, gold, foam = colors
    for k in (-1, 1):
        v = (k * 0.19, k * 1.4)
        s.cut((-k * 0.87, k * 0.56), v, (k * 0.89, k * 0.48), ink, 0)
        s.oval(k * 0.35, 0.04 * k, 0.71, 1.83, base, 1, -22)
        s.cut(v, (-0.77 * k, 0.47 * k), (0.53 * k, 0.43 * k), base, 1)
        s.cut(v, (-0.86 * k, 0.35 * k), (0.05 * k, 0.47 * k), wash, 2)
        s.cut(v, (-0.37 * k, 0.94 * k), (0.38 * k, 0.81 * k), gold, 3)
        s.cut(v, (-0.23 * k, 1 * k), (0.21 * k, 0.84 * k), foam, 4)
        s.cut(v, (0.47 * k, 0.05 * k), (0.14 * k, -0.54 * k), ink, 5)
        s.oval(0.6 * k, -0.11 * k, 0.061, 1.06, wash, 4, -24)
    s.oval(-0.08, 0.03, 0.19, 1.21, gold, 7, -16)
    s.oval(-0.05, 0.10, 0.113, 0.74, foam, 8, -16)
