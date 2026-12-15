"""Checks for the W11D to W12 physical change, independent of the painting pass."""

from collections import Counter, defaultdict
from pathlib import Path

from canvas import T, row
from layout import X, make
from layout_groups import compact, tags

from .atelier import contents, shape_size
from .drift import HEIGHT, NATIVE, ORDER, rebuild
from .shoals import apply
from .sluices import split_flights


def delta(export):
    prev, route = make()
    apply(prev, route)
    split_flights(prev.ob)
    assert len(prev.ob) == NATIVE
    assert [row(k) for k in compact(prev).ob] == contents(Path("build/SunsetW11DProjected.gmd"))[3]
    current, course = make()
    rebuild(current, course)
    assert [row(k) for k in compact(current).ob] == export
    assert set(current.slots) == set(range(2193)) - current.retired
    retired = Counter(prev.ob[i][1] for i in current.retired)
    assert retired == {207: 90, 901: 90, 3604: 25}, retired
    assert all(prev.ob[j][21] in {7, 9, 10} for j in current.old_doors)
    born = Counter(q[1] for i, q in zip(current.slots, current.ob, strict=True) if i >= NATIVE)
    assert born == {207: 15, 901: 14, 216: 3, 3621: 1, 1007: 1, 3604: 1}
    changes = set()
    for j, q in zip(current.slots, current.ob, strict=True):
        if j >= NATIVE:
            continue
        expected = dict(prev.ob[j])
        if j in HEIGHT:
            expected[3] += HEIGHT[j]
        if j == 1276:
            expected[32] = 1.1852
        if j == 1369:
            expected[3] -= 20
        if j == 224:
            expected[29] -= 28
        if q != prev.ob[j]:
            changes.add(j)
        assert q == expected, (j, q, expected)
    assert changes == set(HEIGHT) | {1369, 224}
    assert len(current.volley) == 42 and current.volley[1648].height == 118
    assert current.lip_index == 2189 and current.launch_index == 2158
    return {
        "physical_rows_before": NATIVE,
        "physical_rows_after": len(export),
        "panels_removed": retired[207],
        "triggers_removed": retired[901] + retired[3604],
        "added_flight_pairs": 7,
        "new_teeth": 3,
        "elevated_rows": len(HEIGHT),
        "spawn_y": 105,
        "platform_surface_y": 90,
        "retimed_hazards": len(current.volley),
        "repositioned_hazards": [1276, 1369, 1648],
        "all_other_changes": 0,
    }


def edge(p, j, q, parts):
    """Moving art slides into a fixed sleeve and ends exactly at the solid face."""
    w, h = shape_size(q)
    length, travel = p.sleeves[j]
    u = p.sockets[j].u
    shift = 150 if any(v[1] == 901 and v.get(28) == 150 for v in parts) else 0
    x = q[2] - shift
    y = q[3] + u * h / 2
    assert length > travel + 12
    s = p.seats[j]
    assert abs(y - u * travel - s.nose) < 0.002
    assert abs(y - u * (length - 9) - s.keeper) < 0.002
    for a in parts:
        if a[1] != 211 or a.get(103) or abs(a[2] - x) > 0.002:
            continue
        width, tall = shape_size(a)
        if (
            abs(width - w) < 0.01
            and abs(tall - length) < 0.002
            and abs(a[3] + u * tall / 2 - y) < 0.002
        ):
            return True
    return False


def locks(p, rows):
    pts = [q for q in rows if p.labels["floating spawn"] in tags(q)]
    assert (
        len(pts) == 1
        and pts[0][1] == 3621
        and pts[0][2] == 0
        and pts[0][3] == 105
        and not pts[0].get(103)
    )
    deck = rows[p.row_by_slot[2158]]
    w, h = shape_size(deck)
    assert abs(deck[3] + h / 2 - 90) < 0.002 and abs(deck[2] - w / 2 + 79.5) < 0.002
    assert abs(deck[2] + w / 2 - 274.5) < 0.002
    shutters = [q for q in rows[: p.start_rows] if q[1] == 207 and q[21] in (7, 9, 10, 11)]
    b = [X.beat(q[2]) for q in shutters]
    assert len(b) == 47 and all(68 <= t < 73 or 148 <= t < 153 or 177.48 <= t < 186.59 for t in b)
    assert Counter(s.kind for s in p.sockets.values()) == {"code": 11, "flight": 20, "split": 2}
    wells = [s for s in p.pylons if s.style in {"code", "gate"}]
    assert len(wells) == 44 and all(abs(s.stop - (-490 if s.side > 0 else 772)) < 0.002 for s in wells)
    for s in wells:
        q = rows[s.trunk[-1]]
        assert q[1] == 211 and abs(q[3] - s.side * shape_size(q)[1] / 2 - s.stop) < 0.12
    assert {s.row for s in wells if s.style == "gate"} == p.gallery.keys()
    assert Counter(s.material for s in wells if s.style == "gate") == {
        "kelp": 6,
        "ember": 8,
        "glass": 8,
    }
    apertures = defaultdict(dict)
    clear = []
    for j, beat in p.gallery.items():
        g = p.sockets[j]
        assert g.kind in ("flight", "split")
        gate, move = (rows[p.row_by_slot[i]] for i in (j, g.move))
        assert move[1] == 901 and move[51] in tags(gate) and move[29] * g.u < 0
        t = X.beat(gate[2])
        assert abs(t - beat) < 0.09
        lead = t - g.opened - move[10] / T
        assert lead > 0.40, (j, t, lead)
        clear.append(lead)
        bounds = apertures[beat]
        assert g.u not in bounds
        bounds[g.u] = p.seats[j].nose
    assert sorted(apertures) == ORDER
    widths = [bounds[-1] - bounds[1] for bounds in apertures.values()]
    assert min(widths) > 63.98
    return {
        "memory_groups": 2,
        "ship_passages": len(apertures),
        "movable_leaves": len(p.gallery),
        "anchored_shafts": len(wells),
        "smallest_opening": round(min(widths), 3),
        "minimum_lead_seconds": round(min(clear) * T, 3),
        "open_at_beats": sorted(apertures),
    }
