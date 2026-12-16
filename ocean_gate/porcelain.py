"""Paint the playable platforms from their physical faces.

Use two precise ledges on free blocks and a single edge on deep supports.
Landing stretches at y=0 are broken wherever neither player uses them.
"""

from math import ceil

import numpy as np

from layout import X

from .atelier import simulation
from .cutwater import course


def face(p, w, h, u, b, j, span=False):
    """Expose the uncarved extent of a tall wall in faint, dark glass."""
    p.rect(0, 0, w, h, ("092b43", 0.16 if span or h <= 28 else 0.055), 0, hd=False)
    with p.place(0, u * h * 0.5, z=3):
        course(p, w, h, u, b, j, span)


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
    p.pylons = []
    p.runways = []
    p.springs = []
    for a, b in joined(coverage, 6):
        n = ceil((b - a) / 260)
        for j in range(n):
            lo = a + j * (b - a) / n
            hi = a + (j + 1) * (b - a) / n
            x = (lo + hi) / 2
            # Short flares of gold connect only the plates we truly run on.
            with p.place(x, 0, layer=28, z=-83):
                first = len(p.ob)
                beat = X.beat(x)
                course(p, hi - lo, 36, 1, beat, -1, False)
                if 176.05 < beat < 184:
                    from .pylons import housing

                    # The two floating beaches in the ship channel are part
                    # of the same red pier as the last open pair of jaws.
                    with p.place(z=-27, layer=38):
                        housing(p, -1 - len(p.runways), -6.7, 1, (hi - lo) * 0.64, "shrine", "landing")
                p.runways.append((lo, hi, first, len(p.ob)))
