"""Shackle: the demon lacquer visor that enthrals the guardian manta.

A front-facing ceremonial mask in the hannya / beshimi spirit, stretched over
the manta's broad face: vermilion brow plates rising into horn flares, garnet
cheeks with pale fractured enamel, scowling black-lacquer brows, gold-rimmed
almond eye holes (left open, the real eyes show through), an indigo thunder
band running across the whole brow, and a gilded octagram seal over the
manta's jewel.

The visor is built to shatter into three pieces. Both jagged cracks are defined
once (CRACK) and every piece takes its edge from them, so left|heart and
heart|right coincide exactly; even the thunder band and its zigzag are clipped
to the same crack lines. Hairline glints mark where it will break.

``mask(p, piece)`` with piece in {"left", "heart", "right"} draws one piece
in local coordinates (eyes at (+-32, 4), jewel at (0, 12)), z 0..14.
Approximate object counts: left 152, right 150, heart 87 (389 in total).
Static art only: no groups, triggers, text or circles.
"""

import math

from vectors import gem

from .atelier import path, poly, sparkle

GOLD = "d6a045"
GOLD_HI = "ffe6a8"
GOLD_DK = "7d5020"
GLINT = "fff7e4"
BROW = "2c0a15"
GARNET_DK = "3a0c17"
HEART = "52131f"
HEART_LIT = "6f1d27"
RIDGE = "b4553f"
SEAL_LACQUER = "4a0f1c"
ENAMEL = "ebdfc4"
TEETH = "f3ead6"
CRAZE = "b49e7c"
INDIGO = "262a6e"
GLOW = "ffc46a"
# Light comes from the upper left: the left half is a shade brighter.
UPPER = {-1: "d33924", 1: "b51c19"}
LOWER = {-1: "881828", 1: "721126"}
CHEEK = {-1: "f1e7d0", 1: "dfd0b3"}

# The two cracks, top to bottom. Shared by the heart and the side pieces.
CRACK = {
    -1: (
        (-10.0, 25.0),
        (-12.6, 18.4),
        (-9.4, 14.0),
        (-12.2, 9.0),
        (-9.8, 2.0),
        (-12.6, -3.0),
        (-10.2, -7.5),
        (-11.6, -11.4),
    ),
    1: (
        (10.6, 24.6),
        (12.4, 18.2),
        (9.6, 13.2),
        (12.3, 7.6),
        (10.1, 2.4),
        (12.5, -3.6),
        (10.0, -8.2),
        (11.2, -11.4),
    ),
}
SPLIT = 4  # crack vertex where the brow plate meets the cheek plate

# Right-hand side silhouette (mirrored for the left), x outward.
TOP = ((15.0, 25.4), (26.0, 23.2), (36.5, 25.4))  # inner -> outer
TIP = (42.2, 31.4)  # horn flare
UPPER_OUT = ((41.2, 25.0), (42.3, 17.0), (41.0, 11.5))  # descending
S_O = (42.3, 5.8)  # outer seam point, level with the eye's outer corner
LOWER_OUT = ((41.4, 0.0), (38.5, -5.5), (33.0, -9.6))  # descending
BOTTOM = ((26.0, -8.4), (21.0, -11.4), (16.0, -8.8))  # outer -> inner, one tusk
HEART_BOTTOM = ((-5.0, -9.0), (0.0, -11.4), (5.0, -9.0))
HEART_PEAK = (0.0, 25.4)

# Almond eye opening around (32, 4), x outward: inner corner first, then over
# the top to the outer corner (index 5) and back underneath. Every edge stays
# more than 5.2 units from the centre, so the radius-4 hole is never covered.
EYE_X, EYE_Y = 32.0, 4.0
EYE = (
    (-7.5, -2.0),
    (-5.5, 3.2),
    (-1.5, 6.3),
    (3.5, 6.6),
    (7.0, 4.6),
    (7.6, 1.8),
    (6.2, -3.2),
    (1.5, -5.4),
    (-3.8, -5.0),
)
OUTER_CORNER = 5

