"""Undertail: the guardian manta's pectoral wings and whip tail, seen from the front.

Two rippling triangular wings leave the shoulders at x = +-26 (y -9..19), swell
to their tallest just outside x = 42, bend through an S along the leading edge
and finish in a swept horn at x = +-146, y = 3 + 48 * flex. A thin whip tail
trails up behind the centre and winds off to the right. The face is drawn by
another artist and layered on top, covering the shoulders.

Every wing outline is built from a centre line ``b`` plus strictly positive
upper/lower half-thicknesses over a strictly increasing x, so each outline is a
graph pair and can never fold over itself for any flex in [-1, 1]. All
quantities are smooth in flex; the ivory underside grows from zero as the tips
rise. Light comes sharply from the upper left: the left wing carries the warm
haze, the full sunlit rim and a glint, the right wing a cooler, deeper shade.
Static art only: no groups, triggers, text or collision. Relative z 0..23.
"""

import math

from vectors import bezier, gem, star

from .atelier import path, poly, taper

BASE = "181539"
SHADE = "0a1025"
ROYAL_LIT = "302b88"
ROYAL_DIM = "26246e"
IVORY = "f6ead0"
LIPLINE = "b3a3e0"
GILT = "dba047"
HONEY = "ffbf5c"
RIM = "fff3da"
SPOT = "fff1d0"
STARLIGHT = "fff1cf"
TAIL_SHEEN = "7f77cc"
TAIL_BAND = "d8a24a"
GLINT = "ffe2a0"

TAU = 2.0 * math.pi

# Span samples (s in [0, 1], tip excluded). Band samples are a subset of WING
# so the inner strips share chords with the silhouette and stay inside it.
WING = (0.0, 0.07, 0.13, 0.22, 0.32, 0.43, 0.55, 0.67, 0.78, 0.87, 0.94)
BAND = (0.0, 0.13, 0.32, 0.43, 0.55, 0.67)
BAND_END = 0.78
LIP = (0.0, 0.13, 0.32, 0.55, 0.78)
CURRENT = (0.05, 0.18, 0.3, 0.42, 0.54, 0.66, 0.76)
SPIRAL = ((200, 1.15), (110, 1.0), (20, 0.82), (-70, 0.6), (-160, 0.4), (-240, 0.22))
CLUSTER = ((0.0, 0.0, 1.0), (1.7, 0.9, 0.7), (0.8, -1.25, 0.55))

# Per side. Curls: (s, v, radius, roll, colour); v > 0 is a fraction of the
# upper half-thickness, v < 0 of the lower one. Freckles: (s, v) clusters.
LEFT = {
    "k": -1,
    "curls": (
        (0.22, -0.48, 3.0, 1, GILT),
        (0.40, 0.45, 2.8, -1, HONEY),
        (0.60, -0.55, 2.2, 1, GILT),
    ),
    "freckles": ((0.33, -0.28), (0.52, 0.2)),
    "star": (0.74, -0.25, 3.2),
    "rim": WING + (1.0,),
    "royal": ROYAL_LIT,
    "shade": 0.45,
    "haze": ("ffc06a", 0.22),
    "glint": True,
}
RIGHT = {
    "k": 1,
    "curls": (
        (0.30, 0.42, 3.2, 1, GILT),
        (0.52, -0.55, 2.6, -1, HONEY),
    ),
    "freckles": ((0.40, 0.25), (0.62, -0.35)),
    "star": (0.72, -0.3, 3.4),
    "rim": WING[:6],
    "royal": ROYAL_DIM,
    "shade": 0.32,
    "haze": ("5a4fc0", 0.22),
    "glint": False,
}


