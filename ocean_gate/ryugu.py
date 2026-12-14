"""Ryugu: the dark-gold sea dragon guarding the Ocean gate.

carve(g, j, tip) paints a dragon's head in side profile with the _Frame API
from W9/flowerbed.py (g.at, g.cut, g.seam only). The snout bites into one base
corner, a bright flame mane streams back into the other, backlit turquoise
scales cover the throat, and a golden horn rises to an ivory barb at the apex.
No overall triangle is drawn; open water is left between the forms.
"""

import math

_DARK = "1a1206"  # umber ink: mouth, socket, brow, horn rings
_BRONZE = "6b4a12"  # shadowed dark gold
_GOLD = "b8861b"  # dark gold skull
_BRIGHT = "f2c14e"  # gilded ridges
_PLUM = "2a1838"  # deep shadow under the mane
_DEEP = "0b4f5c"  # deep teal neck
_TURQ = "2fd4c8"  # backlit scales
_AQUA = "9ff7ea"  # back-light rims
_RED = "e8452c"  # flame mane
_ORANGE = "ff9a3c"  # flame mane, lit
_IVORY = "fff3d1"  # barb, teeth, eye


def _lerp(p, q, f):
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)


def _mane(g, P, j):
    """Four flame locks streaming from the nape to the far corner."""
    ends = (0.56, 0.40, 0.24, 0.07)
    for i in range(4):
        lift = (((j * 3 + i * 2) % 5) - 2) * 0.012
        a = P(-0.1, 0.46 - 0.09 * i)
        b = P(-0.3, 0.40 - 0.09 * i)
        end = P(-0.97 + 0.01 * i, ends[i] + lift)
        lit = i % 2 == 0
        g.cut(a, b, end, _RED if lit else _ORANGE, 2)
        g.seam(_lerp(a, b, 0.5), _lerp(_lerp(a, b, 0.5), end, 0.9), 0.85, _ORANGE if lit else _IVORY, 3)
    if j % 2:
        g.seam(P(-0.22, 0.36), P(-0.9, 0.48), 0.6, _BRIGHT, 3, hd=True)


def _scales(g, P, j):
    """Backlit turquoise scales hanging on the throat."""
    shift = ((j * 5) % 3 - 1) * 0.02
    for x, t in ((-0.32, 0.21), (-0.08, 0.19), (-0.44, 0.12), (-0.2, 0.11), (-0.3, 0.035)):
        x += shift
        g.cut(P(x - 0.12, t + 0.035), P(x + 0.12, t + 0.035), P(x, t - 0.045), _TURQ, 4)
    g.seam(P(-0.46 + shift, 0.248), P(0.04 + shift, 0.228), 0.5, _AQUA, 5)
    g.seam(P(-0.58 + shift, 0.158), P(-0.06 + shift, 0.148), 0.5, _AQUA, 5)
    g.seam(P(-0.44 + shift, 0.073), P(-0.16 + shift, 0.073), 0.45, _AQUA, 5, hd=True)


