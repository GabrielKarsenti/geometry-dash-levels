"""Offline stage blocking from the player's accepted 17b input score."""

from math import cos, radians, sin

import numpy as np

from canvas import Canvas
from layout_motion import Motion
from layout_rehearsal import course
from layout_sweep import Sweep, groups
from render_plan import montage
from route import X


def pose():
    p, r = course("OG17b")
    m = Motion(p, r).run()
    sweep = Sweep(m)
    assert not m.bad and not sweep.impacts
    return p, r, m, sweep


def empty(m):
    q = Canvas(X, 1)
    q.m = m
    q.spin = np.zeros_like(m.ys)
    for i in range(2):
        rot = 0
        for j in range(1, len(m.b)):
            if m.modes[i, j] == "cube" and abs(m.ys[i, j] - m.ys[i, j - 1]) > 0.005:
                rot -= 1.79 * m.inv[i, j]
            else:
                rot = round(rot / 90) * 90
            q.spin[i, j] = rot
    # Measured camera bands are separate from the player motion.
    q.bands = ([0.0, 190.0], [111.0, 111.0])
    q.height = np.zeros_like(m.b)
    q.pivots = {}
    q.clusters = []
    return q


def baseline():
    p, _r, m, s = pose()
    q = empty(m)
    q.ch = p.ch.copy()
    for a in p.ob:
        if not X(77) < a[2] < X(101):
            continue
        scale = a.get(32, 1)
        x, y = a[2], a[3]
        w = 30 * a.get(128, 1) * scale
        h = 30 * a.get(129, 1) * scale
        with q.place(x, y, g=list(groups(a))):
            if a[1] == 146:
                col = "e5a76d" if a[21] == 7 else "284960"
                q.rect(0, 0, w, h, col, -14)
                if w > 38:
                    q.rect(0, (h / 2 - 1.6) * (-1 if y > 140 else 1), w, 3.2, "8fe5df", -13)
            elif a[1] == 742:
                for angle in range(0, 360, 45):
                    q.shape(
                        3628,
                        14 * scale * cos(radians(angle)),
                        14 * scale * sin(radians(angle)),
                        11 * scale,
                        10 * scale,
                        "ff8164",
                        0,
                        angle - 90,
                    )
                q.dot(0, 0, 29 * scale, "ff8164", 1)
                q.dot(0, 0, 22 * scale, "4a233c", 2)
                q.dot(0, 0, 8 * scale, "ffbd7b", 3)
            elif a[1] == 144:
                q.shape(3628, 0, 0, w, h, "ffc789", 0, 180 if a.get(5) or a.get(6) else 0)
            else:
                q.ob.append(a)
    q.rect(X(90), -120, 4800, 240, "1c344b", -60)
    q.rect(X(90), -1, 4800, 2, "80b9c3", -59)
    q.tween = sorted([*p.events, *[(t, 901, row) for t, row in s.open.values()]], key=lambda z: z[0])
    q.clusters = [((), (), 1000000, tuple(range(len(q.ob))), [(o, groups(o)) for o in q.ob])]
    return q


if __name__ == "__main__":
    q = baseline()
    montage(
        q,
        [86.88, 87.27, 87.86, 89.9, 90.1, 91.86, 92.24, 94.08],
        w=500,
        n=2,
        aspect=16 / 9,
        name="ocean_gate/boards/select.jpg",
    )
