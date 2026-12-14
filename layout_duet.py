"""Two one-button phrases with changing lead, opposite handoffs and crossovers."""

from develop import clear
from hardcraft import Axle
from interlock import Bolt
from route import X


def other(r, b, i, y, h=1.1):
    r.mode(b, i, y, h)
    r.items[-1].second = True


CROSSINGS = (30, 31, 36, 38.25)


def first(r):
    clear(r, 28, 39.54)
    # A short solo transfer sets up the first split. Snap back down
    # under the shelf just before the second ball enters the upper lane.
    r.tap(27.875)
    r.mark(27.875, 15, 90, "cross")
    r.platform(27.7, 28.565, 129, -1, "pontoon", depth=25)
    r.orb(28.375, 114, 3004, False)
    r.items[-1].d.update({6: 180, 32: 1.04})
    r.hold(28.375, 0.101)
    r.item(1813, 28.439, 15, {128: 1.48, 129: 1.13})
    r.mode(28.89, 286, 46, 1.16)
    r.platform(28, 39.6, 0, kind="ball")
    r.platform(28.13, 31.42, 231, -1, "inverted")
    r.platform(31.42, 39.1, 280, -1, "inverted")
    other(r, 29.835, 1331, 207, 1.15)
    # Two wide swaps frame a shorter call and answer in the middle.
    # The robot cuts its first jump on the black ring as the spider turns.
    r.tap(*CROSSINGS)
    r.mode(31.91, 745, 40, 1.03)
    r.platform(31.77, 34.78, 175, kind="split", depth=17)
    r.platform(32.665, 34.75, 36, kind="landing", depth=36)
    r.hold(32, 0.465)
    r.orb(32.75, 104, 1330, False)
    r.items[-1].d[32] = 1.14
    r.hold(32.75, 0.099)
    r.item(1813, 32.91, 51, {128: 1.5, 129: 1.08})
    r.hold(33.25, 0.124)
    r.mark(33.25, 51, 42, "jump")
    r.mark(32.75, 187, 90, "return")
    r.mark(33.25, 266, -90, "return")
    r.hold(34, 0.319)
    r.mark(32, 13, 42, "long")
    r.mark(34, 49, 42, "long")
    r.mark(32, 265, -90, "return")
    r.mark(34, 189, 90, "return")
    r.bed(32.26, 32.79, 0, sz=0.80)
    r.spikes(32.46, 280, 2, -1, 0.82)
    r.spikes(34.49, 175, 2, 1, 0.82)
    r.spikes(34.42, 36, 2, 1, 0.765)
    r.mode(35.69, 47, 43, 1.06)
    # Split a long crossing into a shelf catch and a shorter return.
    r.platform(36.81, 37.952, 161, kind="pontoon", depth=25)
    r.tap(37, 37.625)
    r.mark(37, 265, -90, "cross")
    r.mark(37, 14, 90, "return")
    r.mark(37.625, 175, 90, "cross")
    r.mark(37.625, 122, -90, "return")
    r.mode(39.40, 287, 55, 1.22)
    # Both pairs cross the whole chamber, once shallow and once deep.
    for j, b in enumerate(CROSSINGS):
        high = 231 if j < 2 else 280
        u = (-1) ** j
        r.mark(b, 15 if u == 1 else high - 15, 90 * u, "cross")
        r.mark(b, high - 15 if u == 1 else 15, -90 * u, "return")


def second(r):
    clear(r, 72.83, 78.95)
    r.platform(72.83, 78.95, 0, kind="ball")
    r.mode(72.97, 286, 42, 1.13)
    r.platform(72.88, 78.91, 247, -1, "inverted")
    r.tap(74)
    r.mark(74, 12, 90, "cross")
    r.mark(74, 235, -90, "return")
    # A single role change. The spider takes the lower bank as its partner
    # rolls to the roof, then they meet on opposite sides of a moving lock.
    r.mode(74.958, 1331, 210, 1.02)
    r.tap(75, 76, 76.625, 77.5, 78.25)
    for t, y1, y2, direction in [
        (75, 233, 15, -1),
        (76, 14, 232, 1),
        (76.625, 96, 151, -1),
        (77.5, 14, 232, 1),
        (78.25, 131, 184, -1),
    ]:
        r.mark(t, y1, 90 * direction, "cross")
        r.mark(t, y2, -90 * direction, "return")
    # Short inner swap, then a higher shelf. The ball has a shorter second
    # roll as the spider's shaft gets longer. The floor path alternates.
    r.platform(75.846, 76.982, 136, kind="pontoon", depth=26)
    r.platform(77.313, 78.634, 169, kind="pontoon", depth=24)
    r.spikes(76.418, 247, 1, -1, 0.69)
    r.spikes(76.31, 0, 2, 1, 0.68)
    r.spikes(77.877, 247, 1, -1, 0.63)
    r.spikes(77.913, 0, 2, 1, 0.84)
    r.spikes(78.59, 145, 1, -1, 0.63)
    r.mode(78.87, 287, 44, 1.1)


def latches():
    return [
        Bolt(30.34, 1, 17, 30.79, 231, 52, -1, 0),
        Bolt(31.29, 1, 214, 31.77, 0, 48, 1, 231),
        Bolt(32.33, 1, 188, 32.89, 0, 124, 1, 175),
        Bolt(33.015, 1, 264, 33.56, 36, 82, 1, 280),
        Bolt(34.34, 1, 265, 34.97, 0, 132, 1, 280),
        Bolt(36.34, 1, 16, 36.92, 280, 67, -1, 0),
        Bolt(37.201, 1, 122, 37.738, 0, 192, 1, 136),
        Bolt(37.859, 1, 15, 38.406, 280, 129, -1, 0),
        Bolt(38.57, 1, 265, 39.18, 0, 89, 1, 280),
        Bolt(75.88, 1, 232, 76.46, 0, 99, 1, 247),
        Bolt(76.554, 1, 151, 77.118, 0, 53, 1, 136),
        Bolt(77.316, 1, 232, 77.871, 0, 139, 1, 247),
        Bolt(78.001, 1, 184, 78.604, 0, 61, 1, 169),
    ]


def drums(r):
    for j, b in enumerate(CROSSINGS):
        h = 231 if j < 2 else 280
        r.wheels.append(
            Axle(
                X(b + (0.37 if j < 2 else 0.315)),
                h - 12 if j % 2 == 0 else 12,
                18 if j != 1 else 16,
                "ratchet",
                32 if j % 2 == 0 else -32,
            )
        )
        r.wheels.append(
            Axle(X(b - (0.205 if b == 31 else 0.215)), h * 0.48, 12 if j < 2 else 16, "bell", 43)
        )
    for b, y, s in [
        (29.11, 136, 23),
        (31.58, 183, 12),
        (33.12, 107, 16),
        (33.596, 39, 11),
        (33.60, 137, 19),
        (33.67, 244, 24),
        (32.994, 181, 13),
        (34.55, 224, 18),
        (35.29, 157, 22),
        (36.762, 83, 14),
        (37.273, 43, 19),
        (37.44, 258, 13),
        (37.884, 123, 13),
        (38.01, 163, 15),
        (38.994, 206, 16),
        (39.19, 151, 22),
        (74.094, 122, 24),
        (75.227, 209, 13),
        (75.244, 148, 15),
        (76.306, 47, 16),
        (76.917, 94, 18),
        (77.271, 84, 15),
        (77.91, 53, 23),
        (78.477, 92, 14),
    ]:
        r.wheels.append(Axle(X(b), y, s, "axle", -30 if y < 80 else 37))
