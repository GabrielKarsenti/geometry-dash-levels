"""Recover the actual collision course, plus independent silhouette and coverage checks."""

from collections import Counter
from pathlib import Path

from canvas import row
from layout import X, make
from layout_groups import compact, tags
from render_plan import ORBS, PORTALS, SPEED

from .atelier import contents, shape_size
from .drift import rebuild, stillwater
from .footing import for_paint
from .riptides import CIRCUIT, COUNTER, ENTRY, EXIT, PHRASES, REEF, RETIRED, SEALS, SURGE
from .shoals import final, shifts


def compare(actual_lines):
    from .guardian import QUIET

    # Compare the *old* build in its original group numbering, so the
    # renumbering after 296 retirements cannot disguise a change.
    b, c = make()
    stillwater(b, c)
    assert [row(v) for v in compact(b).ob] == contents(Path("build/SunsetW15AProjected.gmd"))[3]
    a = dict(zip(b.slots, b.ob, strict=True))
    p, r = make()
    rebuild(p, r)
    assert [row(v) for v in compact(p).ob] == actual_lines
    slots = [None] * (max(p.slots) + 1)
    for k, q in zip(p.slots, p.ob, strict=True):
        slots[k] = q
    d = {k: q for k, q in enumerate(for_paint(p, slots)) if q and q[1]}
    old, new = set(a), set(d)
    changed = {k for k in old & new if row(a[k]) != row(d[k])}
    intended = {
        127,
        129,
        143,
        1022,
        235,
        240,
        242,
        244,
        496,
        547,
        896,
        923,
        924,
        946,
        959,
        1028,
        1029,
        1273,
        1274,
        1286,
        1470,
        1472,
        1478,
        1479,
        1480,
        1481,
        1483,
        1485,
        1487,
        1488,
        1489,
        1491,
        1492,
        1495,
        1040,
        1041,
        1048,
        1504,
        1505,
        1514,
        1516,
        1517,
        1551,
        1568,
        1574,
        1575,
        1577,
        1475,
        1476,
        1506,
        1039,
        952,
        484,
        626,
        1519,
        1520,
        901,
        902,
        1539,
    }
    intended.update(set(range(1522, 1534)) - {1527})
    intended.update((574, 576, 2195))
    for j in (1670, 1671):
        intended.add(j)
        assert a[j][1] == 1707 and 32887 < a[j][2] < 32896
        assert d[j] == {**a[j], 2: 32854.0}
    assert d[1069][2] - 34.5 - d[1670][2] > 34
    intended.update((1576, p.volley[1576].actor, 1620, 1621, 597, 510))
    intended.update((1008, 1484, p.volley[1484].actor, p.volley[1488].actor, p.volley[1492].actor))
    intended.update([*range(147, 158), 159, 160, 918])
    from .riptides import STROKES, TRILL

    intended.update((1676, 1677))
    for j, (lo, hi) in STROKES.items():
        for k, new_move in ((j + 1, lo), (j + 3, hi)):
            assert d[k] == {**a[k], 29: new_move}
            if a[k][29] != new_move:
                intended.add(k)
    assert all(abs(X.beat(d[j][2]) - at) < 0.001 for j, at in ((1676, 180.15), (1677, 180.46)))
    intended.update((1829, 1830, 1831, 1832, 1840))
    assert [d[j][371] for j in (1829, 1831, 1840)] == [0.696, 0.75, 0.699]
    assert all(abs(X.beat(d[j][2]) - t) < 0.001 for j, t in ((1830, 41.83), (1832, 79.15)))
    from .intervals import PRUNED, RELIEF

    intended.update(RELIEF)
    assert changed == intended, (changed - intended, intended - changed)
    assert CIRCUIT <= old - new and not r.musicboxes
    assert not {1812, 1049}.intersection(q[1] for q in d.values())
    assert not any(q[1] == 3027 for q in d.values())
    (pair,) = [q for q in d.values() if q[1] == 747]
    assert pair[3] == 140 and pair[54] == 6 and pair[13] == 1
    assert pair[2] + 5 < d[2205][2] - 12.5 and d[2205][3] == 150
    assert d[2205][1] == 286 and d[2205][129] == 1.18
    view = [(round(X.beat(q[2]), 3), q[29]) for q in d.values() if q[1] == 1916]
    assert view == [(144.38, -28), (152.08, 0)]
    dropped = (
        PRUNED
        | CIRCUIT
        | RETIRED
        | {
            508,
            611,
            1571,
            575,
            702,
            747,
            750,
            919,
            920,
            921,
            922,
            1010,
            1011,
            1297,
            1298,
            1299,
            1300,
            1361,
            1362,
            1363,
            1468,
            1521,
            2016,
            2041,
            2042,
            2127,
            2149,
        }
        | set(range(1600, 1620))
        | QUIET
    )
    auto = {k for k in old - new if a[k][1] == 901}
    kept_tags = {g for q in d.values() for g in tags(q)}
    assert all(a[j][51] not in kept_tags for j in auto)
    assert 611 not in new and a[611][1] == 207
    assert d[1014][1] == 84 and row(d[1014]) == row(a[1014])
    assert all(row(d[j]) == row(a[j]) for j in (610, 612, 613))
    assert old - new == dropped | auto, ((old - new) - dropped - auto, dropped - old)
    extra = [d[j][1] for j in sorted(new - old - p.ribs.keys())]
    assert extra == [35, 10, 3624, 286, 287, 1916, 1916, 747, 36, 1330], extra
    for j, beat, y in ((1517, 120.16, 22), (1516, 120.785, 124)):
        x0, y0 = final(d[j], shifts(p))
        assert abs(X(beat) - x0) < 0.002 and abs(y0 - y) < 0.002
    t0, t1 = set(c.touches), set(r.touches)
    assert t1 - t0 == set(PHRASES)
    assert all(
        64 < b < 73 or 144 < b <= 152.125 or b in (14.5, 15.25, 38.25, 179, 179.5) for b, _ in t0 - t1
    )
    assert r.touches == sorted(t1) and len(r.wave) == len(REEF) + len(SURGE)
    for j, beat, y, h in ENTRY + EXIT:
        q = d[j]
        assert abs(X.beat(q[2]) - beat) < 0.001 and q[3] == y and q[129] == h
        assert q[1] == (660 if beat in (64.36, 144.55) else 47 if j == 959 else 1331)
    assert set(b.volley) - set(p.volley) == QUIET and set(p.volley) < set(b.volley)
    assert all(j not in new and b.volley[j].actor in auto for j in QUIET)
    assert all(sh.crossing < 143.0 or sh.launch > 153.4 for sh in p.volley.values())
    # Check final positions *including* the actual trigger deltas.
    db, dp = shifts(b), shifts(p)
    for j in set(range(1522, 1534)) - {1527}:
        assert abs(d[j][3] - final(a[j], db)[1]) < 0.001 and abs(d[j][3] - final(d[j], dp)[1]) < 0.001
    for j, (dx, dy) in {
        1273: (-6, -7),
        1274: (11, 7),
        1286: (-8, 18),
        1470: (0, 19),
        1472: (24, -28),
        1477: (0, -20),
        1478: (13, 40),
        1479: (-10, 53),
        1480: (19, 0),
        1481: (2, -17),
        1483: (7, -29),
        1484: (22, -18),
        1485: (25, 24),
        1487: (28, 0),
        1488: (18, 14),
        1489: (19, 3),
        1491: (12, 18),
        1492: (18, 1),
        1495: (18, 3),
        1504: (8, -14),
        1505: (4, -18),
        1514: (5, -21),
        1551: (17, 19),
        1568: (-13, -14),
        1574: (-21, 12),
        1575: (-20, 7),
        1576: (24, 1),
        1577: (-3, 8),
        1620: (-16, 3),
        1621: (12, 0),
        1475: (-12, 7),
        1476: (20, -21),
        1506: (22, 10),
        1519: (17, -24),
        1520: (-12, 20),
        1539: (16, 20),
    }.items():
        x, y = final(a[j], db)
        xx, yy = final(d[j], dp)
        assert abs(xx - x - dx) < 0.002 and abs(yy - y - dy) < 0.002, (j, (xx - x, yy - y))
    assert all(v.get(128, 1) * 30 < 112.001 for v in p.ob if v[1] == 207)
    assert len(p.tiles[2158]) >= 4
    assert p.spawn_y == 105
    return {
        "previous": len(t0),
        "current": len(t1),
        "retired": len(old - new),
        "retired_circuit": len(CIRCUIT),
        "retired_inputs": sorted(t for t, _ in t0 - t1),
        "added_holds": len(REEF + SURGE + TRILL),
        "ship_trill": list(TRILL),
        "tightened_ship_gates": len(STROKES),
        "quay": list(PHRASES[:2]),
        "counter": list(COUNTER),
        "waves": [list(REEF), list(SURGE)],
        "changed": sorted(changed),
        "split_platforms": len(p.tiles),
        "attempted_attacks": len(p.volley),
        "wave_throws_removed": sorted(QUIET),
        "fish_shift": [24, -28],
        "final_approach_separation": round(d[1069][2] - 34.5 - d[1670][2], 2),
    }


