"""Isodako: a coiled octopus arm twisting up from between two waves.

carve(g, j, tip) draws on a flowerbed._Frame using only g.at, g.cut, g.seam.

Design space: x is measured in triangle-width units (the triangle spans
-0.5*(1-y) .. 0.5*(1-y)), y is height 0..1 from base to apex. _pt converts
to g.at(sx, t). The arm is a twisting ribbon of alternating diagonal planes,
deep mulberry at the root through orchid to salmon at the curl, with a rhythm
of angular ivory suckers on its inner edge, an ivory thorn at the curl and a
bright warm ivory barb reaching to t=0.99. Stylized wave crests sit in both
base corners: the far one behind the arm, the near one hiding its root.
"""

import math

_IVORY = "fff2d2"
_CREAM = "e8c49a"
_MULB_D = "3a0b2e"
_MULB = "6e1749"
_PLUM = "9b2463"
_ORCHID = "c94f9a"
_ROSE = "e9798a"
_SALMON = "f7a27c"
_DEEP = "0d3b4f"
_TEAL = "2a8f96"
_FOAM = "d6f1ea"

# (x, y, half thickness) along the arm, root to curl.
_SPINE = (
    (-0.24, 0.05, 0.090),
    (-0.06, 0.11, 0.088),
    (0.12, 0.17, 0.084),
    (0.21, 0.27, 0.078),
    (0.19, 0.38, 0.072),
    (0.08, 0.48, 0.064),
    (-0.05, 0.57, 0.056),
    (-0.10, 0.66, 0.048),
    (-0.06, 0.74, 0.040),
    (0.0, 0.81, 0.032),
    (0.04, 0.86, 0.022),
)

_LIT = (_MULB, _MULB, _PLUM, _PLUM, _ORCHID, _ORCHID, _ROSE, _ROSE, _SALMON, _SALMON)
_SHADE = (_MULB_D, _MULB_D, _MULB_D, _MULB, _MULB, _PLUM, _PLUM, _ORCHID, _ORCHID, _ROSE)


def _pt(g, k, q):
    x, y = q
    y = min(1.0, max(0.0, y))
    half = 0.5 * max(1.0 - y, 0.02)
    return g.at(k * x / half, y)


def _mix(p, q, f):
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)


