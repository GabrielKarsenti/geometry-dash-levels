"""Cut original vector shapes into GD primitives. World y is up, angles counterclockwise."""

from contextlib import contextmanager
from itertools import pairwise
from math import atan2, cos, degrees, radians, sin

import shapely

from canvas import mix


def polar(r, a):
    return r * cos(radians(a)), r * sin(radians(a))


def rot(x, y, a):
    u, v = polar(1, a)
    return x * u - y * v, x * v + y * u


def tri(p, a, b, c, color, z=0, *, bleed=0.2, **kw):
    # Two signed right-angled GD slopes split at the altitude of the long side.
    aa, bb, cc = (
        (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2,
        (b[0] - c[0]) ** 2 + (b[1] - c[1]) ** 2,
        (c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2,
    )
    if bb >= aa and bb > cc:
        a, b, c = b, c, a
        aa = bb
    elif cc >= aa and cc > bb:
        a, b, c = c, a, b
        aa = cc
    if aa < 0.02:
        return
    w = aa**0.5
    u, v = (b[0] - a[0]) / w, (b[1] - a[1]) / w
    x, y = c[0] - a[0], c[1] - a[1]
    l = x * u + y * v
    h = -x * v + y * u
    if abs(h) < 0.07:
        return
    da = degrees(atan2(v, u))
    margin = min(bleed, 0.085 * abs(h))
    if margin > 0:
        h += margin * (1 if h > 0 else -1)
    if l > 0.11:
        p.shape(
            693,
            (a[0] + c[0]) / 2 + u * margin * 0.5,
            (a[1] + c[1]) / 2 + v * margin * 0.5,
            l + margin * 1.5,
            h,
            color,
            z,
            da,
            **kw,
        )
    if w - l > 0.11:
        p.shape(
            693,
            (b[0] + c[0]) / 2 - u * margin * 0.5,
            (b[1] + c[1]) / 2 - v * margin * 0.5,
            -(w - l) - margin * 1.5,
            h,
            color,
            z,
            da,
            **kw,
        )


def poly(p, pts, color, z=0, **kw):
    if len(pts) == 3:
        tri(p, *pts, color, z, **kw)
        return
    geom = shapely.Polygon(pts)
    if not geom.is_valid:
        geom = geom.buffer(0)
    for t in shapely.constrained_delaunay_triangles(geom).geoms:
        tri(p, *list(t.exterior.coords)[:-1], color, z, **kw)


def path(p, pts, w, c, z=0, *, closed=False, rounded=False, **kw):
    if closed:
        pts = [*pts, pts[0]]
    for (x, y), (X, Y) in pairwise(pts):
        p.line(x, y, X, Y, w, c, z, **kw)
    if rounded:
        for x, y in pts[:-1] if closed else pts:
            p.dot(x, y, w, c, z, **kw)


def bezier(a, b, c, d, n=6):
    pts = []
    for i in range(n + 1):
        v = i / n
        u = 1 - v
        pts.append(
            tuple(
                u**3 * j + 3 * u * u * v * k + 3 * u * v * v * l + v**3 * m
                for j, k, l, m in zip(a, b, c, d)
            )
        )
    return pts


def curve(p, a, b, c, d, w, col, z=0, n=6, **kw):
    path(p, bezier(a, b, c, d, n), w, col, z, **kw)


def arc(p, x, y, r, a, b, w, c, z=0, *, n=0, sy=1, **kw):
    n = n or max(3, round(abs(b - a) / 13))
    pts = [polar(r, a + (b - a) * j / n) for j in range(n + 1)]
    path(p, [(x + u, y + v * sy) for u, v in pts], w, c, z, **kw)


def ring(p, x, y, r, c, z=0, *, thin=False, **kw):
    if r < 16 and not thin:
        p.shape(3622, x, y, 2 * r, 2 * r, c, z, **kw)
        return
    i = 1830 if thin else 1835
    for k in range(4):
        cx, cy = rot(-r / 2, r / 2, 90 * k)
        p.shape(i, x + cx, y + cy, r, r, c, z, 90 * k, base=15 if thin else 30, **kw)


def tooth(p, x, y, w, h, a, c, z=0, **kw):
    p.shape(3628, x, y, w, h, c, z, a, **kw)


def gem(p, x, y, w, h, c, z=0, a=0, **kw):
    p.shape(3624, x, y, w, h, c, z, a, **kw)


def star(p, x, y, w, h, c, z=0, a=0, **kw):
    for angle, s in [(a, 1), (a + 90, 0.69)]:
        gem(p, x, y, w * 0.17, h * s, c, z, angle, **kw)


def mist(p, x, y, w, h, c, z=0, *, alpha=1, blend=False, **kw):
    p.shape(1011, x, y, w, h, p.color(c, alpha, blend), z, base=30, **kw)


def at(p, x, y):
    """A non-HD, invisible pivot that remains stable under parent movement."""
    g = p.group()
    p.dot(x, y, 1, ("ffffff", 0), -1, g=g, hd=False)
    return g


def spoke(p, x, y, r1, r2, a, w, col, z=0, **kw):
    u, v = polar(1, a)
    p.line(x + u * r1, y + v * r1, x + u * r2, y + v * r2, w, col, z, **kw)


def gear(p, x, y, r, c, inner, z=0, n=12, *, angle=0, rim=None, **kw):
    # Cut rectangular or trapezoidal teeth from a single blank. No game saw sprites.
    p.dot(x, y, r * 1.69, c, z, **kw)
    for j in range(n):
        a = angle + 360 * j / n
        u, v = polar(r * 0.89, a)
        p.rect(x + u, y + v, 0.23 * r, 2.62 * r / n, c, z, a, **kw)
    p.dot(x, y, r * 1.31, inner, z + 1, **kw)
    if rim:
        ring(p, x, y, r * 0.74, rim, z + 2, **kw)


def shell(p, x, y, w, h, c, z=0, *, radius=4, **kw):
    r = min(abs(h) * 0.5, abs(w) * 0.5, radius)
    p.rect(x, y, w - 2 * r + 0.06, h, c, z, **kw)
    p.rect(x, y, w, h - 2 * r + 0.06, c, z, **kw)
    for s in (-1, 1):
        for d in (-1, 1):
            p.dot(x + s * (w * 0.5 - r), y + d * (h * 0.5 - r), 2 * r, c, z, **kw)


def lacquer(p, x, y, w, h, c1, c2, z=0, n=5, **kw):
    for j in range(n):
        p.rect(
            x - w * 0.5 + (j + 0.5) * w / n,
            y,
            w / n + 0.16,
            h,
            mix(c1, c2, (j / (n - 1)) ** 0.72),
            z,
            **kw,
        )


@contextmanager
def mirrored(p, vertical=False, horizontal=False):
    """Reflect a drawing about its local origin without reflecting the timed triggers."""
    j = len(p.ob)
    x, y = p.ox, p.oy
    yield
    if not (vertical or horizontal):
        return
    for o in p.ob[j:]:
        if o.get(36) == 1:
            continue
        for flip, c, k, prop in [(vertical, y, 3, 5), (horizontal, x, 2, 4)]:
            if not flip:
                continue
            o[k] = round(2 * c - o[k], 3)
            if prop in o:
                del o[prop]
            else:
                o[prop] = 1
            if 6 in o:
                o[6] = -o[6]
