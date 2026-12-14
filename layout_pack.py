"""Eliminate redundant teleport triggers while preserving every approach animation."""

from collections import defaultdict


def prepare(p):
    # Bake the zero-time translation into the saved starting position of
    # each assembly. No snap is visible at a slow camera speed. The
    # remaining tween ends at exactly the designed coordinate.
    setup = {}
    cancels = defaultdict(list)
    groups = defaultdict(list)
    for q in p.ob:
        if q[1] == 901 and q.get(29) and not q.get(11) and not q.get(62):
            g = q[51]
            if q.get(10, 1) == 0:
                assert g not in setup
                setup[g] = q
            else:
                cancels[g].append(q)
        for group in str(q.get(57, 0)).split("."):
            groups[int(group)].append(q)
    discard = set()
    for g, marker in setup.items():
        dx, dy = marker[28], marker[29]
        if not groups[g] or len(cancels[g]) != 1:
            continue
        tween = cancels[g][0]
        assert tween[28] == -dx and tween[29] == -dy and tween[2] >= marker[2]
        # A few low decks and gears initially sat below the editor floor.
        # Keep those colliders above zero by shortening their approaches.
        low = min(q[3] for q in groups[g] if q[1] in {144, 146, 673, 742})
        if low + dy < 1:
            dy = 1 - low
            assert dy < 0
            tween[29] = -dy
            for _, i, d in p.events:
                if i == 901 and d.get(51) == g and d.get(10, 0) > 0:
                    d[29] = -dy
        for q in groups[g]:
            assert q[1] in {211, 3621, 3624, 3628, 146, 144, 742}
            q[2] = round(q[2] + dx, 3)
            y = q[3]
            q[3] = round(y + dy, 3)
            assert abs(q[3] + tween[29] - y) < 1e-5
        discard.add(g)
    p.ob = [q for q in p.ob if not (q[1] == 901 and q.get(10, 1) == 0 and q.get(51) in discard)]
    p.events = [
        (t, i, d)
        for t, i, d in p.events
        if not (i == 901 and d.get(10, 1) == 0 and d.get(51) in discard)
    ]
    # Downshift only the decorative teeth and their pivots. Round
    # hazard outlines and their collision bodies remain in both modes.
    pivots = {q[71] for q in p.ob if q[1] == 1346}
    for q in p.ob:
        if q[1] == 1346 or q[1] == 3621 and any(int(g) in pivots for g in str(q.get(57, 0)).split(".")):
            q[103] = 1
    return len(discard)
