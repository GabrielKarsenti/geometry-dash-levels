"""Mechanical choreography of the five paired ship doors, in Ocean gate only.

Leave every panel's width, height, x and destination untouched. Open from
the route center before the ship can reach either lip. No new collision
pieces, no change to the source layout, and no change to the input chart.
"""

from canvas import T
from layout import X
from layout_current import PASSAGES
from layout_groups import tags


def split_flights(rows):
    # Match each jaw by its one controlling group. This also works on the
    # uncompressed diagnostic group numbers used in the offline rehearsal.
    handles = {q[51]: i for i, q in enumerate(rows) if q[1] == 901}
    old = {}
    for b, center, gap, initial, stagger in PASSAGES:
        # Closed like the two halves of a lock. Gold thread spans the join.
        lead = 1.75 if b < 100 else 1.625
        duration = 0.875 if b < 100 else 0.8125
        for direction in (-1, 1):
            x = X(b + direction * stagger)
            (j,) = (
                j for j, q in enumerate(rows)
                if q[1] == 207 and abs(q[2] - x) < 0.002 and q[21] == (9 if direction < 0 else 10)
            )
            slab = rows[j]
            (k,) = (handles[g] for g in tags(slab) if g in handles)
            move = rows[k]
            assert move[29] == -initial and move[28] == 0 and move[30] == 1
            assert not move.get(11) and not move.get(62)
            old[j] = slab.copy()
            old[k] = move.copy()
            end = slab[3] + move[29]
            assert abs(end - direction * slab[129] * 15 - center - direction * gap / 2) < 0.002
            slab[3] = end - direction * gap / 2
            move[29] = direction * gap / 2
            move[2] = round(X(b - lead), 3)
            move[10] = round(duration * T, 5)
            # Lead is checked against a deliberately larger early-contact box.
            assert slab[2] - X(X.beat(move[2]) + move[10] / T) > 95
            assert abs(end - slab[3] - move[29]) < 1e-5
    assert len(old) == 20
    return old


def verify_flights(rows, originals):
    """Check encoded destination, allowed field changes and earliest contact."""
    deltas = {}
    for j, orig in originals.items():
        q = rows[j]
        allowed = {3} if q[1] == 207 else {2, 10, 29}
        assert q.keys() == orig.keys()
        assert {k for k in orig if q[k] != orig[k]} == allowed
        if q[1] != 207:
            continue
        (k,) = (k for k, r in originals.items() if r[1] == 901 and r[51] in tags(q))
        event = rows[k]
        old_event = originals[k]
        u = 1 if q[21] == 10 else -1
        assert u * event[29] > 0 and event[28] == 0
        assert abs(q[3] + event[29] - orig[3] - old_event[29]) < 1e-4
        start = X.beat(event[2])
        clear = start + event[10] / T
        lead = q[2] - X(clear)
        assert lead > 95
        deltas[j] = {
            "start": round(start,4),
            "open": round(clear,4),
            "direction": "top" if u == 1 else "bottom",
            "distance": event[29],
            "margin_blocks": round((lead - q[128] * 15 - 15)/30,2),
            "edge": round(q[3]+event[29] - u*q[129]*15,3),
        }
    assert len(deltas) == 10
    return deltas
