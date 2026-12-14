"""Iwato: a white egret standing on the jetty before a gate.

A still, solid woodblock bird used as a quiet guide to safety. It never moves
toward the player; the caller controls placement and animation.

heron(p, warm, pose)
    Side view facing +x. The foot is at the local origin (0, 0).
    Local bounds x -19..+20, y 0..48, relative z 0..13.
    pose 0: standing, head raised, strong S neck.
    pose 1: slightly bowed, grooming the breast.
    warm=True  -> sunset: hot edge warm apricot gold.
    warm=False -> ocean / moon: hot edge cool pale mint.

Flat opaque colours only. One lit edge (back and rear of neck), ink on the
shadow side (belly, breast and throat). Budget: 55 objects per pose at most
(polygons counted at 2 objects per triangle).
"""

import itertools
import math

from vectors import bezier

from .atelier import poly

_WARM = {
    "body": "efe4cc",
    "wing": "f7efdc",
    "shade": "8d8a92",
    "hot": "ffc56e",
    "ink": "131823",
    "crown": "9a6440",
    "bill": "c79a3c",
    "leg": "1d2029",
    "far": "3a3d48",
    "eye": "06080c",
}

_COOL = {
    "body": "dde6e3",
    "wing": "eef4f0",
    "shade": "7b8791",
    "hot": "d6fbe6",
    "ink": "0c1420",
    "crown": "8b6243",
    "bill": "a8935a",
    "leg": "1d2029",
    "far": "3a3d48",
    "eye": "06080c",
}

# Body: one convex five-sided egg (3 triangles), tail point at the back.
_BODY = [(5.0, 24.0), (-3.0, 28.5), (-18.0, 18.6), (-6.0, 14.5), (5.2, 20.5)]
# Folded wing with its primaries crossing past the tail (2 triangles).
_WING = [(3.0, 25.5), (-4.0, 28.2), (-18.6, 17.0), (-5.0, 19.5)]
# Grey shadow under the wing, visible only below the wing edge (1 triangle).
_SHADE = [(3.0, 22.5), (-16.0, 18.3), (-4.5, 16.2)]

_NECK_W = [3.6, 3.1, 2.7, 2.5, 2.6]

# Per pose: neck bezier controls, head quad, bill tri, crown tri, eye stroke.
_POSES = (
    {
        "neck": ((3.5, 24.0), (14.0, 27.0), (-4.0, 37.0), (9.0, 42.5)),
        "head": [(7.0, 42.2), (8.8, 45.4), (12.8, 44.0), (11.6, 41.4)],
        "bill": [(12.4, 44.1), (12.0, 42.0), (19.6, 42.6)],
        "crown": [(7.8, 44.2), (8.9, 46.0), (11.6, 44.9)],
        "eye": (10.6, 43.4, 11.5, 43.1, 0.6),
    },
    {
        "neck": ((3.5, 24.0), (13.0, 26.0), (-1.0, 38.0), (11.0, 37.0)),
        "head": [(9.6, 38.6), (12.4, 39.2), (14.2, 37.0), (11.6, 35.3)],
        "bill": [(14.0, 36.6), (12.6, 35.4), (8.8, 28.4)],
        "crown": [(9.7, 38.3), (10.9, 40.1), (13.3, 39.0)],
        "eye": (12.2, 37.6, 13.0, 37.2, 0.55),
    },
)


def _rib(pts, widths, inset=0.0):
    """Left (back, lit) and right (front, shadow) offsets of a centre line."""
    left = []
    right = []
    last = len(pts) - 1
    for i, (x, y) in enumerate(pts):
        u, v = pts[max(i - 1, 0)]
        X, Y = pts[min(i + 1, last)]
        dx, dy = X - u, Y - v
        h = (widths[i] * 0.5 - inset) / max(0.01, math.hypot(dx, dy))
        left.append((x - dy * h, y + dx * h))
        right.append((x + dy * h, y - dx * h))
    return left, right


def _stroke(p, pts, w, c, z):
    for (x, y), (X, Y) in itertools.pairwise(pts):
        p.line(x, y, X, Y, w, c, z)


def heron(p, warm, pose):
    k = _WARM if warm else _COOL
    q = _POSES[1 if pose else 0]

    # Legs: far leg slightly greyer, heel joints bending back (6 objects).
    p.line(-4.0, 0.6, -4.6, 10.2, 0.85, k["far"], 1)
    p.line(-4.6, 10.2, -3.0, 17.0, 1.2, k["far"], 1)
    p.line(-5.4, 0.35, -0.9, 0.35, 0.7, k["far"], 1)
    p.line(0.0, 0.6, -2.2, 10.0, 0.9, k["leg"], 2)
    p.line(-2.2, 10.0, -0.5, 17.5, 1.3, k["leg"], 2)
    p.line(-1.6, 0.35, 3.6, 0.35, 0.7, k["leg"], 2)

    # Body, grey under-wing shadow, folded wing (6 + 2 + 4 objects).
    poly(p, _BODY, k["body"], 3)
    poly(p, _SHADE, k["shade"], 4)
    poly(p, _WING, k["wing"], 5)

    # Strong S neck as one ribbon polygon, 5 knots -> 8 triangles (16 objects).
    spine = bezier(*q["neck"], n=4)
    left, right = _rib(spine, _NECK_W)
    poly(p, left + right[::-1], k["body"], 6)

    # Head, russet crown (4 + 2 objects).
    poly(p, q["head"], k["body"], 7)
    poly(p, q["crown"], k["crown"], 8)

    # Ink on the shadow side: tail underside, belly, breast, throat (6 objects).
    _, front = _rib(spine, _NECK_W, 0.35)
    _stroke(p, [_BODY[2], _BODY[3], _BODY[4]], 0.8, k["ink"], 10)
    _stroke(p, [_BODY[4], *front[1:]], 0.8, k["ink"], 10)

    # Bill above the ink so it reads against the breast when grooming (2 objects).
    poly(p, q["bill"], k["bill"], 11)

    # One hot edge: along the back and the rear of the neck (6 objects).
    back, _ = _rib(spine, _NECK_W, 0.35)
    _stroke(p, [(-17.6, 18.8), (-3.0, 28.2), (2.4, 25.4)], 0.8, k["hot"], 12)
    _stroke(p, back, 0.75, k["hot"], 12)

    # Eye: a tiny angular slit, not a dot (1 object).
    ex, ey, eX, eY, ew = q["eye"]
    p.line(ex, ey, eX, eY, ew, k["eye"], 13)