BROW_PTS = (
    (15.0, 9.4),
    (24.0, 14.6),
    (33.0, 16.0),
    (40.4, 19.2),
    (36.0, 13.4),
    (27.0, 11.8),
    (19.5, 9.8),
)
CHEEK_PTS = (
    (14.8, -1.0),
    (22.5, -3.0),
    (30.0, -4.2),
    (37.2, -5.2),
    (31.0, -7.4),
    (22.0, -6.4),
    (15.2, -5.4),
)
CHIPS = (
    ((29.2, -3.95), (31.4, -4.3), (30.2, -5.4)),
    ((22.8, -6.6), (24.8, -6.82), (23.6, -5.6)),
)
CRAZE_PTS = ((18.0, -1.9), (19.6, -3.9), (18.9, -5.6))
MICRO = {1: (3, (15.4, 6.2)), -1: (5, (-15.8, -4.4))}

# Thunder band across the brow: flat over the heart, dipping gently outward.
BAND_TOP, BAND_BOT = 23.2, 18.8
BAND_END = 29.0
BAND_TIP = (33.5, 19.4)
ZIG_X0, ZIG_STEP, ZIG_N = -27.6, 4.6, 13


def _m(k, pts):
    return [(k * x, y) for x, y in pts]


def _xat(k, y):
    """x of the k crack at height y along its first segment (spans the band)."""
    (x0, y0), (x1, y1) = CRACK[k][0], CRACK[k][1]
    return x0 + (x1 - x0) * (y - y0) / (y1 - y0)


def _band(x, top):
    return (BAND_TOP if top else BAND_BOT) - 0.1 * max(0.0, abs(x) - 13.0)


def _eye(k, grow=0.0):
    pts = []
    for u, v in EYE:
        f = (math.hypot(u, v) + grow) / math.hypot(u, v)
        pts.append((k * (EYE_X + u * f), EYE_Y + v * f))
    return pts


def _tests(piece):
    def left(q):
        return _xat(-1, q[1]) - q[0]

    def right(q):
        return q[0] - _xat(1, q[1])

    if piece == "left":
        return (left,)
    if piece == "right":
        return (right,)
    return (lambda q: -left(q), lambda q: -right(q))


def _clip(a, b, tests):
    lo, hi = 0.0, 1.0
    for f in tests:
        f0, f1 = f(a), f(b)
        if f0 < 0 and f1 < 0:
            return None
        if f0 < 0:
            lo = max(lo, f0 / (f0 - f1))
        elif f1 < 0:
            hi = min(hi, f0 / (f0 - f1))
    if hi - lo < 1e-6:
        return None
    return (
        (a[0] + (b[0] - a[0]) * lo, a[1] + (b[1] - a[1]) * lo),
        (a[0] + (b[0] - a[0]) * hi, a[1] + (b[1] - a[1]) * hi),
    )


