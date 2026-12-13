"""Reciprocal bolts on the causeway. Each is driven by the other player's movement."""

from dataclasses import dataclass

from canvas import T
from route import X
from tunnel import solid_rect


@dataclass
class Bolt:
    read: float
    lane: int
    y: int
    gate: float
    root: int
    height: int
    sense: int
    face: int
    group: int = 0
    channel: int = 0

    @property
    def delta(self):
        return -self.sense * (self.height + 6)

    @property
    def duration(self):
        return 0.27 if self.lane else 0.30


def fit(p, r):
    r.bolts = [
        Bolt(30.19, 1, 225, 30.690, 114, 60, -1, 210),
        Bolt(31.52, 0, 16, 32.040, 282, 51, -1, 0),
        Bolt(34.925, 1, 228, 35.445, 130, 40, -1, 182),
        Bolt(36.27, 0, 16, 36.802, 310, 57, -1, 0),
        Bolt(38.285, 1, 244, 38.840, 0, 58, 1, 310),
    ]
    for j, k in enumerate(r.bolts):
        k.group = p.group(f"latch {j + 1}")
        solid_rect(
            p,
            X(k.gate),
            k.root + k.sense * k.height / 2,
            16,
            k.height,
            p.labels["natural surfaces"],
            k.group,
        )
        p.obj(
            901,
            X(k.read),
            k.y,
            {
                11: 1,
                36: 1,
                20: 81,
                10: k.duration * T,
                30: 3,
                85: 2,
                28: 0,
                29: k.delta,
                51: k.group,
                128: 1.04,
                129: 0.96,
            },
        )


def dress(p, r):
    from signalwork import contact_light
    from vectors import gem, tooth

    rim = "f2ad6c"
    iv = "fff2ae"
    sh = "221832"
    for j, k in enumerate(r.bolts):
        start, end = X(k.read), X(k.gate)
        c = k.channel = p.color("c87248", key=f"latch {j}")
        contact_light(p, start, k.y, c, "66fff9", 1.04, 0.96)
        # A small telltale hovers on a double rail fixed to the side that operates it.
        sign = -1 if k.face > 250 else 1
        with p.place(start, k.face, z=29, layer=43):
            p.rect(0, sign * 1.75, 41, 6.5, sh, 1)
            p.rect(0, sign * 2.43, 37, 3.5, c, 2)
            p.rect(0, sign * 3, 25, 1.4, iv, 3)
            for d in (-1, 1):
                p.rect(15 * d, 6 * sign, 2.3, 6.5, c, 1)
                p.dot(15 * d, 9 * sign, 3.7, iv, 2)
            # Downward flying cube and robot read a floating receiver.
            yy = k.y - k.face
            if abs(yy) > 22:
                p.rect(0, yy * 0.5, 1.3, abs(yy), ("ffedae", 0.44), 1, hd=True)
                for d in (-1, 1):
                    p.line(7 * d, yy + 5, 12 * d, yy, 2, c, 3)
                    p.line(7 * d, yy - 5, 12 * d, yy, 2, c, 3)
            else:
                yy = sign * 11
            p.glow(0, yy, 69, 52, c, 3, hd=True)
        # The link passes inside the dark central truss. The two end studs
        # use the same colour as the bolt, including on the reduced-detail route.
        z = 161 if j < 2 else 156
        with p.place(z=6, layer=43):
            h = 11 if j < 2 else 7
            for s in (-1, 1):
                p.line(start, z + s * h, end, z - s * h, 2.8, sh, 1)
                p.line(start, z + s * h, end, z - s * h, 1.28, c, 2)
                p.dot(start, z + s * h, 4.1, c, 3)
                p.dot(end, z - s * h, 4.1, c, 3)
            for x in (start, end):
                p.rect(x, z, 3.6, h * 2, sh, 1)
                p.rect(x, z, 1.7, h * 2, c, 2)
                gem(p, x, z, 12.5, 17, sh, 2)
                gem(p, x, z, 9.2, 13.5, c, 3)
                gem(p, x, z, 3.3, 6, iv, 4, hd=True)
            for u in (0.28, 0.72):
                x = start + (end - start) * u
                p.dot(x, z, 4.2, c, 3, hd=True)
        # A copper bolt retracts *into* the pier, clear of its opposite face.
        d = k.sense
        h = k.height
        with p.place(end, k.root, z=21, layer=43):
            with p.place(g=k.group):
                p.rect(0, d * h / 2, 17.5, h, sh, 1)
                p.rect(0, d * h / 2, 13, h - 1, rim, 2)
                p.rect(0, d * h / 2, 9.8, h - 1, sh, 3)
                for n in range(3):
                    tooth(p, 0, d * (9 + n * (h - 19) / 3), 7, 5, 180 if d > 0 else 0, c, 4)
                p.rect(0, d * (h - 6), 21, 12, sh, 5)
                p.rect(0, d * (h - 7), 17, 6, c, 6)
                p.rect(0, d * (h - 2), 20, 2, iv, 7)
                gem(p, 0, d * (h - 7), 6.8, 7.7, iv, 7)
            p.rect(0, -2 * d, 26, 9, sh, 9)
            p.rect(0, -2 * d, 22, 4, c, 10)
            for s in (-1, 1):
                p.dot(11 * s, -2 * d, 3.6, iv, 11)


def audit(p):
    """Remove each trigger from the export in a local, in-memory scenario.
    Require a new collision in the other lane, with no unrelated misses.
    Also delay all five by 60ms, using the full body in the sweep.
    """
    import numpy as np

    from audit_motion import translate
    from clearance import Sweep, groups

    m = p.m
    s = p.sweep
    pairs = []
    gids = {k.group for k in m.r.bolts}

    class Delay(Sweep):
        def touch(self, q):
            arrival = super().touch(q)
            if arrival is None or q[51] not in gids:
                return arrival
            return (arrival[0] + 0.060 / T, *arrival[1:])

    delayed = Delay(m, solid_ratio=1.0)
    assert not delayed.misses and all(q[3] >= -0.01 for q in delayed.results)
    masks = {q[51]: read for q, read in p.contact_log if q[1] == 1006}
    for k in m.r.bolts:
        label, beat, lane, _, _player_x = s.contacts[k.group]
        at, q = s.open[k.group]
        assert lane == k.lane and masks[k.channel][1] == k.lane
        assert abs(masks[k.channel][0] - at) < 0.0001
        (wall,) = [o for o in p.ob if o[1] == 146 and k.group in groups(o)]
        left = wall[2] - wall[128] * 15 - 15
        i = int(np.searchsorted(m.x, left))
        limit = m.b[i]
        remaining = round(float(((limit - at) * T - q[10]) * 1000), 2)
        assert remaining > 60
        assert abs(float(translate(q, at, limit)) - k.delta) < 0.01

        class Miss(Sweep):
            def touch(self, t, block=k.group):
                return None if t[51] == block else super().touch(t)

        blocked = Miss(m)
        assert blocked.misses == [label]
        (bad,) = [q for q in blocked.results if q[3] < -0.01]
        assert bad[1] == label and bad[2] == 1 - lane
        pairs.append(
            [
                label,
                beat,
                int(lane + 1),
                m.modes[lane, round(at / m.step)],
                m.modes[1 - lane, i],
                remaining,
                round(bad[3], 1),
            ]
        )
    return pairs