def measure(p, rows, actual_lines):
    summary = compare(actual_lines)
    # Every ordinary structure gets an uninterrupted column that extends
    # beyond both tested camera heights. Sentries are hung on cords.
    for v in p.roots:
        lo, hi = v.rows
        assert lo < hi and v.body and all(lo <= j < hi for j in v.body)
        assert v.edge < -485 if v.side > 0 else v.edge > 750, v
        coverage = []
        for j in v.body:
            q = rows[j]
            assert q[1] == 211 and not q.get(103) and not q.get(6), (j, v, q)
            assert p.arcs[j] in tags(q)
            h = shape_size(q)[1]
            coverage.append((q[3] - h * 0.5, q[3] + h * 0.5))
        y, z = sorted([v.edge, v.y])
        for a, b in sorted(coverage):
            assert a < y + 0.17, (v, a, y)
            y = max(y, b)
        assert y > z - 0.17, (v, y, z)
    supported = {v.slot for v in p.roots}
    assert not supported.intersection(p.falls | set(p.guards))
    for j, q in enumerate(p.builtins):
        if q[1] != 3027 and q[1] in (207, 216, 1707, *PORTALS, *ORBS, *SPEED):
            assert (
                j in supported
                or p.gate_of.get(j) in supported
                or j in p.ribs
                or j in p.volley
                or j in p.sockets
                or j in p.falls
                or j in p.guards
            ), (j, q)
    assert p.rib_heads.keys() <= supported
    assert {k for vals in p.courses.values() for k in vals} == p.ribs.keys()
    assert len(SEALS) == len(set(SEALS)) == 4
    assert sum(not u for u, _, _ in p.banks.values()) == len(SEALS)
    for j, (b, u, tip, w) in p.ribs.items():
        q = rows[p.row_by_slot[j]]
        assert q[1] == 207 and p.conceal in tags(q) and q[135] == 1
        assert abs(q[3] + u * 15 * q[129] - tip) < 0.002 and abs(q[2] - X(b)) < 0.002
        assert abs(w - q[128] * 30) < 0.002
    # Recover the luminous outlines from the shipped objects. Every
    # crest has a continuous chain of visible, non-HD-only strokes. This
    # also catches gaps caused by serialization or artistic reassignment.
    from math import cos, dist, radians, sin

    covered = 0
    assert len(p.waterlines) == 4 and len(p.joins) == 22
    for (_, u), names in p.waterlines.items():
        previous = None
        for name in names:
            contour = p.banks[name][1]
            if previous is not None:
                assert previous == contour[0], name
            for k, a, b in zip(p.bank_strokes[name], contour[:-1], contour[1:], strict=True):
                o = rows[k]
                assert o[1] == 211 and not o.get(103) and p.conceal not in tags(o)
                length, h = shape_size(o)
                assert h > 2.30
                angle = radians(-o.get(6, 0))
                for side, pt in [(-1, a), (1, b)]:
                    end = (
                        o[2] + 0.5 * side * (length - 0.12) * cos(angle),
                        o[3] + u * 0.42 + 0.5 * side * (length - 0.12) * sin(angle),
                    )
                    assert dist(end, pt) < 0.035, (k, end, pt)
                covered += 1
            previous = contour[-1]
    assert covered == sum(map(len, p.bank_strokes.values()))
    summary.update(continuous_walls=4, bank_segments=covered, closed_joins=len(p.joins))
    for j, g in p.arcs.items():
        assert tags(rows[j])[-1] == g
    summary.update(
        roots=dict(Counter(v.kind for v in p.roots)),
        structures=len(supported),
        attack_anchors=len(p.volley),
        wave_surfaces=len(p.banks),
        sliced_solids=len(p.ribs),
        mirrored_seals=len(SEALS),
        faded_sprites=len(p.arcs),
    )
    return summary
