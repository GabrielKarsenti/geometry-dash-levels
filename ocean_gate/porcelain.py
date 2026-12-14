"""Freestanding jade platforms, anchored to the actual playable faces.

Everything here is art. There is no new floor, passable block or movement.
The underside has a gilt lotus keel. The exact solid volume of a taller
wall is indicated by translucent glass with a narrow perimeter.
"""

from math import ceil

import numpy as np

from canvas import mix
from layout import X
from vectors import gem

from .atelier import mist, simulation, streak
from .pier import biome

JET = "030f20"
LEAF = "dda551"
GILT = "ffcf75"
SURF = "baffeb"
# Deep lacquer, glancing light in the gold
GLAZE = {
    "opening": ("093239", "dba354"),
    "harbor": ("083844", "eda64d"),
    "koi": ("102e47", "ecb96e"),
    "dive": ("053142", "9fdbca"),
    "memory": ("0d243e", "d7a354"),
    "manta": ("043836", "ffd269"),
    "glass": ("0b294a", "a4e2ec"),
    "furnace": ("242039", "ffa458"),
    "whale": ("062f47", "acddce"),
    "bay": ("0d383e", "faac56"),
    "ship": ("19283a", "ffd278"),
}


def marquetry(p, w, d, s, field, gold, hero):
    """Single asymmetrical seigaiha crest. Horizontal cuts are shared."""
    # origin at the bottom of the lacquer, s points at the running edge.
    a = min((d - 4.25) * 0.86, w * 0.158)
    if a < 3.35 or w < 29:
        gem(p, 0, s * (d - 3.2) * 0.47, w * 0.42, 1.7, gold, 9)
        return
    # The tall, central wave is partly in front of its smaller neighbors.
    # The little wings extend into the open area behind the brass corners.
    size = 0.90 * a
    n = 1 if w > 4.6 * a else 0
    if n:
        for j in (-1, 1):
            for i, r in enumerate([0.74, 0.65, 0.49, 0.4] if hero else [0.67, 0.55]):
                p.oval(
                    j * size * 1.31,
                    0,
                    2 * size * r,
                    2 * size * r,
                    gold if i % 2 == 0 else field,
                    4 + i,
                    hd=i > 1,
                )
            if w > 6 * a:
                streak(
                    p,
                    j * 2.06 * size,
                    s * 1.1,
                    j * min(w * 0.39, size * 3.49),
                    s * 0.74,
                    1.45,
                    gold,
                    4,
                    hd=True,
                )
    for i, r in enumerate(
        [1, 0.922, 0.728, 0.642, 0.45, 0.372, 0.184, 0.12]
        if hero
        else [1, 0.89, 0.662, 0.54, 0.323, 0.215]
    ):
        p.dot(0, 0, 2 * size * r, gold if i % 2 == 0 else field, 8 + i, hd=i > 3)
    # A pair of nested, shallow bows closes the lower half of the fans.
    # The small lobes of the side waves remain as scalloped tips.
    wide = min(w - 2, 4.53 * size)
    p.shape(3628, 0, -s * size * 0.56, wide, -s * size * 1.12, gold, 16)
    p.shape(3628, 0, -s * size * 0.51, wide * 0.969, -s * size * 1.02, field, 17)
    p.rect(0, 0, w - 1, 0.88, gold, 19)
    p.rect(0, -s * 1.84, min(w * 0.21, 20), 0.86, p.lights["lacquer"], 19, hd=True)
    gem(p, 0, -s * 0.23 * size, size * 1.39, 0.19 * size, mix(gold, "75431a", 0.46), 20, hd=True)


