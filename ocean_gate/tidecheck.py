"""Check foreground relief, the moving lanterns and relative scenery motion."""

import json
import sys
from collections import Counter
from math import cos, radians, sin
from pathlib import Path
from statistics import median

from board import world
from canvas import T
from layout import X
from layout_groups import tags

from .duelcheck import inspect as duel
from .proof import readback
from .watercheck import chambers


def project(p, box):
    current = p.labels[box.name + " | lantern current"]
    vertical = p.labels[box.name + " | lantern height"]
    moves = {o[51]: o for o in p.ob if o[1] == 901 and o[51] in (current, vertical)}
    assert moves[current][58]
    changes = [o for o in p.ob if o[1] == 901 and o[51] == vertical]
    assert len(changes) == sum(n.switch for n in box.notes)
    for note, o in zip((n for n in box.notes if n.switch), changes, strict=True):
        assert not o.get(59) and not o.get(11) and not o.get(62)
        when = X.beat(o[2]) - note.b
        assert 0.089 < when < 0.104 and when + o[10] / T < 0.27
        assert o[29] == box.lanes[note.to] - box.lanes[note.floor]
    assert current > p.original_groups and vertical > p.original_groups
    parts = [q for q in p.ob if current in tags(q)]
    assert all(vertical in tags(q) and q[24] == 1 and q[25] < 0 for q in parts)
    washers = [q for q in parts if q[1] in (211, 1011)]
    assert Counter(q[1] for q in washers) == {211: 12, 1011: 12}
    assert all(not q.get(103) for q in washers)
    spots = []
    targets = [q for q in p.builtins if q[1] == 3027]
    late = box.start > 120
    anchor = next(q for q in parts if q[1] == 1888 and not q.get(103))
    for n in box.notes:
        orb = next(q for q in targets if abs(q[2] - n.x) < 0.003)
        assert orb[3] == box.lanes[n.floor] + 20
        remaining = []
        for t in (n.b - 0.13, n.b - 0.065, n.b - 0.02):
            col, groups, _, _ = world(p, t)
            dx, _, fade = groups[current]
            dy = groups[vertical][1]
            assert abs(anchor[2] + dx - X(t) - (32 if late else 23)) < 0.1
            assert abs(anchor[3] + dy - box.lanes[n.floor] - 32) < 0.14
            # Center in the action halo. This predicts attenuation only for
            # art behind it, never pixel brightness or native particle alpha.
            remain = 1
            for o in washers:
                theta = radians(-o.get(6, 0))
                x, y = orb[2] - dx - o[2], orb[3] - dy - o[3]
                u = x * cos(theta) + y * sin(theta)
                v = -x * sin(theta) + y * cos(theta)
                if abs(u) > o[128] * 15 or abs(v) > o[129] * 15:
                    continue
                a = col[o[21]][1] * fade
                if o[1] == 1011:
                    f = v / (o[129] * 30) + 0.5
                    a *= (245 - 171 * f / 0.53 if f < 0.53 else 74 * (1 - f) / 0.47) / 255
                remain *= 1 - a
            remaining.append(remain)
        assert min(remaining) > 0.87, (n, remaining)
        spots.append([n.b, round(min(remaining), 3)])
    for note in box.notes:
        _, pre, _, _ = world(p, note.b + 0.08)
        _, post, _, _ = world(p, note.b + 0.275)
        assert abs(anchor[3] + pre[vertical][1] - box.lanes[note.floor] - 32) < 0.14
        assert abs(anchor[3] + post[vertical][1] - box.lanes[note.answer] - 32) < 0.14
    return {
        "all_switches": spots,
        "tracks_player_x": True,
        "height_from_open_lane": True,
        "vertical_steps": len(changes),
        "early_lane_reveals": 0,
        "above_hero": False,
    }


