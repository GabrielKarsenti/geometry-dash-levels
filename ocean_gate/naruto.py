"""Naruto reef: a solid, low tide-pool island for the foot of a gate.

Local origin (0, 0) is the mouth of the gate. The solid centre (x -20..20)
has its top edge exactly at y=0; only the flanks (|x| > 34) rise above it,
up to y=15. Bounds x -60..61, y +15..-53. Relative z 0..16.

One light source from +x: the right outer edges, the far (left) wall of each
notch and the right side of the tide pool are the only lit strokes. Tiers
below the main mass step darker and toward the background so the base
ghosts into the deep. Object budget (upper bound, ~2 per triangle):
base 62, style 0 -> 71, style 1 -> 74.
"""

import itertools

from vectors import bezier

from .atelier import poly

OCEAN = {
    "deep": "0b1828",
    "mid": "101f35",
    "rock": "1c2449",
    "facet": "1d3350",
    "shade": "141a38",
    "notch": "0c1129",
    "ink": "060a16",
    "lit": "a6e8cf",
    "pool": "0f3b4c",
    "glint": "cff5e4",
    "dormant": "1a1f4d",
}

SUNSET = {
    "deep": "1f1424",
    "mid": "2a1a2c",
    "rock": "3b2330",
    "facet": "4d2c2f",
    "shade": "2e1b29",
    "notch": "1c0f1a",
    "ink": "130a12",
    "lit": "ffb768",
    "pool": "5c3136",
    "glint": "ffd889",
    "dormant": "221c46",
}

OAK_LIT = "a8432c"
OAK_DARK = "7e2c22"

# Stepped tiers, back to front. Every tier overlaps the one above it.
DEEP = [(-40, -31), (38, -33), (30, -46), (6, -52.6), (-26, -49)]
MID = [(-53, -18), (51, -20), (44, -34), (4, -41), (-40, -35)]
LEFT = [(-29, -1), (-35.2, -1), (-38.5, 3), (-47, 2), (-52, -5), (-59.3, -10), (-56, -22), (-29, -25)]
RIGHT = [(29, -1), (35.2, -1), (38.5, 6), (53, 8), (60, -4), (57, -17), (44, -26), (29, -24)]

# Ink rims along the top silhouette (flanks only; the centre rim is a flat rule).
RIM_LEFT = [(-35.5, 0), (-38.5, 3), (-47, 2), (-52, -5), (-59.3, -10)]
RIM_RIGHT = [(35.5, 0), (38.5, 6), (53, 8), (60, -4)]

# Notches in the face; the lit stroke is the far wall that faces +x.
NOTCHES = [
    ([(8, -5), (17, -7), (12, -14)], (8.5, -5.8), (11.6, -13.2)),
    ([(-22, -9), (-13, -10), (-19, -17)], (-21.6, -9.8), (-19.3, -16.2)),
]

# Dormant plant, tucked shut on the left ledge.
BLADES = [
    [(-47, 1.2), (-45, 1.6), (-53, 7)],
    [(-45, 1.5), (-42.5, 1.8), (-49, 11)],
    [(-43, 1.8), (-40.5, 2.0), (-41, 13)],
    [(-41.5, 2.0), (-39, 2.4), (-35.5, 9.5)],
]

# Sea oak fronds on the far right ledge: (points, lit side).
FRONDS = [
    ([(55.3, 4.6), (55.0, 6.2), (59.6, 7.6)], True),
    ([(54.9, 6.0), (54.8, 7.6), (50.8, 9.6)], False),
    ([(55.9, 8.4), (55.9, 10.0), (60.2, 12.0)], True),
    ([(56.9, 10.9), (56.8, 12.4), (53.2, 14.2)], False),
]


def _chain(p, pts, w, c, z):
    for (x, y), (u, v) in itertools.pairwise(pts):
        p.line(x, y, u, v, w, c, z)


def reef(p, warm, style):
    k = SUNSET if warm else OCEAN

    # Ghosting tiers toward the deep.
    poly(p, DEEP, k["deep"], 0)
    poly(p, MID, k["mid"], 2)

    # Main mass: flat-topped core (top edge exactly y=0) and stepped flanks.
    p.rect(0, -12, 71, 24, k["rock"], 4)
    poly(p, LEFT, k["rock"], 4)
    poly(p, RIGHT, k["rock"], 4)

    # Woodblock planes: shadowed lower left, cooler/warmer plane toward the light.
    poly(p, [(-35.5, -9), (-35.5, -24), (2, -24)], k["shade"], 5)
    poly(p, [(35.2, -1), (52, 7), (45, -14)], k["facet"], 5)

    # Tide pool cupped in the right ledge, catching light at its right side.
    poly(p, [(41, 6.0), (50, 7.2), (48.5, 4.0), (42.5, 3.6)], k["pool"], 6)

    # Notches.
    for tri, a, b in NOTCHES:
        poly(p, tri, k["notch"], 6)
        p.line(a[0], a[1], b[0], b[1], 0.8, k["lit"], 8)

    # Ink outline of the top silhouette.
    p.line(-35.5, -0.7, 35.5, -0.7, 1.3, k["ink"], 7)
    _chain(p, RIM_LEFT, 1.2, k["ink"], 7)
    _chain(p, RIM_RIGHT, 1.2, k["ink"], 7)

    # Hot light on the right edge only.
    p.line(20, -1.8, 34, -1.8, 0.9, k["lit"], 8)
    p.line(52.8, 6.2, 58.0, -2.7, 1.0, k["lit"], 8)
    p.line(46, 5.5, 49.3, 6.25, 0.8, k["glint"], 8)

    if style == 0:
        for blade in BLADES:
            poly(p, blade, k["dormant"], 9)
        p.line(-41, 13, -38.3, 11.6, 0.9, k["dormant"], 9)
    else:
        stalk = bezier((55, 4), (53.5, 8), (58.5, 10), (56.5, 14.6), 4)
        for (x, y), (u, v), w in zip(stalk, stalk[1:], (1.8, 1.5, 1.2, 0.9)):
            p.line(x, y, u, v, w, OAK_DARK, 10)
        for frond, lit in FRONDS:
            poly(p, frond, OAK_LIT if lit else OAK_DARK, 9 if lit else 10)