def runway(p, w, d, s, b, *, both=False, light=False, simple=False):
    """Local origin is the touch surface. All heavy paint lies behind it."""
    field, gold = GLAZE[biome(b)]
    heavy = 80 < b < 96 or b < 6 or 160 < b < 176
    # A crest marks a destination. Keep short ledges and strings of
    # connected platforms light, especially around route memorization.
    feature = (heavy and w > 78) or (
        w > 111 and int(b * 0.5) % 3 == 1 and not (63 < b < 81 or 140 < b < 156)
    )
    y = -s * d
    # Decorative lower crest shares the center of the body, never the halo.
    p.rect(0, y * 0.5, w, d, JET)
    p.rect(0, y * 0.5, w - 1.14, d - 1.27, field, 1)
    if not both:
        with p.place(0, y + s * 1.05, z=2):
            if not simple and feature and d >= 12:
                marquetry(p, w - 1.6, d - 1, s, field, gold, heavy)
            else:
                p.rect(0, 0, w - 0.9, 0.87, gold, 3)
    else:
        if d > 13:
            gem(p, 0, 0.5 * y, min(0.33 * w, 42), 1.11, gold, 3, hd=True)
            gem(p, 0, 0.5 * y, min(w * 0.13, 13), min(5, d * 0.28), field, 4, hd=True)
            gem(p, 0, 0.5 * y, min(w * 0.065, 6.2), min(3.4, d * 0.21), gold, 5, hd=True)
    # Little folded corner guards. Everything fits inside the play width.
    if w >= 64 and not simple and (heavy or w > 110):
        v = min(6.4, 0.30 * d, w * 0.076)
        for sign in (-1, 1):
            x = (w * 0.5 - 1.2 - 0.5 * v) * sign
            p.shape(693, x, -s * (3.42 + v * 0.5), sign * v, -s * v, p.lights["leaf"], 23)
            if v > 3.7:
                p.shape(
                    693, x, -s * (3.42 + v * 0.47), sign * 0.48 * v, -s * 0.48 * v, field, 24, hd=True
                )
    for sign in [s, -s] if both else [s]:
        lead = 0 if sign == s else y
        c = SURF if sign > 0 else "f2dcff"
        t = 2.6 if d > 15 else min(2.25, d * 0.21)
        # The actual physical edge gets a continuous luminous trace.
        p.rect(0, lead - sign * 0.56 * t, w, 1.12 * t, p.lights["jade"] if sign > 0 else "b191e3", 26)
        p.rect(0, lead - sign * t * 0.23, w, 0.47 * t, c, 27)
        if not simple:
            p.rect(0, lead - sign * t * 1.3, w - 0.72, 0.67, "112c39", 26, hd=True)
            gem(p, 0, lead - sign * t * 0.57, w * 0.73, t * 0.78, p.lights["crest"], 28, hd=True)
            p.glow(0, lead, w * 1.32, 18, "49e2ba" if sign > 0 else "b392ff", 28, 0.28, hd=True)
        if light and w > 65:
            p.rect(0, lead - sign * t * 0.68, w - 0.3, 0.74, p.lights["cold"], 27, hd=True)


def face(p, w, h, u, b, j, span=False):
    """One lacquered edge for a wall, two for free ledges."""
    d = min(22.3 if w > 92 else 17.6, h, 9.6 + w * 0.10)
    if 80 < b < 96 and w > 110:
        d = min(22.65, h)
    both = span and h <= 35
    if both or h - d < 2.8:
        d = h
    # Never erase a solid's physical ends. Expose them as clear, softly
    # edged glass where a tall support used to obliterate the background.
    p.rect(0, 0, w, h, ("07435b", 0.044) if d < h else JET, 0, hd=False)
    if d < h:
        tip = u * h * 0.5
        v = (h - d) / 2
        for sign in (-1, 1):
            p.rect(sign * (w * 0.5 - 0.51), -0.5 * u * d, 1.02, h - d, ("559dbb", 0.121), 1)
            fall = min(28.0, 2 * v)
            mist(
                p,
                sign * (w * 0.5 - 0.57),
                tip - u * (d + fall * 0.5),
                1.21,
                -u * fall,
                ("aed0df", 0.61),
                2,
                hd=True,
            )
    with p.place(0, u * h * 0.5, z=3):
        runway(p, w, d, u, b, both=both, light=True)
    if span and not both:
        with p.place(0, -u * h * 0.5, z=3):
            runway(p, w, min(12, (h - d) * 0.84), -u, b, simple=True)


def joined(intervals, gap=0):
    result = []
    for lo, hi in sorted(intervals):
        if not result or lo > result[-1][1] + gap:
            result.append((lo, hi))
        else:
            result[-1] = result[-1][0], max(hi, result[-1][1])
    return result


def beaches(p):
    """Expose the baseline exactly where it serves as a real landing."""
    m = simulation()[0]
    coverage = []
    p.contacts = []
    for lane in (0, 1):
        on = np.isfinite(m.ys[lane]) & (m.ys[lane] - m.rad[lane] < 0.45)
        for lo, hi in np.flatnonzero(np.diff(np.r_[False, on, False])).reshape(-1, 2):
            a = m.x[lo]
            b = m.x[hi - 1]
            p.contacts.append((lane, float(a), float(b)))
            coverage.append((float(a) - 33, float(b) + 37))
    # Draw ledges beneath explicit pads and grounded spikes, including
    # hazard groups between stretches with no legal floor contact.
    for x, y, d, s in p.route.spines:
        if y == 0 and d == 1:
            coverage.append((x - 15 * s - 3, x + 15 * s + 3))
    for o in p.builtins:
        if o[1] == 35 and o[3] == 0:
            coverage.append((o[2] - 39, o[2] + 39))
    coverage.append((-215, 80))
    p.runways = []
    for a, b in joined(coverage, 10):
        n = ceil((b - a) / 194)
        for j in range(n):
            lo = a + j * (b - a) / n
            hi = a + (j + 1) * (b - a) / n
            x = (lo + hi) / 2
            # Short flares of gold connect only the plates we truly run on.
            with p.place(x, 0, layer=28, z=-83):
                first = len(p.ob)
                runway(
                    p,
                    hi - lo,
                    18.4,
                    1,
                    X.beat(x),
                    light=True,
                    simple=hi - lo < 60 or (n > 1 and j != n // 2),
                )
                p.runways.append((lo, hi, first, len(p.ob)))
