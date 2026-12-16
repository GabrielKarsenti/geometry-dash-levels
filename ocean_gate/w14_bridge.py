import math


def _deck(x):
    # top of the walking path; rounded drum crown, steep descending ends
    t = min(abs(x), 158.0) / 158.0
    c = max(math.cos(math.pi / 2 * t), 0.0)
    return 6.0 + 70.0 * c ** 1.1


def _intra(u):
    # underside of the stone arch (opening), u in [-1, 1], foot at x=+/-115
    return 60.0 * max(0.0, 1.0 - u * u) ** 0.62


def _outer(u):
    # outer edge of the voussoir ring, foot at x=+/-124
    return 69.0 * max(0.0, 1.0 - u * u) ** 0.62


def _ls(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _ring_x(y):
    # x (positive side) of the ring's outer edge at height y
    return 124.0 * math.sqrt(max(0.0, 1.0 - (y / 69.0) ** (1.0 / 0.62)))


def _stone_x(y):
    # x (positive side) of the stone body's outer edge at height y
    top128 = _deck(128) - 4.5
    if y <= top128:
        return 132.0 - 4.0 * (y + 4.0) / (top128 + 4.0)
    lo, hi = 0.0, 128.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if _deck(mid) - 4.5 > y:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _giboshi(s, cx, by, sc, ink, gold, pearl):
    shape = [(-1.4, 0), (-2.8, 1.6), (-3.0, 3.2), (-2.2, 4.6), (-1.0, 5.6),
             (-0.4, 6.3), (0, 7.4), (0.4, 6.3), (1.0, 5.6), (2.2, 4.6),
             (3.0, 3.2), (2.8, 1.6), (1.4, 0)]
    s.poly([(cx + px * 1.17 * sc, by + ((py - 3.4) * 1.12 + 3.4) * sc)
            for px, py in shape], ink, 24)
    s.poly([(cx + px * sc, by + py * sc) for px, py in shape], gold, 25)
    s.rect(cx, by - 0.5 * sc, 4.6 * sc, 1.9 * sc, ink, 24)
    s.rect(cx, by - 0.5 * sc, 3.8 * sc, 1.2 * sc, gold, 26)
    s.path([(cx - 2.1 * sc, by + 2.0 * sc), (cx - 2.0 * sc, by + 3.6 * sc),
            (cx - 1.3 * sc, by + 4.8 * sc)], 0.6, pearl, 27)


def _half(s, sg, ink, deep, body, rim, red, gold, pearl, light):
    # voussoir joints across the ring
    for u in (0.07, 0.22, 0.37, 0.51, 0.64, 0.76, 0.86, 0.94):
        s.path([(sg * 115 * u, _intra(u)), (sg * 124 * u, _outer(u))],
               0.6, deep, 12)
    # spandrel courses
    for y in (8.0, 17.0, 26.0):
        xi, xo = _ring_x(y), _stone_x(y)
        if xo - xi > 2.5:
            s.path([(sg * xi, y), (sg * xo, y)], 0.5, ink, 12)
    # staggered vertical joints in the spandrel
    for y0, y1, fr in ((0.0, 8.0, (0.5,)), (8.0, 17.0, (0.3, 0.78)),
                       (17.0, 26.0, (0.5,))):
        ym = (y0 + y1) / 2
        xi, xo = _ring_x(ym), _stone_x(ym)
        for f in fr:
            x = xi + f * (xo - xi)
            s.path([(sg * x, y0 + 0.4), (sg * x, y1 - 0.4)], 0.5, ink, 12)
    # stairs: stepped treads over the descending deck
    xs = [120.0, 125.5, 131.0, 136.5, 142.0, 147.5, 153.0, 157.0]
    saw = [(sg * xs[0], _deck(xs[0]))]
    for k in range(len(xs) - 1):
        saw.append((sg * xs[k + 1], _deck(xs[k])))
        saw.append((sg * xs[k + 1], _deck(xs[k + 1])))
    back = [(sg * x, _deck(x) - 1.2) for x in reversed(xs)]
    s.poly(saw + back, ink, 17)
    # timber piers plunging into the water
    for px in (136.0, 146.5, 155.5):
        top = _deck(px) - 4.5
        s.rect(sg * px, (top - 5.0) / 2, 3.2, top + 5.0, deep, 8)
        s.path([(sg * px - 1.25, top - 0.5), (sg * px - 1.25, -1.0)],
               0.6, rim, 9)
    s.path([(sg * 133, 2.2), (sg * 150, 2.2)], 1.6, deep, 9)
    # sculpted upturned rail end
    d140 = _deck(140)
    tip = [(sg * 140, d140 + 14), (sg * 144.5, d140 + 14.8),
           (sg * 148.5, d140 + 16.6), (sg * 151.2, d140 + 19.2)]
    s.arc(tip, [3.8, 3.5, 2.8, 1.8], ink, 19)
    s.arc(tip, [2.3, 2.1, 1.6, 0.8], red, 21)
    s.rect(sg * 151.5, d140 + 19.7, 1.5, 1.1, gold, 23, sg * 60)
    # end post finial
    _giboshi(s, sg * 140, d140 + 18.0, 1.0, ink, gold, pearl)


def paint(s, colors):
    ink,deep,body,rim,red,gold,pearl,light=colors
    # ---- fitted stone arch ----
    top = [(x, _deck(x) - 4.5) for x in _ls(-128, 128, 17)]
    us = [math.cos(math.pi * k / 20) for k in range(21)]
    soffit = [(115 * u, _intra(u)) for u in us]
    s.poly(top + [(132, -4), (118, -4)] + soffit + [(-118, -4), (-132, -4)],
           body, 10)
    ring = [((115 * u + 124 * u) / 2, (_intra(u) + _outer(u)) / 2) for u in us]
    s.path(ring, 8.6, rim, 11)
    s.path(soffit, 0.9, ink, 12)
    s.path([(124 * us[k], _outer(us[k]) - 0.5) for k in range(13, 19)],
           0.55, light, 14)
    s.path([(x, _deck(x) - 6.0) for x in _ls(-124, 124, 17)], 2.2, deep, 13)
    # ---- dark path ----
    s.path([(x, _deck(x) - 2.5) for x in _ls(-156, 156, 31)], 5.0, ink, 16)
    s.path([(x, _deck(x) + 0.1) for x in _ls(-118, 118, 19)], 0.7, rim, 18)
    # ---- mirrored halves: joints, stairs, piers, rail ends ----
    for sg in (-1, 1):
        _half(s, sg, ink, deep, body, rim, red, gold, pearl, light)
    # ---- crimson rail ----
    for i in range(17):
        x = -140 + 17.5 * i
        d = _deck(x)
        if abs(x) > 139:
            h, w = 18.0, 2.6
        elif abs(x) < 1:
            h, w = 15.2, 2.4
        else:
            h, w = 14.0, 2.0
        s.path([(x, d - 0.3), (x, d + h)], w, red, 20)
    xr = _ls(-140, 140, 25)
    s.path([(x, _deck(x) + 14) for x in xr], 3.8, ink, 19)
    s.path([(x, _deck(x) + 14) for x in xr], 2.3, red, 21)
    s.path([(x, _deck(x) + 6.5) for x in xr], 1.4, red, 21)
    # ---- crown finial (focal point) ----
    _giboshi(s, 0, _deck(0) + 15.7, 0.85, ink, gold, pearl)
