"""Gameplay-first rendering. Native solids, spikes and saws do double duty as the visible layout."""

from layout_ink import banner, missed_return
from route import X

SOLID = 207
SPIKE = 216
BLADE = 1707
BODY = {SOLID: 146, SPIKE: 144, BLADE: 742}
SHUT = "ffa85d"
RED = "ff725f"
WHITE = "fff6ca"


def jump_indicators(p, r):
    """One static shape per cue, independent of the moving collision groups."""
    # Use the current score so new jumps and inverted partners keep their timing.
    beats = {round(X(b), 3) for b, _ in r.touches}
    with p.place(layer=3):
        for x, y, angle, kind in r.marks:
            assert round(x, 3) in beats
            if kind in ("cross", "return"):
                color = "84ebec" if kind == "return" else WHITE
                p.shape(3628, x, y, 10, 8, color, 10, 0 if angle > 0 else 180)
            else:
                p.shape(3624, x, y, 8, 11, "ffda68", 10)
        for orb in r.items:
            if orb.i in (1330, 3004):
                up = orb.i == 3004 and not orb.d.get(6)
                p.shape(3628, orb.x, orb.y + (28 if up else -28), 10, 7, WHITE, 10, 0 if up else 180)


def draw(p, r):
    # The memory destination markers are the only generated shapes in the
    # mechanical pass. Keep them intact, including the duplicate lane targets.
    def g(q):
        return tuple(map(int, str(q.get(57, 0)).split(".")))

    hidden = p.labels["natural surfaces"]
    # Keep the entire course readable without a stack of background tiles.
    p.initial.update({1000: "091427", 1001: "0c1930", 1009: "0a172a"})
    p.ob = [q for q in p.ob if not (q[1] == 1007 and q.get(51) == hidden)]
    p.events = [(b, i, d) for b, i, d in p.events if not (i == 1007 and d.get(51) == hidden)]
    levers = {k.group for k in r.bolts}
    levers.update(r.tide_gates)
    levers.update(r.valves)
    shutters = {i for box in r.musicboxes for key in box.notes for i in key.gates}
    overhead = {f.g for f in r.forms if f.height < 0}
    overhead.update(b.g for b in r.blocks if b.up == -1 and b.g)
    # Assign colors before emitting objects. No detached collision proxies
    # on ordinary platforms, memory doors, gears or spikes.
    # Long pool beds don't need a whole row of independent spins.
    stationary = {w.g for w in r.wheels if w.kind in ("boil", "barnacle", "crown")}
    for q in p.ob:
        if q[1] not in (144, 146, 673, 742):
            continue
        tags = g(q)
        assert tags[0] == hidden
        assert q[1] != 673
        q.pop(135, None)
        q.update({64: 1, 67: 1, 96: 1, 24: 1, 25: -15})
        if q[1] == 146:
            q[1] = SOLID
            if shutters.intersection(tags):
                color = "ed8262"
            elif levers.intersection(tags):
                color = SHUT
            elif r.open_water.intersection(tags):
                color = "31798b" if q[3] < 175 else "505c92"
            elif overhead.intersection(tags):
                color = "58558b"
            else:
                color = "336782" if q[3] < 165 else "4b517e"
            q.update({21: p.color(color), 22: p.color(color), 20: 1})
        elif q[1] == 144:
            q.update({1: SPIKE, 21: p.color(RED), 22: p.color(WHITE), 20: 2, 25: 6})
        else:
            if q[32] > 1.45 and not stationary.intersection(tags):
                q.pop(98, None)
            q.update({1: BLADE, 21: p.color(RED), 22: p.color("ffa568"), 20: 2, 25: 6})
    with p.place(layer=3):
        # Keep the O/X puzzle independent of the jump indicators.
        for j, box in enumerate(r.musicboxes):
            banner(p, box, j)
            for k in box.notes:
                p.alpha(k.b + 0.20, k.group, 0, 0.14)
    missed_return(p, r.musicboxes[0])
    # Append the visuals last so every gameplay row and color index stays stable.
    jump_indicators(p, r)


def normalize(p, rows):
    """Represent native collision pieces in the common sweep's vocabulary."""
    hidden = p.labels["natural surfaces"]
    out = []
    for q in rows:
        q = q.copy()
        tags = list(map(int, str(q.get(57, 0)).split(".")))
        if tags[0] == hidden:
            assert q[1] in BODY
            q[1] = BODY[q[1]]
            q[135] = 1
        out.append(q)
    return out
