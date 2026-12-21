"""Carved landings for the crossing. Local Y grows away from the contact.

A landing is always one of the things a harbour shrine keeps by the water. On
the floor: a moored hull, a breaking wave, an open fan, a lotus or a drum
bridge. Overhead: a paper parasol or a bank of seigaiha surf. Free blocks with
two usable faces are lanterns, lotus thrones and shrine rope. The volcano adds
swept horns. Each one keeps a thin exact lip and a silhouette of its own.
"""

from itertools import pairwise
from math import cos, hypot, pi, sin

from .cutwater import CEDAR, PORT, TILE, Join, record, section

# Ceilings that share their structure with a gate. The gate's own axis is
# given from the centre of the landing, then the half span of its posts and the
# height of the tie beam above the lip.
RIDGES = {
    550: (-4.7, 32.5, 20),
    556: (-18.5, 53.5, 19),
    578: (-3.0, 31.5, 20),
    562: (66.4, 34.25, 21),
    626: (-9.2, 32.5, 17),
}
# Lamps hang at the crown of these bridges.
LAMPS = {574, 576, 588, 642, 647}
FORMS = {
    "hull": (
        494,
        609,
        497,
        502,
        581,
        504,
        648,
        491,
        492,
        509,
        514,
        515,
        657,
        659,
        -1,
        -2,
        -5,
        -7,
        -10,
        -12,
        -13,
        -24,
        -26,
        -27,
        -28,
        -29,
    ),
    "wave": (495, 503, 591, 483, 489, 490, 596, 653, 655, 665, -4, -8, -11),
    "fan": (496, 501, 559, 584, 482, 484, 547, 666, -6, -22, -23),
    "lotus": (610, 614, 560, 580, 649, 656, 660, 663, -3, -14, -15, -30),
    "bridge": (
        574,
        576,
        588,
        612,
        499,
        592,
        507,
        624,
        642,
        645,
        647,
        488,
        511,
        516,
        517,
        493,
        -9,
        -16,
        -17,
        -18,
        -25,
    ),
    "horn": (617, 618, 620, 621, 640, 641, -19, -20, -21, 619, 622, 623, 627, 629, 630, 632, 633),
    "parasol": (
        599,
        498,
        548,
        553,
        555,
        582,
        586,
        594,
        563,
        565,
        505,
        568,
        643,
        646,
        650,
        651,
        486,
        597,
        654,
        512,
        661,
        662,
    ),
    "surf": (
        607,
        613,
        500,
        551,
        552,
        554,
        579,
        595,
        564,
        506,
        616,
        625,
        628,
        631,
        634,
        644,
        485,
        487,
        652,
        510,
        513,
        658,
    ),
}
FORM = {j: name for name, group in FORMS.items() for j in group}
# Depth of each carving as a limit and as a share of its width.
DEPTH = {
    "hull": (42, 0.34),
    "wave": (50, 0.40),
    "fan": (54, 0.42),
    "lotus": (44, 0.46),
    "bridge": (52, 0.27),
    "horn": (52, 0.42),
    "parasol": (54, 0.36),
    "surf": (54, 0.35),
}


def hand(j):
    return -1 if j % 2 else 1


def recipe(w, h, u, b, j, both):
    """Name, pigments and carved depth. Never deeper than the solid block."""
    if b < 16:
        col = CEDAR if j in (604, 608) else TILE if u < 0 else PORT
    else:
        col = section(w, h, u, b, j, both)[2]
    if j == 1:
        return "causeway", PORT, 37
    if both:
        return ("lantern" if h > w * 0.85 else "throne" if h >= 32 else "rope"), col, h
    if j in RIDGES:
        return "gate beam", col, min(h, RIDGES[j][2])
    if w <= 52:
        return "bud", col, min(h, 32, w * 0.74)
    name = FORM.get(j) or ("surf" if u < 0 else "bridge" if w > 190 else "hull")
    limit, share = DEPTH[name]
    return name, col, min(h, limit, w * share)


def footing(w):
    """Half width of a bridge foot, and its inset from the end of the lip."""
    return min(8.5, w * 0.055), min(8, w * 0.045)


def mounts(style, w, j):
    """Fractions of the width where the carving gathers its load."""
    k = hand(j)
    if style == "bridge":
        foot, inset = footing(w)
        x = 0.5 - (foot + inset) / w
        return (-x, x)
    if style == "hull":
        return (-0.25, 0.22) if w >= 215 else (-0.075 * k,)
    if style == "wave":
        return (0.105 * k,)
    if style == "horn":
        return (-0.10 * k,)
    if style == "surf":
        return (0.13 * k,)
    if style == "gate beam":
        return (RIDGES[j][0] / w,)
    return (0,)


