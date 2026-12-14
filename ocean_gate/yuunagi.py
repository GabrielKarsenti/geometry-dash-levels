"""Yuunagi: a single red-crowned crane wading in a still mountain lake.

roost(p, late) draws one bird, feet at the local origin, facing right, y up.
late=False is the moonlit stance, neck raised in a slow S. late=True is the
sunrise stance, body tipped forward and the head lowered to drink. Static
geometry only: ovals, lines, dots and a few slope triangles.

Bird spans about x -26..22 and y 0..45; the broken reflection reaches -17.9.
Every stroke is clamped to x [-50, 50], y [-18.4, 64] including its width.
Local z stays in 1..15.
"""

import itertools
from math import hypot

from vectors import bezier, rot, tri

# Plume, belly shade, ink (neck, face, tertials), feather split, leg, bill,
# crown, rim light, nape patch, reflection, ripple.
MOON = {
    "plume": "b8c0cc",
    "shade": "838da0",
    "ink": "1a1e28",
    "split": "2f3544",
    "leg": "3b404c",
    "bill": "7b7e6e",
    "crown": "6e3341",
    "rim": "93a2b9",
    "nape": "a3abb8",
    "water": ("9fb0c8", 0.18),
    "ripple": ("aab9cf", 0.3),
}
DAWN = {
    "plume": "d3c5b8",
    "shade": "a08f8c",
    "ink": "211c22",
    "split": "3a3035",
    "leg": "433a3a",
    "bill": "a39367",
    "crown": "8a3c3d",
    "rim": "c49550",
    "nape": "bfb1a5",
    "water": ("c8a07e", 0.18),
    "ripple": ("d6b08a", 0.3),
}

X_LIM = 50.0
Y_LO = -18.4
Y_HI = 64.0


def _clamp(x, y, w=0.0):
    r = w * 0.5 + 0.2
    return (
        max(-X_LIM + r, min(X_LIM - r, x)),
        max(Y_LO + r, min(Y_HI - r, y)),
    )


def _line(p, a, b, w, c, z):
    x, y = _clamp(a[0], a[1], w)
    X, Y = _clamp(b[0], b[1], w)
    p.line(x, y, X, Y, w, c, z)


def _tilt(pt, deg):
    """Pitch the body forward about the hip, just above the legs."""
    if not deg:
        return pt
    x, y = rot(pt[0] + 1.0, pt[1] - 17.0, deg)
    return x - 1.0, y + 17.0


def _head(p, hx, hy, ang, k, z):
    """Black face, pale nape patch, dusky crown and a long horn bill."""

    def at(u, v):
        x, y = rot(u, v, ang)
        return hx + x, hy + y

    tri(p, at(1.4, 0.75), at(12.2, -0.35), at(1.6, -0.8), k["bill"], z)
    p.oval(hx, hy, 4.6, 3.1, k["ink"], z + 1, ang)
    nx, ny = at(-1.45, -0.15)
    p.oval(nx, ny, 1.9, 2.2, k["nape"], z + 1, ang)
    cx, cy = at(-0.4, 1.05)
    p.oval(cx, cy, 2.4, 1.25, k["crown"], z + 1, ang)


def _neck(p, ctrl, w0, w1, k, z):
    """A tapered S ribbon: pale at the base, ink above, one rim along the nape."""
    pts = bezier(*ctrl, n=6)
    n = len(pts) - 1
    ws = [w0 + (w1 - w0) * i / n for i in range(n + 1)]
    for i in range(n):
        col = k["plume"] if i < 2 else k["ink"]
        zz = z if i < 2 else z + 1
        _line(p, pts[i], pts[i + 1], (ws[i] + ws[i + 1]) * 0.5, col, zz)
        if i:
            x, y = pts[i]
            p.dot(x, y, ws[i], k["plume"] if i < 2 else k["ink"], zz)
    rim = []
    for i in range(2, n + 1):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        d = max(0.01, hypot(tx, ty))
        off = ws[i] * 0.5 - 0.3
        rim.append((pts[i][0] - ty / d * off, pts[i][1] + tx / d * off))
    for a, b in itertools.pairwise(rim):
        _line(p, a, b, 0.5, k["rim"], z + 2)
    return pts[-1]


