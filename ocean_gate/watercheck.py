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


def seats(p, rows):
    assert set(p.sockets) == set(p.seats)
    assert {j for j, g in p.sockets.items() if g.kind != "code"} == set(p.piers) == set(p.burials)
    assert {g.move for g in p.sockets.values() if g.kind in ("key", "touch")} == set(
        p.wet_leaves.values()
    )
    assert len(p.piers) == 98 and len(p.wet_leaves) == 78 and len(p.stays) >= 30
    travel = []
    for j, gate in p.sockets.items():
        q = rows[j]
        u = gate.u
        w, h = shape_size(q)
        s = p.seats[j]
        e = rows[gate.move]
        assert e[28] == 0 and u * e[29] < 0
        assert abs(q[3] - u * h * 0.5 - s.root) < 0.002
        assert abs(q[3] + u * h * 0.5 + e[29] - s.nose) < 0.002
        o = rows[s.frame[0] : s.frame[1]]
        assert o and all(
            0 < q.get(24, 0) < 2 and q[25] < 0 or (q.get(24, 0) < 0 or q.get(36)) for q in o
        )
        shift = 150 if q[2] + w > p.end_x else 0
        if gate.kind == "code":
            assert s.paint is None
            assert sum(q.get(1) == 211 for q in o) >= 8
            continue
        # The opening slot actually touches the closed and moving panel.
        assert any(
            q1[1] == 211
            and abs(q1[2] + shift - q[2]) < 0.002
            and abs(q1[3] + u * 1.98 - s.keeper) < 0.002
            and abs(shape_size(q1)[0] - w - 8.36) < 0.005
            for q1 in o
        )
        d, wash = p.burials[j]
        assert abs(d - ((s.keeper - s.root) * u + abs(e[29]))) < 0.002
        assert wash > 20
        if gate.kind in ("flight", "split"):
            length = p.trimmed[j]
            assert abs(length - ((q[3] - s.keeper) * u + h * 0.5 + 8.5)) < 0.005
            # A panel stays inserted by at least a quarter block.
            assert length - abs(e[29]) >= 0.25 * 30
            stopped = (s.nose - s.keeper) * u
            assert stopped > 20 and stopped < h - abs(e[29]) and s.paint is None
            travel.append(stopped)
        else:
            assert s.paint and abs(s.keeper - s.root) < 0.001
            assert (s.nose - s.keeper) * u < 0
            lo, hi = p.skin_bindings[j]
            assert all(s.paint in tags(v) for v in rows[lo:hi] if not v.get(36))
    assert len(travel) == 20
    return {
        "leaves": len(p.seats),
        "moorings": len(p.piers),
        "linked_under_ledges": len(p.stays),
        "rails": len(p.seats) - len(p.piers),
        "withdrawn_panels": len(p.wet_leaves),
        "exposed_after_split": round(min(travel), 2),
        "by_role": dict(Counter(s.kind for s in p.sockets.values())),
    }