def carving(q, pts, col, z=4):
    a = q.w * 0.5
    q.shape([(x * a, y * q.d) for x, y in pts], col, z)


def brush(q, pts, width, col, z=7, hd=False):
    a = q.w * 0.5
    q.line([(x * a, y * q.d) for x, y in pts], width, col, z, hd=hd)


def swell(n, thick, tip=0.3):
    """A brush that lands lightly, presses and lifts."""
    return [tip + (thick - tip) * sin(pi * i / (n - 1)) ** 0.7 for i in range(n)]


def leaf(q, base, tip, belly, dark, light, z, ink=None):
    """One lotus petal folded along its spine, in local units."""
    (x, y), (u, v) = base, tip
    dx, dy = u - x, v - y
    n = max(0.01, hypot(dx, dy))
    nx, ny = -dy / n * belly, dx / n * belly
    if nx > 0:
        # The first side always faces the light on the left.
        nx, ny = -nx, -ny

    def at(t, s):
        return x + dx * t + nx * s, y + dy * t + ny * s

    q.shape(
        [
            at(0, 0.45),
            at(0.34, 1),
            at(0.68, 0.86),
            at(1, 0),
            at(0.68, -0.86),
            at(0.34, -1),
            at(0, -0.45),
        ],
        ink or q.c.ink,
        z,
    )
    inset = max(0.42, 1 - 1.5 / max(2.4, belly))
    for s, col in ((inset, light), (-inset, dark)):
        q.shape(
            [at(0.05, 0), at(0.05, 0.4 * s), at(0.35, s), at(0.67, 0.8 * s), at(0.92, 0)], col, z + 1
        )


# ----------------------------------------------------------------- the floor

HULL = (
    (-1, 0.04),
    (-0.96, 0.33),
    (-0.86, 0.64),
    (-0.68, 0.87),
    (-0.42, 0.99),
    (-0.12, 1),
    (0.20, 0.93),
    (0.48, 0.77),
    (0.72, 0.52),
    (0.90, 0.23),
    (1, 0.04),
)


def hull(q):
    """A moored hull. Three nested strakes meet the lip at a raked bow."""
    c, k = q.c, hand(q.step)
    side = [(k * x, y) for x, y in HULL]
    carving(q, side, c.ink)
    for f, col, z in ((0.89, c.shadow, 5), (0.66, c.body, 6), (0.35, c.red, 7)):
        carving(q, [(x * 0.982, 0.03 + y * f) for x, y in side], col, z)
    brush(q, [(x * 0.985, y * 0.95) for x, y in side[1:-1]], swell(9, 1.9), c.copper, 8)
    brush(q, [(x * 0.97, 0.03 + y * 0.66) for x, y in side[2:-1]], swell(8, 1.2), c.light, 8)
    brush(q, [(x * 0.97, 0.03 + y * 0.35) for x, y in side[1:]], swell(10, 1.3), q.p.lights["leaf"], 9)
    # Brass on the stem, and one long reflection on the lacquer.
    carving(q, [(k * 0.985, 0.06), (k * 0.88, 0.25), (k * 0.80, 0.07)], c.gold, 10)
    q.petal(-k * 0.12 * q.w, 0.18 * q.d, 0.44 * q.w, 1.7, q.p.lights["tide reflection"], 10)


