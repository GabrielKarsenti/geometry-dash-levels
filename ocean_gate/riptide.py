"""Clear the top and bottom where the route has already been lost.

There is never an extra death trigger. These are specific existing colliders
from the score. Keep art at every interior point, every near-miss and every
spider transfer, even if the latter takes only one step to cross an edge.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from layout import X
from layout_groups import tags
from layout_motion import translate

from .atelier import simulation


@dataclass(frozen=True)
class Boundary:
    y: float
    below: bool
    spare: float
    width: float
    center: float


@lru_cache(maxsize=1)
def guardrails():
    m, sw, _ = simulation()
    guards = {}
    for j, q in enumerate(m.p.ob):
        # Only the uniform, out-of-bounds spines may lose their paint.
        # A nonuniform tooth is part of a ship jaw even when a good
        # trajectory just clears it by more than twenty units.
        if q[1] != 144 or 128 in q or 129 in q:
            continue
        x = q[2]
        b = X.beat(x)
        if 64 < b < 76 or 144 < b < 156 or b > 175:
            continue
        u = -1 if q.get(6, 0) == 180 else 1
        half = 15 * q.get(32, 1)
        path = next((m.relx[g] for g in tags(q) if g in m.relx), m.x)
        at = int(np.searchsorted(path, x))
        s = slice(*np.searchsorted(path, [x - half - 34, x + half + 34]))
        y = np.full_like(path[s], q[3])
        for g in tags(q):
            assert g not in sw.open
            for t, d in m.moving.get(g, ()):
                y += translate(d, t, m.b[s])
        height = y[at - s.start] - u * half
        if (u > 0 and height > 0.07) or (u < 0 and height < 210):
            continue
        gaps = []
        for lane in (0, 1):
            yy = m.ys[lane, s]
            rr = m.rad[lane, s]
            close = (abs(path[s] - x) < half + rr + 9.75) & np.isfinite(yy) & (rr > 0)
            if not close.any():
                continue
            if np.any(m.warp[lane, s][close]):
                gaps.append(-999)
            gaps.append(np.min(((yy - y) * u - rr - half)[close]))
        if gaps and min(gaps) >= 20.0:
            guards[m.p.slots[j]] = Boundary(float(height), u > 0, float(min(gaps)), half * 2, x)
    return guards
