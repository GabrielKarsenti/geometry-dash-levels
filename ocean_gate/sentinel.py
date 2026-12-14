"""Sentinel: the guardian manta rising out of the deep toward us, head and
shoulders seen from the front, tilted slightly down.

The same creature as ``homewing`` (indigo mantle, honey leading edge, pale rim,
gilded wave curls and star freckles), now facing the viewer: a broad flat head
with heavy enchanted lids, a wide smiling mouth over a pale ivory underside,
two curling cephalic horns unfurling beside the mouth, and a faceted aqua core
set in the brow at (0, 12). Light falls sharply from the upper left.

The golden mask, pectoral wings and tail are drawn elsewhere. The shoulder
flanks (x = +-28..48, y = -9..19) end in a clean edge so the wings can join
behind them. Static art only: no groups, triggers or collision.
"""

import math

from vectors import gem, polar, star, tri

from .atelier import path, poly, sparkle, taper

INK = "181539"
DEEP = "0a1025"
SHEEN = "2a2c6c"
HORN = "1c1944"
IVORY = "efe4c8"
IVORY_HI = "fbf5e6"
IVORY_LO = "cdbfa3"
HONEY = "ffbf5c"
RIM = "fff3da"
GILT = "dba047"
GOLD = "d6a045"
SPOT = "fff1d0"
FLECK = "f2c262"
JADE = "dcf8ee"
AQUA = "36e0d4"

# Broad, flat head and shoulders, clockwise from the crown. Slightly uneven.
BODY = (
    (0.0, 28.0),
    (15.0, 26.9),
    (28.0, 24.2),
    (39.5, 20.6),
    (46.4, 16.6),
    (48.2, 9.5),
    (48.0, -2.0),
    (46.4, -9.0),
    (41.6, -13.8),
    (33.0, -19.0),
    (20.5, -23.8),
    (0.0, -26.0),
    (-20.0, -23.6),
    (-33.4, -18.8),
    (-42.0, -13.4),
    (-46.8, -8.6),
    (-48.4, -1.6),
    (-48.4, 9.8),
    (-46.6, 17.0),
    (-39.8, 21.0),
    (-28.4, 24.6),
    (-15.2, 27.2),
)

# Core shadow on the lower right flank, away from the light.
SHADE = (
    (46.4, 16.6),
    (48.2, 9.5),
    (48.0, -2.0),
    (46.4, -9.0),
    (41.6, -13.8),
    (33.0, -19.0),
    (20.5, -23.8),
    (19.0, -20.6),
    (30.0, -15.6),
    (38.6, -10.6),
    (43.0, -3.0),
    (44.0, 6.0),
    (43.2, 13.5),
)

# Cool sheen across the upper left of the brow.
LUSTRE = (
    (-46.6, 17.0),
    (-39.8, 21.0),
    (-28.4, 24.6),
    (-15.2, 27.2),
    (0.0, 28.0),
    (8.0, 27.4),
    (2.0, 24.6),
    (-10.0, 23.4),
    (-22.0, 20.8),
    (-32.0, 16.6),
    (-40.0, 11.4),
    (-46.0, 8.0),
)

# Leading edge across the crown, shoulder to shoulder.
CROWN = (
    (-46.6, 17.0),
    (-39.8, 21.0),
    (-28.4, 24.6),
    (-15.2, 27.2),
    (0.0, 28.0),
    (15.0, 26.9),
    (28.0, 24.2),
    (39.5, 20.6),
    (46.4, 16.6),
)

UPPER_LIP = (
    (-22.0, -10.6),
    (-15.0, -12.4),
    (-7.0, -13.4),
    (0.0, -13.6),
    (8.0, -13.2),
    (15.5, -12.2),
    (21.0, -11.2),
)
LOWER_LIP = ((18.6, -13.4), (11.0, -17.8), (1.0, -19.6), (-9.0, -18.6), (-18.4, -14.0))
PALATE = ((-14.0, -15.2), (-5.0, -17.4), (4.0, -17.8), (12.0, -15.8), (6.0, -14.8), (-4.0, -15.0))
RAKERS = (
    (-10.5, -13.6, -15.6),
    (-5.2, -14.0, -16.2),
    (0.0, -14.2, -16.4),
    (5.2, -14.0, -16.4),
    (10.4, -13.6, -15.8),
)

CHIN = (
    (-30.0, -17.8),
    (-18.4, -14.0),
    (-9.0, -18.6),
    (1.0, -19.6),
    (11.0, -17.8),
    (18.6, -13.4),
    (29.0, -17.6),
    (20.0, -23.4),
    (9.0, -25.4),
    (0.0, -25.7),
    (-10.0, -25.3),
    (-20.0, -23.2),
)
CHIN_SHADE = ((10.0, -19.8), (18.6, -14.6), (27.4, -18.0), (19.4, -23.0), (8.4, -25.0), (2.0, -24.6))
GROOVES = (
    ((-17.0, -20.6), (-12.6, -21.9), (-8.6, -22.7)),
    ((-3.6, -23.3), (0.6, -23.6), (4.4, -23.2)),
    ((9.4, -22.4), (13.0, -21.6), (16.2, -20.4)),
)

