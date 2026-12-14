"""Read the moving ink and gate hardware from the exported artwork.

Test the full silhouette of each brush, including HD hairlines. The
reference coordinates are local, so the test is independent of aspect.
"""

from collections import Counter
from math import cos, radians, sin

import shapely as geo

from board import world
from layout import X
from layout_groups import tags

from .atelier import shape_size
from .sightlines import SHAPES, silhouette


def cast(p, box):
    lock, height, extents = p.curls[box.name]
    assert height and len(extents) == 3
    pieces = {}
    for g, lo, hi in extents:
        segment = p.ob[lo:hi]
        assert all({lock, height, g} <= set(tags(q)) and q[24] == 1 and q[25] < 0 for q in segment)
        parts = [silhouette(o) for o in segment if o[1] in SHAPES]
        assert len(parts) > 90
        pieces[g] = geo.GeometryCollection(parts)

    def distance(center, groups, turns):
        distances = []
        for g, area in pieces.items():
            x, y = (
                n - sum(groups[u][axis] for u in (lock, height, g)) for axis, n in enumerate(center)
            )
            for pivot, a, scale in reversed(turns.get(g, ())):
                ox, oy = p.pivots[pivot]
                c, s = cos(radians(-a)) / scale, sin(radians(-a)) / scale
                x, y = ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c
            distances.append(area.distance(geo.Point(x, y)))
        return min(distances)

    # On the input and through its delayed switch. Check both sides of the
    # tap; do not test after the transfer against an already spent note.
    centers = []
    incoming = []
    for n in box.notes:
        center = (n.x, box.lanes[n.floor] + 20)
        for d in (-0.16, -0.13, -0.065, -0.02, 0, 0.035, 0.081):
            b = n.b + d
            _, groups, turns, _ = world(p, b)
            centers.append(distance(center, groups, turns))
            incoming.append(distance((X(b), center[1]), groups, turns))
    assert min(centers) > 25 and min(incoming) > 23, (box.name, min(centers), min(incoming))
    return {
        "notes": len(box.notes),
        "samples": len(centers),
        "closest_ink_to_orb": round(min(centers), 2),
        "closest_ink_to_lane": round(min(incoming), 2),
    }


def chambers(p):
    from .undertow import SURGES

    passes = {}
    for s in SURGES:
        g, height, bands = p.curls[s.label]
        assert height is None and len(bands) == 2
        coords = []
        for h, lo, hi in bands:
            for q in p.ob[lo:hi]:
                assert q[24] == 1 and q[25] < -80 and g in tags(q) and h in tags(q)
                coords.append(q[25])
        poses = []
        for b in (s.start, s.full + 0.005, s.release - 0.01, s.stop + 0.01):
            _, groups, _, _ = world(p, b)
            poses.append(round(groups[g][2], 4))
        assert poses[0] < 0.01 and max(poses) < 0.6 and poses[-1] < 0.01
        assert min(poses[1:3]) > s.strength - 0.01
        passes[s.label] = {"alpha": poses, "front_order": max(coords)}
    assert len(p.curls) == len(passes) + len(p.route.musicboxes)
    return {"locks": {b.name: cast(p, b) for b in p.route.musicboxes}, "flight": passes}


def interval(o):
    _, h = shape_size(o)
    return o[3] - h / 2, o[3] + h / 2


def stack(p, rows, j, posts, m):
    """Within one cipher stack the only hole should be the moving passage."""
    import numpy as np

    from .porcelain import joined

    x = rows[j][2]
    g = p.sockets[j]
    motion = rows[g.move][29]
    assert g.u == -1 and motion == 82
    bottom, top = sorted(posts, key=lambda d: d.start)
    assert bottom.side == 1 and top.side == -1 and bottom.material == top.material == "moon"
    parts = []
    for k, q in enumerate(rows[: p.start_rows]):
        if q[1] != 207 or q[21] != 11 or abs(q[2] - x) > 0.01:
            continue
        lo, hi = p.skin_bindings[k]
        track = rows[lo]
        assert hi > lo and track[1] == 211 and not track.get(103) and abs(track[2] - x) < 0.002
        assert (g.parent in tags(track)) == (k == j)
        assert shape_size(track)[0] >= shape_size(q)[0] * 0.7
        parts.append((k, *interval(track)))
    assert len(parts) in (2, 3) and j in [k for k, _, _ in parts]
    for d in np.linspace(0, motion, 83):
        spans = [(bottom.stop, bottom.start), (top.start, top.stop)]
        for k, l, r in parts:
            v = d if k == j else 0
            spans.append((l + v, r + v))
        seams = joined(spans, 0.002)
        assert len(seams) in (1, 2), (j, spans, d)
        if d == 0:
            assert len(seams) == 1, (j, d, spans)
        if d == motion:
            assert len(seams) == 2, (j, d, spans)
            a, b = seams[0][1], seams[1][0]
            assert b - a > 80 and b - a <= 82.01, (j, a, b)
    spare = []
    for lane in (0, 1):
        r = m.rad[lane]
        y = m.ys[lane]
        keep = (abs(m.x - x) < shape_size(rows[j])[0] * 0.5 + r) & (r > 0) & np.isfinite(y)
        if keep.any():
            spare.append(float(np.min(np.minimum(y[keep] - a, b - y[keep]) - r[keep])))
    assert spare and min(spare) > 0, (j, spare, a, b)
    return len(parts), b - a, min(spare)


