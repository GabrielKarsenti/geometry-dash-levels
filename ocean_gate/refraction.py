"""Slow pressure waves on the painted distance, never on the playfield.

BG through B2 only. The nearest painted reef, the player, cues, hazards,
and portal symbols are in front of this range. The pair of incoming waves
marks the *entrances* to the memory locks, not individual answers.
"""

from layout import X

# beat of opening, direction and strength of each crest, elapsed beats to
# disable. Allow the last wave ample time to travel out of the frame.
TIDES = (
    (9.46, ((10.0, 0.047, False),), 13.82),
    (38.45, ((39.47, 0.052, False), (42.8, 0.082, True), (46.76, 0.066, False)), 50.33),
    (54.1, ((54.98, 0.080, False), (58.24, 0.057, True)), 62.06),
    (67.14, ((67.77, 0.105, True), (72.62, 0.082, False)), 76.41),
    (95.54, ((96, 0.097, False),), 99.92),
    (130.32, ((131.35, 0.062, False), (134.33, 0.061, True)), 138.1),
    (147.31, ((147.97, 0.123, True), (152.29, 0.084, False)), 156.17),
    (175.86, ((176.94, 0.039, False), (181.52, 0.052, True), (183.96, 0.06, False)), 186.50),
)


def waves(p):
    for begin, pulses, end in TIDES:
        p.trigger(begin, 2904, {196: 1, 197: 6, 103: 1}, 10)
        for b, power, invert in pulses:
            data = {
                103: 1,
                175: 1.09 if invert else 1.18,
                176: power,
                179: 0.83,
                180: 0.48,
                181: 0.24,
                182: 0.64,
            }
            if invert:
                data.update({184: 1, 183: 0.32, 191: 1.08})
            p.trigger(b, 2905, data, 11)
        p.trigger(end, 2904, {192: 1, 196: 1, 197: 6, 103: 1}, 10)


def inspect(p, rows):
    effects = [q for q in rows if q[1] in (2904, 2905)]
    active = False
    n = i = 0
    prev = -1
    for q in effects:
        assert q[36] == q[103] == 1 and q[20] == 80 and q[2] > prev
        prev = q[2]
        if q[1] == 2904:
            assert set(q) <= {1, 2, 3, 20, 36, 103, 192, 196, 197}
            assert q[196] == 1 and q[197] == 6
            assert active == bool(q.get(192))
            active = not active
        else:
            assert active and set(q) <= {
                1,
                2,
                3,
                20,
                36,
                103,
                175,
                176,
                179,
                180,
                181,
                182,
                183,
                184,
                191,
            }
            assert 0 < q[176] < 0.13 and q[181] > 0.21 and q[182] > 0.5
            n += 1
            i += q.get(184, 0)
    assert not active and len(effects) == 2 * len(TIDES) + n
    assert n == sum(len(row[1]) for row in TIDES)
    assert 186.49 < X.beat(prev) < 186.58
    # Every collider skin and cue lives above the refracting range.
    assert all(
        q[24] >= 1 for lo, hi in p.skin_bindings.values() for q in rows[lo:hi] if q.get(24) is not None
    )
    return {
        "scenes": len(TIDES),
        "waves": n,
        "inward": i,
        "through": "B2",
        "last": round(X.beat(prev), 3),
    }