# Cephalic horns, written for the right side (x > 0). Root at the mouth corner,
# sweeping down and out, then unfurling upward into a curled tip.
HORN_R = (
    (21.0, -12.0),
    (31.0, -19.6),
    (43.0, -20.6),
    (51.8, -12.0),
    (55.0, 2.0),
    (53.4, 16.0),
    (48.4, 27.0),
    (42.6, 32.0),
    (39.6, 29.4),
)
HORN_R_W = (5.4, 8.4, 7.8, 6.6, 5.6, 4.6, 3.2, 1.8, 0.4)
HORN_L = (
    (22.0, -11.4),
    (32.0, -19.8),
    (44.0, -20.2),
    (52.6, -10.6),
    (54.9, 4.0),
    (53.0, 18.6),
    (47.6, 29.4),
    (41.4, 34.2),
    (38.2, 31.2),
)
HORN_L_W = (5.8, 8.8, 8.0, 6.8, 5.8, 4.6, 3.2, 1.8, 0.4)

ALMOND = ((-6.2, 0.3), (-3.0, 3.3), (2.6, 3.4), (6.4, -0.2), (2.8, -3.1), (-3.2, -2.9))

# Faceted jewel-core, 17 wide, lit from the upper left.
CORE = (
    (0.0, 19.0),
    (5.6, 16.4),
    (8.5, 12.0),
    (5.6, 7.6),
    (0.0, 5.0),
    (-5.6, 7.6),
    (-8.5, 12.0),
    (-5.6, 16.4),
)
FACETS = ("9ff7ea", "4fd9d2", "1f9fb0", "16788f", "2bb7c0", "5fe6dc", "b8fff4", "e6fffb")
VEINS = (
    ((-9.6, 12.3), (-12.8, 14.2), (-15.4, 13.6)),
    ((9.6, 11.6), (12.4, 9.8), (14.8, 10.6)),
    ((0.2, 20.2), (1.0, 23.0)),
    ((-0.2, 3.8), (-1.0, 1.2)),
)

# Gilded freckles, grouped in small drifts (x, y, size).
FRECKLES = (
    # left brow, a falling arc toward the eye
    (
        (-12.5, 19.2, 1.9),
        (-16.0, 18.0, 1.6),
        (-19.2, 16.2, 1.4),
        (-22.0, 14.0, 1.2),
        (-24.2, 11.4, 1.0),
        (-14.8, 15.0, 1.0),
        (-18.6, 12.8, 0.8),
    ),
    # right shoulder
    (
        (36.6, 15.4, 1.6),
        (40.4, 13.0, 1.3),
        (43.2, 9.6, 1.1),
        (33.0, 13.4, 1.0),
        (44.6, 5.0, 0.9),
        (45.0, 0.6, 0.7),
    ),
    # left cheek
    (
        (-38.4, -6.2, 1.4),
        (-35.0, -8.6, 1.2),
        (-31.4, -10.0, 1.0),
        (-41.2, -9.4, 0.9),
        (-37.6, -11.6, 0.8),
    ),
    # right cheek
    ((24.6, -4.6, 1.1), (27.6, -6.4, 0.9), (25.0, -8.0, 0.7)),
    # crown
    ((6.4, 23.2, 1.0), (9.6, 22.4, 0.8), (-4.6, 23.8, 0.7)),
)
CURLS = (
    (-19.5, 6.4, 3.2, -1),
    (19.6, 7.6, 2.8, 1),
    (-38.6, 13.6, 2.2, -1),
    (40.6, -6.4, 2.4, 1),
    (-16.0, -3.2, 2.0, -1),
)
CURRENT_L = ((-43.0, 9.4), (-36.0, 15.6), (-26.0, 19.8), (-15.0, 22.4), (-6.0, 23.0))
CURRENT_R = ((14.0, 23.4), (21.0, 21.8), (30.6, 18.0))


def _curl(p, cx, cy, r, k, z):
    """A small gilded wave crest: a sweeping tail rolling into a spiral."""
    pts = [(cx - k * 2.2 * r, cy - 0.9 * r)]
    for t, a in ((200, 1.15), (110, 1.0), (20, 0.82), (-70, 0.6), (-160, 0.4), (-240, 0.22)):
        u, v = polar(a * r, t)
        pts.append((cx + k * u, cy + v))
    path(p, pts, 0.75, GILT, z, hd=True)