def _body(p, tilt, k, z):
    def B(x, y):
        return _tilt((x, y), tilt)

    # Silk body and rounded breast, a cool belly shade beneath.
    x, y = B(-4.0, 22.6)
    p.oval(x, y, 24, 11, k["plume"], z, 5 + tilt)
    x, y = B(4.6, 23.6)
    p.oval(x, y, 9.5, 9.4, k["plume"], z, tilt)
    x, y = B(-4.5, 20.0)
    p.oval(x, y, 16, 4.0, k["shade"], z + 1, 4 + tilt)
    # Folded wing edge, barely there.
    _line(p, B(4.0, 21.2), B(-8.0, 24.4), 0.45, k["shade"], z + 1)
    # Black tertials, the drooping bustle over the tail.
    x, y = B(-14.5, 21.8)
    p.oval(x, y, 13.5, 7.2, k["ink"], z + 2, -14 + tilt)
    tri(p, B(-10.0, 25.2), B(-25.5, 17.2), B(-15.0, 19.2), k["ink"], z + 2)
    tri(p, B(-12.0, 21.0), B(-23.5, 15.4), B(-14.5, 18.4), k["ink"], z + 2)
    _line(p, B(-11.0, 24.0), B(-22.5, 18.2), 0.35, k["split"], z + 3)
    _line(p, B(-10.0, 21.8), B(-20.0, 17.3), 0.35, k["split"], z + 3)


def _legs(p, late, k, z):
    if late:
        near = ((1.6, 0.0), (2.4, 8.5), (0.8, 19.0))
        far = ((-2.2, 0.0), (-2.8, 8.8), (-2.0, 19.0))
    else:
        near = ((1.3, 0.0), (1.9, 8.6), (0.2, 19.0))
        far = ((-1.6, 0.1), (-1.2, 8.4), (-2.6, 19.0))
    for leg, zz, w in ((far, z, 0.8), (near, z + 1, 0.9)):
        _line(p, leg[0], leg[1], w, k["leg"], zz)
        _line(p, leg[1], leg[2], w * 1.1, k["leg"], zz)
        x, y = leg[1]
        p.dot(x, y, w * 1.15, k["leg"], zz)


def _water(p, late, k, z):
    """Broken, low-contrast reflection strokes and the ring of the stance."""
    strokes = [
        (-2.6, -1.3, 2.8, 0.55),
        (-1.8, -3.4, 0.2, 0.45),
        (0.9, -3.6, 2.4, 0.45),
        (-1.4, -6.2, 1.9, 0.4),
        (-1.0, -9.3, 0.6, 0.35),
        (0.2, -11.8, 1.6, 0.35),
        (-9.0, -15.2, -3.5, 0.5),
        (-2.0, -15.4, 5.5, 0.5),
        (-14.0, -17.4, -6.0, 0.55),
        (-4.5, -17.6, 2.5, 0.5),
    ]
    if late:
        strokes += [(20.5, -1.6, 27.5, 0.45), (22.5, -3.7, 25.5, 0.4)]
    for x, y, X, w in strokes:
        _line(p, (x, y), (X, y), w, k["water"], z)
    ripples = [(-5.2, 0.25, -2.4), (-0.6, 0.15, 3.8)]
    if late:
        ripples.append((23.8, 0.3, 28.4))
    for x, y, X in ripples:
        _line(p, (x, y), (X, y), 0.45, k["ripple"], z + 15)


def roost(p, late):
    k = DAWN if late else MOON
    tilt = -6.0 if late else 0.0
    _water(p, late, k, 1)
    _legs(p, late, k, 4)
    _body(p, tilt, k, 8)
    base = _tilt((5.5, 26.4), tilt)
    if late:
        ctrl = (base, (14.0, 30.0), (21.0, 24.0), (21.5, 13.5))
        ang = -70.0
        w1 = 2.2
    else:
        ctrl = (base, (15.0, 30.0), (-2.0, 36.0), (7.5, 42.5))
        ang = -8.0
        w1 = 2.3
    end = _neck(p, ctrl, 4.4, w1, k, 11)
    dx, dy = rot(1.0, 0.2, ang)
    _head(p, end[0] + dx, end[1] + dy, ang, k, 14)
