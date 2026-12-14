"""Original wave channels. The wall itself sets the release window.
Each triangle has a small inside inset. Clip shared outlines so they do not
draw false X junctions behind the intended route.
"""

from itertools import pairwise
from math import ceil

from tunnel import HEIGHT, Form

# Hand-set silhouettes. The upper and lower shoulders meet the wave at its
# turns. Where a bank spans a change of scale its width anticipates the
# steeper mini slope. All dimensions are in world units, including the gaps.
BOTTOM = (
    (47, 134, 128),
    (47.57, 165, 143),
    (48.375, 101, 91),
    (49.25, 102, 94),
    (49.935, 98, 88),
    (51.00, 111, 112),
    (52.0625, 99, 99),
    (53.28, 86, 130),
    (53.55, 124, 132),
    (54.50, 343, 343),
    (56.23, 335, 168),
    (57.338, 338, 169),
    (57.66, 206, 103),
    (59, 78, 78),
    (59.875, 82, 82),
    (60.99, 56, 81),
    (62.25, 143, 144),
)
TOP = (
    (47.41, 269, 117),
    (47.905, 180, 177),
    (48.375, 151, 108),
    (49.25, 150, 112),
    (49.935, 152, 118),
    (50.50, 43, 310),
    (51.531, 39, 318),
    (52.513, 44, 331),
    (53.281, 163, 210),
    (53.585, 221, 166),
    (55.25, 216, 170),
    (56.75, 174, 107),
    (58.625, 44, 297),
    (59.44, 39, 303),
    (60.29, 43, 303),
    (61.09, 139, 137),
    (61.625, 46, 332),
    (62.997, 44, 314),
)


def in_wave(b):
    return 46.66 < b < 63.25


def banks(r):
    for root, bank in [(0, BOTTOM), (HEIGHT, TOP)]:
        for b, tip, span in bank:
            f = Form(b, root, span, tip - root, "fin")
            f.dy = 0
            r.forms.append(f)


def solid_rect(p, x, y, w, h, group, extra):
    n = max(1, ceil(w / 250))
    for j in range(n):
        p.obj(
            146,
            x + w * ((j + 0.5) / n - 0.5),
            y,
            {20: 0, 128: (w / n + 0.01) / 30, 129: h / 30, 57: f"{group}.{extra}", 135: 1},
        )


def install(p, r):
    # Reuse the standard ship columns and contact-operated wave doors.
    assert not r.doors
    for f in r.forms:
        if f.kind == "wing":
            solid_rect(
                p,
                f.x,
                f.y + f.height / 2,
                f.width * 1.75,
                abs(f.height),
                p.labels["natural surfaces"],
                f.g,
            )
    hidden = p.labels["natural surfaces"]
    for f in r.forms:
        if f.kind != "fin":
            continue
        # Real slopes keep the exact incline with only a few seams. Each
        # piece fits within the engine's normal object activation distance.
        h, w = abs(f.height), f.width
        sign = 1 if f.height > 0 else -1
        inside = 1 - min(0.08, 4.25 / w)
        h *= inside
        w *= inside
        n = max(1, ceil(max(h, w) / 235))
        dh, dw = h / n, w / n
        for j in range(n):
            cy = f.y + sign * (h - (j + 0.5) * dh)
            for direction in (-1, 1):
                p.obj(
                    673,
                    f.x + direction * (j + 0.5) * dw,
                    cy,
                    {
                        20: 0,
                        57: f"{hidden}.{f.g}",
                        135: 1,
                        4: int(direction > 0),
                        5: int(sign < 0),
                        128: dw / 30,
                        129: dh / 30,
                    },
                )
            if j:
                solid_rect(p, f.x, cy, 2 * dw * j, dh, hidden, f.g)

        # Stopping bars inside the visible bank also cover the narrow
        # ceiling and floor seams when the wave changes size or gravity.
        if 50 < f.b < 63.2:
            hcap = abs(f.height) - abs(f.height / f.width) * 10 - 8
            outside = 98 if sign == -1 else 0
            solid_rect(p, f.x, f.y + sign * (hcap - outside) * 0.5, 17, hcap + outside, hidden, f.g)


def exposed(f, all_forms, d):
    # Solve the union of the triangular faces along one side of this fin.
    other = [
        g
        for g in all_forms
        if g is not f and g.kind == "fin" and g.y == f.y and abs(g.x - f.x) < g.width + f.width
    ]
    dx = f.width * d
    cuts = {0.0, 1.0}

    def excess(g, u):
        return abs(g.height) * (1 - abs(f.x + dx * u - g.x) / g.width) - abs(f.height) * (1 - u)

    for g in other:
        x0 = (g.x - f.x) / dx
        points = [0.0, x0, 1.0] if 0 < x0 < 1 else [0.0, 1.0]
        for a, b in pairwise(points):
            a0, b0 = excess(g, a), excess(g, b)
            if a0 * b0 < 0:
                cuts.add(a + (b - a) * a0 / (a0 - b0))
            cuts.add(b)
    visible = []
    for a, b in pairwise(sorted(cuts)):
        if b - a < 1e-5 or any(excess(g, (a + b) / 2) > 0.01 for g in other):
            continue
        if visible and abs(a - visible[-1][1]) < 1e-5:
            visible[-1] = (visible[-1][0], b)
        else:
            visible.append((a, b))
    return [(dx * a, f.height * (1 - a), dx * b, f.height * (1 - b)) for a, b in visible]