def wave(q):
    """A breaker rises from one root and curls below its own crest."""
    c, k = q.c, hand(q.step)

    def m(pts):
        return [(k * x, y) for x, y in pts]

    back = [(1, 0.035), (0.92, 0.18), (0.79, 0.41), (0.63, 0.65), (0.47, 0.85), (0.32, 0.97), (0.14, 1)]
    hollow = [
        (0.07, 0.86),
        (0.03, 0.69),
        (-0.05, 0.53),
        (-0.17, 0.41),
        (-0.31, 0.35),
        (-0.43, 0.39),
        (-0.49, 0.50),
        (-0.50, 0.68),
    ]
    crest = [(-0.62, 0.62), (-0.76, 0.48), (-0.88, 0.29), (-0.96, 0.13), (-1, 0.035)]
    carving(q, m(back + hollow + crest), c.ink)
    carving(
        q,
        m(
            [
                (0.93, 0.07),
                (0.74, 0.40),
                (0.57, 0.65),
                (0.41, 0.84),
                (0.20, 0.92),
                (0.12, 0.72),
                (0.03, 0.49),
                (-0.12, 0.34),
                (-0.31, 0.27),
                (-0.48, 0.30),
                (-0.74, 0.07),
            ]
        ),
        c.body,
        5,
    )
    carving(
        q,
        m(
            [
                (0.93, 0.07),
                (0.74, 0.40),
                (0.57, 0.65),
                (0.41, 0.84),
                (0.44, 0.52),
                (0.36, 0.23),
                (0.20, 0.07),
            ]
        ),
        c.shadow,
        6,
    )
    # The water climbs the face and goes over.
    for pts, t, col in (
        (
            [(0.17, 0.89), (0.14, 0.66), (0.05, 0.44), (-0.12, 0.27), (-0.34, 0.20), (-0.56, 0.27)],
            3.3,
            c.light,
        ),
        (
            [(0.27, 0.87), (0.27, 0.62), (0.18, 0.38), (0.01, 0.19), (-0.24, 0.115), (-0.52, 0.13)],
            2.2,
            c.light,
        ),
        (
            [(0.38, 0.80), (0.41, 0.54), (0.33, 0.30), (0.18, 0.14), (-0.02, 0.085)],
            1.5,
            q.p.lights["tide reflection"],
        ),
    ):
        brush(q, m(pts), swell(len(pts), t), col, 8)
    # A rounded head of foam rolls over the back of the wave. No points
    # here: a sharp white tip under a landing would read as a hazard.
    a, d = q.w * 0.5, q.d
    carving(
        q,
        m(
            [
                (-0.95, 0.08),
                (-0.86, 0.27),
                (-0.74, 0.44),
                (-0.61, 0.57),
                (-0.52, 0.55),
                (-0.55, 0.42),
                (-0.64, 0.28),
                (-0.80, 0.07),
            ]
        ),
        c.light,
        9,
    )
    for x, y, r in ((-0.565, 0.565, 0.19), (-0.70, 0.475, 0.14)):
        q.bead(k * x * a, y * d, r * d, r * d, c.light, 9)
    brush(q, m([(-0.93, 0.13), (-0.82, 0.32), (-0.69, 0.47), (-0.57, 0.555)]), swell(4, 2.3), c.lit, 10)
    brush(q, m(hollow[:-1]), swell(7, 1.5), q.p.lights["leaf"], 10)


def fan(q):
    """An open folding fan. Water shows between the bare ribs at the rivet."""
    c, d = q.c, q.d
    a = q.w * 0.5
    n = 8 if q.w > 118 else 6
    r = d * 0.42

    def ray(x, dist):
        far = hypot(x * a, d * 0.95)
        return x * a * dist / far, d - d * 0.95 * dist / far

    lip = [-1 + 2 * i / n for i in range(n + 1)]
    inner = [ray(x, r) for x in lip]
    q.shape([(-a, d * 0.04), (a, d * 0.04)] + [ray(x, r - 1.4) for x in lip[::-1]], c.ink, 3)
    for i, (x0, x1) in enumerate(pairwise(lip)):
        col = (c.body if x0 < 0 else c.shadow) if i % 2 else (c.light if x0 < -0.01 else c.body)
        q.shape(
            [(x0 * a * 0.975, d * 0.07), (x1 * a * 0.975, d * 0.07), inner[i + 1], inner[i]], col, 5
        )
    for x in lip[1:-1]:
        q.line([ray(x, 2), ray(x, r + 1)], 1.7, c.copper, 6)
    q.line(inner, swell(n + 1, 1.8, 1.1), q.p.lights["leaf"], 8)
    # Painted sun on the paper, lacquered guards either side.
    q.bead(0, d * 0.32, d * 0.37, d * 0.37, q.p.lights["lacquer"], 8)
    for s in (-1, 1):
        q.line([(0, d - 0.5), (s * a * 0.965, d * 0.09)], [4.6, 3], c.ink, 9)
        q.line([(0, d - 0.5), (s * a * 0.95, d * 0.10)], [2.7, 1.5], c.red, 10)
    q.bead(0, d - 1.4, 7.6, 7.6, c.ink, 11)
    q.bead(0, d - 1.4, 5.2, 5.2, q.p.lights["metal"], 12)