def _inward(pts, k):
    """Unit normals pointing into the curl of a horn (toward the face)."""
    out = []
    n = len(pts)
    for i in range(n):
        ax, ay = pts[max(i - 1, 0)]
        bx, by = pts[min(i + 1, n - 1)]
        dx, dy = bx - ax, by - ay
        m = math.hypot(dx, dy) or 1.0
        out.append((-dy / m * k, dx / m * k))
    return out


def _horn(p, k, spine, widths, z):
    pts = [(k * x, y) for x, y in spine]
    nin = _inward(pts, k)
    lit = k < 0

    def shift(i, f):
        return pts[i][0] + nin[i][0] * f, pts[i][1] + nin[i][1] * f

    # Soft contact shadow where the horn leaves the mouth corner.
    p.oval(pts[0][0] + k * 2.5, pts[0][1] - 2.5, 13, 7, DEEP, z - 3, -24 * k)
    taper(p, pts, list(widths), HORN, z)
    # Outer band: sheen on the lit left horn, deep shadow on the right one.
    idx = range(1, 6)
    taper(
        p,
        [shift(i, -0.27 * widths[i]) for i in idx],
        [0.34 * widths[i] for i in idx],
        "2d2f74" if lit else DEEP,
        z + 1,
    )
    # Pale ivory inner face, the rolled underside of the fin.
    idx = range(7)
    taper(
        p,
        [shift(i, 0.2 * widths[i]) for i in idx],
        [0.46 * widths[i] for i in idx],
        "d6c9ad" if lit else "f5ecd6",
        z + 2,
    )
    # Gold leading rim along the outer edge.
    path(
        p,
        [shift(i, -(0.5 * widths[i] - 0.35)) for i in range(len(pts))],
        1.25 if lit else 0.8,
        HONEY if lit else GOLD,
        z + 3,
        hd=True,
    )
    # The right horn's inner edge faces the light.
    if not lit:
        path(p, [shift(i, 0.5 * widths[i] - 0.3) for i in range(7)], 0.5, "fff7e6", z + 3, hd=True)
    # Cartilage folds.
    for i in (2, 3, 4, 5):
        a = shift(i, -0.08 * widths[i])
        b = shift(i, -0.46 * widths[i])
        p.line(a[0], a[1], b[0], b[1], 0.4, "8f6a3a", z + 3, hd=True)


def _eye(p, k, s, droop, brow):
    cx, cy = 32.0 * k, 4.0
    c, sn = math.cos(math.radians(8)), math.sin(math.radians(8))

    def at(u, v):
        # u points away from the face centre; the outer corner sags gently.
        return cx + k * s * (u * c + v * sn), cy + s * (v * c - u * sn)

    a = -8 * k
    path(p, [at(-7.8, 3.4), at(-2.8, 6.6), at(3.6, 6.4), at(8.6, 2.8)], 1.3, brow, 6, hd=True)
    p.glow(cx, cy, 18 * s, 12 * s, "9ff2dc", 7, 0.2, a, hd=True)
    sx, sy = at(0.2, -0.2)
    p.oval(sx, sy, 15.6 * s, 10.6 * s, DEEP, 8, a)
    poly(p, [at(u, v) for u, v in ALMOND], JADE, 9)
    ix, iy = at(-0.9, 0.0)
    p.oval(ix, iy, 5.4 * s, 5.6 * s, "3f9c98", 10, a)
    p.oval(ix, iy - 0.1, 2.9 * s, 4.2 * s, "0b1430", 11, a)
    # Catchlights follow the world light, not the mirror.
    p.dot(ix - 1.1 * s, iy + 0.8 * s, 1.5 * s, "ffffff", 12, hd=True)
    p.dot(ix + 0.9 * s, iy - 1.3 * s, 0.7 * s, "e9fff9", 12, hd=True)
    # Heavy, enchanted upper lid with a gilded lash line.
    lid = ((-7.2, 0.5), (-3.3, 4.3), (2.9, 4.4), (7.2, -0.2), (3.2, droop + 0.3), (-3.0, droop + 0.7))
    poly(p, [at(u, v) for u, v in lid], INK, 13)
    path(
        p,
        [at(-6.8, 0.5), at(-3.0, droop + 0.7), at(3.2, droop + 0.3), at(6.9, -0.2)],
        0.75,
        HONEY,
        14,
        hd=True,
    )
    path(p, [at(-5.8, -0.7), at(-2.8, -3.5), at(2.7, -3.7), at(6.1, -0.8)], 0.55, IVORY, 14, hd=True)


