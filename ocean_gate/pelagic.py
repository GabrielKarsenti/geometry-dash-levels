"""A current of brush-stroke fish. The bell sends it to the breaker; the whales bend it again.

Each fish is two tapered strokes (head and flicked tail) laid along its heading,
so the shoal reads as calligraphy rather than as dots. A near school and a
receding school share one path shape per scene: a descent, exactly one turn,
then a rising run. Segments of the ribbon light up in order, so the shoal
appears to flow. Everything sits on layer 19 between z -393 and -298.
"""

import itertools
from math import atan2, cos, exp, hypot, pi, radians, sin
from random import Random

from vectors import bezier

from .art import plane
from .atelier import pivot, streak

STEPS = 24


def track(parts):
    """Polyline, cumulative lengths and the arc length of the single turn."""
    pts = []
    for i, part in enumerate(parts):
        seg = bezier(*part, n=STEPS)
        pts.extend(seg if i == 0 else seg[1:])
    acc = [0.0]
    for (x, y), (u, v) in itertools.pairwise(pts):
        acc.append(acc[-1] + hypot(u - x, v - y))
    return pts, acc, acc[STEPS]


def along(pts, acc, s):
    s = max(0.0, min(acc[-1], s))
    i = 0
    while i < len(acc) - 2 and acc[i + 1] < s:
        i += 1
    (x, y), (u, v) = pts[i], pts[i + 1]
    t = (s - acc[i]) / max(1e-6, acc[i + 1] - acc[i])
    return x + (u - x) * t, y + (v - y) * t, atan2(v - y, u - x)


def shoal(rng, path, n, sizes, half, amp, phase):
    """Fish spaced by a density that crowds the turn and breathes along the run."""
    pts, acc, turn = path
    total = acc[-1]
    m = 160
    grid, cum = [0.0], [0.0]
    for j in range(1, m + 1):
        s = total * j / m
        f = 1 + amp * exp(-(((s - turn) / (0.12 * total)) ** 2))
        f += 0.45 * sin(phase + 6.0 * s / total) ** 2
        grid.append(s)
        cum.append(cum[-1] + f * total / m)
    fish = []
    for i in range(n):
        goal = (i + 0.5 + rng.uniform(-0.32, 0.32)) / n * cum[-1]
        k = 1
        while k < m and cum[k] < goal:
            k += 1
        t = (goal - cum[k - 1]) / max(1e-6, cum[k] - cum[k - 1])
        s = grid[k - 1] + (grid[k] - grid[k - 1]) * t
        x, y, a = along(pts, acc, s)
        f = s / total
        size = (sizes[0] + (sizes[1] - sizes[0]) * f) * rng.uniform(0.84, 1.14)
        width = half * (0.55 + 0.45 * sin(pi * f))
        off = width * (0.7 * sin(phase + 9.5 * f) + rng.uniform(-0.45, 0.45))
        x -= sin(a) * off
        y += cos(a) * off
        a += radians(rng.uniform(-7, 7))
        flick = (-1) ** i * rng.uniform(0.05, 0.13)
        fish.append((s, x, y, a, size, flick))
    return fish


def fish(p, x, y, a, size, flick, body, tail, glint=None):
    """Head stroke, then a thinner flicked tail stroke. Faces its heading."""
    c, s = cos(a), sin(a)

    def at(u, v):
        return x + u * c - v * s, y + u * s + v * c

    streak(p, *at(0.52 * size, 0.015 * size), *at(-0.2 * size, 0), 0.284 * size, body, 0)
    streak(p, *at(-0.1 * size, 0), *at(-0.64 * size, flick * size), 0.155 * size, tail, 0)
    if glint:
        streak(p, *at(0.34 * size, 0.075 * size), *at(0, 0.07 * size), 0.05 * size, glint, 1, hd=True)


