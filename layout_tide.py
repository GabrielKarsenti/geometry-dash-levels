"""The first drop moves through a chain of tide locks. Align the doors to Aura's backbeat."""

from canvas import T
from develop import clear
from hardcraft import Axle
from interlock import Bolt
from layout_channels import solid_rect
from layout_cut import arch, cross, dash, plunge, ring, snap, step
from layout_sunset import EXIT, height
from route import X
from tunnel import HEIGHT, Form


def route(r):
    clear(r, 46.64, 63.38)
    r.ship = [(b, t) for b, t in r.ship if b < 46.64]
    r.wave = []
    # Fall out of the ship onto the approach. The first snap makes the
    # launch height independent of how much lift the ship kept on entry.
    r.mode(46.77, 12, 220, 1.62)
    step(r, 46.765, 47.756, 48, 48)
    snap(r, 47, 150, 48)
    r.items[-2].d.pop(32)
    r.items[-2].d.update({128: 1.12, 129: 2.26})
    r.jump(47.50, 48, 0)
    arch(r, 47.177, 47.61, 154)
    r.spikes(47.368, 154, 1, -1, 0.82)
    step(r, 47.78, 49.64, 74, 74)
    arch(r, 47.86, 49.48, 175)
    r.spikes(48.387, 74, 2, 1, 0.71)
    r.spikes(48.977, 175, 2, -1, 0.68)
    # Carry one breath over two beats. The held line passes both shutters
    # before a snap to the ceiling, then the ball rolls to the pickup.
    dash(r, 48, 130, 0, 1.75, 130)
    ring(r, 50, 108, 3004, 1.20, 0, 0.105)
    arch(r, 49.71, 51.88, 211)
    r.item(1813, 50.046, 226, {128: 1.52, 129: 1.1})
    r.mode(50.30, 47, 219, 1.1)
    step(r, 49.76, 50.89, 52, 52)
    cross(r, 51.5, 211, -1)
    r.spikes(51.887, 211, 2, -1, 0.74)
    r.platform(51.045, 52.18, 29)
    dash(r, 52, 94, -26, 0.44, 126)
    # Two offbeat transfers replace the four equal wall taps. The lower
    # landing retracts the next overhead gate as the cube portal approaches.
    step(r, 52.265, 53.735, 79, 79)
    r.mode(52.72, 1331, 104, 1.18)
    arch(r, 51.955, 54.353, 194)
    cross(r, 53.5, 79, 1)
    r.spikes(53.755, 79, 1, 1, 0.64)
    step(r, 53.819, 54.314, 84, 33)
    cross(r, 54, 194, -1)
    r.spikes(54.272, 194, 1, -1, 0.68)
    arch(r, 54.43, 54.825, 246)
    r.platform(54.319, 55.186, 54)
    r.mode(54.795, 12, 86, 1.12)

    # Rise across an angled pressure lock. The pair on the return
    # journey open around a downward dash from a held robot jump.
    r.jump(55, 54, 0)
    step(r, 55.254, 55.938, 77, 77)
    arch(r, 54.864, 55.59, 202)
    r.spikes(55.43, 202, 1, -1, 0.73)
    dash(r, 55.5, 138, -28, 0.75, 211, True)
    arch(r, 55.78, 56.82, 293)
    step(r, 56.105, 56.383, 142, 142)
    snap(r, 56.50, 234, 90)
    r.items[-2].d[32] = 1.30
    r.mode(56.94, 745, 126, 1.16)
    r.platform(56.39, 57.688, 90)
    arch(r, 56.855, 57.517, 173)
    r.mark(57.5, 104, 43)
    r.hold(57.50, 0.416)
    dash(r, 58, 182, 32, 0.875, 87)
    step(r, 57.79, 58.341, 100, 100)
    arch(r, 57.718, 58.404, 235)
    r.platform(58.617, 59.739, 45)
    arch(r, 58.598, 59.425, 163)
    r.hold(59.50, 0.235)
    r.mark(59.5, 59, 45)
    plunge(r, 60, 114, 25)
    r.platform(59.805, 61.11, 25)
    arch(r, 59.565, 60.419, 166)
    r.spikes(59.764, 166, 2, -1, 0.65)
    r.mode(60.351, 47, 52, 1.13)

    # Ball return. A low roll goes through the rising lock, reverses
    # down the back of it, then sails through a side pocket to the exit.
    arch(r, 60.45, 61.87, 176)
    cross(r, 60.75, 25, 1)
    r.spikes(61.125, 25, 2, 1, 0.65)
    cross(r, 61.5, 176, -1)
    r.spikes(61.86, 176, 2, -1, 0.67)
    r.platform(61.286, 62.787, 0)
    ring(r, 62, 60, 36, 1.15)
    arch(r, 61.964, 62.85, 187)
    plunge(r, 62.5, 149, 0)
    r.items[-2].d[32] = 1.30
    r.platform(62.787, 64, 0)
    r.mode(63.22, 12, 47, 1.26)
    r.touches.sort()