def lotus(q, n=None):
    """Overlapping petals hold the lip like a lotus throne."""
    c, d = q.c, q.d
    a = q.w * 0.5
    n = n or (7 if q.w > 74 else 5)
    half = n // 2
    belly = min(d * 0.31, 1.18 * a / n + 1.2)
    # Fill the throat behind the petals so that the cup stays solid.
    q.shape(
        [
            (-a, d * 0.035),
            (a, d * 0.035),
            (a * 0.55, d * 0.52),
            (a * 0.16, d * 0.94),
            (-a * 0.16, d * 0.94),
            (-a * 0.55, d * 0.52),
        ],
        c.ink,
        3,
    )
    for step in range(half, -1, -1):
        for s in (-1, 1) if step else (0,):
            t = s * step / half
            tip = (a * 0.985 * t, d * (0.055 if step else 0.09))
            dark, light = (c.shadow, c.body) if step == half else (c.body, c.light)
            if not step:
                dark, light = q.p.lights["lacquer"], c.copper
            leaf(
                q,
                (a * 0.10 * t, d * 0.95),
                tip,
                belly * (0.80 if step == half else 1),
                dark,
                light,
                5 + (half - step) * 2,
            )
    q.block(0, d * 0.95, max(5, a * 0.30), 3.4, c.ink, 13)
    q.block(0, d * 0.95, max(4, a * 0.27), 1.4, q.p.lights["metal"], 14)


def bridge(q, lamp=False):
    """A drum bridge. One long arch, two feet and open water beneath."""
    c, d = q.c, q.d
    a = q.w * 0.5
    foot, inset = footing(q.w)
    outer = a - inset
    inner = outer - 2 * foot
    crown = min(0.36, 13 / d)

    def arc(grow, n=12):
        return [
            ((inner + grow) * cos(pi * i / n), d - (d * (1 - crown) + grow) * sin(pi * i / n))
            for i in range(n + 1)
        ]

    q.shape(
        [(-a, d * 0.035), (-a * 0.985, d * 0.24), (-outer - 1, d * 0.55), (-outer, d)]
        + arc(0)[::-1]
        + [(outer, d), (outer + 1, d * 0.55), (a * 0.985, d * 0.24), (a, d * 0.035)],
        c.ink,
        3,
    )
    for s in (-1, 1):
        # Broad quiet spandrels, brighter where they face the sun.
        x = s * outer
        q.shape(
            [
                (s * a * 0.955, d * 0.10),
                (x, d * 0.42),
                (x - s * 1.6, d * 0.97),
                (x - s * 1.72 * foot, d * 0.97),
                (s * inner * 0.90, d * 0.52),
                (s * inner * 0.56, d * 0.25),
                (s * inner * 0.34, d * 0.12),
            ],
            c.body if s < 0 else c.shadow,
            5,
        )
        q.shape(
            [
                (s * a * 0.90, d * 0.12),
                (x - s * 3, d * 0.44),
                (s * inner * 0.86, d * 0.36),
                (s * inner * 0.60, d * 0.13),
            ],
            c.light if s < 0 else q.p.lights["wax"],
            6,
        )
        q.block(x - s * foot, d - 2.2, 2 * foot + 4, 4.4, c.ink, 11)
        q.block(x - s * foot, d - 2.6, 2 * foot + 2.4, 1.4, q.p.lights["metal"], 12)
    ring = arc(2.4)
    q.line(ring, 5, c.ink, 8)
    q.line(ring, 2.9, q.p.lights["lacquer"], 9)
    q.line(arc(0.7), 1.25, q.p.lights["leaf"], 10)
    if lamp:
        from .lantern_quay import lamp as hang

        hang(q, 0, d * crown + min(0.18 * d, 8), min(0.18 * d, 8))


