"""Ocean gate settings for native orbs and portals. Drop-in for fittings.pearl / aperture.

The pearl stays behind the native orb at z 0..10 relative. Nothing is
drawn over the native icon, nothing else is round and bright enough to read as
another orb, and the native dashed ring keeps a dark window behind it.
"""

from itertools import pairwise
from math import atan2, cos, hypot, radians, sin

from render_plan import ORBS
from vectors import polar

from .atelier import streak
from .pier import GOLDS, INK, MAT

NACRE = "b9c2d6"
NACRE_LO = "6f7c94"
MEMORY = 3027
DASH = (1704, 1751)


def on_ellipse(a_axis, b_axis, a):
    return a_axis * cos(radians(a)), b_axis * sin(radians(a))


def sweep(p, a_axis, b_axis, a0, a1, n, w0, w1, c, z, hd=None):
    """A brush stroke along an ellipse: full in the middle, fine at both tips.

    Neighbouring strokes overlap so the chain reads as one crescent. The tip
    strokes are detail; the middle ones carry the shape in low detail.
    """
    pts = [on_ellipse(a_axis, b_axis, a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    for k, ((x, y), (X, Y)) in enumerate(pairwise(pts)):
        e = abs((k + 0.5) / n - 0.5) * 2
        gx, gy = (X - x) * 0.18, (Y - y) * 0.18
        if k > 0:
            x, y = x - gx, y - gy
        if k < n - 1:
            X, Y = X + gx, Y + gy
        streak(p, x, y, X, Y, w0 + (w1 - w0) * e, c, z, hd=True if hd or e > 0.5 else None)


def curl(p, a_axis, b_axis, a, e, rc, c, z, n=3, turn=250):
    """Curl the tip of a stroke outward, like the lip of a breaking wave."""
    x, y = on_ellipse(a_axis, b_axis, a)
    tx, ty = -a_axis * sin(radians(a)) * e, b_axis * cos(radians(a)) * e
    d = hypot(tx, ty) or 1
    tx, ty = tx / d, ty / d
    nx, ny = cos(radians(a)) / a_axis, sin(radians(a)) / b_axis
    d = hypot(nx, ny) or 1
    nx, ny = nx / d, ny / d
    cx, cy = x + nx * rc, y + ny * rc
    f0 = atan2(-ny, -nx)
    sg = 1 if -sin(f0) * tx + cos(f0) * ty > 0 else -1
    pts = [
        (cx + rc * cos(f0 + sg * radians(turn) * k / n), cy + rc * sin(f0 + sg * radians(turn) * k / n))
        for k in range(n + 1)
    ]
    for k, ((u, v), (U, V)) in enumerate(pairwise(pts)):
        streak(p, u, v, U, V, 1.5 - 0.7 * k / max(1, n - 1), c, z, hd=True)


def pearl(p, i, b, o):
    """Mother-of-pearl lip outside the native dashes, held by two gold prongs."""
    if i == MEMORY:
        # Spare and neutral, the same at every decision.
        body, line = MAT["memory"]
        p.dot(0, 0, 44, body, 0)
        p.dot(0, 0, 42, line, 1)
        p.dot(0, 0, 40, body, 2)
        return
    c = ORBS[i]
    dash = i in DASH
    r = 20 if dash else 18.5
    # Shell valves sit beside the orb, across any arrow rather than on it.
    a0 = (90 if dash else 0) - o.get(6, 0)
    p.glow(0, 0, 3.4 * r, 3.4 * r, c, 0, 0.24, hd=True)
    p.dot(0, 0, 2 * r + 9, INK, 1)
    p.dot(0, 0, 2 * r + 6.4, NACRE_LO, 2)
    p.dot(0, 0, 2 * r + 4.4, INK, 3)
    rr = r + 6.6
    for s in (0, 180):
        sweep(p, rr, rr, a0 + s - 40, a0 + s + 40, 3, 2.6, 1.2, NACRE, 5)
    for s in (90, 270):
        x, y = polar(r + 4.4, a0 + s)
        p.rect(x, y, 3.6, 1.5, GOLDS[2], 6, a0 + s, hd=True)


def filigree(p,w,h,side):
    """Curled wave tips sit on the same ellipse as the brass comb."""
    a=90*side
    sweep(p,w+2.4,h+2.4,a-34,a+34,5,1.64,1.09,GOLDS[2],6,hd=True)
    for e in (-1,1):
        curl(p,w+2.4,h+2.4,a+e*34,e,2.16,GOLDS[2],7,n=4)


