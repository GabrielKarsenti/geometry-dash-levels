"""A visual and wiring test of the exported guardian. Re-run the scene
with each release withheld to distinguish a contact from a timed break.
"""

from collections import Counter
from copy import copy
from math import dist

from board import world
from layout import X
from layout_groups import tags

from .atelier import simulation
from .guardian import BLOWS, FLAPS, HINGE, OFF, ON, VOLLEYS, curve


def catch(p, rows, index):
    q = rows[index]
    source = rows[p.boss_reactions[index]]
    assert p.trial_start <= index < p.trial_last and q[2] == source[2] and source[1] == 901
    assert q[20] == 79 and q[36] == 1 and 0 < q[10] < 0.53
    assert q[1] in (901, 1346, 1007) and p.original_groups < q[51] <= p.ng
    assert set(q) <= {1, 2, 3, 10, 11, 20, 28, 29, 30, 35, 36, 51, 57, 62, 68, 71, 85, 128, 129}
    if source.get(11):
        assert q[11] == 1 and not q.get(62) and not tags(q)
        assert all(q[k] == source[k] for k in (3, 128, 129))
    else:
        assert q[62] == source[62] == 1 and tags(q) == tags(source) and not q.get(11)
        assert any(m[1] == 3604 and m[51] in tags(q) for m in rows[: p.start_rows])
    if 71 in q:
        assert q[1] == 1346 and p.original_groups < q[71] <= p.ng
    assert not any(q[51] in tags(m) for m in rows[: p.start_rows])