def horns(q):
    """Obsidian horns swept one way by the heat, lit from inside the root."""
    c, k = q.c, hand(q.step)
    if q.w > 190:
        spec = (
            (-0.98, -0.64, -0.52, 0.50),
            (-0.73, -0.26, -0.06, 1),
            (-0.31, 0.03, 0.15, 0.60),
            (-0.02, 0.36, 0.52, 0.86),
            (0.31, 0.63, 0.73, 0.52),
            (0.60, 0.985, 0.97, 0.30),
        )
    else:
        spec = (
            (-0.98, -0.46, -0.30, 0.52),
            (-0.58, 0.10, 0.27, 1),
            (0.02, 0.60, 0.70, 0.66),
            (0.50, 0.985, 0.96, 0.32),
        )
    carving(q, [(-1, 0.03), (1, 0.03), (0.93, 0.17), (-0.93, 0.17)], c.ink, 3)
    for i, (x0, x1, xt, h) in enumerate(spec):
        span = x1 - x0
        front = [(x0, 0.05), (x0 + 0.05 * span, h * 0.36), (x0 + 0.36 * span, h * 0.72), (xt, h)]
        back = [(x1 + 0.12 * (xt - x1), h * 0.62), (x1 - 0.10 * span, h * 0.33), (x1, 0.05)]
        z = 4 + (i % 2) * 5
        carving(q, [(k * x, y) for x, y in front + back], c.ink, z)
        carving(
            q,
            [
                (k * x, y)
                for x, y in (
                    (x0 + 0.10 * span, 0.12),
                    (x0 + 0.17 * span, h * 0.40),
                    (x0 + 0.46 * span, h * 0.70),
                    (xt - 0.05 * span, h * 0.92),
                    (x0 + 0.64 * span, h * 0.50),
                    (x0 + 0.55 * span, 0.12),
                )
            ],
            c.light if i % 2 else c.body,
            z + 1,
        )
        brush(
            q,
            [
                (k * x, y)
                for x, y in (
                    (x0 + 0.03 * span, 0.10),
                    (x0 + 0.10 * span, h * 0.37),
                    (x0 + 0.40 * span, h * 0.71),
                    (xt, h * 0.98),
                )
            ],
            [0.4, 1.7, 1.5, 0.3],
            c.copper,
            z + 2,
        )
    brush(
        q,
        [(-0.94, 0.14), (-0.40, 0.19), (0.20, 0.15), (0.94, 0.13)],
        [0.4, 2.5, 2, 0.4],
        q.p.lights["leaf"],
        15,
    )


# ----------------------------------------------------------------- overhead


def profile(s):
    """Height of the oiled paper at a share of the radius."""
    return 0.045 + 0.85 * (1 - s**1.9)


def parasol(q):
    """A wagasa seen from the side. Panels narrow toward either edge."""
    c, d = q.c, q.d
    reach = (0, 0.42, 0.74, 0.92, 1)
    right = [(s, profile(s)) for s in reach]
    carving(q, [(-x, y) for x, y in right[:0:-1]] + right, c.ink)
    n = 8
    ribs = [sin(pi * 0.5 * (-1 + 2 * i / n)) for i in range(n + 1)]

    def rib(x, f=0.93):
        return [(x * s * 0.985, 0.035 + (profile(s) - 0.035) * f) for s in reach]

    warm = q.step % 3 != 1
    for i in range(n):
        near = rib(ribs[i])
        far = rib(ribs[i + 1])
        if warm:
            col = (c.red if i < 5 else c.body) if i % 2 else (c.body if i < 5 else c.shadow)
        else:
            col = (c.light if i < 5 else c.body) if i % 2 else (c.body if i < 5 else c.shadow)
        carving(q, near[1:] + far[:0:-1] + [near[0]], col, 5)
    for x in ribs[1:-1]:
        q_pts = rib(x)
        brush(q, [q_pts[0], q_pts[1], q_pts[2], q_pts[4]], 1.05, q.p.lights["leaf"], 7, hd=abs(x) > 0.8)
    # A band of darker paper at the hem, then the lacquered boss.
    hem = [
        (x, 0.035 + (profile(abs(x)) - 0.035) * 0.965)
        for x in (-0.99, -0.9, -0.7, -0.4, 0, 0.4, 0.7, 0.9, 0.99)
    ]
    brush(q, hem, swell(9, 1.7), c.copper, 8)
    q.shape([(-7, d * 0.86), (7, d * 0.86), (3.4, d), (-3.4, d)], c.ink, 9)
    q.block(0, d * 0.885, 10.6, 1.5, q.p.lights["metal"], 10)


def dome(cx, rx, ry, y0, n=9):
    return [(cx + rx * cos(pi * i / n), y0 + ry * sin(pi * i / n)) for i in range(n + 1)]


def surf(q):
    """Three swells of seigaiha, drawn as a bank of cloud over the lane."""
    c, d, k = q.c, q.d, hand(q.step)
    light = q.p.lights
    a = q.w * 0.5
    y0 = d * 0.045
    if q.w > 185:
        swells = (
            (0.26, 0.40, 0.955, 4),
            (-0.34, 0.33, 0.68, 4),
            (0.71, 0.265, 0.53, 9),
            (-0.02, 0.21, 0.42, 9),
            (-0.755, 0.225, 0.40, 9),
        )
    else:
        swells = ((0.26, 0.50, 0.955, 4), (-0.37, 0.42, 0.66, 9), (0.72, 0.265, 0.45, 9))
    carving(q, [(-1, 0.035), (1, 0.035), (0.90, 0.15), (-0.90, 0.15)], c.ink, 3)
    for x, r, h, z in swells:
        cx, rx, ry = k * x * a, r * a, h * d - y0
        small = min(rx, ry)
        back = z == 4
        rings = [
            (1, c.ink, 9),
            (1 - 1.7 / small, c.copper if back else light["leaf"], 9),
            (1 - 3.1 / small, c.body, 9),
        ]
        if small > 11:
            # The heart of each swell is open to the light of the room.
            rings += [(0.66, c.light if back else c.red, 7), (0.50, light["wax"], 7)]
        for i, (f, col, n) in enumerate(rings):
            q.shape(dome(cx, rx * f, ry * f, y0, n), col, z + i)


