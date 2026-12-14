"""Homewing: the guardian manta seen from behind and a little above, flying
straight away into the sun.

A dark indigo silhouette with a pale rim and a honey leading edge, gilded wave
curls and star spots, and one tiny gold saddle whose angular ember stands for
the distant passenger. ``flex`` (-1 lowered tips, 0 flat, +1 raised tips) bends
both wings along smooth parametric spans, so every pose in between is valid.
Static art only: no triggers, groups or collision.
"""

import math
from random import Random

from vectors import bezier, gem, polar, star

from .atelier import path, poly, sparkle, taper

INK = "1b1842"
BODY = "1d1a46"
SHEEN = "2a2c6c"
RIDGE = "27275e"
BELLY = "3f3880"
TAIL = "1a1740"
RIM = "fff3da"
HONEY = "ffbf5c"
GILT = ("e3a648", 0.9)
SPOT = "fff1d0"
LILAC = ("c4b2f2", 0.85)
GOLD = "d6a045"
LACQUER = "6e2630"

# Span samples for the wing silhouette, the underside lip and the inner sheen.
WING = (0.0, 0.14, 0.28, 0.42, 0.56, 0.7, 0.83, 0.94, 1.0)
LIP = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
BAND = (0.0, 0.33, 0.66, 1.0)
CURRENT = (0.06, 0.2, 0.34, 0.48, 0.62, 0.76, 0.88)
CURLS = ((0.3, -0.35, 3.4), (0.58, 0.05, 2.6))
STARS = ((0.45, 0.55), (0.78, 0.2))


def _span(f):
    """Right-wing frame. Returns s -> (x, y, lead, trail, under) for s in [0, 1].

    x is strictly increasing in s and lead/trail are positive until the tip,
    so the outline never folds over itself for any flex in [-1, 1].
    """
    reach = 107.0 - 7.0 * f * f
    lift = f * (57.0 + 5.0 * f)
    low = 0.5 * (1.0 - f)

    def at(s):
        q = max(0.0, 1.0 - s)
        x = 8.0 + reach * s * (1.08 - 0.08 * s)
        dx = reach * (1.08 - 0.16 * s)
        y = 8.0 * s * q - 3.0 * s**3 + lift * s * s * (0.45 + 0.55 * s)
        dy = 8.0 - 16.0 * s - 9.0 * s * s + lift * (0.9 * s + 1.65 * s * s)
        # Steep sections foreshorten; a raised wing curls and narrows.
        k = (0.55 + 0.45 / math.hypot(1.0, dy / dx)) * (1.0 - 0.15 * f * s)
        lead = 15.0 * q**0.8 * (1.0 + 0.35 * s) * k
        trail = 21.0 * q**1.4 * k
        under = 0.8 * q + (1.2 + 7.0 * low * low) * (4.0 * s * q) ** 0.8
        return x, y, lead, trail, under

    return at


def _curl(p, cx, cy, r, k, z):
    """A small gilded wave crest: a sweeping tail rolling into a spiral."""
    pts = [(cx - k * 2.2 * r, cy - 0.9 * r)]
    for t, a in ((200, 1.15), (110, 1.0), (20, 0.82), (-70, 0.6), (-160, 0.4), (-240, 0.22)):
        u, v = polar(a * r, t)
        pts.append((cx + k * u, cy + v))
    path(p, pts, 0.8, GILT, z, hd=True)


