"""Spike profiles fitted to the measured flight path, in editor units."""

from pathlib import Path

import numpy as np

from route import X
from score_cuts import REFERENCE

# Balance the two sides on the measured mini-ship run. Both columns
# move together where possible, rather than widening the whole passage.
SHIP_LIPS = {
    # beat: (bottom shift, top shift)
    41: (0, 2),
    41.71: (-4, -2),
    42.29: (-9, -10),
    42.74: (1, -5),
    43.59: (1, -6),
    44.17: (-8, -14),
    44.86: (-8, -13),
    45.61: (8, -4),
    46.17: (-3, -18),
}


def refit(r):
    path = np.load(Path("checks/TL01-flight.npz"))
    x = path["x"]
    track = path["heights"].copy()
    from layout_air import change

    late = (x >= REFERENCE(132)) & (x < REFERENCE(136.2))
    track[late] += change(np.array([REFERENCE.beat(t) for t in x[late]]))

    def height(xx, side, reach):
        xx = REFERENCE(X.beat(xx))
        return float(np.min(side * track[np.abs(x - xx) <= reach]) * side)

    for f in r.forms:
        if f.kind == "diamond":
            continue
        u = 1 if f.height > 0 else -1
        if 132.5 < f.b < 135.8:
            # Stagger opposite faces. Cut across one passage and lift
            # back through the next rather than passing equal columns.
            f.b = {
                132.86: 132.76,
                133.19: 133.24,
                133.87: 133.76,
                134.29: 134.44,
                134.9: 134.91,
                135.3: 135.34,
            }.get(f.b, f.b) + (0.068 if u > 0 else -0.068)
        b = f.b
        if f.kind == "wing":
            # Weave between paired tooth tips. The outer lips are shaped so
            # the measured ship path also clears with its leading corner.
            if b > 136:
                continue
            ship = 40 < b < 46.62
            w = min(f.width, 24 if ship else 18)
            if b in (41, 132.2):
                w = min(f.width, 28)
            f.width = w
            mini = 43.5 < b < 45.8
            room = (12.25 if mini else 12.0) if ship else 6.8
            if ship and b > 43:
                room += 16 if u == 1 and 45.45 < b < 46.4 else 7 if u == 1 else 4
            if b < 13 or 46 < b < 47.4 or 49.4 < b < 50 or b >= 135.7:
                room += 2
            if b < 13:
                room -= 1.0 if b == 11.04 and u == 1 else 4.0
            if b > 130:
                room += 3.25 if b > 134.7 else 1.8
            # Leave room to recover from the long descent into the last flap.
            if 135.17 < b < 135.53:
                room += 21.5
            elif b > 135.53:
                room += 14.0
            elif b > 134.8:
                room += 10.0
            elif 133.29 < b < 133.32 and u > 0:
                room += 2.2
            elif b == 46.17 and u < 0:
                room += 4.0
            # With the new visible teeth, a rise through these two edges
            # could hit both on adjacent frames. Keep the other tips in place.
            if (b == 11.55 and u == -1) or (b == 12 and u == 1):
                room += 6.25
            # Align point and player center. Flaring the outer lips means
            # a slightly early dive can still clear the side of the column.
            ys = height(f.x, u, 18)
            target = ys - u * (15 + room)
            extent = 14 if w < 20 else 17
            base = target - u * extent
            edge = height(f.x, u, 15 + w * 0.875) - u * (15 + room)
            if u * (base - edge) > 0:
                base = edge
            if u * (base - f.y) < 10:
                continue
            size = min(0.80, u * (target - base) / 30)
            if size < 0.32:
                continue
            if b in SHIP_LIPS:
                base += SHIP_LIPS[b][u < 0]
            f.height = base - f.y
            f.points = [(f.x, base, u, size)]
            if b in SHIP_LIPS:
                # One broad tooth replaces each cluster of two or three.
                f.tooth_width = 1.53 * w
                continue
            if w >= 23:
                opposite = -1 if (b * 100) % 3 > 1 else 1
                dx = opposite * w * 0.56
                top = height(f.x + dx, u, 18.5) - u * (15 + room)
                height2 = min(12, (top - base) * u)
                if height2 > 7:
                    f.points.append((f.x + dx, base, u, height2 / 30))
                if mini and u * (height(f.x - dx, u, 15) - base) > 32:
                    f.points.append((f.x - dx, base, u, 0.35))


def arm(r):
    from layout_channels import in_wave
    from layout_hw import Array

    for f in r.forms:
        if in_wave(f.b):
            continue
        pts = getattr(f, "points", None)
        if pts:
            r.arrays.append(Array(pts, "coral", None, f.g))
    # In each memory phrase a transfer inverts the ball. The second press
    # comes off the new ceiling, before this short tooth. All lanes match.
    for box in r.musicboxes:
        for k in box.notes:
            for y in box.lanes:
                pos = k.b + ((0.71 if k.b < 100 else 0.674) if k.switch else 0.185)
                r.arrays.append(Array([(X(pos), y + 71, -1, 0.67)], "coral", None, 0))
