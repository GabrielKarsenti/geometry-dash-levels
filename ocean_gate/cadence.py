"""Check the fore- and after-strokes against the measured song, not just the speed keys."""

from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np

from canvas import OFFSET, SONG, T
from layout import X
from layout_groups import tags
from safe import sha


def inspect(p):
    filename = Path("study", f"energy{SONG}.npz")
    with np.load(filename) as fp:
        assert float(fp["T"]) == T
        beat = (fp["t"] - OFFSET) / T
        flux = np.maximum(0, fp["env"])
        bass = fp["bands"][0]
        high = fp["bands"][-1]
        measured = float(fp["phase"])

    def window(b):
        k = (beat >= b) & (beat < b + 4)
        return np.array((bass[k].mean(), high[k].mean(), flux[k].mean()))

    # The drop is the first sustained bass and percussion attack after
    # the setup. The first pronounced decay in both measures ends it.
    opens = [
        i
        for i in range(80, 113, 4)
        if window(i)[0] > 0.4 and window(i - 4)[0] < 0.12 and window(i)[2] > 3 * window(i - 4)[2]
    ]
    assert 96 in opens
    closes = [
        i
        for i in range(100, 177, 4)
        if window(i)[0] < 0.4 * window(i - 4)[0] and window(i)[2] < 0.35 * window(i - 4)[2]
    ]
    assert closes[0] == 160
    end = closes[0]
    assert dict(X.changes)[end] == 1 and dict(X.changes)[96] == 4
    moments = [(v.launch, v.kind) for v in p.volley.values()]
    moments += [(t, "gate") for _, t, *_ in p.summon.values()]
    moments += [(t, "refracted light") for _, t in p.cipher_surge]
    moments.sort()
    assert len(moments) == 45 and moments[0][0] >= 96 and moments[-1][0] < end
    assert 0 < end - max(v.crossing for v in p.volley.values()) < 0.48
    # Every phrase of the fight has a visible pressure event in both modes.
    bars = [sum(b <= t < b + 4 for t, _ in moments) for b in range(96, 160, 4)]
    assert min(bars) > 0
    source, _ = p.knockout
    from .atelier import simulation

    hit = simulation()[2][source]
    assert 0 < (end - hit) * T < 0.5
    return {
        "analysis": sha(filename.read_bytes()),
        "song": SONG,
        "phase_ms": round(1000 * measured, 2),
        "song_offset_s": OFFSET,
        "start_s": 96 * T,
        "end_s": end * T,
        "source_release_s": end * T + OFFSET,
        "delta_last_hit_to_release_s": round((end - hit) * T, 4),
        "means": [
            "30–140 Hz relative magnitude",
            "4–14 kHz relative magnitude",
            "positive spectral flux above mean",
        ],
        "previous_bar": window(end - 4).astype(float).round(4).tolist(),
        "next_bar": window(end).astype(float).round(4).tolist(),
        "attacks_per_bar": bars,
        "actions": dict(Counter(k for _, k in moments)),
        "longest_pause_s": round(T * max(b[0] - a[0] for a, b in pairwise(moments)), 4),
    }


def fin_check(p):
    anchors = {a: g for g, a in p.return_joints}
    assert len(anchors) == 5
    controls = defaultdict(list)
    front = defaultdict(set)
    for q in p.ob[p.start_rows :]:
        if q[1] == 1346 and q.get(71) in anchors:
            assert q[51] == anchors[q[71]]
            controls[q[51]].append(q)
        if not q.get(36):
            groups = set(tags(q))
            for a in groups & anchors.keys():
                assert a not in front and p.first_return in groups and not q.get(103)
                front[a] = groups
    assert set(controls) == set(anchors.values()) and set(front) == set(anchors)
    for i, (g, a) in enumerate(p.return_joints):
        if i < 3:
            assert {q[0] for q in p.return_joints[:i]} <= front[a]
        moves = sorted(controls[g], key=lambda q: q[2])
        assert len(moves) == (6 if i < 3 else 4)
        assert all(q[30] == 1 for q in moves)
        assert min(q[68] for q in moves) < 0 < max(q[68] for q in moves)
        assert all((X.beat(y[2]) - X.beat(x[2])) * T > x[10] for x, y in pairwise(moves))
        assert all(p.first_return in tags(q) for q in p.ob[p.start_rows :] if g in tags(q))
    return {
        "linked_tail_joints": 3,
        "counterstroked_fins": 2,
        "curved_keys": sum(map(len, controls.values())),
    }