def _head(g, P, j, tip):
    gape = (j % 3) * 0.012
    crown = P(0.05, 0.55)
    brow = P(0.55, 0.47)
    snout = P(0.97, 0.2)
    lip = P(0.9, 0.13)
    hinge = P(0.15, 0.12)
    nape = P(-0.2, 0.3)

    # Skull in dark gold planes.
    g.cut(nape, crown, brow, _GOLD, 3)
    g.cut(nape, brow, hinge, _BRONZE, 3)
    g.cut(brow, snout, hinge, _GOLD, 3)
    g.cut(snout, lip, hinge, _BRONZE, 3)

    # Teal gill frill flaring back over the mane.
    frill = P(-0.64, 0.31 + ((j * 3) % 4) * 0.01)
    g.cut(P(-0.1, 0.28), P(0.08, 0.2), frill, _TURQ, 4)
    g.seam(P(-0.02, 0.255), frill, 0.5, _AQUA, 5)

    # Open mouth, lower jaw and fangs.
    g.cut(P(0.2, 0.115), P(0.93, 0.13), P(0.88, 0.055 - gape), _DARK, 4)
    g.cut(P(0.1, 0.035), P(0.92, 0.015), P(0.4, 0.095 - gape), _GOLD, 4)
    g.seam(P(0.15, 0.03), P(0.88, 0.02), 0.7, _BRIGHT, 5)
    g.cut(P(0.55, 0.125), P(0.66, 0.126), P(0.6, 0.082 - gape), _IVORY, 5)
    g.cut(P(0.76, 0.06 - gape), P(0.84, 0.058 - gape), P(0.8, 0.11), _IVORY, 5)

    # Gilded ridge down the snout, nostril and a curling whisker.
    g.seam(P(0.15, 0.52), P(0.9, 0.22), 0.9, _BRIGHT, 5)
    g.cut(P(0.76, 0.25), P(0.9, 0.24), P(0.82, 0.2), _DARK, 6)
    g.seam(P(0.75, 0.16), P(0.98, 0.36 + (j % 2) * 0.04), 0.6, _IVORY, 6)

    # Fierce slanted eye under a heavy brow.
    g.cut(P(0.2, 0.43), P(0.66, 0.39), P(0.42, 0.33), _DARK, 5)
    g.cut(P(0.28, 0.418), P(0.6, 0.392), P(0.42, 0.352), _IVORY, 6)
    g.seam(P(0.45, 0.405), P(0.47, 0.36), 0.55, _RED, 7)
    g.seam(P(0.05, 0.47), P(0.62, 0.395), 1.4, _DARK, 6)
    g.seam(P(0.02, 0.5), P(0.45, 0.45), 0.6, tip, 7)


def carve(g, j, tip):
    j = int(j)
    k = -1 if j % 4 == 3 else 1
    sway = math.sin(j * 1.7) * 0.01

    def P(x, t):
        return g.at(k * x, t + sway * t * (1 - t))

    # Deep teal neck descending to the base, rimmed by back-light.
    g.cut(P(-0.45, 0.0), P(0.25, 0.0), P(-0.15, 0.36), _DEEP, 1)
    g.cut(P(-0.5, 0.0), P(-0.05, 0.0), P(-0.35, 0.2), _PLUM, 1)
    _mane(g, P, j)
    g.seam(P(-0.47, 0.02), P(-0.17, 0.36), 0.7, _AQUA, 3)
    _scales(g, P, j)
    _head(g, P, j, tip)
    _horns(g, P, j, tip)


def _horns(g, P, j, tip):
    """A swept-back spike and the tall horn ending in the ivory barb at the apex."""
    lean = ((j * 7) % 3 - 1) * 0.05
    spike = P(-0.78, 0.66 + (j % 2) * 0.03)
    g.cut(P(-0.27, 0.44), P(-0.04, 0.5), spike, _BRONZE, 3)
    g.seam(P(-0.3, 0.5), spike, 0.55, _BRIGHT, 4)
    # The great horn: lit and shadow planes, ringed, capped by the barb.
    peak = P(lean * 0.2, 0.975)
    g.cut(P(-0.17, 0.5), P(0.22, 0.52), peak, _BRIGHT, 4)
    g.cut(P(0.04, 0.51), P(0.22, 0.52), peak, _BRONZE, 5)
    g.seam(P(-0.13 + lean, 0.6), P(0.17 + lean, 0.6), 0.45, _DARK, 6)
    g.seam(P(-0.1 + lean, 0.69), P(0.14 + lean, 0.69), 0.4, _DARK, 6)
    g.cut(P(0.0, 0.99), P(-0.26 + lean, 0.8), P(0.2 + lean, 0.8), _IVORY, 6)
    g.seam(P(lean * 0.5, 0.77), P(0.0, 0.995), 1.0, tip, 7)
