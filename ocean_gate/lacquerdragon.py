"""Lacquer detail for the waking sea dragon: inked scales, a ridge glint, an eye gleam.

Written for the stage package beside ascent.py, and drawn inside its joint
space. ``fr`` is ``tidewyrm.frames()``: 113 tuples ``(x, y, tx, ty, nx, ny, w)``
from nape (0) to tail tip (112); t points to the tail, n to the back, w is the
full body width, all in tidewyrm local units (y up). ascent.py draws joint k
for the half-open frame span ``i = ROOTS[k] .. j = ROOTS[k + 1]`` inside
``p.place(g=flex)`` of plane(z=-303, scale=0.84, layer=17), so p.s is 0.84
and relative z here is added to about -303.

scale_light(p, fr, i, j): call inside that joint's flex place, after art.body.
whisker(p): call inside the first joint's flex place (k == 0), with the head.
Only new groups, prefixed "lqd |", receive triggers. Every trigger fires
before beat 114.
"""

import itertools
from math import atan2, cos, degrees, hypot, radians, sin

from vectors import bezier

from .atelier import pivot, sparkle, streak, taper

# Copy of ascent.ROOTS (not imported, to avoid a circular import).
ROOTS = (0, 15, 30, 43, 56, 69, 82, 97, 112)

# Melodic accents already used for the dragon's eye flare in ascent.breathe.
PHRASES = (104.12, 107.94, 111.46)
LAG = 0.17  # beats per joint: the light runs nape to tail in about 1.2 beats

INK = "1b1726"
GILT = "d8b26a"
GLINT = "fff1c8"
FLECK = "fff6dc"
WARM = "ffc36a"
IVORY = "e9d6a0"
BEAD = "d9c08c"
SPECULAR = "fffbe8"


def _side(fr, n, off):
    x, y, _, _, nx, ny, w = fr[n]
    return x + nx * off * w / 2, y + ny * off * w / 2


def _joint(i):
    k = 0
    for idx, root in enumerate(ROOTS[:-1]):
        if root <= i:
            k = idx
    return k


def _rim(cx, cy, r, theta, span, steps):
    """Points on the tail-facing rim of a scale centred at (cx, cy)."""
    out = []
    for s in range(steps + 1):
        a = radians(theta - span + 2 * span * s / steps)
        out.append((cx + r * cos(a), cy + r * sin(a)))
    return out


def _chain(p, pts, w, c, z, **kw):
    for (a, b), (u, v) in itertools.pairwise(pts):
        p.line(a, b, u, v, w, c, z, **kw)


def _scale(p, fr, n, off, r, glint):
    """One engraved scale: ink rim, gilt inner rim, a keel tick, and a fleck for the glint."""
    _x, _y, tx, ty, *_ = fr[n]
    cx, cy = _side(fr, n, off)
    theta = degrees(atan2(ty, tx))
    _chain(p, _rim(cx, cy, r, theta, 72, 5), 0.55, INK, 24, hd=True)
    _chain(p, _rim(cx, cy, r * 0.68, theta, 52, 4), 0.4, GILT, 25, hd=True)
    p.line(
        cx + tx * r * 0.12,
        cy + ty * r * 0.12,
        cx + tx * r * 0.46,
        cy + ty * r * 0.46,
        0.35,
        INK,
        24,
        hd=True,
    )
    with p.place(g=glint, hd=True):
        (a, b), (u, v) = _rim(cx, cy, r * 0.97, theta, 26, 1)
        streak(p, a, b, u, v, 0.62, FLECK, 30)


def scale_light(p, fr, i, j):
    """A few inked scales and a staggered gold glint along this joint's dorsal ridge."""
    k = _joint(i)
    glint = p.group(f"lqd | ridge glint {k}")
    p.alpha(100, glint, 0)
    peak = 0.95 - 0.04 * k
    for b in PHRASES:
        t = b + 0.12 + LAG * k
        p.alpha(t, glint, peak, 0.16)
        p.alpha(t + 0.16, glint, 0, 0.62)

    # Scales: none on the neck (the mane covers it) or the thin tail.
    if 1 <= k <= 6:
        c = (i + j) // 2
        w = fr[c][6]
        if w >= 16:
            r = 0.11 * w
            for n, off in ((c - 1, 0.56), (c + 1, 0.56), (c, 0.3)):
                _scale(p, fr, n, off, r, glint)
        else:
            _scale(p, fr, c, 0.5, 2.0, glint)

    # The ridge streak lies on the existing gold band (offset 0.74..0.8).
    first = max(i, 11) if k == 0 else i
    last = min(j, len(fr) - 1)
    ridge = [_side(fr, n, 0.78) for n in range(first, last + 1)]
    if len(ridge) < 2:
        return
    m = len(ridge) - 1
    mid = fr[(first + last) // 2][6]
    top = min(1.4, 0.05 * mid + 0.3)
    widths = [0.35 + top * max(0.0, sin(3.14159 * q / m)) ** 0.8 for q in range(m + 1)]
    with p.place(g=glint, hd=True):
        for a in range(0, m, 7):
            q = ridge[a : a + 8]
            if len(q) < 3 and a:
                continue
            (x0, y0), (x1, y1) = q[0], q[-1]
            L = hypot(x1 - x0, y1 - y0)
            p.glow(
                (x0 + x1) / 2,
                (y0 + y1) / 2,
                L * 1.1,
                max(4, 0.3 * mid),
                WARM,
                27,
                0.14,
                degrees(atan2(y1 - y0, x1 - x0)),
            )
        taper(p, ridge, widths, GLINT, 29)
        sx, sy = ridge[round(0.35 * m)]
        sparkle(p, sx, sy, 3 + 0.06 * mid, FLECK, 31)


def whisker(p):
    """An eye gleam and one fine brow filament on the head (first joint)."""
    gleam = p.group("lqd | eye gleam")
    p.alpha(100, gleam, 0.6)
    for b in PHRASES:
        p.alpha(b - 0.06, gleam, 1, 0.2)
        p.alpha(b + 0.3, gleam, 0.6, 0.9)
    with p.place(g=gleam, hd=True):
        # Inside the iris (centre 160.5, 61.4; radii 3.4 x 2.5), either side of the slit pupil.
        p.dot(158.7, 63.0, 1.25, SPECULAR, 36)
        p.dot(162.6, 60.2, 0.55, FLECK, 36)

    # A long eyebrow hair from the tip of the gilded brow, rising over the open
    # water above the muzzle (well clear of the antlers and the barbel loop).
    root = (171.2, 66.4)
    axis = pivot(p, *root)
    fil = p.group("lqd | brow filament")
    for b, deg, n in ((103.91, -7, 1.4), (105.26, 11, 1.6), (107.05, -8, 1.5), (109.86, 4, 1.8)):
        p.rotate(b, fil, axis, deg, n, ease=1)
    with p.place(g=fil, hd=True):
        hair = bezier(root, (178.5, 71.5), (179, 79.5), (170.5, 84.5), 9)
        taper(p, hair, [0.85, 0.22], IVORY, 37)
        p.dot(*root, 1.3, BEAD, 38)
