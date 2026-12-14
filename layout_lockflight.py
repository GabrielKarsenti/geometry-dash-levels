"""First wave. Catch the pickup, carry the downbeat through two shutters and cut down."""

from canvas import T
from layout_channels import solid_rect
from route import X
from tunnel import HEIGHT, Form

DROP = 48
TRACK = 126
STOP = 50.08
LOCKS = ((48.27, 48.90), (49.01, 49.65))
PHRASE = (
    (47, 0.41),
    (48, 2),
    (50.50, 0.5),
    (51.625, 0.4375),
    (52.625, 0.875),
    (54.50, 0.75),
    (56.25, 0.50),
    (58.625, 0.375),
    (59.5, 0.375),
    (60.375, 0.75),
    (61.625, 0.625),
)


def route(r):
    from develop import clear

    clear(r, 46.64, 63.38)
    r.ship = [(a, d) for a, d in r.ship if a < 46.64]
    r.wave = list(PHRASE)
    r.touches.extend(PHRASE)
    r.mode(46.77, 660, 222, 1.42)
    r.mark(47, 160, 45, "jump")
    # Entry cue, rising inverse and the shallower green return all have a
    # real S block. Hold through the streak, release just outside the gate.
    for b, y, kind, angle, width, height, end, ey in [
        (DROP, TRACK, 1704, 0, 0.84, 1.32, STOP, TRACK),
        (52.625, 18, 1751, -32, 1.09, 1.19, 53.553, 156),
        (60.375, 18, 1704, -24, 1.10, 1.21, 61.18, 99),
    ]:
        r.orb(b, y, kind, False)
        r.items[-1].d.update({128: width, 129: height, 6: angle})
        r.item(1829, end, ey, {128: 0.88, 129: 3.90})
        r.dash.append((b, end, y))
    r.mode(55.92, 101, 333, 1.63)
    r.mode(57.53, 10, 346, 1.55)
    r.mode(57.95, 99, 158, 1.83)
    r.mode(63.25, 12, 42, 1.42)
    r.platform(62.95, 64, 0)
    r.touches.sort()


def geometry(r):
    r.forms = [f for f in r.forms if not 46.5 < f.b < 55.5]
    r.wheels = [w for w in r.wheels if not 46.5 < w.b < 55.41]
    # Left and right banks are separate carriages. Each point and its
    # visible body have the same move group and settle before first contact.
    for b, y, u, w, n in [
        (46.59, 165, 1, 20, 2),
        (46.59, 290, -1, 21, 2),
    ]:
        root = 0 if u == 1 else HEIGHT
        h = y - root - 15 * u
        a = Form(b, root, w, h, "wing")
        a.dy = -u * (58 if b < 48 else 84)
        a.points = [(X(b) + (k - (n - 1) / 2) * 13, root + h, u, 0.50) for k in range(n)]
        r.forms.append(a)


def door(p, r):
    hidden = p.labels["natural surfaces"]
    r.wave_gates = []
    for j, (read, gate) in enumerate(LOCKS):
        for s in [1, -1]:
            g = p.group(f"latch wave {j} {s}")
            r.wave_gates.append((g, s, j))
            solid_rect(p, X(gate), TRACK + 96 * s, 16, 192, hidden, g)
            p.obj(
                901,
                X(read),
                TRACK,
                {
                    11: 1,
                    36: 1,
                    20: 81,
                    10: 0.38 * T,
                    30: 3,
                    85: 2,
                    28: 0,
                    29: 34 * s,
                    51: g,
                    128: 1.38,
                    129: 1.66,
                },
            )


def guide(p, r):
    from signalwork import contact_light
    from vectors import gem, tooth

    with p.place(layer=3):
        for j, (read, gate) in enumerate(LOCKS):
            c = p.color("ffbc72", key=f"wave relay {j}")
            contact_light(p, X(read), TRACK, c, "83fff2", 1.38, 1.66)
            for g, s, idx in r.wave_gates:
                if j != idx:
                    continue
                with p.place(X(gate), TRACK, g=g, z=7):
                    p.rect(0, s * 96, 16, 192, "764764", 0)
                    p.rect(0, s * 96, 10, 192, "121e36", 1)
                    p.rect(0, s * 1.75, 18, 4, c, 3)
                    for k in range(2):
                        p.rect(0, s * (10 + 6 * k), 9, 1.8, c, 3)
                    gem(p, 0, s * 69, 8, 14, c, 3)
        # Two streaks light in sequence. The downstroke at the mouth of the
        # chute marks the release. Neither obscures the wave's center line.
        for i in range(8):
            b = DROP + 0.25 * i
            c = p.color("356379", key=f"dash light {i}")
            p.pulse(b, c, "a4ffe0", 0.52)
            for s in (-1, 1):
                p.rect(X(b + 0.13), TRACK + s * 20, 33, 1.7, c, 3)
        for j in range(2):
            tooth(p, X(50) + 6 * j, TRACK - 15 - 7 * j, 10, 6, 180, "ffda68", 8)
        for t, y in [
            (50.75, 13),
            (54.5, HEIGHT - 13),
            (56.25, HEIGHT - 12),
            (58.625, 13),
            (61.625, 13),
        ]:
            gem(p, X(t), y, 7, 10, "ffda68", 9)
        for t, y, u in [(53.5, 156, 1), (61.125, 99, -1)]:
            for k in (1, 2):
                tooth(p, X(t) + 6 * k, y + u * (11 + 7 * k), 10, 6, 0 if u > 0 else 180, "ffda68", 8)
        for t in (51.625, 52.625, 55.25, 55.92, 56.75, 57.53, 57.95, 59.375, 60.375, 62.25):
            p.pulse(t, "a393f3" if t < 57.53 else "79e9dd", "f8fbef", 0.41)
        p.pulse(47, "a393f3", "ffebd9", 0.48)
        p.pulse(48, "79e9dd", "f8fbef", 0.61)
        p.pulse(50, "a393f3", "a7ffff", 0.49)