def tie(q):
    """The gate's own beam runs out past its posts into two long eaves."""
    c, d = q.c, q.d
    axis, span, _ = RIDGES[q.step]
    a = q.w * 0.5

    def eave(s, f, lift=0):
        root = axis + s * (span + 5)
        end = s * a
        pts = []
        for t in (0, 0.10, 0.24, 0.42, 0.64, 0.84, 1):
            rise = 2.1 + (d - 2.1) * (1 - t) ** 2.6
            pts.append((root + (end - root) * t, lift + rise * f))
        return pts

    left, right = (eave(s, 1) for s in (-1, 1))
    q.shape([(-a, 0.7), *left[::-1], *right, (a, 0.7)], c.ink, 3)
    inner_l, inner_r = (eave(s, 0.80) for s in (-1, 1))
    q.shape([(-a * 0.99, 1.5), *inner_l[:-1][::-1], *inner_r[:-1], (a * 0.99, 1.5)], c.red, 5)
    q.block(axis, d * 0.52, 2 * span - 9, d * 0.62, c.ink, 6)
    q.block(axis, d * 0.52, 2 * span - 12, d * 0.62 - 2.4, c.shadow, 7)
    for s in (-1, 1):
        q.line(eave(s, 0.90), [1.7, 1.7, 1.6, 1.4, 1.1, 0.7, 0.3], q.p.lights["leaf"], 8)
        # A single wave runs along the transom from each post.
        pts = [
            (axis + s * span * x, d * y)
            for x, y in ((0.82, 0.38), (0.55, 0.62), (0.28, 0.63), (0.10, 0.44))
        ]
        q.line(pts, [0.4, 1.9, 1.7, 0.4], q.p.lights["metal"], 9)


# --------------------------------------------------------- free double blocks


def paper(q, top, foot, f, n=8):
    """The swelling outline of an oiled paper lantern, down one side and back."""
    a = q.w * 0.5
    side = [
        (f * a * (0.60 + 0.34 * sin(pi * i / n) ** 0.72), top + (foot - top) * i / n)
        for i in range(n + 1)
    ]
    return [(-x, y) for x, y in side] + side[::-1]


def lantern(q):
    """A tall paper lantern between two lacquered caps."""
    c, w, d = q.c, q.w, q.d
    a = w * 0.5
    top, foot = d * 0.13, d * 0.87
    q.shape(paper(q, top, foot, 1), c.ink, 3)
    q.shape(paper(q, top, foot, 0.90), c.red, 5)
    q.shape(paper(q, top, foot, 0.46), c.copper, 6)
    q.petal(0, d * 0.5, a * 0.44, (foot - top) * 0.80, c.gold, 7)
    q.petal(0, d * 0.5, a * 0.20, (foot - top) * 0.44, c.lit, 8)
    hoops = 6 if d > 70 else 5
    for i in range(1, hoops):
        t = i / hoops
        y = top + (foot - top) * t
        r = a * 0.92 * (0.60 + 0.34 * sin(pi * t) ** 0.72)
        bow = (t - 0.5) * 5
        q.line(
            [(-r, y), (-r * 0.5, y + bow * 0.8), (0, y + bow), (r * 0.5, y + bow * 0.8), (r, y)],
            1.25,
            c.ink,
            9,
        )
    for cap in (
        ((1, 0.7), (0.93, d * 0.055), (0.62, d * 0.145)),
        ((1, d - 0.7), (0.93, d * 0.945), (0.62, d * 0.855)),
    ):
        q.shape([(-x * a, y) for x, y in cap] + [(x * a, y) for x, y in cap[::-1]], c.ink, 10)
    for y0, y1 in ((2, d * 0.115), (d - 2, d * 0.885)):
        q.shape([(-a * 0.90, y0), (a * 0.90, y0), (a * 0.58, y1), (-a * 0.58, y1)], c.body, 11)
    for y in (d * 0.125, d * 0.875):
        q.block(0, y, a * 1.16, 1.5, q.p.lights["metal"], 12)