def flow(
    p, tag, parts, n, seed, sizes, half, rows, colors, swell, *, every=0, glow=None, cuts=None, nudge=()
):
    """Draw one school inside an open plane. rows: reveal, fade in, opacity, hold, fade out,
    drift, drift duration and easing for each segment of the ribbon."""
    path = track(parts)
    pts, acc, turn = path
    total = acc[-1]
    rng = Random(seed)
    school = shoal(rng, path, n, sizes, half, 1.3, seed * 0.37)
    if cuts is None:
        cuts = [total * k / len(rows) for k in range(1, len(rows))]
    tx, ty, _ = along(pts, acc, turn)
    axis = pivot(p, tx, ty)
    whole = p.group(f"{tag}_swell")
    at, factor, span = swell
    p.scale(at, whole, axis, factor, span, ease=1)
    body, tail, glint, warm = colors
    first = rows[0][0] - 1.2
    with p.place(g=whole):
        for k, (r, fade_in, peak, hold, fade_out, drift, dur, ease) in enumerate(rows):
            members = [f for f in school if sum(f[0] >= c for c in cuts) == k]
            if not members:
                continue
            g = p.group(f"{tag}_seg{k}")
            p.alpha(first, g, 0)
            p.alpha(r, g, peak, fade_in)
            p.alpha(r + hold, g, 0, fade_out)
            ux = sum(cos(f[3]) for f in members)
            uy = sum(sin(f[3]) for f in members)
            d = max(1e-6, hypot(ux, uy))
            p.move(r, g, drift * ux / d, drift * uy / d, dur, ease=ease)
            for b, idx, dx, dy, span in nudge:
                if idx == k:
                    p.move(b, g, dx, dy, span, ease=1)
            from .silverside import lanes

            layers = lanes(
                p, seed + k, 1 if ux > 0 else -1, len(members), (r, r + hold + fade_out), True
            )
            with p.place(g=g):
                for j, (s, x, y, a, size, flick) in enumerate(members):
                    shine = None
                    if every and j % every == 1 and glint:
                        shine = warm if abs(s - turn) < 0.07 * total else glint
                    with p.place(g=layers[min(int(j / len(members) * len(layers)), len(layers) - 1)]):
                        fish(p, x, y, a, size, flick, body, tail, shine)
                lo = cuts[k - 1] if k else 0
                hi = cuts[k] if k < len(cuts) else total
                if glow and lo <= turn + 1 < hi:
                    w, h, col, op = glow
                    p.glow(tx + 14, ty + 10, w, h, col, 2, op)


