"""Three species of moving reef at the extreme lower corners.

Only six little stands are drawn for the whole course. Each is transported
under a closed alpha envelope, then rises, flexes and leaves laterally.
There is no curtain across the surface and no plants in a code window.
"""

from collections import defaultdict
from dataclasses import dataclass
from math import ceil
from types import SimpleNamespace

import numpy as np

from board import ease
from layout import X
from view_motion import camera_y

from .atelier import simulation
from .eelgrass import garden

# peak / leave / approach / departure / silhouette / corners / amount
CUTS = (
    (0.04, 1.62, 0, 1.72, 0, "LR", 0.87),
    (6.85, 7.62, 1.56, 1.39, 0, "R", 0.86),
    (11.12, 11.74, 0.83, 0.89, 1, "L", 0.86),
    (15.29, 15.93, 1.07, 1.38, 0, "L", 0.96),
    (19.24, 20.09, 1.45, 1.08, 0, "R", 0.95),
    (22.48, 23.17, 0.82, 1.29, 1, "LR", 0.92),
    (27.07, 27.62, 1.03, 0.88, 0, "L", 0.9),
    (31.68, 32.45, 1.41, 1.56, 1, "R", 0.8),
    (36.21, 37.65, 1.36, 1.44, 1, "L", 0.94),
    (41.06, 42.21, 1.03, 1.73, 0, "LR", 0.91),
    (46.06, 47.86, 1.86, 1.14, 1, "LR", 1.11),
    (51.29, 52.35, 1.31, 1.06, 0, "R", 0.81),
    (55.25, 55.81, 1.32, 0.87, 1, "L", 0.87),
    (58.66, 60.71, 1.66, 1.87, 1, "R", 0.79),
    (63.17, 63.36, 1.15, 0.66, 0, "L", 0.75),
    (74.84, 76.22, 1.63, 1.75, 1, "LR", 0.86),
    (80.71, 81.67, 1.44, 1.18, 0, "L", 0.86),
    (84.02, 85.02, 1.32, 1.05, 1, "R", 0.84),
    (89.27, 91.29, 2.64, 2.69, 0, "LR", 1.01),
    (95.52, 95.86, 1.04, 1.12, 1, "L", 0.97),
    (99.53, 99.88, 0.89, 1.05, 1, "R", 0.79),
    (103.09, 103.57, 1.06, 0.99, 0, "L", 0.78),
    (107.11, 108.31, 1.33, 1.44, 1, "LR", 0.76),
    (111.44, 111.92, 1.09, 1.2, 2, "R", 0.93),
    (115.34, 117.42, 1.78, 1.35, 2, "L", 0.92),
    (120.02, 120.98, 1.12, 1.31, 2, "R", 0.96),
    (124.41, 124.91, 1.04, 0.91, 2, "L", 0.76),
    (127.49, 128.05, 0.96, 1.41, 1, "R", 0.87),
    (133.4, 135.33, 1.25, 1.52, 0, "LR", 0.97),
    (139.96, 141.95, 1.94, 1.7, 1, "L", 0.9),
    (154.08, 154.95, 1.06, 1.26, 2, "R", 0.86),
    (159.55, 160.33, 1.88, 1.1, 2, "LR", 0.84),
    (166.85, 168.81, 2.51, 2.14, 0, "L", 0.94),
    (171.76, 173.62, 1.64, 1.1, 2, "R", 0.84),
    (178.09, 179.5, 1.78, 1.48, 2, "L", 0.86),
    (184.86, 185.53, 1.98, 1.84, 2, "LR", 0.83),
)


@dataclass
class Mark:
    kind: str
    style: int
    g: int
    glide: int
    start: float
    peak: float
    release: float
    end: float
    x: float
    y: float
    extent: tuple


def rail(p, group, prev_x, prev_y, x, y, time, after):
    dx, dy = x - prev_x, y - prev_y
    steps = max(1, ceil(abs(dx) / 2900))
    assert time - after > 0.5, (after, time)
    for j in range(steps):
        t = after + 0.2 + (time - after - 0.43) * j / steps
        p.move(t, group, dx / steps, dy / steps, 0.037)


def view(p, beat, q):
    zoom = 0.8
    for o in sorted((o for o in p.ob if o[1] == 1913), key=lambda o: o[2]):
        t = beat - X.beat(o[2])
        if t < 0:
            break
        zoom += (o[371] - zoom) * ease(t * 0.46875 / o[10] if o[10] else 1, o[30])
    return 495 / zoom, camera_y(q, beat)


def unfold(p, q, kind, edge, directions):
    g = p.group(f"reef | {kind} {edge}")
    glide = p.group()
    side = 1 if edge == "L" else -1
    extent = None
    last_x = last_y = previous = 0.0
    for peak, release, rise, fall, amount in directions:
        start, end = peak - rise, release + fall
        width, cy = view(p, peak, q)
        xx = width * (-0.349 if side > 0 else 0.651) + side * 7
        yy = cy - 0.289 * width - 13 - (1 - amount) * 91
        # Keep the entire stand out of the action window. The uppermost
        # tips are always pushed outward when the ship camera rises.
        if side < 0:
            xx = max(367, xx)
        else:
            xx = min(-187, xx)
        dx, dy = -side * 69, -101
        x, y = X(start) + xx + (dx if rise else 0), yy + (dy if rise else 0)
        if extent is None:
            if start > 0.3:
                p.alpha(0.015, g, 0)
            first = len(p.ob)
            with p.place(x, y, g=[g, glide], z=270, s=1.03 if side == 1 else 0.94, layer=40):
                garden(p, side, kind)
            extent = first, len(p.ob)
        else:
            rail(p, glide, last_x, last_y, x, y, start, previous)
        p.move(start, g, 0, 0, end - start, lock=True)
        if rise:
            p.alpha(start, g, 1, min(0.45, rise * 0.55))
            p.move(start, glide, -dx, -dy, rise, ease=3)
        sway, drift = side * 7.4, 4.8
        p.move(peak + 0.008, glide, sway, drift, release - peak - 0.019, ease=1)
        p.move(release, glide, dx - sway, dy - drift, fall, ease=2)
        fade = min(186.52, end - 0.36)
        p.alpha(fade, g, 0, end - fade)
        last_x, last_y = X(end) + xx + dx, yy + dy
        previous = end
        p.shots.append(Mark(edge, kind, g, glide, start, peak, release, end, xx, yy, extent))


def wings(p):
    from .proof import HEIGHTS

    m = simulation()[0]
    q = SimpleNamespace(m=m, bands=tuple(zip(*HEIGHTS)), height=np.zeros_like(m.b))
    p.shots = []
    acts = defaultdict(list)
    for peak, release, rise, fall, style, keys, reach in CUTS:
        for j, key in enumerate(keys):
            lag = 0.093 * j if rise else 0
            acts[style, key].append((peak + lag, release + 0.05 * j, rise, fall, reach))
    for (kind, key), marks in acts.items():
        unfold(p, q, kind, key, marks)
    p.shots.sort(key=lambda s: s.peak)
