"""Bound every swept limb against both paths and the thin spider transit.

The axis follows the collider. Outside the close interval the entire
bounding circle misses the player on X alone. Inside it, we take a
circumscribed polygon of the complete angular interval of each joint.
This includes every time between simulation ticks for the drawing.
"""

from collections import Counter, defaultdict
from math import ceil, cos, radians, sin

import numpy as np
from scipy.spatial import ConvexHull

from canvas import T
from layout import X
from layout_groups import tags

from .atelier import shape_size, simulation
from .clearwater import sweep
from .sightlines import SHAPES


def points(q, center):
    x, y = center
    w, h = shape_size(q)
    a = -radians(q.get(6, 0))
    mat = np.array([[cos(a), sin(a)], [-sin(a), cos(a)]])
    m = np.array(SHAPES[q[1]]) * [w * (-0.5 if q.get(4) else 0.5), h * (-0.5 if q.get(5) else 0.5)]
    return m @ mat + [q[2] - x, q[3] - y]


def inspect(p):
    pivots = defaultdict(list)
    controls = defaultdict(list)
    axes = {a for spec in p.swimmers.values() for a in (spec.axis, *spec.roots.values())}
    for q in p.ob[p.start_rows :]:
        if q[1] in {1346, 2067} and q[71] in axes:
            controls[q[51]].append(q)
        for g in tags(q):
            if g in axes:
                pivots[g].append(q)
    visits = 0
    cmin = 999
    radii = []
    joints = 0
    entries = []
    m = simulation()[0]
    for i, s in p.swimmers.items():
        c = sweep()[i]
        core = p.ob[p.row_by_slot[i]]
        (axis,) = pivots[s.axis]
        origin = axis[2], axis[3]
        assert origin == (core[2], core[3]) and not axis.get(103)
        assert set(p.companions(core)) <= set(tags(axis))
        x = next((m.relx[g] for g in tags(m.p.ob[m.p.row_by_slot[i]]) if g in m.relx), m.x)
        a, b = np.searchsorted(m.b, [s.entry, s.exit])
        left = core[2] - x[a - 1]
        right = x[b] - core[2]
        bounds = {}
        maxima = {}
        offsets = {}
        for arm, root in s.roots.items():
            (dot,) = pivots[root]
            assert not dot.get(103)
            assert {*p.companions(core), s.bank, root} == set(tags(dot))
            offsets[arm] = np.array([dot[2], dot[3]]) - origin
            assert np.linalg.norm(offsets[arm]) < 0.95 * c.radius, (i, arm, c.radius, offsets[arm])
        for g in [s.bank, *s.limbs.values()]:
            if not g:
                continue
            seq = sorted(controls[g], key=lambda q: q[2])
            bell = g == s.limbs.get("bell")
            assert len(seq) >= 3
            t0 = -1
            peak = 0
            z = 1 if bell else 0
            extrema = []
            for q in seq:
                assert (
                    q[71] == s.roots.get(g, s.axis) and q[30] == 1 and q[1] == (2067 if bell else 1346)
                )
                start = X.beat(q[2])
                end = start + q[10] / T
                assert start >= t0 - 0.0001 and end > start
                t0 = end
                new = z * q[150] if bell else z - q[68]
                if end >= s.entry and start < s.exit - 0.001:
                    extrema.extend([z, new])
                peak = max(peak, abs(new - 1 if bell else new))
                z = new
            assert peak > (0.02 if bell else 1.0)
            if bell:
                assert max(extrema, default=1) < 1.0003
                bounds[g] = 0
            else:
                bounds[g] = radians(max(map(abs, extrema), default=0)) + 0.0001
            maxima[g] = radians(peak)
            joints += 1
        a, b = p.skin_bindings[i]
        cloud = defaultdict(list)
        for q in p.ob[a:b]:
            gt = tags(q)
            if s.bank:
                assert s.bank in gt
            groups = tuple(g for g in gt if g in bounds)
            cloud[groups].append(points(q, origin))
        assert {g for gs in cloud for g in gs} == set(bounds)
        covers = []
        reach = 0
        for group, pts in cloud.items():
            v = np.vstack(pts)
            r = np.max(np.linalg.norm(v, axis=1))
            if s.limbs.get("bell") in group:
                r *= 1.026
            # Local sweep about the anatomy first, then the bank of the body.
            # Bound the furthest point outside the close interval from the
            # maximum translation of a displaced rotation centre.
            local = [g for g in group if g in offsets]
            if local:
                (g,) = local
                assert group == (s.bank, g)
                arm = offsets[g]
                r += 2 * sin(maxima[g] / 2) * np.linalg.norm(arm)
                spread = bounds[g]
                k = max(1, ceil(spread / 0.035))
                cloud_v = (v - arm) / cos(spread / k) * 1.00031
                v = np.vstack(
                    [
                        cloud_v @ np.array([[cos(t), sin(t)], [-sin(t), cos(t)]]) + arm
                        for t in np.linspace(-spread, spread, k + 1)
                    ]
                )
                v = v[ConvexHull(v).vertices]
            reach = max(reach, r)
            rad = sum(bounds[g] for g in group if g not in offsets)
            n = max(1, ceil(rad / 0.035))
            # Tangents circle a complete arc, including both endpoints.
            v = v / cos(rad / n) * 1.00031
            covers.extend(
                v @ np.array([[cos(t), sin(t)], [-sin(t), cos(t)]])
                for t in np.linspace(-rad, rad, n + 1)
            )
        vertices = np.vstack(covers)
        polygon = vertices[ConvexHull(vertices).vertices]
        gap = c.gap(polygon)
        assert gap > 1.0, (i, s.source, s.name, round(gap, 5), s.near)
        assert min(left, right) > reach + 16, (i, left, right, reach)
        visits += len(c.body)
        radii.append(reach / c.radius)
        cmin = min(cmin, gap)
        entries.append(min(left, right) - reach - 15)
    return {
        "rigs": len(p.swimmers),
        "hinges": joints,
        "articulated_roots": sum(len(s.roots) for s in p.swimmers.values()),
        "motions": sum(len(seq) for seq in controls.values()),
        "shapes": dict(Counter(s.name for s in p.swimmers.values())),
        "envelope_checks": visits,
        "close_clearance": round(float(cmin), 4),
        "outside_clearance": round(float(min(entries)), 4),
        "max_relative_reach": round(float(max(radii)), 4),
    }
