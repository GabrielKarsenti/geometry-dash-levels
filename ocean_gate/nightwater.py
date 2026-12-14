"""Night water: a fold-out ink landscape for the walls behind the memory sequences.

lake(p, late=False) paints two great mountains in mist over one low, quiet horizon:
- the main peak rises from the left (summit at about x -174, y 204)
- a smaller peak rises from the right (summit near x 152, y 151)
- distant snowy peaks descend behind each of them
- pines cling to the cliffs, and long banks of vapor break off the stone
- soft, broken reflections lie below the waterline at y 0

The valley between x -80 and 80 is left empty for your light and temple.
late=False: moonlit peacock blue, slate, blue jade, deep teal and ink-navy
shadow, with dim turquoise mist. late=True: old indigo stone, plum shadow,
lavender-grey mist and a few muted burnt-orange touches of dawn on the peaks.
Bounds x -348..348, y -36..209. Relative z 0..40. Static art only, no background.
"""

from math import pi, sin

from vectors import bezier, gem

from .atelier import path, poly, taper

NIGHT = {
    "far": "1b3346",
    "far_lit": "244459",
    "snow": "5f8290",
    "snow_lit": "7a9ea8",
    "stone": "15303e",
    "lit": "235060",
    "jade": "2c6068",
    "shadow": "0b1a2c",
    "near": "0d2230",
    "near_lit": "17384a",
    "tex": "0e2030",
    "tex_lit": "2d5a66",
    "mist": "2a6468",
    "mist_hi": "3a7f80",
    "mist_far": "1f4a56",
    "pine": "081624",
    "reflect": "0f2533",
    "reflect2": "133040",
    "haze": "1e4652",
}
LATE = {
    "far": "3a3a5e",
    "far_lit": "4a4870",
    "snow": "8e88a6",
    "snow_lit": "aaa2bc",
    "stone": "2b2a50",
    "lit": "3f3d68",
    "jade": "4a4876",
    "shadow": "2a1c38",
    "near": "23182f",
    "near_lit": "3a2c4c",
    "tex": "221a36",
    "tex_lit": "575282",
    "mist": "6c6a88",
    "mist_hi": "8a88a2",
    "mist_far": "54536f",
    "pine": "1a1228",
    "reflect": "241e3c",
    "reflect2": "2e2848",
    "haze": "5a5878",
    "ember": "9a5636",
    "ember2": "b06a3e",
}

FAR_LEFT = [
    (-346, 0),
    (-344, 40),
    (-336, 72),
    (-330, 82),
    (-322, 74),
    (-312, 92),
    (-300, 112),
    (-292, 124),
    (-284, 116),
    (-272, 130),
    (-258, 148),
    (-246, 158),
    (-236, 150),
    (-226, 140),
    (-214, 128),
    (-200, 0),
]
FAR_RIGHT = [
    (166, 0),
    (172, 90),
    (182, 112),
    (196, 128),
    (206, 120),
    (218, 112),
    (230, 104),
    (238, 106),
    (248, 98),
    (262, 88),
    (276, 80),
    (282, 80),
    (292, 70),
    (306, 58),
    (322, 48),
    (334, 30),
    (342, 14),
    (346, 0),
]
MAIN = [
    (-340, 0),
    (-326, 10),
    (-312, 18),
    (-298, 30),
    (-286, 38),
    (-272, 52),
    (-258, 62),
    (-246, 80),
    (-232, 96),
    (-222, 118),
    (-210, 140),
    (-198, 162),
    (-188, 184),
    (-180, 198),
    (-174, 204),
    (-168, 200),
    (-162, 190),
    (-158, 178),
    (-150, 170),
    (-146, 156),
    (-138, 148),
    (-134, 132),
    (-126, 120),
    (-122, 104),
    (-114, 92),
    (-108, 76),
    (-100, 64),
    (-96, 48),
    (-92, 30),
    (-88, 16),
    (-84, 6),
    (-82, 0),
]
MAIN_RIDGE = [
    (-174, 204),
    (-180, 180),
    (-190, 150),
    (-196, 120),
    (-206, 92),
    (-214, 64),
    (-228, 40),
    (-236, 20),
    (-240, 0),
]
SECOND = [
    (82, 0),
    (88, 10),
    (94, 24),
    (100, 40),
    (108, 56),
    (114, 72),
    (120, 90),
    (128, 108),
    (136, 124),
    (142, 138),
    (148, 148),
    (152, 151),
    (158, 146),
    (166, 136),
    (176, 124),
    (188, 112),
    (200, 96),
    (214, 82),
    (228, 66),
    (244, 52),
    (262, 40),
    (282, 28),
    (302, 18),
    (320, 10),
    (336, 4),
    (344, 0),
]
SECOND_RIDGE = [(152, 151), (158, 124), (166, 96), (172, 66), (180, 34), (186, 0)]
LEFT_HILL = [
    (-336, 0),
    (-320, 12),
    (-300, 22),
    (-282, 26),
    (-266, 24),
    (-250, 16),
    (-236, 8),
    (-226, 0),
]
LEFT_SPUR = [
    (-168, 0),
    (-160, 14),
    (-150, 30),
    (-140, 44),
    (-132, 54),
    (-124, 60),
    (-116, 58),
    (-110, 50),
    (-104, 40),
    (-100, 28),
    (-96, 14),
    (-92, 0),
]
RIGHT_SPUR = [
    (84, 0),
    (90, 8),
    (98, 20),
    (106, 30),
    (114, 36),
    (122, 34),
    (130, 26),
    (138, 16),
    (148, 8),
    (158, 0),
]