def _wing(p, at, k, f, spots):
    tip = at(1.0)
    frame = [at(s) for s in WING]

    # Luminous haze behind the leading edge, aligned with the span.
    a0, a1, am = at(0.15), at(0.85), at(0.5)
    ux, uy = k * (a1[0] - a0[0]), (a1[1] + a1[2]) - (a0[1] + a0[2])
    angle = math.degrees(math.atan2(uy, ux))
    p.glow(k * am[0], am[1] + am[2] * 0.6, math.hypot(ux, uy) * 1.25, 22, "ffc06a", 0, 0.3, angle)

    # Underside lip, wider when the tips are lowered.
    lip = [at(s) for s in LIP]
    poly(
        p,
        [(k * x, y - 0.3 * t) for x, y, _, t, _ in lip[:-1]]
        + [(k * tip[0], tip[1])]
        + [(k * x, y - t - u) for x, y, _, t, u in reversed(lip[:-1])],
        BELLY,
        2,
    )
    path(p, [(k * x, y - t - u) for x, y, _, t, u in lip], 0.7, LILAC, 3, hd=True)

    # Dark silhouette.
    poly(
        p,
        [(k * x, y + l) for x, y, l, _, _ in frame[:-1]]
        + [(k * tip[0], tip[1])]
        + [(k * x, y - t) for x, y, _, t, _ in reversed(frame[:-1])],
        INK,
        3,
    )

    # Cool sheen on the far half of the dorsal surface.
    band = [at(s) for s in BAND]
    poly(
        p,
        [(k * x, y + 0.7 * l) for x, y, l, _, _ in band[:-1]]
        + [(k * tip[0], tip[1])]
        + [(k * x, y - 0.15 * t) for x, y, _, t, _ in reversed(band[:-1])],
        SHEEN,
        4,
    )

    # Gilded current and wave crests.
    path(p, [(k * x, y + 0.36 * l) for x, y, l, _, _ in map(at, CURRENT)], 0.75, GILT, 5, hd=True)
    for s, v, r in CURLS:
        x, y, l, t, _ = at(s)
        _curl(p, k * x, y + (v * l if v > 0 else v * t), r, k, 5)

    # Star spots.
    for s, v, d in spots:
        x, y, l, t, _ = at(s)
        gem(
            p, k * x, y + 0.85 * (v * l if v > 0 else v * t), 0.7 * d, 1.2 * d, SPOT, 6, k * 20, hd=True
        )
    for s, v in STARS:
        x, y, l, _, _ = at(s)
        star(p, k * x, y + v * l, 4.2, 4.2, "fff1cf", 6, hd=True)

    # Honey leading edge with a pale rim of sunlight on top.
    path(
        p,
        [(k * x, y + l - 0.9 * min(1.0, l / 4.0)) for x, y, l, _, _ in frame],
        2.0 + 0.4 * (1.0 + f),
        HONEY,
        6,
    )
    path(p, [(k * x, y + l + 0.25) for x, y, l, _, _ in frame], 0.85, RIM, 7)

    a = at(0.62)
    p.glow(k * a[0], a[1] + a[2], 26, 10, "ffe2a0", 21, 0.3, angle, hd=True)


def _horn(p, k):
    poly(
        p,
        [(k * 4.0, 13.0), (k * 9.5, 16.0), (k * 10.0, 21.5), (k * 6.5, 23.0), (k * 7.5, 18.0)],
        INK,
        8,
    )
    path(p, [(k * 9.5, 16.0), (k * 10.0, 21.5), (k * 6.5, 23.0)], 0.8, HONEY, 9, hd=True)


def _body(p, f):
    sh = 2.0 * f
    p.glow(0, 6, 64, 40, "ffc77a", 0, 0.26)
    poly(
        p,
        [
            (0.0, 17.0),
            (7.0, 15.0),
            (14.0, 10.0 + 0.5 * sh),
            (19.0, 2.0 + sh),
            (18.0, -7.0),
            (12.0, -15.0),
            (5.0, -21.0),
            (0.0, -23.0),
            (-5.0, -21.0),
            (-12.0, -15.0),
            (-18.0, -7.0),
            (-19.0, 2.0 + sh),
            (-14.0, 10.0 + 0.5 * sh),
            (-7.0, 15.0),
        ],
        BODY,
        10,
    )
    poly(
        p,
        [
            (0.0, 13.0),
            (6.0, 9.0),
            (9.0, 0.0),
            (6.0, -11.0),
            (0.0, -17.0),
            (-6.0, -11.0),
            (-9.0, 0.0),
            (-6.0, 9.0),
        ],
        RIDGE,
        11,
    )
    head = [(-13.0, 10.5 + 0.5 * sh), (-7.0, 15.0), (0.0, 17.0), (7.0, 15.0), (13.0, 10.5 + 0.5 * sh)]
    path(p, [(x, y - 0.6) for x, y in head], 1.6, HONEY, 11)
    path(p, [(x, y + 0.2) for x, y in head], 0.7, RIM, 12, hd=True)
    for x, y in ((9.0, 5.0), (-9.0, 5.0), (7.0, -13.0), (-7.0, -13.0)):
        gem(p, x, y, 0.9, 1.6, SPOT, 12, hd=True)