def geometry(r):
    r.forms = [f for f in r.forms if not 46.5 < f.b < 63.4]
    r.wheels = [w for w in r.wheels if not 46.5 < w.b < 63.4]
    for y, u, width in [(165, 1, 20), (290, -1, 21)]:
        root = 0 if u == 1 else HEIGHT
        h = y - root - 15 * u
        f = Form(46.59, root, width, h, "wing")
        f.dy = -u * 58
        f.points = [(X(f.b) + dx, root + h, u, 0.50) for dx in (-6.5, 6.5)]
        r.forms.append(f)


def wheels(r):
    for b, y, radius in [
        (47.296, 126, 19),
        (47.769, 51, 21),
        (49.65, 49, 20),
        (50.36, 102, 25),
        (51.23, 128, 21),
        (51.877, 34, 19),
        (52.171, 42, 15),
        (52.873, 162, 19),
        (53.20, 159, 16),
        (53.742, 116, 14),
        (54.31, 143, 16),
        (54.727, 143, 25),
        (55.243, 42, 18),
        (55.693, 91, 21),
        (56.285, 286, 22),
        (56.706, 184, 17),
        (57.28, 59, 24),
        (57.78, 215, 18),
        (58.17, 94, 20),
        (58.60, 31, 22),
        (59.796, 39, 16),
        (60.328, 117, 21),
        (60.95, 163, 18),
        (61.456, 76, 24),
        (61.975, 7, 12),
        (62.11, 178, 15),
        (62.403, 61, 18),
        (62.873, 140, 20),
    ]:
        r.wheels.append(Axle(X(b), y, radius, "axle", -30 if y < 90 else 38))


def latches():
    return [
        Bolt(46.976, 0, 53, 47.704, 177, 129, -1, 48),
        Bolt(50.18, 0, 222, 50.806, 0, 173, 1, 211),
        Bolt(52.23, 0, 102, 52.89, 194, 115, -1, 79),
        Bolt(53.156, 0, 93, 53.74, 0, 145, 1, 79),
        Bolt(53.74, 0, 180, 54.365, 246, 163, -1, 194),
        Bolt(54.21, 0, 98, 54.901, 0, 135, 1, 84),
        Bolt(56.744, 0, 105, 57.41, 173, 83, -1, 90),
        Bolt(59.211, 0, 60, 59.802, 25, 131, 1, 45),
        Bolt(60.46, 0, 40, 61.214, 176, 124, -1, 25),
        Bolt(61.342, 0, 161, 61.88, 0, 146, 1, 176),
        Bolt(62.308, 0, 118, 62.895, 0, 149, 1, 145),
    ]


# Each pair opens a slot around the path of the dash. The beams move
# apart only when the player reaches the preceding sensor.
DOORS = [
    (48.10, 130, 48.592, 130, 30),
    (48.934, 130, 49.521, 134, 31),
    (55.592, 145, 56.13, 202, 42),
    (58.069, 177, 58.656, 109, 44),
]


def door(p, r):
    hidden = p.labels["natural surfaces"]
    r.tide_gates = []
    sunset = (185.82, height(X(185.82)), EXIT, height(X(EXIT)), 32)
    for j, (when, y, b, slot, gap) in enumerate([*DOORS, sunset]):
        for side in (-1, 1):
            g = p.group(f"iris {j} {side}")
            r.tide_gates.append(g)
            h = slot if side < 0 else 371 - slot
            solid_rect(p, X(b), slot + side * h / 2, 21, h, hidden, g)
            p.obj(
                901,
                X(when),
                y,
                {
                    11: 1,
                    36: 1,
                    20: 81,
                    10: 0.33 * T,
                    30: 3,
                    85: 2,
                    28: 0,
                    29: gap * side,
                    51: g,
                    128: 1.08,
                    129: 1.7,
                },
            )
