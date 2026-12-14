"""Distant fish move in a loose formation.

The leader's turn passes through a school, with a short lag and a shallower
stroke in the outer rank. Re-use two or three eddy groups per school.
"""

from math import ceil


def lanes(p, seed, direction, n, span=None, strong=False):
    span = span or getattr(p, "depth_span", None)
    if span is None:
        return [None]
    start, end = span
    if end - start < 1.2:
        return [None]
    cohorts = 3 if n > 19 else 2
    p.schools = getattr(p, "schools", {})
    groups = []
    for k in range(cohorts):
        g = p.group()
        groups.append(g)
        t = start + 0.16 * k
        duration = end - t
        p.schools[g] = (t, end)
        flip = 1 if (seed // 3) % 2 else -1
        d = (11 if strong else 6) + (seed + k * 7) % 3
        # A continuous advance in world coordinates. The surface cameras
        # keep their separate slow drift and the end of the score is fixed.
        p.move(t, g, round(direction * (1.22 + 0.14 * k) * duration), 0, duration)
        nkeys = min(8, max(3, ceil(duration / (2.27 + 0.098 * (seed % 5)))))
        width = duration / nkeys
        a = 0
        for j in range(nkeys):
            b = round((0.75 + 0.25 * ((j + k) % 2)) * flip * d * (0.78 + 0.14 * k))
            p.move(t + width * j, g, 0, b - a, width - 0.012, ease=1)
            a = b
            flip = -flip
    return groups


def inspect(p):
    from collections import defaultdict

    from canvas import T
    from layout_groups import tags

    by = defaultdict(list)
    check = defaultdict(list)
    for q in p.ob:
        for g in tags(q):
            if g in p.schools:
                by[g].append(q)
        if q.get(51) in p.schools:
            check[q[51]].append(q)
    rate = 0
    for g in p.schools:
        assert by[g] and all(q.get(24) < 1 and not q.get(36) for q in by[g])
        assert all(q[1] == 901 for q in check[g])
        movers = check[g]
        assert min(q[29] for q in movers) < 0 < max(q[29] for q in movers)
        assert sum(bool(q[28]) for q in movers) == 1
        rate = max(rate, max(abs(q[28]) * T / q[10] for q in movers))
    return {
        "schools": len(p.schools),
        "ink_in_motion": sum(map(len, by.values())),
        "drift": round(rate, 3),
    }
