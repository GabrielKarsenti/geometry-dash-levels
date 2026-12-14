"""Validate the boundary between the approved route and the new film."""

from collections import Counter

from canvas import T
from layout import X
from layout_groups import tags

from .homecoming import BLOOM, CUT, START, STOP


def verify_cut(p, rows):
    from .audit import ART, LIGHT, VISUAL

    tail = rows[p.cut_index :]
    assert abs(X.beat(p.end_x) - 186.58) < 1e-4
    assert X(186.8) < X(BLOOM) < X(CUT) < X(STOP) < p.finish_x
    assert X(STOP) + 317 <= p.finish_x and p.finish_x < X(STOP + 2)
    assert X(187.67) > p.end_x + 30
    assert not any(o[1] in (1612, 33, 3600) for o in rows[: p.cut_index])
    # This is an explicit allowlist for the non-interactive coda. Only
    # the side camera's own mantle is allowed as a previous destination.
    assert {o[1] for o in tail}.issubset(ART | LIGHT | VISUAL | {33, 1612, 3600})
    assert Counter(q[1] for q in tail if q[1] in (1612, 33, 3600)) == {1612: 1, 33: 1, 3600: 1}
    stops = [q for q in tail if q[1] in (1612, 33, 3600)]
    for q in stops:
        assert not q.get(103) and not q.get(62) and not q.get(11)
        assert q[36] == 1 and q[20] == 80 and not tags(q)
        if q[1] == 3600:
            assert q[2] == round(X(STOP), 3) and q[460] == q[487] == 1
            assert set(q) == {1, 2, 3, 20, 36, 71, 460, 487}
            tip = q[71]
        else:
            assert q[2] == round(X(CUT), 3) and set(q) == {1, 2, 3, 20, 36}
    (target,) = [q for q in rows if tip in tags(q)]
    assert target[1] == 3621 and target[2] == p.finish_x and not target.get(103)
    assert next(key[1] for key, val in p.ch.items() if val == target[21]) == 0
    first = p.labels["voyage | after the last gate"]
    track = p.labels["voyage | tracking"]
    flash = p.labels["voyage | sun through glass"]
    latch = p.carry[0]
    # No detail mode removes the camera or substitutes a different route.
    for q in tail:
        if q[1] in ART:
            if q == target:
                continue
            gs = set(tags(q))
            assert track in gs and len(gs.intersection({first, flash})) == 1
            assert q[20] in (44, 45, 46, 47) and q[24] >= 3
            # Only the three read-only gill marks receive light from the
            # earlier fight. Their motion belongs entirely to the coda.
            prior = {g for g in gs if g < first}
            if prior:
                assert len(prior) == 1 and prior <= set(p.redeemed.values()) and q[20] == 46
                assert p.labels["voyage | back of the rider"] in gs
                assert first in gs and q[24] >= 5
        if q[1] in VISUAL:
            assert q[51] >= first or (q[51] == latch and q[1] == 1007 and q[2] > X(188.28))
    (travel,) = [q for q in tail if q[1] == 901 and q[51] == track]
    assert travel[58] and travel[2] == round(X(START), 3)
    assert travel[10] > (STOP - START) * T
    for group, onset in ((first, CUT - 0.07), (flash, BLOOM)):
        ramps = sorted((q[2], q) for q in tail if q[1] == 1007 and q[51] == group)
        assert ramps[0][0] < X(175.1) and ramps[0][1][35] == 0
        assert ramps[1][0] == round(X(onset), 3)
        assert all(not q.get(103) for _, q in ramps)
    poses = set(p.poses.values())
    assert len(poses) >= 20
    for full in (True, False):
        alive = [q for q in tail if full or not q.get(103)]
        for g in poses:
            assert sum(1 for q in alive if g in tags(q)) > 20
        # Alpha switches for the hand-drawn strokes must form a partition
        # even after they are rounded to the game's numeric precision.
        transitions = {}
        for q in alive:
            if q[1] == 1007 and q[51] in poses:
                assert q[10] == 0
                transitions.setdefault(q[2], {})[q[51]] = q[35]
        active = set()
        for x, steps in sorted(transitions.items()):
            for g, v in steps.items():
                if v:
                    active.add(g)
                else:
                    active.discard(g)
            if x > X(188):
                assert len(active) == 1
    return {
        "last_door_beat": X.beat(p.end_x),
        "coda_controls": 0,
        "aft_poses": len(poses),
        "wing_switches": len(p.wing_keys),
        "final_dash_beat": 185,
        "turn_beat": CUT,
        "end_trigger_beat": STOP,
        "end_seconds": round(STOP * T, 4),
        "seconds_after_gate": round((STOP - X.beat(p.end_x)) * T, 4),
        "seconds_added_to_previous_projection": round((STOP - 187.76) * T, 4),
        "coda_objects": len(tail),
        "coda_visual_only": True,
    }