SNOW = (
    [(-258, 148), (-246, 158), (-236, 150), (-240, 144), (-246, 148), (-252, 142)],
    [(-300, 112), (-292, 124), (-284, 116), (-288, 112), (-293, 116)],
    [(-336, 72), (-330, 82), (-322, 74), (-327, 72)],
    [(186, 116), (196, 128), (206, 120), (201, 116), (196, 120), (191, 114)],
    [(230, 104), (238, 106), (248, 98), (242, 96), (237, 100)],
    [(262, 88), (270, 84), (276, 80), (282, 80), (286, 76), (278, 74), (270, 78)],
    [
        (-188, 184),
        (-180, 198),
        (-174, 204),
        (-168, 200),
        (-162, 190),
        (-166, 186),
        (-170, 192),
        (-176, 184),
        (-182, 190),
    ],
    [(142, 138), (148, 148), (152, 151), (158, 146), (166, 136), (160, 136), (154, 142), (148, 136)],
)
SNOW_STREAKS = (
    (-249, 140, 9, 10),
    (-242, 141, 7, -15),
    (-291, 110, 7, 8),
    (195, 112, 8, 12),
    (240, 92, 6, -10),
    (-178, 178, 10, 12),
    (-168, 182, 8, -14),
    (150, 130, 8, 8),
    (160, 128, 6, -12),
)

