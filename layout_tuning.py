"""Short-release catches, ledge exits and empty jump checks in version two."""

import json
from pathlib import Path

from hardcraft import Axle
from route import X
from score_cuts import REFERENCE

# These timings were rechecked for proximity to the next mode and for other body clearances.
PICK = {
    2.5,
    4,
    8.5,
    18,
    21.5,
    22.75,
    24.25,
    26.375,
    34,
    56.5,
    57.75,
    60.08,
    61.5,
    62,
    64.375,
    66.75,
    78.4375,
    83,
    87,
    112.965,
    121.5,
    122.5,
    124.5,
    126,
    127.5,
    129.5,
    130.21,
    145,
    147.5,
    152.875,
    153.375,
    154.125,
    154.75,
    155.875,
    156.63,
    158,
}


def gates(r):
    for b, ls in json.loads(Path("checks/new_gates.json").read_text()):
        if b not in PICK or 28 < b < 40 or 72.8 < b < 79:
            continue
        _, x, y, d, _ = ls[0]
        if b < 10 or 17.2 < b < 21.03 or 46.7 < b < 63.4 or 95.5 < b < 119.6:
            continue
        x += X(b) - REFERENCE(b)
        if abs(X.beat(x) - b) > 1:
            raise ValueError("Speed map changed. Refit the pressure points.")
        if b in (26.375, 122.5, 124.5, 126, 127.5, 130.21, 145, 147.5, 158):
            x += 5 if b in (124.5, 127.5) else 3
        r.wheels.append(Axle(x, y, d, "needle", -24 if y < 91 else 29))

    # Guard the landing side of the beam as well as the departure side.
    # Each transfer is readable from the space between the two rotors.
    for b, y, offset, radius in [
        (21.5, 211, -36, 13),
        (22.125, 211, 34, 12),
        (22.75, 173, -35, 12),
        (23.375, 62, -36, 14),
        (64.375, 181, -36, 14),
        (65, 88, -35, 13),
        (65.5, 231, -35, 13),
        (66, 87, -34, 12),
        (66.75, 162, -35, 13),
        (67.5, 69, -35, 13),
        (136.5, 236, -38, 14),
        (137, 139, -39, 14),
        (152.875, 207, -41, 16),
        (153.375, 82, -39, 14),
        (154.125, 197, -40, 14),
        (154.75, 81, -39, 14),
    ]:
        # Allow the same reaction time in milliseconds after each speed-up.
        if offset < 0:
            offset -= 5 if b in (64.375, 65, 66.75, 152.875) else 3
        r.wheels.append(Axle(X(b) + offset, y, radius, "ratchet", 28 if offset < 0 else -28))
