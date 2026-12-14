"""Fit the faster lines to shorter windows, preserving the new lock timings."""

from hardcraft import Axle
from route import X

# Each is a specific counter to an offbeat alternative which cleared a prior build.
# Upper and lower edges alternate. No change to the double-press pattern.
STOPS = (
    (1.8301, 85, 16),
    (3.5218, 115, 16),
    (3.8301, 140, 16),
    (8.8981, 215, 17),
    (13.0801, 115, 16),
    (19.0667, 190, 17),
    (23.5941, 115, 15),
    (26.091, 205, 22),
    (34.0274, 130, 16),
    (66.2465, 185, 18),
    (74.4382, 235, 16),
    (82.8301, 115, 17),
    (94.3981, 155, 15),
    (95.2378, 55, 12),
    (100.4278, 110, 17),
    (107.2583, 220, 12),
    (108.1778, 245, 18),
    (109.5528, 250, 16),
    (110.6778, 245, 15),
    (112.6037, 90, 15),
    (116.2204, 150, 16),
    (118.625, 120, 16),
    (121.31, 20, 16),
    (122.4088, 110, 18),
    (125.9088, 165, 17),
    (126.6276, 40, 18),
    (127.4088, 105, 16),
    (128.3084, 110, 16),
    (130.0066, 125, 15),
    (136.6982, 100, 16),
    (137.5441, 225, 16),
    (139.2203, 190, 17),
    (139.3899, 80, 16),
    (140.9641, 90, 16),
    (142.5584, 215, 16),
    (144.9088, 75, 15),
    (156.185, 40, 12),
    (157.9453, 115, 16),
    (165.3737, 60, 16),
    (167.3058, 130, 16),
    (169.9417, 90, 16),
    (175.9853, 65, 15),
)


def install(r):
    # Keep the guard that faces the player where two old wheels occupied
    # the same pocket. The 27.54 drum covers the earlier pin by itself.
    # The last four centers and radii are entirely inside solid decks.
    redundant = {22.438, 23.062, 27.44, 86.097, 136.753, 153.125, 3.67, 57.28, 65.26, 173.79}
    r.wheels = [w for w in r.wheels if round(w.b, 3) not in redundant]
    for w in r.wheels:
        b = w.b
        # The new lifts start below their final takeoff height. Shift only
        # the approach-side teeth that face a descending icon.
        if abs(b - 16.5) < 0.005 and w.kind == "barnacle":
            w.x -= 5
        if 85.34 < b < 85.37 and w.kind == "boil":
            w.x -= 7
        if abs(b - 90.44) < 0.003 and w.kind == "ratchet":
            w.x -= 5
            w.y -= 2.5
        if abs(b - 4.80) < 0.005:
            w.y -= 2.5
        if w.kind == "ratchet" and any(
            abs(b - v) < 0.006
            for v in (
                22.51,
                23.129,
                64.129,
                64.76,
                65.767,
                66.51,
                136.291,
                136.785,
                152.688,
                153.197,
                153.943,
            )
        ):
            # Center a spider transfer between its two edges.
            w.x -= 1.7
        if 15.24 < b < 15.29:
            w.x -= 11
            w.radius -= 3
        if 21.1 < b < 24 or 64 < b < 67.9 or 136.17 < b < 137.34 or 152.55 < b < 155.1:
            w.radius += 1.8
        elif 17 < b < 21.05 or 100 < b < 103.7 or 140.31 < b < 143.9 or 172.15 < b < 176.4:
            w.radius += 2.75
        elif (
            2.8 < b < 5.45 or 6.64 < b < 9.82 or 80.75 < b < 88.8 or 116 < b < 121.09 or 125 < b < 129.1
        ):
            w.radius += 2
    for b, y, radius in STOPS:
        r.wheels.append(Axle(X(b), y, radius, "pin", -19 if y < 97 else 23))