def _frames(spine):
    """Edge points plus unit tangent and left normal at every spine point."""
    n = len(spine)
    L, R, T, N = [], [], [], []
    for i in range(n):
        x0, y0, _a0 = spine[max(0, i - 1)]
        x1, y1, _a1 = spine[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        m = math.hypot(dx, dy) or 1.0
        tx, ty = dx / m, dy / m
        nx, ny = -ty, tx
        x, y, a = spine[i]
        L.append((x + nx * a, y + ny * a))
        R.append((x - nx * a, y - ny * a))
        T.append((tx, ty))
        N.append((nx, ny))
    return L, R, T, N


def _waves(g, P, j):
    # Far crest, right corner, behind the arm.
    g.cut(P((0.50, 0.0)), P((0.02, 0.0)), P((0.37, 0.21)), _DEEP, 1)
    g.cut(P((0.30, 0.0)), P((0.05, 0.0)), P((0.34, 0.17)), _TEAL, 2)
    g.cut(P((0.37, 0.21)), P((0.20, 0.15)), P((0.28, 0.13)), _FOAM, 2)
    g.seam(P((0.47, 0.03)), P((0.38, 0.19)), 0.45, _FOAM, 2)
    # Near crest, left corner, swallowing the root of the arm.
    peak = (-0.36, 0.23 + 0.01 * (j % 3))
    g.cut(P((-0.50, 0.0)), P((-0.04, 0.0)), P(peak), _DEEP, 4)
    g.cut(P((-0.30, 0.0)), P((-0.06, 0.0)), P((-0.33, 0.19)), _TEAL, 5)
    g.cut(P(peak), P((-0.18, 0.17)), P((-0.27, 0.15)), _FOAM, 6)
    g.seam(P((-0.47, 0.03)), P((-0.37, 0.20)), 0.5, _FOAM, 6)
    g.cut(P((-0.18, 0.17)), P((-0.11, 0.12)), P((-0.16, 0.115)), _IVORY, 6)


def _spray(g, P, j, tip):
    for m in range(1 + j % 2):
        x = -0.28 + 0.06 * m + 0.01 * ((j * 3) % 3)
        y = 0.29 + 0.05 * m
        col = tip if m == 0 else _FOAM
        g.cut(P((x, y)), P((x + 0.03, y - 0.02)), P((x - 0.005, y - 0.035)), col, 7)


def carve(g, j, tip):
    j = int(j)
    k = 1 if (j % 4) in (0, 3) else -1

    def P(q):
        return _pt(g, k, q)

    sway = ((j * 7) % 5 - 2) * 0.007
    thick = 1.0 + 0.04 * ((j * 3) % 3 - 1)
    spine = [(x + sway * math.sin(math.pi * y), y, a * thick) for x, y, a in _SPINE]
    L, R, T, N = _frames(spine)
    n = len(spine)

    _waves(g, P, j)

    # Twisting ribbon: diagonals alternate so the planes read as a turning arm.
    for i in range(n - 1):
        lit, shade = _LIT[i], _SHADE[i]
        if (i + j) % 2 == 0:
            g.cut(P(L[i]), P(R[i]), P(L[i + 1]), lit, 3)
            g.cut(P(R[i]), P(R[i + 1]), P(L[i + 1]), shade, 3)
        else:
            g.cut(P(L[i]), P(R[i]), P(R[i + 1]), shade, 3)
            g.cut(P(L[i]), P(R[i + 1]), P(L[i + 1]), lit, 3)

    # Salmon light on the outer rim, mulberry shadow under the suckers.
    for i, col in ((3, _ROSE), (4, _SALMON), (5, _SALMON)):
        g.seam(P(_mix(R[i], spine[i][:2], 0.2)), P(_mix(R[i + 1], spine[i + 1][:2], 0.2)), 0.4, col, 4)
    for i in (4, 5, 6):
        g.seam(P(L[i]), P(L[i + 1]), 0.55, _MULB_D, 4, hd=True)

    # Angular suckers along the inner edge, shrinking toward the curl.
    last = 9 if j % 3 != 2 else 8
    for i in range(2, last + 1):
        ex, ey = L[i]
        tx, ty = T[i]
        nx, ny = N[i]
        s = spine[i][2] * 0.62
        col = _IVORY if (i + j) % 2 == 0 else _CREAM
        g.cut(
            P((ex + nx * s * 0.9, ey + ny * s * 0.9)),
            P((ex - tx * s - nx * s * 0.5, ey - ty * s - ny * s * 0.5)),
            P((ex + tx * s - nx * s * 0.5, ey + ty * s - ny * s * 0.5)),
            col,
            6,
        )

    # Curl, claw thorn and the defensive barb at the apex.
    hook = (0.045 + 0.005 * (j % 2), 0.905)
    g.cut(P(L[n - 1]), P(R[n - 1]), P(hook), _SALMON, 5)
    tx, ty = T[n - 2]
    nx, ny = N[n - 2]
    r9 = R[n - 2]
    thorn = (r9[0] - nx * 0.045 + tx * 0.03, r9[1] - ny * 0.045 + ty * 0.03)
    g.cut(P(r9), P(thorn), P(R[n - 1]), _IVORY, 6)
    g.cut(P((-0.03, 0.865)), P((0.03, 0.875)), P((0.0, 0.99)), _IVORY, 7)
    g.seam(P((0.0, 0.88)), P((0.0, 0.985)), 0.6, tip, 7)

    _spray(g, P, j, tip)