def petal(foot, mid, tip, r, levels, k=1.0):
    """One broad petal of the double lotus. Levels are its root, hip and tip."""
    root, hip, top = levels
    end = top + (1 - k) * (hip - top) * 0.7
    return [
        (foot - r * 0.62 * k, root),
        (mid - r * k, hip),
        (tip, end),
        (mid + r * k, hip),
        (foot + r * 0.62 * k, root),
    ]


def throne(q):
    """A double lotus: broad petals open to one landing and close to the other."""
    c, w, d = q.c, q.w, q.d
    light = q.p.lights
    a = w * 0.5
    waist = 0.66 if w > 120 else 0.60
    right = [
        (1, 0.03),
        (0.93, 0.15),
        (0.82, 0.29),
        (waist + 0.03, 0.42),
        (waist, 0.5),
        (waist + 0.03, 0.58),
        (0.82, 0.71),
        (0.93, 0.85),
        (1, 0.97),
    ]
    carving(q, right + [(-x, y) for x, y in right[::-1]], c.ink, 3)
    n = 7 if w > 120 else 5
    half = n // 2
    pitch = 2 * a * waist / (n - 0.6)
    # The back row closes the gaps, then the front row fans outward.
    order = [(s * (k + 0.5), 0) for k in range(half - 1, -1, -1) for s in (-1, 1)]
    order += [(s * k, 1) for k in range(half, 0, -1) for s in (-1, 1)] + [(0, 1)]
    for up in (1, -1):
        for t, front in order:
            foot = t * pitch
            tip = 0.945 * a * t / half
            mid = foot + (tip - foot) * 0.62
            r = pitch * (0.60 if front else 0.50)
            levels = [
                d * (0.5 - up * (0.5 - v))
                for v in ((0.47, 0.27, 0.10) if front else (0.47, 0.23, 0.075))
            ]
            z = 5 + front * 3 + (half - int(abs(t))) * front
            if up > 0:
                lit, dark = (c.light, c.body) if front else (c.body, c.shadow)
            else:
                lit, dark = (c.body, c.shadow) if front else (c.shadow, c.shadow)
            q.shape(petal(foot, mid, tip, r, levels), c.ink, z)
            face = petal(foot, mid, tip, r, levels, 0.80)
            q.shape(face, dark, z + 1)
            q.shape([face[0], face[1], face[2], (foot, levels[0])], lit, z + 2)
            if front:
                q.line(face[1:4], [0.5, 1.5, 0.5], light["leaf"] if up > 0 else c.copper, z + 3)
    q.block(0, d * 0.5, 2 * a * waist + 3, d * 0.13, c.ink, 18)
    q.block(0, d * 0.5, 2 * a * waist, d * 0.13 - 2.4, light["lacquer"], 19)
    q.block(0, d * 0.47, 2 * a * waist, 1.1, light["metal"], 20)


def rope(q):
    """Twisted shrine rope, thickest in the middle, bound at both ends."""
    c, w, d = q.c, q.w, q.d
    a = w * 0.5
    end = min(13, w * 0.10)
    m = a - end

    def girth(x):
        return (d * 0.5 - 2.6) * (0.50 + 0.50 * cos(0.5 * pi * min(1, abs(x) / m)) ** 0.8)

    xs = [-m + 2 * m * i / 12 for i in range(13)]
    q.shape(
        [(x, d * 0.5 - girth(x)) for x in xs] + [(x, d * 0.5 + girth(x)) for x in xs[::-1]], c.ink, 3
    )
    pitch = max(9.5, d * 0.62)
    n = int(2 * m / pitch)
    pitch = 2 * m / n
    for i in range(n):
        x = -m + (i + 0.5) * pitch
        g = girth(x) - 0.9
        lean = min(pitch * 0.62, g * 0.72)
        half = pitch * 0.36
        q.shape(
            [
                (x - half - lean, d * 0.5 - g),
                (x + half * 0.7 - lean, d * 0.5 - g),
                (x + half + lean * 0.4, d * 0.5 + g * 0.1),
                (x + half + lean, d * 0.5 + g),
                (x - half * 0.7 + lean, d * 0.5 + g),
                (x - half - lean * 0.4, d * 0.5 - g * 0.1),
            ],
            c.copper if i % 2 else c.red,
            5,
        )
        q.line(
            [(x - half * 0.5 - lean * 0.8, d * 0.5 - g * 0.82), (x - lean * 0.1, d * 0.5 - g * 0.2)],
            [1.5, 0.5],
            c.gold,
            7,
        )
    for s in (-1, 1):
        # Closed ends show the real side of the block.
        q.shape(
            [
                (s * a, 0.7),
                (s * (a - end * 1.35), 0.7),
                (s * (a - end), d * 0.5),
                (s * (a - end * 1.35), d - 0.7),
                (s * a, d - 0.7),
                (s * (a - 3.6), d * 0.5),
            ],
            c.ink,
            8,
        )
        q.line(
            [(s * (a - 2), 2.2), (s * (a - 5.6), d * 0.5), (s * (a - 2), d - 2.2)],
            [1, 2.6, 1],
            q.p.lights["wax"],
            9,
        )
        q.block(s * (a - end - 0.6), d * 0.5, 2, d * 0.62, q.p.lights["metal"], 10)