def _mouth(p):
    poly(p, list(UPPER_LIP + LOWER_LIP), DEEP, 7)
    poly(p, list(PALATE), "2e2a5e", 8)
    for x, y0, y1 in RAKERS:
        p.line(x, y0, x, y1, 0.45, "4b4f8f", 9, hd=True)
    path(p, list(LOWER_LIP), 1.3, "f6eedb", 8, hd=True)
    path(p, list(UPPER_LIP), 0.9, HONEY, 9, hd=True)
    # Upturned corners: the smile.
    p.line(-22.0, -10.6, -24.5, -8.4, 0.6, HONEY, 9, hd=True)
    p.line(21.0, -11.2, 23.2, -9.2, 0.55, GOLD, 9, hd=True)
    # Dark nostrils above the mouth, each with a sliver of sheen.
    p.oval(-7.6, -7.0, 2.8, 1.5, DEEP, 8, 22)
    p.oval(7.0, -7.6, 2.5, 1.4, DEEP, 8, -26)
    p.line(-9.2, -5.7, -6.0, -5.4, 0.5, "3b3d88", 8, hd=True)
    p.line(5.6, -6.3, 8.4, -6.6, 0.45, "30326f", 8, hd=True)


def _underside(p):
    poly(p, list(CHIN), IVORY, 6)
    poly(p, list(CHIN_SHADE), IVORY_LO, 6)
    path(p, [(-25.0, -17.6), (-17.2, -16.4), (-9.6, -19.8)], 0.7, IVORY_HI, 7, hd=True)
    for g in GROOVES:
        path(p, list(g), 0.45, "d6c8ac", 7, hd=True)
    # The pale underside just turning at the lower shoulder edges.
    path(p, [(-46.8, -8.6), (-42.0, -13.4), (-33.4, -18.8)], 1.2, "e9dcc0", 4)
    path(p, [(46.4, -9.0), (41.6, -13.8), (33.0, -19.0)], 0.9, "b9ad94", 4)


def _crown(p):
    p.glow(-20, 24, 56, 14, "ffc06a", 9, 0.22, 10, hd=True)
    n = len(CROWN) - 1
    for j in range(n):
        (x, y), (X, Y) = CROWN[j], CROWN[j + 1]
        t = j / (n - 1)
        p.line(x, y - 0.75, X, Y - 0.75, 2.3 - 1.1 * t, HONEY, 10)
        p.line(x, y + 0.1, X, Y + 0.1, 0.75 - 0.35 * t, RIM, 11, hd=True)


def _markings(p):
    path(p, list(CURRENT_L), 0.75, GILT, 9, hd=True)
    path(p, list(CURRENT_R), 0.7, GILT, 9, hd=True)
    for cx, cy, r, k in CURLS:
        _curl(p, cx, cy, r, k, 9)
    i = 0
    for drift in FRECKLES:
        for j, (x, y, d) in enumerate(drift):
            col = SPOT if j == 0 else FLECK
            gem(p, x, y, 0.7 * d, 1.2 * d, col, 9, (i * 37) % 60 - 30, hd=True)
            i += 1
    star(p, 26.5, 12.6, 3.2, 3.2, "fff1cf", 10, hd=True)
    star(p, -43.2, -2.4, 2.8, 2.8, "fff1cf", 10, 12, hd=True)


def _core(p):
    p.glow(0, 12, 46, 34, AQUA, 26, 0.32)
    p.glow(0, 12, 24, 19, "8ff8ec", 27, 0.5)
    for v in VEINS:
        path(p, list(v), 0.5, "6fd9d0", 28, hd=True)
    setting = [(1.08 * x, 12.0 + 1.08 * (y - 12.0)) for x, y in CORE]
    path(p, setting, 1.2, GOLD, 29, closed=True)
    c = (-0.9, 12.9)
    for i in range(8):
        tri(p, c, CORE[i], CORE[(i + 1) % 8], FACETS[i], 30)
    path(p, [setting[6], setting[7], setting[0]], 0.5, RIM, 31, hd=True)
    gem(p, -0.7, 12.6, 4.6, 7.0, "f2fffd", 31)
    p.glow(-1.2, 13.6, 9, 7, "ffffff", 32, 0.55, hd=True)
    sparkle(p, -3.2, 15.6, 6.5, "ffffff", 33, hd=True)


def face(p):
    """Draw the guardian's face at the local origin. z spans 0..33."""
    # Deep water light around the emerging head.
    p.glow(0, 2, 104, 70, "203a86", 0, 0.28)
    p.glow(-22, 18, 70, 30, "ffc06a", 1, 0.16, 12)

    # Silhouette and broad tonal planes.
    poly(p, list(BODY), INK, 3)
    poly(p, list(SHADE), DEEP, 4)
    poly(p, list(LUSTRE), SHEEN, 5)

    _underside(p)
    _mouth(p)
    _eye(p, -1, 1.06, 1.5, "34368a")
    _eye(p, 1, 1.0, 1.1, "262863")
    _markings(p)
    _crown(p)

    _horn(p, -1, HORN_L, HORN_L_W, 14)
    _horn(p, 1, HORN_R, HORN_R_W, 14)

    _core(p)