def _frame(f):
    """Right-wing frame: s -> (x, b, up, down).

    x rises strictly from 26 to 146, b runs from 5 to the tip height, and the
    half-thicknesses up/down are positive for s < 1 and vanish at the tip.
    """
    lift = 3.0 + 48.0 * f - 5.0
    ripple = 2.4 - 0.8 * f

    def at(s):
        e = max(0.0, 1.0 - s)
        x = 26.0 + 120.0 * s * (1.12 - 0.12 * s)
        b = 5.0 + lift * s * s * (1.6 - 0.6 * s) + ripple * math.sin(TAU * s) - 60.0 * s**4 * e
        up = (15.0 + 62.0 * s) * e**2.28 * (1.0 + 0.18 * math.sin(1.5 * TAU * s))
        down = 16.0 * e**1.13 * (1.0 + 1.25 * s)
        return x, b, up, down

    return at


def _slope(at, s):
    x0, b0, _, _ = at(max(0.0, s - 0.01))
    x1, b1, _, _ = at(min(1.0, s + 0.01))
    return math.atan2(b1 - b0, x1 - x0)


def _mirror(pts, k):
    return [(k * x, y) for x, y in pts]


def _band(at, hi, lo):
    """A strip between two inner offset curves, closed at a point on its midline."""
    rows = [(s, *at(s)) for s in BAND]
    se = BAND_END
    _, be, ue, de = at(se)
    xe = at(se)[0]
    upper = [(x, hi(s, b, u, d)) for s, x, b, u, d in rows]
    lower = [(x, lo(s, b, u, d)) for s, x, b, u, d in rows]
    end = (xe, 0.5 * (hi(se, be, ue, de) + lo(se, be, ue, de)))
    return upper + [end] + lower[::-1]


def _curl(cx, cy, r, roll, th):
    """A small wave crest: a sweeping tail rolling into a spiral, along the span."""
    raw = [(-roll * 2.2 * r, -0.9 * r)]
    for t, a in SPIRAL:
        raw.append((roll * a * r * math.cos(math.radians(t)), a * r * math.sin(math.radians(t))))
    c, sn = math.cos(th), math.sin(th)
    return [(cx + u * c - v * sn, cy + u * sn + v * c) for u, v in raw]


def _wing(p, at, f, side):
    k = side["k"]
    fp = max(0.0, f) ** 1.4

    def iv(s, d):
        return fp * (0.42 * d + 2.2 * s * (1.0 - s))

    tip = at(1.0)
    frame = [at(s) for s in WING]

    # Soft haze along the span, behind everything.
    a0, a1, am = at(0.15), at(0.85), at(0.5)
    th = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
    span = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
    colour, alpha = side["haze"]
    p.glow(k * am[0], am[1] + 0.3 * am[2], 0.95 * span, 18.0, colour, 0, alpha, k * math.degrees(th))

    # Silhouette.
    outline = (
        [(x, b + u) for x, b, u, _ in frame]
        + [(tip[0], tip[1])]
        + [(x, b - d) for x, b, _, d in reversed(frame)]
    )
    poly(p, _mirror(outline, k), BASE, 4)

    # Shadowed lower flank, a dark seam of base, then the imperial upper body.
    sh = side["shade"]
    poly(
        p,
        _mirror(_band(at, lambda s, b, u, d: b - sh * d, lambda s, b, u, d: b - 0.9 * d), k),
        SHADE,
        6,
    )
    poly(
        p,
        _mirror(_band(at, lambda s, b, u, d: b + 0.78 * u, lambda s, b, u, d: b - 0.15 * d), k),
        side["royal"],
        8,
    )

    # Ivory underside, turning into view as the tips rise.
    if f > 0.05:
        poly(
            p,
            _mirror(
                _band(
                    at,
                    lambda s, b, u, d: b - d + iv(s, d),
                    lambda s, b, u, d: b - d - 0.4 * iv(s, d),
                ),
                k,
            ),
            IVORY,
            10,
        )
    lip = [(x, b - d - 0.4 * iv(s, d) - 0.15) for s, (x, b, _, d) in ((s, at(s)) for s in LIP)]
    path(p, _mirror(lip + [(tip[0], tip[1])], k), 0.6, LIPLINE, 11, hd=True)

    # Gilded seam between the upper body and the flank.
    seam = [(x, b - 0.15 * d) for x, b, _, d in map(at, CURRENT)]
    path(p, _mirror(seam, k), 0.75, GILT, 13, hd=True)

    # Signature wave curls, aligned with the local span.
    for s, v, r, roll, col in side["curls"]:
        x, b, u, d = at(s)
        cy = b + (v * u if v > 0 else v * d)
        path(p, _mirror(_curl(x, cy, r, roll, _slope(at, s)), k), 0.8, col, 14, hd=True)

    # Grouped star freckles: tiny gems in small constellations.
    for s, v in side["freckles"]:
        x, b, u, d = at(s)
        cy = b + (v * u if v > 0 else v * d)
        th = _slope(at, s)
        c, sn = math.cos(th), math.sin(th)
        for dx, dy, size in CLUSTER:
            gx = x + dx * c - dy * sn
            gy = cy + dx * sn + dy * c
            gem(
                p, k * gx, gy, 0.6 * size, 1.15 * size, SPOT, 16, k * (20.0 + math.degrees(th)), hd=True
            )
    s, v, size = side["star"]
    x, b, u, d = at(s)
    star(p, k * x, b + (v * u if v > 0 else v * d), size, size, STARLIGHT, 17, k * 12.0, hd=True)

    # Thin honey leading edge and the sunlit rim above it.
    edge = [(x, b + u - 0.7 * min(1.0, u / 3.0)) for x, b, u, _ in frame] + [(tip[0], tip[1])]
    path(p, _mirror(edge, k), 1.1, HONEY, 19, hd=True)
    rim = [(x, b + u + 0.3) for x, b, u, _ in map(at, side["rim"])]
    path(p, _mirror(rim, k), 0.6, RIM, 21, hd=True)

    if side["glint"]:
        x, b, u, _ = at(0.24)
        p.glow(
            k * x, b + u + 0.5, 24.0, 7.0, GLINT, 23, 0.28, k * math.degrees(_slope(at, 0.24)), hd=True
        )