# (x0, x1, y, width, sag, rise, colour, z, hd)
VAPOR = (
    (-330, -210, 96, 7, 4, 2, "mist_far", 7, False),
    (196, 336, 70, 6, -3, 2, "mist_far", 7, False),
    (-262, -104, 124, 9, 5, -4, "mist", 18, False),
    (-238, -128, 132, 3, 3, 2, "mist_hi", 19, True),
    (-318, -112, 64, 11, -4, 6, "mist", 18, False),
    (-290, -150, 56, 3, 3, 0, "mist_hi", 19, True),
    (104, 296, 98, 8, -4, 4, "mist", 18, False),
    (124, 250, 104, 2.6, 3, 2, "mist_hi", 19, True),
    (96, 340, 46, 10, 4, -3, "mist", 18, False),
    (-200, -94, 36, 8, 3, 4, "mist", 30, False),
    (-340, -230, 16, 6, 2, 0, "mist_far", 30, True),
    (150, 330, 20, 6, -2, 2, "mist", 30, False),
    (170, 300, 26, 2.4, 2, 0, "mist_hi", 31, True),
)
# Vapor curling up off the cliffs: (x, y, reach); a negative reach curls toward the valley from the right.
CURLS = (
    (-134, 132, 22),
    (-108, 76, 16),
    (-146, 156, 14),
    (120, 90, -20),
    (100, 40, -14),
    (136, 124, -12),
)
# (x, y, size, lean, hd); pines rooted on the rock, leaning out over the valley.
PINES = (
    (-150, 170, 10, 0.3, False),
    (-138, 148, 9, 0.4, True),
    (-126, 120, 11, 0.35, False),
    (-108, 76, 8, 0.5, True),
    (-124, 60, 14, 0.2, False),
    (-116, 58, 10, 0.3, False),
    (-132, 54, 9, -0.1, True),
    (-108, 50, 8, 0.4, True),
    (-300, 22, 11, -0.1, True),
    (-282, 26, 13, 0.05, False),
    (-266, 24, 9, 0.1, True),
    (114, 72, 9, -0.35, True),
    (128, 108, 8, -0.3, True),
    (114, 36, 13, -0.2, False),
    (122, 34, 10, -0.1, False),
    (106, 30, 8, -0.3, True),
    (134, 22, 8, 0.1, True),
)
# Axe-cut texture strokes: (points, width, colour key).
STROKES = (
    (((-160, 172), (-156, 150)), 1.6, "tex"),
    (((-148, 150), (-144, 130)), 1.4, "tex"),
    (((-136, 128), (-130, 108)), 1.4, "tex"),
    (((-122, 100), (-118, 82)), 1.2, "tex"),
    (((-112, 80), (-106, 62)), 1.2, "tex"),
    (((-188, 176), (-196, 150)), 1.2, "tex_lit"),
    (((-200, 150), (-210, 120)), 1.2, "tex_lit"),
    (((-220, 110), (-232, 80)), 1.2, "tex_lit"),
    (((-246, 74), (-262, 52)), 1.1, "tex_lit"),
    (((-276, 46), (-292, 30)), 1, "tex_lit"),
    (((146, 132), (140, 112)), 1.2, "tex"),
    (((132, 104), (126, 86)), 1.1, "tex"),
    (((118, 70), (112, 52)), 1, "tex"),
    (((176, 110), (188, 90)), 1.1, "tex_lit"),
    (((204, 84), (220, 66)), 1, "tex_lit"),
    (((236, 56), (254, 42)), 1, "tex_lit"),
)


def span(outline, h):
    xs = []
    for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1]):
        if y1 != y2 and min(y1, y2) <= h <= max(y1, y2):
            xs.append(x1 + (h - y1) * (x2 - x1) / (y2 - y1))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def vapor(p, x0, x1, y, W, sag, rise, col, z, hd=None):
    L = x1 - x0
    pts = bezier(
        (x0, y), (x0 + L / 3, y + sag), (x0 + 2 * L / 3, y + 0.3 * sag + 0.6 * rise), (x1, y + rise), 14
    )
    m = len(pts) - 1
    taper(
        p,
        pts,
        [max(0.5, W * sin(pi * i / m) ** 0.6 * (1 - 0.55 * i / m)) for i in range(m + 1)],
        col,
        z,
        hd=hd,
    )


def curl(p, x, y, reach, col, z):
    d = reach
    taper(
        p,
        bezier(
            (x, y),
            (x + d * 0.3, y + abs(d) * 0.2),
            (x + d * 0.7, y + abs(d) * 0.25),
            (x + d, y + abs(d) * 0.6),
            8,
        ),
        [2.2, 0.5],
        col,
        z,
        hd=True,
    )


def pine(p, x, y, s, lean, col, z, hd=None):
    taper(
        p,
        [(x, y), (x + lean * s * 0.4, y + s * 0.5), (x + lean * s, y + s)],
        [s * 0.12, s * 0.05],
        col,
        z,
        hd=hd,
    )
    for f, wf in ((0.42, 1), (0.62, 0.82), (0.8, 0.58), (0.96, 0.32)):
        gem(p, x + lean * s * (f + 0.25 * wf), y + s * f, s * 0.95 * wf, s * 0.16, col, z, hd=hd)


def reflect(p, outline, k, cols, z):
    for j in range(12):
        y = -(1.6 + 3.0 * j)
        sp = span(outline, -y / k) if y >= -34 else None
        if not sp or sp[1] - sp[0] < 7:
            break
        a, b = sp[0] + 2, sp[1] - 2
        gem(p, (a + b) / 2, y, 2, b - a, cols[j % 2], z, -90, hd=j % 2 == 1)