def seats(p, rows):
    """Check the drawn gate from its free edge to beyond the camera on both axes."""
    import numpy as np

    from .atelier import simulation
    from .porcelain import joined
    from .pylons import MATERIAL, limit, region

    m = simulation()[0]
    assert set(p.sockets) == set(p.seats)
    assert {j for j, g in p.sockets.items() if g.kind != "code"} == set(p.sleeves)
    assert {g.move for g in p.sockets.values() if g.kind in ("key", "touch")} == set(
        p.wet_leaves.values()
    )
    assert len(p.sleeves) == 98 and len(p.wet_leaves) == 78
    gates = {}
    for post in p.pylons:
        spans = []
        for i in post.trunk:
            v = rows[i]
            assert v[1] == 211 and not v.get(103) and not v.get(6) and abs(v[2] - post.x) < 0.002
            assert abs(shape_size(v)[0] - post.width) < 0.002
            spans.append(interval(v))
        (span,) = joined(spans)
        assert abs(span[0] - min(post.start, post.stop) + 0.1) < 0.002
        assert abs(span[1] - max(post.start, post.stop) - 0.1) < 0.002
        assert post.stop < -400 if post.side > 0 else post.stop > 640
        if post.style in {"gate", "code"}:
            assert post.stop == limit(post.side)
            gates.setdefault(post.row, []).append(post)
        elif post.style == "landing":
            a, b, lo, hi = p.runways[-post.row - 1]
            assert a < post.x < b and all(lo <= v < hi and not tags(rows[v]) for v in post.trunk)
            assert 176.05 < X.beat(post.x) < 184
        else:
            assert post.style in ("gallery", "quay")
            assert all(set(p.companions(rows[post.row])).issubset(tags(rows[i])) for i in post.trunk)
    assert set(gates) == set(p.sockets)
    travel, margin, clear, code = [], [], [], []
    for j, gate in p.sockets.items():
        q = rows[j]
        u = gate.u
        w, h = shape_size(q)
        s = p.seats[j]
        e = rows[gate.move]
        assert e[28] == 0 and u * e[29] < 0 and gate.parent == e[51]
        assert abs(q[3] - u * h * 0.5 - s.root) < 0.002
        tip = q[3] + u * h * 0.5
        assert abs(tip + e[29] - s.nose) < 0.002
        frame = rows[s.frame[0] : s.frame[1]]
        assert frame and all(
            0 < v.get(24, 0) < 2 and v[25] < 0 or v.get(24, 0) < 0 or v.get(36) for v in frame
        )
        shift = 150 if q[2] + w > p.end_x else 0
        for post in gates[j]:
            assert abs(post.x + shift - q[2]) < 0.002
            assert all(gate.parent not in tags(rows[i]) for i in post.trunk)
        if gate.kind == "code":
            assert s.paint is None and len(gates[j]) == 2
            code.append(stack(p, rows, j, gates[j], m))
            continue
        (post,) = gates[j]
        assert post.side == u and abs(post.start - s.keeper) < 0.002
        assert post.material == region(X.beat(q[2]))
        length, stroke = p.sleeves[j]
        assert stroke == abs(e[29])
        lo, hi = p.skin_bindings[j]
        # Find the actual full-opacity inlay on the physical leaf.
        (panel,) = [
            v
            for v in rows[lo:hi]
            if v[1] == 211
            and not v.get(103)
            and abs(v[2] + shift - q[2]) < 0.002
            and gate.parent in tags(v)
            and abs(shape_size(v)[0] - w) < 0.002
            and abs(shape_size(v)[1] - length) < 0.002
        ]
        L = shape_size(panel)[1]
        assert abs(panel[3] + u * L * 0.5 - tip) < 0.002
        heel = panel[3] - u * L * 0.5
        # Both endpoints are sufficient. Travel is a translation along y.
        lap = min((s.keeper - heel - t * e[29]) * u for t in (0, 1))
        assert lap > 8.99, (j, lap)
        margin.append(lap)
        stopped = (s.nose - s.keeper) * u
        if gate.kind in ("flight", "split"):
            assert stopped > 12.9 and s.paint is None
            travel.append(stopped)
        else:
            assert s.paint and abs(stopped - 6.8) < 0.002
            assert all(s.paint in tags(v) for v in rows[lo:hi] if not v.get(36))
        visit = []
        for lane in (0, 1):
            r = m.rad[lane]
            y = m.ys[lane]
            close = (abs(m.x - q[2]) < r + post.width / 2 + 4.5) & np.isfinite(y) & (r > 0)
            if close.any():
                visit.append(float(np.min((y[close] - s.keeper) * u - r[close])))
        assert visit and min(visit) > 0, (j, visit)
        clear.extend(visit)
    assert len(travel) == 20 and len(code) == 11
    styles = Counter(z.material for z in p.pylons if z.style in ("gate", "code"))
    assert set(styles) == set(MATERIAL)
    return {
        "leaves": len(gates),
        "moorings": len(margin),
        "rails": len(code),
        "withdrawn_panels": len(p.wet_leaves),
        "exposed_after_split": round(min(travel), 2),
        "smallest_overlap": round(min(margin), 3),
        "minimum_post_clearance": round(min(clear), 3),
        "memory_panels": sum(z[0] for z in code),
        "minimum_memory_opening": round(min(z[1] for z in code), 3),
        "minimum_memory_clearance": round(min(z[2] for z in code), 3),
        "by_role": dict(Counter(s.kind for s in p.sockets.values())),
        "posts": dict(Counter(z.style for z in p.pylons)),
        "gate_materials": dict(styles),
    }