def carvings(p):
    """Keep the precise outer limit of every native triangular obstacle."""
    from .guardian import VOLLEYS
    from .sightlines import silhouette

    assert len(p.inhabitants) == 413 and len(p.forests) == 227
    assert set(p.forests) == {j for j, q in enumerate(p.ob[: p.start_rows]) if q[1] == 216}
    assert set(p.armaments) == set(VOLLEYS)
    assert all(p.inhabitants[j] == p.volley[j].kind for j in VOLLEYS)
    details = 0
    low = 0
    for k in p.forests:
        a, b = p.skin_bindings[k]
        if k in p.guards:
            assert a == b and p.forests[k] == "fall"
            continue
        base = p.ob[a]
        assert base[1] == 3628 and not base.get(103)
        shape = silhouette(base).buffer(0.064)
        for q in p.ob[a + 1 : b]:
            assert set(tags(q)) == set(tags(base))
            assert shape.covers(silhouette(q)), (k, p.forests[k], q)
            low += int(not q.get(103))
            details += 1
    return {
        "triangles": len(p.forests),
        "designs": dict(Counter(p.forests.values())),
        "full_inner_facets": details,
        "low_inner_facets": low,
        "hulls": len(p.inhabitants),
        "animals": dict(Counter(p.inhabitants.values())),
        "gilt_boats": len(p.barges),
    }


def inspect(p):
    from .cadence import fin_check
    from .cadence import inspect as cadence
    from .channelcheck import boundaries
    from .channelcheck import framing as bookends
    from .schoolcheck import inspect as moving_ink
    from .silverside import inspect as shoals

    # Compare serialized displacements inside the visible part of a pan.
    speeds = {}
    for name, (scroll, wind, periods) in p.tracks.items():
        ms = [o for o in p.ob if o[1] == 901 and o[51] == wind and o[28] < 0]
        assert len(ms) == len(periods)
        rates = []
        for o, (a, b, _) in zip(ms, periods, strict=True):
            assert abs(o[10] - (b - a) * T) < 0.001
            velocity = -o[28] / (b - a)
            ratio = -o[28] / (X(b) - X(a))
            assert 0 < ratio < 0.12
            rates.append([round(velocity, 2), round(ratio * 100, 2)])
        speeds[name] = {
            "units_per_beat": max(x for x, _ in rates),
            "max_pct_of_player_speed": max(y for _, y in rates),
        }
    framing = {}
    for label in (
        "dive | cliffs",
        "dive | bell",
        "twin | two carp",
        "sanctum | red torii",
        "palace | gold roof",
        "pearl | seabed",
        "sunset | mountains",
        "inlet | islands",
    ):
        lock = p.labels[label]
        track = next(o for o in p.ob if o[1] == 901 and o[51] == lock)
        assert track[58]
        g = lock + 1
        pan = next(o for o in p.ob if o[1] == 901 and o[51] == g)
        assert abs(pan[10] - track[10]) < 0.0001
        assert any(lock in tags(o) and g in tags(o) for o in p.ob)
        framing[label] = round(abs(pan[28]) * T / track[10], 3)
    # Every retained slab has one playable lip, with a second underside
    # only for thick floating slabs. Count geometry, not an old art total.
    from .atelier import shape_size

    moves = {o[51]: o.get(29, 0) for o in p.ob[: p.start_rows] if o[1] == 901}
    plates = []
    for q in p.ob[: p.start_rows]:
        if q[1] != 207 or q[21] in {7, 9, 10, 11}:
            continue
        w, h = shape_size(q)
        y = q[3] + sum(moves.get(g, 0) for g in tags(q))
        plates.append(w)
        if h > 35 and h / 2 + 2 < y < 375 - h / 2:
            plates.append(w)
    ground = [b - a for a, b, _, _ in p.runways]
    drawn = [w for _, w, _, _, low in p.islets if not low] + [v[-1] for v in p.panels]
    soil = [w for _, w, _, _, low in p.islets if low]
    assert len(p.panels) == 24
    for expected, actual in ((plates, drawn), (ground, soil)):
        assert len(expected) == len(actual), (len(expected), len(actual))
        assert max(abs(l - r) for l, r in zip(sorted(expected), sorted(actual), strict=True)) < 0.012
    return {
        "lighting": {box.name: project(p, box) for box in p.route.musicboxes},
        "ink": chambers(p),
        "guardian": duel(p),
        "music": cadence(p),
        "recovery": fin_check(p),
        "carvings": carvings(p),
        "swimmers": moving_ink(p),
        "falls": boundaries(p),
        "framing": bookends(p),
        "background_fish": shoals(p),
        "islets": len(p.islets),
        "incised_lock_panels": len(p.panels),
        "median_opaque_width_ratio_long_plates": round(
            median(a / w for b, w, a, *_ in p.islets if w > 105), 3
        ),
        "scrolls": speeds,
        "set_units_per_beat": framing,
    }


if __name__ == "__main__":
    version = sys.argv[1]
    stats = inspect(readback(version))
    Path(f"checks/{version}-tides.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats))