def far_range(p, c):
    poly(p, FAR_LEFT, c["far"], 2)
    poly(p, FAR_RIGHT, c["far"], 2)
    poly(p, [(-246, 158), (-236, 150), (-226, 140), (-232, 138), (-240, 148)], c["far_lit"], 3)
    poly(p, [(-292, 124), (-284, 116), (-288, 108), (-294, 116)], c["far_lit"], 3)
    poly(p, [(196, 128), (206, 120), (218, 112), (210, 110), (200, 118)], c["far_lit"], 3)
    poly(p, [(238, 106), (248, 98), (262, 88), (254, 86), (242, 96)], c["far_lit"], 3)
    for pts in SNOW[:6]:
        poly(p, pts, c["snow"], 4)


def second(p, c):
    poly(p, SECOND, c["stone"], 10)
    poly(p, SECOND[11:] + list(reversed(SECOND_RIDGE[1:])), c["shadow"], 11)
    poly(p, [(100, 40), (108, 56), (114, 72), (120, 90), (116, 88), (110, 70), (104, 54)], c["lit"], 11)
    poly(p, [(136, 124), (142, 138), (148, 148), (146, 140), (140, 126)], c["jade"], 11)
    poly(p, SNOW[7], c["snow"], 12)


def main(p, c):
    poly(p, MAIN, c["stone"], 13)
    poly(p, MAIN[:15] + MAIN_RIDGE[1:], c["shadow"], 14)
    poly(
        p,
        [
            (-168, 200),
            (-162, 190),
            (-158, 178),
            (-150, 170),
            (-146, 156),
            (-138, 148),
            (-134, 132),
            (-140, 128),
            (-150, 140),
            (-158, 156),
            (-166, 176),
            (-172, 196),
        ],
        c["jade"],
        15,
    )
    poly(
        p,
        [(-126, 120), (-122, 104), (-114, 92), (-108, 76), (-116, 78), (-124, 96), (-132, 112)],
        c["lit"],
        15,
    )
    poly(p, SNOW[6], c["snow"], 16)


def near(p, c):
    for shape in (LEFT_HILL, LEFT_SPUR, RIGHT_SPUR):
        poly(p, shape, c["near"], 21)
    poly(
        p,
        [
            (-124, 60),
            (-116, 58),
            (-110, 50),
            (-104, 40),
            (-100, 28),
            (-104, 30),
            (-110, 42),
            (-118, 52),
        ],
        c["near_lit"],
        22,
    )
    poly(p, [(84, 0), (90, 8), (98, 20), (106, 30), (102, 30), (94, 20), (88, 8)], c["near_lit"], 22)
    poly(p, [(-300, 22), (-282, 26), (-266, 24), (-276, 22), (-290, 21)], c["near_lit"], 22)


def reflection(p, late=False):
    c = LATE if late else NIGHT
    reflect(p, MAIN, 0.16, (c["reflect"], c["reflect2"]), 1)
    reflect(p, SECOND, 0.16, (c["reflect"], c["reflect2"]), 1)
    reflect(p, LEFT_SPUR, 0.3, (c["near"], c["reflect"]), 2)
    reflect(p, RIGHT_SPUR, 0.3, (c["near"], c["reflect"]), 2)


def lake(p, late=False):
    c = LATE if late else NIGHT
    far_range(p, c)
    for x, y, h, a in SNOW_STREAKS[:5]:
        gem(p, x, y, 1.2, h, c["snow_lit"], 5, a, hd=True)
    second(p, c)
    main(p, c)
    for x, y, h, a in SNOW_STREAKS[5:]:
        gem(p, x, y, 1.2, h, c["snow_lit"], 17, a, hd=True)
    for pts, w, key in STROKES:
        path(p, list(pts), w, c[key], 17, hd=True)
    if late:
        path(p, [(-174, 204), (-168, 200), (-162, 190), (-158, 178)], 1, c["ember"], 17)
        path(p, [(-246, 158), (-236, 150)], 0.8, c["ember2"], 5)
        path(p, [(152, 151), (158, 146), (166, 136)], 0.8, c["ember"], 12)
        path(p, [(196, 128), (206, 120)], 0.7, c["ember2"], 5, hd=True)
    for x0, x1, y, W, sag, rise, key, z, hd in VAPOR:
        vapor(p, x0, x1, y, W, sag, rise, c[key], z, hd=hd or None)
    near(p, c)
    for x, y, s, lean, hd in PINES:
        pine(p, x, y, s, lean, c["pine"], 26, hd=hd or None)
    for x, y, reach in CURLS:
        curl(p, x, y, reach, c["mist_hi"], 32)
    gem(p, -190, 0, 1.2, 300, c["haze"], 36, -90)
    gem(p, 190, 0, 1.2, 300, c["haze"], 36, -90)


