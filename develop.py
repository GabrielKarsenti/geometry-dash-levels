"""Demon arrangement. Each input below is a single-button action in a playtest."""

from itertools import pairwise

from route import X


def clear(r, a, b):
    for kind in ["touches", "spines", "marks", "items", "blocks", "shaft"]:

        def beat(q, kind=kind):
            if kind == "items":
                return X.beat(q.x)
            if kind == "blocks":
                return X.beat(q.x)
            if kind in ("marks", "spines"):
                return X.beat(q[0])
            return q[0]

        setattr(r, kind, [q for q in getattr(r, kind) if not a <= beat(q) < b])


def clock_duet(r):
    clear(r, 28, 39.6)
    r.mode(28.24, 286, 50, 1.11)
    r.mode(29.52, 1331, 279, 1.36)
    r.mode(34.09, 12, 269, 1.13)
    r.mode(39.09, 287, 56, 1.2)
    r.platform(28, 39.54, 0, kind="ball")
    # The first two levers are short and the third opens into a much deeper well.
    r.platform(29.37, 31.90, 210, kind="split", depth=96)
    r.platform(31.90, 38.87, 182, kind="split", depth=52)
    r.platform(30.335, 30.79, 310, -1, "inverted")
    r.platform(30.79, 32.53, 282, -1, "inverted")
    r.platform(32.53, 38.78, 310, -1, "inverted")
    times = [30, 31, 32.3125, 33.3125, 34.625, 35.75, 36.875, 38]
    r.tap(*times)
    for j, (b, e) in enumerate(pairwise(times + [38.93])):
        s = (-1) ** j
        cross = 114 if j < 2 else 130
        h = 0 if s > 0 else cross
        r.mark(b, h + 12 * s, 90 * s, "ball")
        r.spikes(b + (e - b) * 0.49, h, 2 + (j == 2), s, 0.74 if j == 2 else 0.92)
        if j < 4:
            u = (310, 210, 282, 182)[j]
            r.mark(b, u - 13 * s, -90 * s, "spider")
            r.spikes(b + (e - b) * 0.5, 310 if j == 2 else u, 3 if j not in (1, 2) else 2, -s, 0.91)
        else:
            r.mark(b, 298, -42, "jump")
            r.spikes(b + 0.437, 310, 2, -1, 0.92)
        r.shaft.append((b, h, cross - h, s))


def flight(r):
    clear(r, 40.8, 55.7)
    r.ship = [(41, 0.76), (42.6, 0.6), (44, 0.48), (45.4, 0.69)]
    r.touches += r.ship
    r.mode(46.64, 111, 190, 2.34)
    r.tap(47.25, 48.46, 49.62)
    r.mode(50.45, 660, 192, 2.65)
    mini = [(51.12, 0.68), (52.19, 0.38), (53.32, 0.70), (54.48, 0.40)]
    r.touches += mini
    r.ship += mini


def switches(r):
    clear(r, 64, 79)
    r.rail(64, 68.4, 0, [65, 66.125, 66.875, 67.5], [0, 201, 44, 235, 0], "spider")
    r.mode(68.09, 47, 46, 1.11)
    r.rail(68.4, 72.46, 0, [68.625, 69.625, 70.625, 71.625], [0, 184, 46, 207, 0], "ball")
    r.mode(72.45, 1331, 51, 1.16)
    r.rail(
        72.46,
        78.95,
        0,
        [73, 73.625, 74.25, 75, 75.625, 76.25, 77, 78],
        [0, 235, 69, 185, 46, 211, 16, 186, 0],
        "spider",
    )


def undertow(r):
    clear(r, 96.2, 119.6)
    r.wave = [
        (97, 1),
        (98.5, 0.5),
        (99.5, 0.75),
        (101, 0.5),
        (102, 0.5),
        (104, 0.75),
        (105.125, 1.875),
        (108.125, 0.5),
        (110.375, 0.625),
        (112.5, 0.55),
        (113.75, 0.51),
        (115, 0.46),
        (116.25, 0.58),
        (117.75, 0.49),
    ]
    r.touches += r.wave
    r.mode(102.61, 286, 190, 1.97)
    r.mode(111.92, 12, 49, 1.37)
    r.mode(119.04, 287, 52, 1.24)
    r.items = [q for q in r.items if not (q.i == 12 and 119.5 < X.beat(q.x) < 119.9)]
    r.platform(111.95, 119.56, 0, kind="wake")
    for j, (b, d) in enumerate(r.wave[-5:]):
        r.mark(b, 12, 42)
        r.spikes(b + 0.46, 0, [2, 3, 2, 3, 3][j])
        r.mark(b, 372, -42)


def redesign(r):
    clock_duet(r)
    flight(r)
    switches(r)
    undertow(r)
    from phrases import compose

    compose(r)
