"""Freestanding jade platforms, anchored to the actual playable faces.

Everything here is art. There is no new floor, passable block or movement.
The underside has a gilt lotus keel. The exact solid volume of a taller
wall is indicated by translucent glass with a narrow perimeter.
"""

from math import ceil

import numpy as np

from layout import X

from .atelier import mist, simulation
from .rafts import raft


def face(p, w, h, u, b, j, span=False):
    """One lacquered edge for a wall, two for free ledges."""
    d = min(28.5 if w > 92 else 21.4, h, 13.2 + w * 0.131)
    if 80 < b < 96 and w > 110:
        d = min(29.5, h)
    both = span and h <= 35
    if both or h - d < 2.8:
        d = h
    # Never erase a solid's physical ends. Expose them as clear, softly
    # edged glass where a tall support used to obliterate the background.
    p.rect(0, 0, w, h, ("07435b", 0.024) if d < h else ("092b43", 0.21), 0, hd=False)
    if d < h:
        tip = u * h * 0.5
        v = (h - d) / 2
        for sign in (-1, 1):
            p.rect(sign * (w * 0.5 - 0.51), -0.5 * u * d, 1.02, h - d, ("559dbb", 0.062), 1)
            fall = min(28.0, 2 * v)
            mist(
                p,
                sign * (w * 0.5 - 0.57),
                tip - u * (d + fall * 0.5),
                1.21,
                -u * fall,
                ("aed0df", 0.34),
                2,
                hd=True,
            )
    with p.place(0, u * h * 0.5, z=3):
        raft(p, w, d, u, b, both=both)
    if span and not both:
        with p.place(0, -u * h * 0.5, z=3):
            raft(p, w, min(12, (h - d) * 0.84), -u, b, simple=True)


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
            coverage.append((float(a) - 16.4, float(b) + 16.4))
    # A spine with no landing needs only its own warning. The old
    # gold platform beneath each isolated spike looked like an invitation
    # to land directly in the hazard.
    for o in p.builtins:
        if o[1] == 35 and o[3] == 0:
            coverage.append((o[2] - 21, o[2] + 21))
    coverage.append((-303, 49))
    from .dripstone import weep
    from .lacquer import biome

    p.pylons = []
    p.runways = []
    p.springs = []
    for a, b in joined(coverage, 6):
        n = 1 if a < 0 else ceil((b - a) / 260)
        for j in range(n):
            lo = a + j * (b - a) / n
            hi = a + (j + 1) * (b - a) / n
            x = (lo + hi) / 2
            # Short flares of gold connect only the plates we truly run on.
            with p.place(x, 0, layer=28, z=-83):
                first = len(p.ob)
                depth = min(25.75, 13.8 + (hi - lo) * 0.117)
                beat = X.beat(x)
                kind = biome(beat)
                # The native floor is the lowest playable surface. Reserve
                # the empty water below a few plinths for one falling drip.
                if (
                    4.1 < beat < 182
                    and kind not in {"memory", "glass"}
                    and hi - lo >= 127
                    and (not p.springs or x - p.springs[-1][0] > 1030)
                ):
                    with p.place(hd=True):
                        weep(p, hi - lo, depth, 1, beat, kind)
                    p.springs.append((x, beat, kind))
                if lo < 0:
                    from .landing import launch

                    launch(p, lo, hi)
                    p.runways.append((lo, hi, first, len(p.ob)))
                    continue
                raft(
                    p,
                    hi - lo,
                    depth,
                    1,
                    X.beat(x),
                    ground=True,
                    simple=hi - lo < 60 or (n > 1 and j != n // 2),
                )
                if 176.05 < beat < 184:
                    from .pylons import housing

                    # The two floating beaches in the ship channel are part
                    # of the same red pier as the last open pair of jaws.
                    with p.place(z=-27, layer=38):
                        housing(p, -1 - len(p.runways), -6.7, 1, (hi - lo) * 0.64, "shrine", "landing")
                p.runways.append((lo, hi, first, len(p.ob)))
