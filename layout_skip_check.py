"""Check input omissions against physical geometry, ignoring input-script error flags."""

import json
import sys
from collections import Counter
from pathlib import Path

from layout_air_response import FLYING
from layout_motion import Motion
from layout_sweep import Sweep


def sweep(z):
    # Smaller hazard cores make any surviving omissions easier to detect.
    return Sweep(z, blade_radius=11.78, solid_ratio=0.40, spike=(0.2, 0.4))


def trial(label):
    m = Motion().run(record=True, physical=True)
    ref = sweep(m)
    assert not m.bad and not ref.misses and not [h for h in ref.results if h[3] < -0.05]
    z = Motion(m.p, m.r)

    def mode(t):
        return m.taps[t][0][1]

    bs = [t for t, d in m.r.touches]
    misses = []
    passed = []

    def check(drops):
        alt = z.run(reference=m, physical=True, skip=set(drops))
        s = sweep(alt)
        hits = sorted(
            (round(t, 3), name, round(d, 2))
            for t, name, k, d, *_ in s.results
            if t >= drops[0] - 0.23 and d < -0.05
        )
        outside = []
        for t, k, portal, y in alt.portal:
            if abs(portal.y - y) > portal.d.get(129, 1) * 45 + 15:
                outside.append([round(t, 3), portal.i])
        row = [list(drops), mode(drops[0]), hits[:1], list(s.misses), outside[:1]]
        (misses if hits else passed).append(row)

    for j, t in enumerate(bs):
        if t in FLYING:
            continue
        check([t])
        if j + 1 < len(bs) and bs[j + 1] not in FLYING:
            check([t, bs[j + 1]])
        if j + 2 < len(bs) and all(t1 not in FLYING for t1 in bs[j : j + 3]):
            check(bs[j : j + 3])

    def counts(rows):
        return dict(Counter(len(row[0]) for row in rows))

    print("Physical hits", counts(misses), "No hit", counts(passed))
    print("Other candidates", passed[:14])
    Path(f"checks/{label}-shortcuts.json").write_text(
        json.dumps({"hits": misses, "candidates": passed})
    )


if __name__ == "__main__":
    trial(sys.argv[1])