def wall(p, side, late):
    """A silk painting on a real pair of moving leaves. The division is
    hidden on the low horizon until the temple opens along that very seam."""
    from random import Random

    from .atelier import mist, streak
    from .bay import postgate
    from .islands import shrine
    from .moonwindow import aperture, mirror

    ground = "151327" if late else "081229"
    halo = "fd9833" if late else "29aecc"
    high = "d18756" if late else "2f9fc4"
    ink = "331930" if late else "0a2138"
    p.rect(0, side * 215, 1376, 430, ground, 0)
    mist(p, 0, side * 133, 1083, side * 263, ("864153" if late else "105270", 0.71), 1)
    p.glow(0, 2 * side, 623, 412, halo, 1, 0.35)
    p.glow(0, 5 * side, 475, 125, high, 1, 0.32)
    rng = Random(684)
    if side > 0:
        for sign in (-1, 1):
            p.glow(244 * sign, 151, 338, 226, high, 1, 0.29)
            shrine(
                p,
                182 * sign,
                0,
                1.1,
                1,
                roof=ground,
                wall=ink,
                levels=3 if sign == 1 else 2,
                thin=True,
                lit=late,
            )
        with p.place(z=3, s=1.11):
            lake(p, late)
        with p.place(z=35):
            aperture(p, late)
        with p.place(z=51):
            postgate(p, 0, 0, 1.38, 0, lit=late, ropes=False)
        for i in range(63):
            a = rng.uniform(-454, 444)
            y = rng.uniform(27, 217)
            p.oval(a, y, 1.37, 0.97, ("fff1cd", 0.42), 5, hd=True)
            if i % 14 == 0:
                p.glow(a, y, 17, 15, "f06d41" if late else "65dcd9", 7, 0.44, hd=True)
        mist(p, 0, 14, 1054, 91, ("301e34" if late else "0d2d47", 0.47), 36)
    else:
        with p.place(z=1, s=1.11):
            reflection(p, late)
        with p.place(z=30):
            mirror(p, late)
        p.glow(0, -51, 167, 288, halo, 3, 0.34)
        for j in range(9):
            for sign in (-1, 1):
                x = sign * (39 + j * 0.8) + rng.uniform(-5, 5)
                gem(p, x, -j * 5.5 - 2, 18 + 0.97 * j, 4.75, ink, 4)
        for j in range(114):
            u = rng.random() ** 2
            x = rng.uniform(-355, 355)
            y = -3 - 189 * u
            g = 1.48 if j % 3 else 2.43
            v = 0.21 if abs(x) > 93 else 0.42
            gem(p, x, y, rng.uniform(7, 68), g, (high, v, True), 6, hd=j % 4 != 0)
            if j % 9 == 0 and abs(x) < 185:
                p.glow(x, y, 57, 12, high, 7, 0.36, hd=True)
        for j in range(4):
            q = bezier(
                (-378, -109 - j * 9), (-208, -64 - j * 15), (-8, -159 - j * 7), (330, -70 - j * 9), n=16
            )
            path(p, q, 0.96, (high, 0.42, True), 8, hd=True)
        mist(p, 0, -131, 1337, -262, ("090e27", 0.84), 13)
        from .silt import reflection as drown

        drown(p, late)
    # Light travels along this horizon after each consumed slot.
    p.rect(0, 0.9 * side, 1040, 1.9, ink, 36)
    streak(p, -341, 1.42 * side, 353, 1.42 * side, 1.37, high, 37, hd=True)
