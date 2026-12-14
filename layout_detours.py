"""Look for ways around an orb by changing nearby timing or using another action.
Only contact with geometry counts as a blocked shortcut. Missing an expected input
or a trigger is deliberately not scored as a death here.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from canvas import T
from layout_motion import Motion
from layout_rehearsal import course
from layout_sweep import Sweep


def detours(m, idx, deep):
    b, _dur = m.r.touches[idx]
    a, d = m.r.touches[idx - 1]
    c = m.r.touches[idx + 1][0] if idx + 1 < len(m.r.touches) else b + 4.0
    yield ("miss", {})
    for ms in (-75, -50, -33, -18, 18, 33, 50, 75):
        yield ("takeoff", {"offsets": {a: ms}})
        if c < b + 2:
            yield ("recovery", {"offsets": {c: ms}})
        if (m.taps[a][0][1] in ("ship", "robot") or d > 0.19) and d * T + 0.001 * ms > 0.013:
            yield ("release", {"changes": {a: ms}})
    for ms in (-175, -125, -92, 92, 125, 175):
        at = b + ms / (1000 * T)
        if a + d + 0.028 < at < c - 0.104:
            yield ("other press", {"added": [(at, 0.074)]})
    if not deep:
        return
    for ms in (-75, -48, -25, 25, 48, 75):
        for extra in (-56, -26, 26, 56):
            if c < b + 2:
                yield ("pair", {"offsets": {a: ms, c: extra}})
            if (m.taps[a][0][1] in ("ship", "robot") or d > 0.19) and d * T + 0.001 * extra > 0.013:
                yield ("takeoff & release", {"offsets": {a: ms}, "changes": {a: extra}})
            at = b + (extra + (-104 if extra < 0 else 104)) / (1000 * T)
            if a + d + 0.028 + ms / (1000 * T) < at < c - 0.104:
                yield ("redirect", {"offsets": {a: ms}, "added": [(at, 0.074)]})


def run(label, deep, subset=None):
    p, r = course(label) if label.startswith("OG") else (None, None)
    m = Motion(p, r).run(physical=True, record=True)
    z = Motion(m.p, m.r)
    s = Sweep(m)
    assert not s.impacts and not m.bad and not s.misses
    totals = Counter()
    found = []
    late = []
    for i, (b, d) in enumerate(m.r.touches):
        if (b, 0) not in m.ring or subset and b not in subset:
            continue
        for kind, kw in detours(m, i, deep):
            z.run(reference=m, skip={b}, physical=True, **kw)
            s = Sweep(z, blade_radius=11.42, solid_ratio=0.40, spike=(0.19, 0.37))
            totals[b] += 1
            if not s.impacts:
                standard = Sweep(z)
                found.append([b, kind, kw, min(standard.impacts, default=None)])
            elif min(s.impacts)[0] > b + 1.75:
                late.append([b, kind, kw, min(s.impacts)])
    out = {
        "probed": len(totals),
        "attempts": totals.total(),
        "per_orb": dict(totals),
        "bypass": found,
        "delayed": late,
    }
    Path(f"checks/{label}-detours.json").write_text(json.dumps(out, indent=1))
    print(
        label,
        len(totals),
        "orbs",
        totals.total(),
        "variants",
        len(found),
        "survivors",
        Counter(v[0] for v in found),
        "late",
        Counter(v[0] for v in late),
        flush=True,
    )
    print("Default core survivors", Counter(v[0] for v in found if v[-1] is None))
    print(found[:5])
    return out


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2] == "deep", list(map(float, sys.argv[3:])))
