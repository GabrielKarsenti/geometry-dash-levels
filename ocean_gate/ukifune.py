"""Ukifune: a sleek crescent hull drifting under the pier, caught by one quiet wave.

Artist 2. keel(p, w, d, s, ink, field, lit, gold, shine) draws the whole
floating silhouette below the playable rim. Work is done in local (x, u)
where u is depth away from the surface; actual y = -s * u.

The deck spans the full width at the top. A raked prow on the right sweeps
back into a long keel. A short stern rises on the left. Beneath, one wave
holds the keel: its tail trails out under the prow, and its crest curls toward
the stern, leaving an open hollow under the lip. Both bottom corners stay
open. The foot is the rounded belly of the wave.
"""

import itertools
from math import hypot

from vectors import tri

from .atelier import path, poly


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _clip(v, lo, hi):
    return max(lo, min(hi, v))


def _turn(pts):
    area = sum(x * v - u * y for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]))
    return 1 if area > 0 else -1


def _normal(a, b, turn):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = hypot(dx, dy) or 1.0
    return (-dy * turn / n, dx * turn / n)


def _inset(pts, i, dist, turn):
    """Move vertex i inward along its bisector (mitred, clamped)."""
    a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
    n1 = _normal(a, b, turn)
    n2 = _normal(b, c, turn)
    mx, my = n1[0] + n2[0], n1[1] + n2[1]
    m = hypot(mx, my)
    if m < 1e-6:
        mx, my, m = n1[0], n1[1], 1.0
    mx, my = mx / m, my / m
    k = min(dist / max(mx * n1[0] + my * n1[1], 0.3), 3.2 * dist)
    return (b[0] + mx * k, b[1] + my * k)


def _interp(chain, x):
    if x <= chain[0][0]:
        return chain[0][1]
    for (x0, y0), (x1, y1) in itertools.pairwise(chain):
        if x <= x1:
            t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
            return y0 + (y1 - y0) * t
    return chain[-1][1]


def keel(p, w, d, s, ink, field, lit, gold, shine):
    a = w * 0.5
    W = a - 0.35  # silhouette half-width; leaves room for triangle bleed
    U0 = 2.0  # deck line, just below the caller's rim (1.65 + bleed margin)
    U1 = d - 0.35  # deepest point of the foot
    H = U1 - U0
    ins = _clip(0.062 * d, 1.0, 1.6)  # ink frame showing round the plates
    band = _clip(0.085 * d, 1.2, 2.3)  # lit swash on the wave crest
    gw = _clip(1.15 + 0.016 * d, 1.2, 1.6)  # gold stroke width
    b = min(0.92 * a, 3.0 * H)  # the wave's half-span stays compact when wide
    cx = -0.10 * a  # the wave sits a little toward the stern

    def at(m, f):
        return (cx + m * b, U0 + f * H)

    def cl(q, m):
        return (_clip(q[0], -W + m, W - m), _clip(q[1], U0 + m, U1 - m))

    def Y(q):
        return (q[0], -s * q[1])

    # Hull and wave as one ink silhouette (15 vertices).
    h4 = at(0.36, 0.50)  # prow foot where the keel meets the wave tail
    h3 = (h4[0] + 0.72 * (W - h4[0]), U0 + 0.26 * H)  # raked, overhanging prow
    tail = at(0.52, 0.64)
    v6 = at(0.24, 0.86)
    v7 = at(-0.18, 1.0)  # the foot
    v8 = at(-0.52, 0.91)
    v9 = at(-0.72, 0.70)  # back of the crest
    v10 = at(-0.66, 0.50)  # crest top
    lip = at(-0.40, 0.53)  # curling lip, reaching for the hull
    hollow = at(-0.49, 0.62)  # open hollow under the lip
    join = at(-0.27, 0.50)
    h7 = at(-0.58, 0.30)  # stern rising away from the wave
    h8 = (-W, U0 + 0.16 * H)  # short transom
    k = at(0.04, 0.56)

    outline = [
        (-W, U0),
        (W, U0),
        h3,
        h4,
        tail,
        v6,
        v7,
        v8,
        v9,
        v10,
        lip,
        hollow,
        join,
        h7,
        h8,
    ]
    poly(p, [Y(q) for q in outline], ink, 0)

    # Field deck plate: a tapered crescent inset inside the hull.
    src = [(-W, U0), (W, U0), h3, h4, k, join, h7]
    tp = _turn(src)
    plate = [cl(_inset(src, i, ins, tp), 0.6) for i in range(len(src))]
    poly(p, [Y(q) for q in plate], field, 1)

    # The underside of the plate, as a function of x.
    chain = [(-W, U0), h7, join, k, h4, h3, (W, U0)]
    ptop = U0 + ins

    def room(x):
        return _interp(chain, x) - ins - ptop

    xs = join[0]
    for j in range(1, 49):
        x = join[0] + (-W - join[0]) * j / 48
        if room(x) < 1.1:
            break
        xs = x
    xe = h4[0]
    for j in range(1, 49):
        x = h4[0] + (W - h4[0]) * j / 48
        if room(x) < 1.1:
            break
        xe = x

    # Lit sheer strake: a pointed crescent just under the deck.
    xc3 = xs + 0.30 * (xe - xs)
    xc1 = xs + 0.72 * (xe - xs)
    A = (xs, ptop)
    B = (xe, ptop)
    C1 = (xc1, ptop + 0.40 * room(xc1))
    C3 = (xc3, ptop + 0.40 * room(xc3))
    poly(p, [Y(cl(q, 0.6)) for q in (A, B, C1, C3)], lit, 2)

    # Lit swash over the wave crest, pointed at both ends.
    to = _turn(outline)
    o8 = _inset(outline, 7, ins, to)
    o10 = _inset(outline, 9, ins, to)
    nx, ny = _normal(v10, lip, to)
    m = _lerp(v10, lip, 0.55)
    e = (m[0] + nx * ins, m[1] + ny * ins)
    i10 = _inset(outline, 9, ins + band, to)
    poly(p, [Y(cl(q, 0.6)) for q in (o8, o10, e, i10)], lit, 2)

    # Two gold strokes: the sheer line, and the keel line where the wave
    # takes the hull.
    sheer = []
    for j in range(5):
        x = xs + (0.08 + 0.195 * j) * (xe - xs)
        u = ptop + 0.70 * room(x)
        u = max(min(u, _interp(chain, x) - 1.0), U0 + 1.0)
        sheer.append(Y(cl((x, u), 1.0)))
    path(p, sheer, gw, gold, 3)

    water = []
    for f in (-0.12, 0.07, 0.26):
        x = cx + f * b
        water.append(Y(cl((x, _interp(chain, x) + 0.35 + gw * 0.5), 1.0)))
    path(p, water, gw, gold, 3)

    # One champagne glint at the prow end of the strake.
    tri(p, Y(cl(B, 0.6)), Y(cl(_lerp(B, A, 0.2), 0.6)), Y(cl(_lerp(B, C1, 0.35), 0.6)), shine, 4)
