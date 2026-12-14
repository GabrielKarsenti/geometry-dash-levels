"""Oceangate. Native orb actions drive retractable sluices.
Event numbers follow the G.js Event IDs table. Only the first matching action
after each listener is armed can spawn the corresponding one-shot move.
"""

from canvas import T
from layout_channels import solid_rect
from route import X

# See https://github.com/g-js-api/G.js/blob/main/tutorials/Event%20IDs.md
EVENT = {36: 34, 141: 35, 1333: 36, 84: 37, 1022: 38, 1330: 39, 1704: 41, 1751: 42, 3004: 43}
# Old position checks that could be tripped without using the intended orb.
REPLACED = {4.836, 7.50, 14.11, 46.976, 116.998, 140.171, 159.432}

# Orb, location of bolt, low edge, high edge, width, direction.
# Low shutters retract into the floor. Hanging shutters lift clear of the roof.
PORTS = (
    (5.125, 6.023, 0, 145, 21, -1),
    (7.125, 7.848, 34, 184, 20, 1),
    (7.625, 8.213, 0, 146, 16, -1),
    (13.625, 14.282, 0, 117, 18, -1),
    (14.125, 14.834, 35, 238, 17, 1),
    (15.25, 15.903, 0, 92, 24, -1),
    (27.065, 27.647, 0, 111, 30, -1),
    (47, 47.704, 43, 179, 16, 1),
    (60, 60.658, 23, 159, 23, 1),
    (62.50, 63.014, 0, 95, 21, -1),
    (81.375, 82.143, 0, 117, 32, -1),
    (88.995, 89.797, 12, 144, 30, 1),
    (92.5, 93.268, 0, 184, 18, -1),
    (99.75, 100.378, 0, 149, 29, -1),
    (116.75, 117.632, 0, 248, 19, -1),
    (117.875, 118.482, 0, 126, 33, -1),
    (128.48, 129.206, 57, 189, 30, 1),
    (130.21, 130.88, 13, 141, 22, 1),
    (140, 140.769, 0, 119, 21, -1),
    (147.5, 148.107, 0, 166, 31, -1),
    (156.63, 157.246, 0, 145, 27, -1),
    (159, 159.756, 0, 144, 21, -1),
    (162.5, 163.31, 0, 215, 20, -1),
    (173.5, 174.255, 89, 232, 16, 1),
    (175, 175.81, 0, 120, 22, -1),
)


def mount(p, r):
    objects = {round(X.beat(o.x), 4): o for o in r.items if o.i in EVENT}
    r.valves = {}
    for beat, exit_b, low, high, width, direction in PORTS:
        orb = objects[beat]
        start = X.beat(orb.x - 77)
        # Exclude all neighboring orbs of the same kind, even at the edges of
        # their activation boxes. A different color cannot release this gate.
        assert [
            q for q in objects.values() if q.i == orb.i and X(start) - 48 <= q.x <= X(exit_b) + 48
        ] == [orb]
        assert X(exit_b) - orb.x - width / 2 - 15 > 40
        group = p.group(f"valve {beat:g}")
        release = p.group(f"orb {beat:g} opens valve")
        r.valves[group] = beat
        solid_rect(
            p, X(exit_b), (low + high) / 2, width, high - low, p.labels["natural surfaces"], group
        )
        p.trigger(start, 3604, {51: release, 430: EVENT[orb.i]}, 7)
        dy = (high + 12) * -1 if direction < 0 else max(high - low + 10, 249 - low)
        p.obj(
            901,
            orb.x,
            751,
            {20: 82, 36: 1, 51: group, 57: release, 62: 1, 28: 0, 29: dy, 10: T * 0.29, 30: 3, 85: 2},
        )
