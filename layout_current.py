"""Moving pier decks, tide gates and linked banks for the gameplay pass."""

from collections import defaultdict

from layout_channels import solid_rect
from route import X

# Each list entry describes a surface that actually carries a player.
# Design coordinates refer to the position at takeoff, not touchdown.
ELEVATORS = {
    # left edge: (start beat, end beat, stroke)
    3.030: (3.375, 3.84, 16),
    16.640: (16.86, 17.35, 11),
    21.988: (22.225, 22.615, 12),
    25.530: (25.87, 26.22, 14),
    49.710: (50.40, 51.23, 31),
    56.390: (56.87, 57.32, 15),
    65.890: (66.15, 66.60, 16),
    85.520: (85.87, 86.72, 6),
    90.620: (91.05, 91.81, 25),
    115.420: (115.75, 116.10, 12),
    128.585: (128.90, 129.34, 15),
    153.960: (154.235, 154.62, 12),
    164.050: (164.39, 164.84, 17),
    170.650: (171.19, 171.79, 21),
    173.602: (174.14, 174.39, 9),
}


def deck(p, a, j):
    b = X.beat(a.l)
    left = round(b, 3)
    if left in ELEVATORS:
        start, finish, rise = ELEVATORS[left]
        a.g = p.group(f"elevator {left}")
        a.dy = -a.up * rise
        p.move(b - 2.8, a.g, 0, a.dy, 0)
        p.move(start, a.g, 0, -a.dy, finish - start, ease=1)
        return
    if a.kind in ("gallery", "lockbase", "pool", "split") or b < 2.7 or (a.y == 0 and a.up == 1):
        return
    # Change the approach vector across each phrase. Wider piers cross the
    # screen together, with railings and teeth carried by the same move.
    a.g = p.group(f"sliding block {j}")
    direction = (-1, 1, 0, 1, -1, 0, 1, 0)[j % 8]
    dx = direction * (31 if X.speed(b) in (1, 0) else 53)
    a.dy = -min(76, max(11, int(a.y * 0.46))) if a.up == 1 else (84 if a.y < 270 else 58)
    if a.kind == "landing":
        dx = 0
    if b >= 183.8:
        a.dy = -21 if a.up == 1 else 38
        dx = 0
    # Conclude the approach before the icon's leading corner arrives.
    lead = 1.66 if X.speed(b) == 4 else 1.85
    ready = 0.38 if X.speed(b) == 1 else 0.30
    p.move(b - lead - 1.1, a.g, dx, a.dy, 0)
    p.move(b - lead, a.g, -dx, -a.dy, lead - ready, ease=1)


def banks(p, r):
    # Share triggers between neighboring objects. Alternate the direction
    # of travel between roof teeth, mid-height drums and submerged teeth.
    buckets = defaultdict(list)
    moving = {d[51] for b, i, d in p.events if i == 901}
    for w in r.wheels:
        if w.parent or w.g in moving or w.b < 2.6:
            continue
        side = 1 if w.y < 25 or w.y >= 126 else -1
        buckets[(int(w.b / 1.18), side)].append(w)
    for (k, side), batch in buckets.items():
        group = p.group("undertow " + str(k) + " " + str(side))
        for w in batch:
            w.parent = group
        lead = min(X.beat(w.x - w.radius) for w in batch)
        dy = side * (30 + 9 * (k % 3))
        if side < 0:
            dy = max(dy, -min(w.y for w in batch) + 2)
        p.move(lead - 2.2, group, 0, dy, 0)
        p.move(lead - 1.32, group, 0, -dy, 0.97, ease=1)
    for field in r.arrays:
        if field.g or field.kind != "coral" or field.b < 2.4:
            continue
        x, y, u, size = field.points[0]
        field.g = p.group()
        b = X.beat(x - 15 * size)
        dy = 20 if y < 25 and u == 1 else -34 if u == 1 else 34
        p.move(b - 2.25, field.g, 0, dy, 0)
        p.move(b - 1.37, field.g, 0, -dy, 1.0, ease=1)


# Both edges of the aperture travel in the same direction. They remain
# separated throughout the animation and never require a hidden switch.
PASSAGES = (
    # beat, center, open height, initial displacement, jaw offset
    (42.984, 175, 132, -45, 0.065),
    (45.240, 222, 116, 46, 0.085),
    (178.82, 113, 128, 48, 0.080),
    (182.37, 157, 111, -44, 0.077),
    (183.94, 111, 119, 42, 0.071),
)


def channels(p, r):
    r.open_water = set()
    for b, center, gap, shift, stagger in PASSAGES:
        for u in (-1, 1):
            g = p.group(f"tideway {b} {u}")
            r.open_water.add(g)
            edge = center + u * gap / 2
            h = edge + max(0, shift) + 7 if u < 0 else 435 - edge
            x = X(b + u * stagger)
            solid_rect(p, x, edge + u * h / 2 + shift, 21, h, p.labels["natural surfaces"], g)
            p.move(b - 1.36 + u * stagger, g, 0, -shift, 1.35, ease=1)