def _saddle(p):
    with p.place(0, -4, 1, 13):
        for k in (-1, 1):
            p.line(k * 6.0, -1.0, k * 14.0, -4.6, 0.9, "c98d3c", -1, hd=True)
        poly(
            p,
            [
                (-6.4, -0.6),
                (-4.4, 2.8),
                (-1.6, 4.0),
                (1.6, 4.0),
                (4.4, 2.8),
                (6.4, -0.6),
                (4.0, -3.8),
                (-4.0, -3.8),
            ],
            GOLD,
            0,
        )
        poly(
            p, [(-3.7, 0.0), (-2.5, 2.4), (2.5, 2.4), (3.7, 0.0), (2.3, -2.4), (-2.3, -2.4)], LACQUER, 1
        )
        path(p, [(-4.4, 2.8), (-1.6, 4.0), (1.6, 4.0), (4.4, 2.8)], 0.6, "ffe3a0", 2, hd=True)
        # The passenger: a small angular ember, far away and burning.
        p.glow(0, 0.2, 26, 22, "ffb04a", 2, 0.55)
        gem(p, 0, 0.2, 3.6, 1.7, "ff9a3a", 2)
        gem(p, 0, 0.2, 2.0, 4.4, "fff2c6", 3)
        p.glow(0, 0.2, 10, 10, "fff1c4", 3, 0.7, hd=True)
        sparkle(p, 0, 0.2, 8, "fff7e2", 3, hd=True)


def _tail(p, f):
    # One whip in an S, a little off-centre: left, back right, and a final hook.
    p0, c1, c2, p1 = (0.0, -21.0), (0.5, -37.0), (-10.0 - 2.0 * f, -49.0), (-6.0, -61.0)
    tx, ty = p1[0] - c2[0], p1[1] - c2[1]
    c3 = (p1[0] + 0.6 * tx, p1[1] + 0.6 * ty)
    c4, p2 = (9.0 + 1.5 * f, -80.0), (5.0, -94.0)
    pts = bezier(p0, c1, c2, p1, 3) + bezier(p1, c3, c4, p2, 3)[1:]
    widths = [5.4, 4.4, 3.4, 2.5, 1.7, 0.9, 0.2]
    taper(p, pts, widths, TAIL, 17)
    path(
        p,
        [(x + 0.5 * w + 0.2, y) for (x, y), w in zip(pts[:5], widths)],
        0.6,
        ("cdbdf7", 0.8),
        18,
        hd=True,
    )
    for i in (1, 2, 3):
        (ax, ay), (bx, by) = pts[i - 1], pts[i + 1]
        n = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / n, (bx - ax) / n
        h = widths[i] * 0.5 + 0.4
        x, y = pts[i]
        p.line(x - nx * h, y - ny * h, x + nx * h, y + ny * h, 0.7, "d8a24a", 18, hd=True)


def rider(p, flex=0.0):
    """Draw the departing guardian with its mantle at the local origin."""
    f = float(flex)
    f = 0.0 if not math.isfinite(f) else max(-1.0, min(1.0, f))
    rng = Random(5108)
    spots = [(rng.uniform(0.1, 0.9), rng.uniform(-0.6, 0.8), rng.uniform(0.9, 1.9)) for _ in range(9)]
    at = _span(f)
    for k in (-1, 1):
        _wing(p, at, k, f, spots)
        _horn(p, k)
    _body(p, f)
    _saddle(p)
    _tail(p, f)