def inspect(p):
    _, _, ev = simulation()
    group, lock = p.trial
    assert set(p.seals_broken) == {b.target for b in BLOWS} and set(p.attacks) == set(VOLLEYS)
    assert set(p.boss_reactions.values()) == {b.switch for b in BLOWS}
    paint = [q for q in p.ob[p.trial_start : p.trial_last] if not q.get(36)]
    # The engine batches additive light before solid ink on each plane.
    # Use the same key as the native sort in the projector. A T1 glow
    # may light up the water, but nothing may cover a physical silhouette.
    add = {i for (_, _, blended, _), i in p.ch.items() if blended}

    def depth(q):
        return q[24], -(q.get(21) in add), q.get(25, 0)

    assert all(q[20] == 48 and {lock, group} <= set(tags(q)) for q in paint)
    assert all(q[24] < 1 or (q[24] == 1 and q[21] in add and q[25] < 0) for q in paint)
    near = max(depth(q) for q in paint)
    assert all(
        near < depth(q)
        for a, b in p.skin_bindings.values()
        for q in p.ob[a:b]
        if q.get(24) and q.get(21) not in add
    )
    # Any visible parts of the protagonist, controls or hazards MUST be
    # above the entire boss illustration in both detail modes.
    assert all(q[24] >= 1 for (a, b) in p.skin_bindings.values() for q in p.ob[a:b] if q.get(24))
    active = {p.ob[j][51] for j in p.boss_reactions}
    echoes = {}
    for name, outside in (("lantern", 22), ("grip", 24), ("sun", 46)):
        for key, g in p.redeemed.items():
            a, b = p.sigils[name][key]
            assert b > a and any(not q.get(103) for q in p.ob[a:b])
            for k in range(a, b):
                assert p.ob[k][20] == outside and not p.ob[k].get(36)
                assert active.intersection(tags(p.ob[k])) == {g}
                echoes[k] = g
    assert len(p.sigils) == 3 and len(p.redeemed) == 3
    for k, q in enumerate(p.ob):
        if not q.get(36) and not active.isdisjoint(tags(q)):
            assert k in echoes or p.trial_start <= k < p.trial_last
        if q.get(51) in p.redeemed.values():
            assert q[1] == 1007 and (k in p.boss_reactions or q[35] == 0)
    trials = []
    for hit in BLOWS:
        source = hit.switch
        start = ev[source]
        m, j, g, lo, hi = p.seals_broken[hit.target]
        assert m == source and 96 < start < 111.25
        assert all({j, g} <= set(tags(q)) for q in p.ob[lo:hi])
        assert any(not q.get(103) for q in p.ob[lo:hi])
        skip = {id(p.ob[k]) for k, v in p.boss_reactions.items() if v == source}
        omitted = copy(p)
        omitted.tween = [r for r in p.tween if id(r[2]) not in skip]
        assert len(p.tween) - len(omitted.tween) == len(skip)
        lane, light, shot, anchor, destination = p.returns[source]
        assert lane == (hit.target == "heart")
        assert abs(simulation()[0].at(start, lane) - anchor[1]) < 0.05
        _, visible, _, _ = world(p, start + 0.225)
        _, dormant, _, _ = world(omitted, start + 0.225)
        assert visible[light][2] > 0.97 and dormant[light][2] == 0
        for at in (164.55, 187.62, 191.45):
            lit = world(p, at)[1]
            skipped = world(omitted, at)[1]
            assert all(lit[mark][2] == 1 for mark in p.redeemed.values())
            assert [key for key, mark in p.redeemed.items() if skipped[mark][2] < 0.5] == [hit.target]
        assert dist((anchor[0] + visible[shot][0], anchor[1] + visible[shot][1]), destination) < 0.01
        _, old, _, _ = world(p, start - 0.02)
        _, new, turn, _ = world(p, start + 1.05)
        _, failed, turn2, _ = world(omitted, start + 1.05)
        assert old[g][2] > 0.999 and new[g][2] < 0.001 and failed[g][2] > 0.999
        assert dist(failed[j][:2], (0, 0)) < 0.0001 and not turn2.get(j)
        assert dist(new[j][:2], hit.recoil) < 0.001
        assert abs(turn[j][0][1] + hit.spin) < 0.001
        dark, free = p.eye_groups
        if source == BLOWS[-1].switch:
            assert failed[dark][2] > 0.999 and failed[free][2] < 0.001
            assert new[dark][2] < 0.001 and new[free][2] > 0.999
        trials.append(
            {
                "piece": hit.target,
                "beat": round(start, 3),
                "activation": "orb" if p.ob[m].get(62) else "gate",
                "on_contact": "detached",
                "return_from_icon": lane + 1,
                "on_omission": "intact",
                "recall_beats": [164.55, 187.62, 191.45],
            }
        )
    checks = []
    for j, (a, b, origin, end, bolt, halo, trail) in p.attacks.items():
        assert p.ob[j][1] == 1707
        _, gs, _, _ = world(p, b)
        q = p.ob[j]
        expected = (q[2] - X(b) + sum(gs[g][0] for g in tags(q)), q[3] + sum(gs[g][1] for g in tags(q)))
        endpoint = (origin[0] + gs[bolt][0], origin[1] + gs[bolt][1])
        assert dist(endpoint, expected) < 0.16, (j, endpoint, expected)
        assert (
            dist(expected, end) < 0.02
            and gs[halo][2] > 0.6
            and min(gs[g][2] for g in (bolt, trail[-1])) > 0.25
        )
        _, over, _, _ = world(p, X.beat(q[2]) + 0.24)
        assert over[halo][2] < 0.07
        checks.append(dist(endpoint, expected))
    frames, schedule = p.boss_frames
    inks = Counter(g for q in paint if not q.get(103) for g in tags(q))
    assert all(inks[g] > 10 for g in frames.values())
    total = 0
    for at, key in schedule:
        _, gs, rots, _ = world(p, at + 0.006)
        for sign, wing in p.flap_axes.items():
            assert all(pivot == p.boss_axis[-1] for pivot, _, _ in rots[wing])
            angle = sum(a for _, a, _ in rots[wing])
            assert abs(angle - sign * HINGE * curve(at + 0.006, FLAPS)[0]) < 0.11, (sign, angle, at)
        assert [n for n, g in frames.items() if gs[g][2] > 0.001] == [key]
        total += 1
    assert world(p, ON - 0.2)[1][group][2] == world(p, OFF + 0.2)[1][group][2] == 0
    return {
        "volley_count": len(checks),
        "endpoint_error_units": round(max(checks), 5),
        "breaks": trials,
        "poses": len(frames),
        "continuous_fin_hinges": len(p.flap_axes),
        "mark_rows": len(echoes),
        "pose_changes": total,
        "time_window": [ON, OFF],
        "objects": len(paint),
        "over_player": False,
    }