def _zig(p, piece, z):
    """Raijin lightning zigzag, one global stroke clipped to this piece."""
    pts = []
    for j in range(ZIG_N):
        x = ZIG_X0 + ZIG_STEP * j
        pts.append((x, _band(x, True) - 1.0 if j % 2 else _band(x, False) + 1.0))
    tests = _tests(piece)
    for j in range(ZIG_N - 1):
        a, b = pts[j], pts[j + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        e = 0.4 / math.hypot(dx, dy)
        if j > 0:
            a = (a[0] - dx * e, a[1] - dy * e)
        if j < ZIG_N - 2:
            b = (b[0] + dx * e, b[1] + dy * e)
        seg = _clip(a, b, tests)
        if seg:
            (x, y), (X, Y) = seg
            p.line(x, y, X, Y, 1.3, INDIGO, z)


def _side(p, k):
    cr = CRACK[k]
    eye = _eye(k)
    inner, outer = eye[0], eye[OUTER_CORNER]
    top = _m(k, TOP)
    tip = (k * TIP[0], TIP[1])
    up = _m(k, UPPER_OUT)
    so = (k * S_O[0], S_O[1])
    low = _m(k, LOWER_OUT)
    bot = _m(k, BOTTOM)

    # Lacquer planes: vermilion brow plate above the eye, garnet cheek below.
    upper = [*cr[: SPLIT + 1], inner, *eye[1:OUTER_CORNER], outer, so, *up[::-1], tip, *top[::-1]]
    lower = [*cr[SPLIT:], *bot[::-1], *low[::-1], so, outer, *eye[OUTER_CORNER + 1 :], inner]
    poly(p, upper, UPPER[k], 0)
    poly(p, lower, LOWER[k], 0)

    # Thunder band, its gold rules and the zigzag, clipped at the crack.
    pt = (_xat(k, BAND_TOP), BAND_TOP)
    pb = (_xat(k, BAND_BOT), BAND_BOT)
    a = (k * BAND_END, _band(BAND_END, True))
    c = (k * BAND_END, _band(BAND_END, False))
    end = (k * BAND_TIP[0], BAND_TIP[1])
    poly(p, [pt, a, end, c, pb], ENAMEL, 3)
    path(p, [pt, a, end], 0.6, GOLD, 4)
    path(p, [pb, c, end], 0.6, GOLD, 4)
    _zig(p, "left" if k < 0 else "right", 5)

    # Scowling black-lacquer brow with a gilt upper edge.
    brow = _m(k, BROW_PTS)
    poly(p, brow, BROW, 4)
    path(p, [(x, y - 0.35) for x, y in brow[:4]], 0.4, GOLD_HI, 7, hd=True)

    # Pale fractured enamel over the cheekbone, chipped to the lacquer.
    poly(p, _m(k, CHEEK_PTS), CHEEK[k], 3)
    for chip in CHIPS:
        poly(p, _m(k, chip), GARNET_DK, 4, hd=True)
    path(p, _m(k, CRAZE_PTS), 0.22, CRAZE, 4, hd=True)

    # Gold binding along the silhouette, lit from the upper left.
    rim = [cr[0], *top, tip, *up, so, *low, *bot, cr[-1]]
    path(p, rim, 1.2, GOLD, 6)
    path(p, [(x - 0.15, y + 0.22) for x, y in [cr[0], *top, tip]], 0.35, GOLD_HI, 7, hd=True)
    edge = [tip, *up, so]
    if k < 0:
        path(p, [(x - 0.25, y + 0.05) for x, y in edge], 0.35, GOLD_HI, 7, hd=True)
    else:
        path(p, [(x + 0.25, y - 0.05) for x, y in edge], 0.4, GOLD_DK, 7, hd=True)
    gem(p, k * 21.0, -10.1, 1.4, 3.0, GOLD, 6)

    # Gold eye rim, outside the hole, with a lit upper-left arc.
    path(p, _eye(k, 0.6), 0.9, GOLD, 6, closed=True)
    lit = _eye(k, 1.05)
    path(p, [lit[i] for i in ((0, 1, 2) if k > 0 else (5, 4, 3))], 0.35, GOLD_HI, 7, hd=True)

    # Seams between the plates.
    p.line(*cr[SPLIT], *inner, 0.6, GOLD_DK, 5, hd=True)
    p.line(*outer, *so, 0.6, GOLD_DK, 5, hd=True)

    # Hairline glints just inside the crack, and one branching fissure.
    for i in range(len(cr) - 1):
        (x, y), (X, Y) = cr[i], cr[i + 1]
        bright = i % 2 == 0
        p.line(
            x + 0.45 * k,
            y,
            X + 0.45 * k,
            Y,
            0.3 if bright else 0.2,
            GLINT if bright else GOLD_HI,
            8,
            hd=True,
        )
    i, (mx, my) = MICRO[k]
    p.line(cr[i][0] + 0.45 * k, cr[i][1], mx, my, 0.2, GLINT, 8, hd=True)

    if k < 0:
        sparkle(p, -40.6, 29.0, 4.0, GLINT, 8, hd=True)


def _heart(p):
    cl, cr = CRACK[-1], CRACK[1]
    poly(p, [*cl, *HEART_BOTTOM, *cr[::-1], HEART_PEAK], HEART, 0)

    # Lit left facet of the nose ridge and a soft ridge line.
    poly(p, [(0.0, 18.8), (-3.6, 7.0), (-2.6, -1.0), (0.0, -3.2)], HEART_LIT, 1)
    p.line(0.15, 18.6, 0.15, -3.0, 0.3, RIDGE, 2, hd=True)

    # Thunder band between the two cracks.
    lt, rt = (_xat(-1, BAND_TOP), BAND_TOP), (_xat(1, BAND_TOP), BAND_TOP)
    lb, rb = (_xat(-1, BAND_BOT), BAND_BOT), (_xat(1, BAND_BOT), BAND_BOT)
    poly(p, [lt, rt, rb, lb], ENAMEL, 3)
    p.line(*lt, *rt, 0.6, GOLD, 4)
    p.line(*lb, *rb, 0.6, GOLD, 4)
    _zig(p, "heart", 5)

    # Gilded octagram seal over the jewel, with a gold lightning mark.
    p.glow(0, 12, 17, 17, GLOW, 9, 0.09)
    for a in (0, 45):
        p.rect(0.45, 11.55, 8.6, 8.6, GOLD_DK, 10, a)
    for a in (0, 45):
        p.rect(0, 12, 8.6, 8.6, GOLD, 11, a)
    for a in (0, 45):
        p.rect(0, 12, 6.2, 6.2, SEAL_LACQUER, 12, a)
    gem(p, 0, 12, 3.4, 5.4, INDIGO, 13)
    path(p, [(-1.3, 14.3), (0.7, 12.6), (-0.7, 11.4), (1.3, 9.7)], 0.55, GOLD_HI, 14, hd=True)
    for x, y, X, Y in (
        (-4.0, 16.0, -1.9, 16.0),
        (-1.6, 16.1, 0.0, 17.65),
        (-4.0, 16.0, -4.0, 13.9),
        (-4.1, 13.5, -5.65, 12.0),
    ):
        p.line(x, y, X, Y, 0.35, GOLD_HI, 14, hd=True)

    # Beshimi clenched mouth: gold lip, enamel teeth, central tusk.
    path(p, [(-8.0, -3.4), (-3.6, -5.4), (0.0, -4.5), (3.6, -5.4), (8.0, -3.4)], 1.1, GOLD, 5)
    poly(p, [(-5.6, -6.2), (5.6, -6.2), (3.4, -8.6), (-3.4, -8.6)], TEETH, 4)
    for x in (-1.9, 1.9):
        p.line(x, -6.3, x * 0.85, -8.5, 0.22, CRAZE, 5, hd=True)
    gem(p, 0, -10.1, 1.6, 3.0, GOLD, 6)

    # Gold binding on the heart's own top and bottom edges.
    path(p, [cl[-1], *HEART_BOTTOM, cr[-1]], 1.2, GOLD, 6)
    path(p, [cl[0], HEART_PEAK, cr[0]], 1.2, GOLD, 6)
    path(p, [(x - 0.15, y + 0.22) for x, y in (cl[0], HEART_PEAK, cr[0])], 0.35, GOLD_HI, 7, hd=True)


def mask(p, piece):
    """Draw one piece of the visor: "left", "heart" or "right"."""
    if piece == "left":
        _side(p, -1)
    elif piece == "right":
        _side(p, 1)
    elif piece == "heart":
        _heart(p)
    else:
        raise ValueError(piece)
