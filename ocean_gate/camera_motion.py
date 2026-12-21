"""Eased framing at musical phrases. Positions use the native editor's units.

Both tracks are added after the immutable course, so moving the camera can
never move the portal, change the held input or delay its activation.
"""

from bisect import bisect_right

from board import ease
from canvas import T
from layout import X

# (beat, zoom, duration in beats). Preserve the base score's entrance
# zooms. Let the shot linger rather than pumping on successive clicks.
LENS = (
    (0.20, 0.952, 1.30),
    (1.68, 0.784, 2.32),
    (16.92, 0.79, 3.08),
    (21, 0.892, 2.4),
    (29.5, 0.716, 2.75),
    (33, 0.787, 2.75),
    (46.25, 0.845, 2.5),
    (49.75, 0.922, 2.25),
    (53.5, 0.794, 3),
    (58, 0.873, 2.74),
    (65.5, 0.817, 3.5),
    (70, 0.705, 2.60),
    (89, 0.915, 3),
    (96.5, 0.854, 2.5),
    (100, 0.717, 2.75),
    (108.5, 0.814, 3.5),
    (115, 0.738, 2.75),
    (123.75, 0.758, 3),
    (132.25, 0.718, 2.52),
    (137, 0.872, 3),
    (153.5, 0.851, 3),
    (167.25, 0.785, 2.50),
    (170.75, 0.868, 2.5),
    (177.25, 0.756, 2.35),
    (180, 0.704, 2.36),
    (184, 0.699, 1.75),
)

# (beat, look ahead, vertical bias, duration in beats). Move with the
# contour of a string of jumps rather than chasing the avatar vertex by
# vertex. Give the wave a stationary axis and release before the rescue.
TRACK = (
    (1.44, 14, 20, 1.82),
    (4.46, 10, -7, 1.83),
    (6.58, 5, 6, 1.55),
    (8.98, 24, -10, 2.46),
    (11.78, 9, -18, 1.62),
    (14.1, 0, 0, 1.82),
    (16.95, 14, 8, 2.65),
    (21, 20, -20, 2.79),
    (24.15, 4, 7, 2.73),
    (27.5, 20, -24, 3.45),
    (32, 10, -15, 3.52),
    (36.5, 24, -26, 2.15),
    (38.94, 32, -42, 2.22),
    (41.75, 18, 8, 3.14),
    (45, 28, -11, 2.25),
    (47.82, 8, 14, 2.19),
    (51.1, 18, -11, 2.47),
    (54.5, 10, 17, 2.64),
    (58.5, 24, -8, 2.44),
    (62.1, 28, -37, 2.66),
    (66.44, 12, -23, 3.26),
    (70, 27, -38, 2.91),
    (73.5, 10, -23, 3),
    (78, 0, 0, 2.04),
    (80.45, 18, 8, 3.15),
    (84.88, 11, -12, 2.4),
    (88.5, 20, -21, 2.35),
    (91, 5, 7, 2.13),
    (94, 0, 0, 1.52),
    (96.4, 10, 15, 1.82),
    (99, 24, -23, 3.38),
    (103.75, 10, -20, 2.95),
    (107, 20, -34, 2.32),
    (109.68, 8, 11, 3.74),
    (115.2, 19, 22, 2.51),
    (118.08, 12, -13, 2.91),
    (122, 26, 8, 2.92),
    (125.4, 11, -12, 2.5),
    (128.3, 15, 6, 1.87),
    (130.5, 28, -40, 2.36),
    (134.5, 18, -22, 2.36),
    (137, 9, 3, 1.92),
    (139.5, 23, -7, 1.96),
    (142, 0, 0, 2.08),
    # The two native alignment keys at 144.38 and 152.08 own this shot.
    (153.7, 19, -11, 1.74),
    (155.75, 8, 10, 2.12),
    (158.5, 0, 0, 1.72),
    (160.95, 14, 9, 2.15),
    (164.1, 20, -13, 2.72),
    (167.54, 7, 15, 2.57),
    (171.3, 20, -8, 2.34),
    (174, 34, -44, 2.91),
    (177.4, 23, -29, 2.15),
    (179.77, 33, -47, 1.87),
    (181.9, 19, -23, 2.3),
    (184.32, 0, 0, 2),
)


def direct(p):
    for b, z, n in LENS:
        p.zoom(b, z, n)
    for b, x, y, n in TRACK:
        p.trigger(b, 1916, {28: x, 29: y, 10: n * T, 30: 1, 85: 2, 64: 1, 67: 1}, 6)


def read(p):
    # The base bands already model the original split-camera correction.
    # Read only the additional editor offsets from the saved numeric rows.
    rows = sorted((X.beat(o[2]), o) for o in p.ob[p.start_rows :] if o[1] == 1916)
    beats = [a for a, _ in rows]

    def extra(b):
        k = bisect_right(beats, b) - 1
        if k < 0:
            return 0.0, 0.0
        a, q = rows[k]
        t = ease((b - a) * T / q[10], q[30])
        prev = rows[k - 1][1] if k else {28: 0, 29: 0}
        return tuple((1 - t) * prev[i] + t * q[i] for i in (28, 29))

    return extra


def check(p, rows):
    """Check the recovered numeric tracks against the multi-speed score."""
    from itertools import pairwise

    from score_cuts import SPEED_MAP
    from tempo import Clock

    clock = Clock(SPEED_MAP)
    after = rows[p.start_rows :]
    for i, score, fields in ((1913, LENS, (371,)), (1916, TRACK, (28, 29))):
        keys = [q for q in after if q[1] == i]
        for q, (at, *params, n) in zip(keys, score, strict=True):
            assert abs(clock.beat(q[2]) - at) < 0.00001
            assert abs(q[10] - n * T) < 0.00001 and q[30] == 1 and q[85] == 2
            assert [q[k] for k in fields] == params
        times = sorted((clock.beat(q[2]), q[10] / T) for q in rows if q[1] == i)
        for (at, n), (b, _) in pairwise(times):
            assert at + n <= b + 0.0001, (i, at, n, b)
    assert all(q[36] == 1 and not q.get(103) for q in rows if q[1] in (1913, 1916))
    shifts = [(clock.beat(q[2]), q[28], q[29]) for q in rows if q[1] == 1916]
    assert [(round(t, 2), x, y) for t, x, y in shifts if 144 <= t < 153.6] == [
        (144.38, 0, -28),
        (152.08, 0, 0),
    ]
    assert TRACK[-1][0] + TRACK[-1][-1] < 186.58
    return {
        "pans": len(shifts),
        "zooms": sum(q[1] == 1913 for q in rows),
        "new_pans": len(TRACK),
        "new_zooms": len(LENS),
        "dual_axis_held": True,
    }