def currents(p):
    # 40..48. Anchored to the bell plane (chime.bronze_toll: cx 53, y 218, speed 61.1,
    # peak 47.98) so the origin is the bell's centre at its peak. The breaker
    # (breakers.surge: cx 124, y 118, speed 51.7, peak 51.89) is ~+280..+330 to the right,
    # its curl near our y 0..80 while it rises. Fish gather left of the bell and
    # stream right into the crest once the bell is struck at 47.9.
    with plane(
        p, "pel_dive_near", 44.2, 51.0, 47.95, cx=53, y=94, speed=58, z=-300, layer=19, fade=1.0
    ):
        parts = [
            ((-235, 112), (-172, 120), (-120, 72), (-82, 18)),
            ((-82, 18), (-28, 46), (150, 36), (326, 62)),
        ]
        lead = track(parts)[2]
        rest = track(parts)[1][-1] - lead
        flow(
            p,
            "pel_dive_near",
            parts,
            30,
            4071,
            (9.7, 13.7),
            11,
            [
                (44.55, 1.1, 0.72, 3.45, 0.9, 14, 3.3, 1),
                (45.15, 1.1, 0.78, 3.0, 0.9, 14, 2.9, 1),
                (47.93, 0.22, 0.92, 1.25, 0.95, 30, 1.9, 3),
                (48.12, 0.24, 0.9, 1.25, 0.95, 32, 1.9, 3),
                (48.32, 0.26, 0.86, 1.25, 0.95, 34, 1.9, 3),
                (48.52, 0.28, 0.8, 1.2, 0.95, 36, 1.9, 3),
            ],
            (("8fe3d6", 0.6), ("5fbcc2", 0.48), ("e6fff6", 0.7), ("ffe0aa", 0.68)),
            (47.93, 1.1, 2.0),
            every=4,
            glow=(92, 46, "5fe0d8", 0.11),
            cuts=[lead * 0.5, lead, lead + rest * 0.25, lead + rest * 0.5, lead + rest * 0.75],
        )
    with plane(
        p,
        "pel_dive_far",
        44.5,
        51.3,
        48.3,
        cx=32,
        y=127,
        speed=44,
        z=-392,
        layer=19,
        fade=1.0,
        ld=True,
    ):
        parts = [
            ((-210, 118), (-172, 122), (-140, 85), (-118, 52)),
            ((-118, 52), (-62, 80), (110, 70), (255, 105)),
        ]
        lead = track(parts)[2]
        rest = track(parts)[1][-1] - lead
        flow(
            p,
            "pel_dive_far",
            parts,
            24,
            5183,
            (6.0, 3.6),
            7,
            [
                (44.9, 1.1, 0.62, 3.25, 0.9, 10, 3.2, 1),
                (45.5, 1.1, 0.66, 2.85, 0.9, 10, 2.9, 1),
                (48.15, 0.3, 0.74, 1.3, 1.0, 22, 2.2, 3),
                (48.38, 0.3, 0.7, 1.3, 1.0, 24, 2.2, 3),
                (48.6, 0.3, 0.66, 1.3, 1.0, 26, 2.2, 3),
                (48.82, 0.3, 0.6, 1.25, 1.0, 28, 2.2, 3),
            ],
            (("3f8fa8", 0.5), ("347c98", 0.42), None, None),
            (48.15, 0.88, 2.4),
            cuts=[lead * 0.5, lead, lead + rest * 0.25, lead + rest * 0.5, lead + rest * 0.75],
        )
    # 128..144. Anchored to the whale plane (pearl.whales: cx 132, y 173, speed 34.55,
    # peak 135.2), origin = adult whale centre at rest. The near school drops past the
    # far ruined torii, turns once at the rostrum and rides over the back and fluke.
    # The far school crosses it, slips behind the head and climbs away, shrinking.
    with plane(
        p, "pel_whale_near", 127.8, 143.3, 135.2, cx=132, y=103, speed=36, z=-300, layer=19, fade=1.5
    ):
        rows = [(128.3 + 1.15 * k, 1.0, 0.84 - 0.02 * k, 5.3, 1.8, 26, 7, 1) for k in range(6)]
        flow(
            p,
            "pel_whale_near",
            [
                ((-345, 175), (-300, 165), (-262, 98), (-232, 38)),
                ((-232, 38), (-192, 104), (-45, 150), (60, 152)),
                ((60, 152), (150, 154), (238, 152), (330, 212)),
            ],
            34,
            1290,
            (10.2, 13.6),
            13,
            rows,
            (("a6eee4", 0.62), ("7cc8d8", 0.5), ("e9fffb", 0.72), ("ffe0aa", 0.68)),
            (130.6, 1.08, 5),
            every=4,
            glow=(110, 60, "62e6dc", 0.1),
            # The adult sinks at 132.4 and rises at 136.51. The current over its back follows.
            nudge=[(132.45, k, 0, -12, 4) for k in (2, 3, 4)]
            + [(136.55, k, 0, 18, 5.5) for k in (2, 3, 4)],
        )
    with plane(
        p,
        "pel_whale_far",
        128.2,
        143.6,
        135.7,
        cx=115,
        y=41,
        speed=27,
        z=-392,
        layer=19,
        fade=1.5,
        ld=True,
    ):
        rows = [(128.9 + 1.2 * k, 1.1, 0.6, 5.4, 2.0, 16, 7.5, 1) for k in range(6)]
        flow(
            p,
            "pel_whale_far",
            [
                ((-335, 112), (-290, 108), (-205, 88), (-165, 60)),
                ((-165, 60), (-120, 100), (10, 190), (130, 215)),
                ((130, 215), (210, 230), (268, 252), (320, 285)),
            ],
            26,
            2611,
            (6.2, 3.4),
            8,
            rows,
            (("6c7fd0", 0.5), ("5a6fb8", 0.42), None, None),
            (131, 0.86, 6),
        )