def launch(q):
    """The first long quay: one lacquered line, turned up at both ends."""
    c = q.c
    xs = [-1, -0.94, -0.82, -0.62, -0.34, 0, 0.34, 0.62, 0.82, 0.94, 1]

    def deck(f):
        return [(x * 0.99 if f < 1 else x, 0.035 + 0.66 * f * (1 - abs(x) ** 3.4)) for x in xs]

    carving(q, deck(1), c.ink)
    carving(q, deck(0.84), c.body, 5)
    carving(q, deck(0.44), c.red, 6)
    brush(q, deck(0.93), swell(11, 1.9), c.copper, 8)
    brush(q, deck(0.44), swell(11, 1.5), q.p.lights["leaf"], 8)
    q.petal(-0.14 * q.w, 0.17 * q.d, 0.42 * q.w, 1.7, q.p.lights["tide reflection"], 9)


def rim(q, b, side):
    """A thin uninterrupted contact stroke and a pair of tapered warm ends."""
    light = q.p.lights
    bed = light["jade"] if side > 0 else "513c76"
    edge = light["crest"] if side > 0 else "b68ed7"
    shine = light["cold"] if side > 0 else "f2dcff"
    h = min(3.2, max(1.8, q.w * 0.055), q.d * 0.168)
    c = q.c
    w = q.w
    # The bed answers the bass, the edge the beat and the shine the high notes.
    q.block(0, h * 0.51, w, h * 1.02, bed, 24)
    q.block(0, h * 0.34, w, h * 0.68, edge, 25)
    q.petal(w * 0.037, h * 0.27, w * 0.912, h * 0.54, shine, 26)
    for s in (-1, 1):
        q.cut(
            (s * 0.5 * w, 0),
            (s * 0.5 * w, 0.91 * h),
            (s * (0.5 * w - min(w * 0.23, 15.44)), h * 0.39),
            c.lit,
            27,
        )
    if w >= 56:
        q.glint(0.055 * w, 0.33 * h, 0.864 * w, 10.5, "41ffe5" if side > 0 else "bf7aff", 28, 0.37)
    if w >= 114 and q.step > 0 and q.step % 4 == 1 and 2 < b < 181:
        # A single sliding glint on the long edges.
        p = q.p
        start = b - 1.1
        g = p.group()
        p.alpha(max(0.03, start - 6), g, 0)
        p.alpha(start, g, 0.8, 0.41)
        p.move(start, g, w * 0.7, 0, 1.8, ease=1)
        p.alpha(start + 1.18, g, 0, 0.6)
        with p.place(-0.35 * w, -side * h * 0.42, z=29, g=g, hd=True):
            p.shape(3624, 0, 0, min(31, 0.27 * w), 0.832 * h, "fff7d9")
            p.shape(3624, 0, 0, 1.18, 6.2, "fff6ef")


CARVE = {
    "causeway": launch,
    "hull": hull,
    "wave": wave,
    "fan": fan,
    "lotus": lotus,
    "bud": lambda q: lotus(q, 5 if q.w > 33 else 3),
    "horn": horns,
    "parasol": parasol,
    "surf": surf,
    "gate beam": tie,
    "lantern": lantern,
    "throne": throne,
    "rope": rope,
}


def course(p, w, h, u, b, j, both=False):
    style, col, d = recipe(w, h, u, b, j, both)
    q = Join(p, u, w, d, col, j)
    if style == "bridge":
        bridge(q, j in LAMPS)
    else:
        CARVE[style](q)
    rim(q, b, u)
    if both:
        with p.place(0, -u * d):
            rim(Join(p, -u, w, d, col, j + 1), b, -u)
    record(q, b, style, both)
    p.landing_edges = getattr(p, "landing_edges", {})
    if j > 0:
        p.landing_edges[p.launch_index if j == 1 else j] = (u, both, style)