def _tail(p, f):
    """A foreshortened whip rising behind the centre and winding off to the right."""
    p0 = (1.0, 6.0)
    c1 = (-8.0 - 2.0 * f, 28.0)
    c2 = (-4.0 - 3.0 * f, 46.0)
    p1 = (7.0 - 1.5 * f, 57.0)
    c3 = (p1[0] + 0.8 * (p1[0] - c2[0]), p1[1] + 0.8 * (p1[1] - c2[1]))
    c4 = (34.0 + 3.0 * f, 66.0 + 2.0 * f)
    p2 = (41.0 + 4.0 * f, 79.0 + 2.0 * f)
    pts = bezier(p0, c1, c2, p1, 4) + bezier(p1, c3, c4, p2, 4)[1:]
    widths = [3.6, 3.1, 2.6, 2.1, 1.65, 1.2, 0.8, 0.45, 0.15]
    taper(p, pts, widths, BASE, 1)

    def normal(i):
        ax, ay = pts[max(0, i - 1)]
        bx, by = pts[min(len(pts) - 1, i + 1)]
        n = max(0.01, math.hypot(bx - ax, by - ay))
        return -(by - ay) / n, (bx - ax) / n

    # Sunlit upper-left edge.
    sheen = []
    for i in range(6):
        nx, ny = normal(i)
        x, y = pts[i]
        h = 0.5 * widths[i] - 0.4
        sheen.append((x + nx * h, y + ny * h))
    path(p, sheen, 0.5, TAIL_SHEEN, 2, hd=True)

    # Three thin gilded rings.
    for i in (2, 4, 6):
        nx, ny = normal(i)
        x, y = pts[i]
        h = 0.5 * widths[i] + 0.35
        p.line(x - nx * h, y - ny * h, x + nx * h, y + ny * h, 0.55, TAIL_BAND, 2, hd=True)


def wings(p, flex):
    """Draw both pectoral wings and the whip tail about the local origin."""
    f = float(flex)
    f = 0.0 if not math.isfinite(f) else max(-1.0, min(1.0, f))
    at = _frame(f)
    _tail(p, f)
    for side in (LEFT, RIGHT):
        _wing(p, at, f, side)
