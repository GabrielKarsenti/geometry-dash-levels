"""The Stolen Sunset. A hand-cut spotted reef manta with two curled cephalic lobes.

The curved outlines are cubic pen strokes cut into right triangles, ovals, narrow
light strips and partial glows. All coordinates are local. There is no texture or
runtime dependency. The fin, whip and body have independent in-game motions.
"""

from math import cos, radians, sin
from random import Random

from vectors import bezier

from .art import Ink, plane

PEAK = 90.32
S = 0.2878
DUSK = "313757"
BLUE = "274562"
DEEP = "112b49"
PEACH = "ffb576"
SUN = "ffe7ad"
PINK = "cf7572"
LILAC = "ab8f9d"
CORAL = "ef8851"
PALE = "fee2bd"
DARK = "181c35"
BRONZE = "955162"


def stroke(*nodes, n=7):
    """One chain of connected cubic Bezier curves in mural space."""
    assert len(nodes) % 3 == 1
    out = [nodes[0]]
    for i in range(0, len(nodes) - 1, 3):
        out.extend(bezier(*nodes[i : i + 4], n=n)[1:])
    return out


def wave(d, x, y, s, tilt=0, z=0, hd=True):
    """A breaking comb from the continuous gilt border on the wing."""
    co, si = cos(radians(tilt)), sin(radians(tilt))

    def t(*points):
        return [(x + s * (co * u - si * v), y + s * (si * u + co * v)) for u, v in points]

    curve = stroke(*t((-34, 5), (-12, 6), (-24, -20), (-5, -23), (7, -26), (15, -18), (10, -10)), n=5)
    d.pen(curve, [1, 2, 3, 5, 6, 7, 7, 6, 4, 3, 0.3], PEACH, z, hd=hd)
    d.thread(t((-38, 0), (-20, -1), (-19, -16), (-9, -16)), 1.4, SUN, z, n=4, hd=hd)
    d.sweep(t((-11, -8), (-3, -17), (4, 6), (23, -5)), [3, 0], PEACH, z, n=5, hd=hd)
    for u, v, sz in [(6, -17, 3.4), (1, -12, 3), (-7, -18, 4), (13, -3, 3.3), (-39, -8, 2.5)]:
        a, b = t((u, v))[0]
        d.round(a, b, sz * s, sz * s, SUN, z + 1, hd=hd)


def whip(p, d, active):
    # The two tapers form a moving whip. Its root remains under the far wing.
    tail = p.group() if active else None
    if active:
        axis = d.pin(682, 253)
        for at, da, n in [
            (81, 4.5, 2.1),
            (83.12, -6.25, 3.5),
            (86.64, 1.75, 3.65),
            (90.36, 5, 2.66),
            (93.05, -9, 3.65),
            (96.73, 3.8, 2.2),
        ]:
            p.rotate(at, tail, axis, da, n, ease=1)
    with p.place(g=tail):
        pts = stroke(
            (116, 250), (231, 188), (281, 323), (420, 308), (498, 295), (561, 234), (722, 244), n=10
        )
        widths = [0.35, 3, 5, 7, 8, 10, 11, 11, 10, 9, 8, 6, 4.6, 6, 10, 19, 28, 39, 56, 60, 65]
        d.pen(pts, widths, "253856", 0)
        d.pen(pts[:14], [0.4, 2, 4, 5, 6, 7, 8, 8, 7, 6, 5, 4, 2, 0], "505074", 1, hd=True)
        d.pen(pts[11:], [2, 2, 6, 13, 20, 33, 41, 45, 51, 57], "1c405e", 1, hd=True)
        line = [(x, y + w * 0.5) for (x, y), w in zip(pts, widths)]
        d.ink(line, 1.5, "aa6a71", 2)
        d.thread([(407, 312), (476, 308), (508, 270), (581, 259)], 2.35, PEACH, 2, n=7)
        d.studline([(473, 299), (548, 265), (648, 246), (704, 244)], 4, PEACH, 2)
        d.sweep([(450, 306), (529, 282), (555, 260), (667, 264)], [0.2, 9], "4a5773", 2, n=6, hd=True)
        rnd = Random(297)
        for j in range(22):
            x = 514 + 8.5 * j
            yy = 242 + 42 * (1 - j / 23) ** 2
            k = rnd.random()
            d.round(x, yy + 3 + j * 0.64 * k, 3 + 4 * k, 1.45 + 1.3 * k, SUN, 3, 15, hd=True)
    d.fill(
        stroke(
            (621, 253),
            (703, 224),
            (796, 233),
            (953, 275),
            (882, 291),
            (835, 328),
            (772, 353),
            (794, 309),
            (741, 283),
            (621, 253),
            n=6,
        ),
        "233751",
        4,
    )
    d.fill([(695, 245), (787, 257), (899, 306), (821, 336), (773, 353), (823, 312)], "474367", 5)
    d.sweep([(847, 325), (818, 334), (802, 341), (772, 353)], [11, 0.35], "916068", 6)


def quilt(p, d):
    # The main rib folds over the far wing. Long scalloped contour, then a
    # second ink wash. Highlights are deliberately broken on the leading edge.
    upper = stroke(
        (481, 100), (583, 31), (683, 118), (795, 181), (905, 244), (1043, 274), (1171, 227), n=11
    )
    lower = stroke(
        (1171, 237),
        (1109, 279),
        (1049, 353),
        (972, 363),
        (920, 370),
        (893, 343),
        (826, 344),
        (788, 334),
        (779, 283),
        (695, 252),
        (564, 209),
        (611, 157),
        (531, 111),
        (515, 98),
        (495, 94),
        (481, 100),
        n=6,
    )
    d.fill(upper + lower, "384265", 7)
    d.fill(
        stroke(
            (499, 92),
            (590, 46),
            (683, 132),
            (773, 175),
            (880, 222),
            (974, 289),
            (1144, 239),
            (1065, 305),
            (922, 333),
            (821, 266),
            (676, 163),
            (628, 151),
            (499, 92),
            n=7,
        ),
        "374165",
        8,
        hd=True,
    )
    d.fill(
        stroke(
            (547, 98),
            (636, 98),
            (704, 181),
            (786, 208),
            (849, 230),
            (944, 268),
            (1001, 270),
            (872, 271),
            (809, 232),
            (757, 212),
            (670, 171),
            (627, 114),
            (547, 98),
            n=5,
        ),
        "304368",
        9,
        hd=True,
    )
    d.fill(
        stroke(
            (536, 114),
            (627, 152),
            (655, 193),
            (730, 209),
            (814, 232),
            (868, 299),
            (1007, 262),
            (926, 294),
            (851, 283),
            (751, 253),
            (662, 224),
            (623, 207),
            (588, 157),
            (568, 135),
            (552, 120),
            (536, 114),
            n=5,
        ),
        "634965",
        9,
        hd=True,
    )
    d.fill(
        stroke(
            (585, 155),
            (640, 181),
            (666, 230),
            (766, 244),
            (868, 263),
            (916, 328),
            (1076, 295),
            (1007, 390),
            (891, 331),
            (830, 341),
            (772, 315),
            (786, 291),
            (700, 252),
            (617, 222),
            (611, 195),
            (585, 155),
            n=6,
        ),
        "845670",
        10,
    )
    d.fill(
        stroke(
            (631, 216),
            (724, 224),
            (748, 248),
            (800, 290),
            (842, 323),
            (936, 284),
            (1008, 323),
            (968, 350),
            (863, 323),
            (835, 339),
            (790, 312),
            (733, 261),
            (664, 235),
            (652, 230),
            (642, 221),
            (631, 216),
            n=5,
        ),
        "a5626a",
        11,
        hd=True,
    )
    d.fill(
        stroke(
            (781, 301),
            (851, 355),
            (925, 283),
            (1034, 313),
            (947, 384),
            (875, 321),
            (826, 343),
            (810, 337),
            (796, 319),
            (781, 301),
            n=5,
        ),
        "c47b6c",
        12,
    )
    d.fill(
        stroke(
            (786, 245),
            (865, 285),
            (923, 309),
            (998, 274),
            (906, 286),
            (843, 226),
            (733, 188),
            (765, 218),
            (779, 223),
            (786, 245),
            n=5,
        ),
        "454463",
        11,
        hd=True,
    )
    d.sweep([(657, 217), (744, 254), (815, 237), (877, 276)], [22, 0], "6b506f", 12, n=7, hd=True)
    d.sweep([(602, 124), (647, 118), (688, 156), (723, 175)], [0.7, 6], "536080", 12, n=7, hd=True)
    d.shine(723, 198, 428, 149, "5c539b", 13, 0.25, -25)
    d.shine(835, 272, 396, 110, "ff693c", 14, 0.21, -21, hd=True)
    d.shine(941, 314, 304, 163, "ffa24c", 15, 0.34)
    d.shine(962, 352, 224, 53, "ffa049", 16, 0.54, 7)
    d.shine(1031, 277, 178, 148, "ff7429", 15, 0.43)
    d.ink(upper, 2.6, "efa688", 16)
    d.ink(upper[3:12], 1.57, PALE, 17)
    d.ink(upper[12:], 2.33, "fff1ca", 17)
    d.ink(lower, 2.42, "e89568", 16)
    d.pen(lower[:13], [7, 0.35], PEACH, 17)
    d.shine(970, 242, 411, 26, "ff8750", 17, 0.45, -6, hd=True)
    d.shine(938, 347, 133, 44, "fa8743", 17, 0.49, -3)
    # The shell border follows the roll of the fin in gold.
    edge = stroke(
        (586, 152),
        (630, 197),
        (622, 213),
        (696, 236),
        (798, 265),
        (786, 324),
        (851, 331),
        (911, 330),
        (904, 359),
        (972, 352),
        (1034, 348),
        (1049, 300),
        (1085, 285),
        n=7,
    )
    d.pen(
        edge,
        [
            0.9,
            1.7,
            3.2,
            5.1,
            5.5,
            5.1,
            5,
            4,
            4,
            4,
            6,
            6,
            4.5,
            3.4,
            3,
            4,
            6,
            7,
            7,
            6,
            4,
            3,
            4,
            4,
            3,
            2,
            2.1,
            2,
            0.4,
        ],
        "e9a06a",
        18,
        hd=True,
    )
    d.ink([(x, y + 4.3) for x, y in edge[4:-2]], 1.43, SUN, 19, hd=True)
    d.studline(edge[2:24:2], 4.5, PEACH, 19, hd=True)
    for x, y, s, a in [
        (631, 197, 1.0, 41),
        (711, 241, 1.5, 23),
        (851, 329, 1.38, 4),
        (961, 353, 0.67, -17),
    ]:
        wave(d, x, y, s, a, 20, hd=True)
    # Wind-scored lines incised in the lacquer. Keep the pattern under the rim.
    rng = Random(74)
    for i in (0, 2, 4):
        x = 550 + 18 * i
        y = 88 + 13 * i
        d.thread(
            [(x, y), (645 + i * 3, y + 21), (646 + i * 4, 115 + i * 8), (713 + i * 8, 162 + 8 * i)],
            1.08,
            ("ffc392", 0.55),
            19,
            n=5,
            hd=True,
        )
    for i in range(0, 19, 2):
        x = 722 + i * 16 + rng.uniform(-6, 6)
        y = 162 + (0.36 * (x - 722)) + rng.uniform(24, 48)
        if x > 916:
            y -= 0.43 * (x - 916)
        d.slash(x, y, x - 8, y + 8, rng.uniform(1.2, 3.2), PEACH, 20, hd=True)
        if i % 3 == 1:
            d.thread(
                [(x, y), (x - 22, y + 25), (x - 14, y + 28), (x - 13, y + 43)],
                1.22,
                ("ffc392", 0.55),
                20,
                n=4,
                hd=True,
            )
    for j in range(2):
        for i in range(32):
            x = 594 + 15 * i + rng.uniform(-5, 5)
            y = 80 + (x - 590) * 0.5 + 16 + j * 10
            if x > 805:
                y -= (x - 805) * 0.19
            if x > 924:
                y -= (x - 924) * 0.27
            if x > 958:
                y += 8
            y += rng.uniform(0, 12)
            sz = rng.uniform(2, 5.1)
            if x < 725:
                y += 19
            d.round(x, y, sz * 1.16, sz * 0.71, SUN if not j else PEACH, 22, -20, hd=bool(i % 3))
            if i % 5 == 0:
                d.shine(x, y, 18, 12, "ff984a", 23, 0.41, hd=True)
    # Light passes from the glass onto the moving wing.
    d.shine(968, 268, 218, 214, "ff893d", 24, 0.23)
    d.shine(923, 335, 66, 76, "ffb463", 25, 0.51)
    d.shine(818, 319, 109, 48, "ffbf69", 25, 0.28, -37, hd=True)


def lobe(d, pts, widths, z):
    d.pen(pts, widths, "f7c595", z)
    d.pen(pts, [k * 0.85 for k in widths], "ae8b93", z + 1, hd=True)
    d.pen(pts, [k * 0.58 for k in widths], "b6959d", z + 2, hd=True)
    d.round(*pts[-1], widths[-1], widths[-1], SUN, z + 3)


def head(p, d):
    far = stroke(
        (1288, 247), (1373, 246), (1395, 206), (1368, 190), (1354, 181), (1342, 185), (1336, 192), n=6
    )
    lobe(d, far, [27, 27, 24, 22, 19, 17, 16, 15, 14, 13, 12, 11, 10], 2)
    d.shine(1352, 194, 68, 47, "ff974a", 5, 0.31, hd=True)
    edge = stroke(
        (963, 342),
        (1033, 319),
        (1126, 232),
        (1216, 223),
        (1258, 217),
        (1266, 225),
        (1291, 226),
        (1302, 230),
        (1323, 224),
        (1328, 235),
        (1322, 244),
        (1336, 250),
        (1316, 263),
        (1249, 316),
        (1138, 324),
        (1077, 322),
        (1034, 321),
        (1016, 359),
        (959, 362),
        n=6,
    )
    d.fill(edge, "a97882", 1)
    d.fill(
        stroke(
            (997, 341),
            (1108, 304),
            (1111, 263),
            (1174, 248),
            (1227, 236),
            (1259, 253),
            (1326, 238),
            (1316, 273),
            (1195, 328),
            (1064, 320),
            (1046, 320),
            (1017, 350),
            (997, 341),
            n=6,
        ),
        "c69086",
        2,
    )
    d.fill(
        stroke(
            (1026, 322),
            (1122, 272),
            (1137, 219),
            (1243, 220),
            (1275, 223),
            (1308, 231),
            (1328, 232),
            (1321, 252),
            (1230, 249),
            (1198, 257),
            (1141, 263),
            (1080, 305),
            (1026, 322),
            n=7,
        ),
        "243355",
        4,
    )
    d.fill(
        stroke(
            (1126, 264),
            (1171, 222),
            (1196, 219),
            (1260, 224),
            (1205, 242),
            (1174, 243),
            (1126, 264),
            n=7,
        ),
        "42547e",
        5,
    )
    d.fill(
        stroke(
            (1112, 275),
            (1271, 222),
            (1267, 307),
            (1158, 306),
            (1113, 298),
            (1116, 296),
            (1112, 275),
            n=6,
        ),
        "b98585",
        3,
        hd=True,
    )
    d.fill(
        stroke(
            (1022, 338),
            (1080, 307),
            (1175, 329),
            (1259, 289),
            (1232, 302),
            (1164, 335),
            (1083, 323),
            (1056, 321),
            (1047, 329),
            (1022, 338),
            n=5,
        ),
        "ffbe88",
        7,
    )
    d.shine(1105, 302, 225, 74, "ff884c", 8, 0.51, 14)
    d.shine(1207, 303, 152, 38, "ffca82", 8, 0.27, 14)
    for j in range(10):
        x = 1206 - j * 7.9
        y = 255 + 0.20 * (1206 - x)
        d.sweep(
            [
                (x, y),
                (x - 12 - j * 0.4, y + 8),
                (x - 16 - j, y + 25 + j * 0.8),
                (x + 14 - j, y + 34 + j * 0.6),
            ],
            [3.6 - j * 0.28, 0.1],
            "533955" if j < 5 else BRONZE,
            9,
            n=6,
            hd=j > 1,
        )
    d.sweep([(1204, 254), (1135, 267), (1104, 289), (1062, 322)], [7, 0.2], "975469", 10)
    d.sweep([(1120, 284), (1157, 255), (1189, 259), (1216, 242)], [0.4, 12], "36294b", 10)
    d.ink(edge[3:20], 2.5, PEACH, 11)
    d.ink(edge[20:], 1.95, PALE, 11)
    d.thread([(1327, 236), (1325, 248), (1294, 262), (1252, 265)], 2.3, "693d55", 12)
    d.sweep([(1318, 253), (1300, 269), (1284, 277), (1254, 275)], [3.4, 0.3], PEACH, 12)
    # Ringed, back-lit eye and two white catches.
    d.round(1225, 242, 37, 27, "452f4c", 13, 13)
    d.round(1227, 242, 22, 22, PEACH, 14)
    d.round(1229, 242, 18, 18, DARK, 15)
    d.round(1233, 239, 6, 7, "fff4cd", 16)
    d.round(1222, 247, 2.4, 2.6, "ffe7ad", 16, hd=True)
    d.sweep([(1182, 242), (1216, 215), (1239, 228), (1256, 238)], [0.35, 4, 6.5, 7, 6, 3, 0.3], SUN, 16)
    d.shine(1212, 231, 65, 27, "ffae50", 17, 0.53, 16)
    for i in range(9):
        x = 1137 + 8.12 * i
        d.round(x, 254 - (i * 3.24) + 2 * (i % 3), 3.2 + i * 0.35, 3, SUN, 16, 20, hd=True)
    near = stroke(
        (1227, 265), (1267, 255), (1322, 229), (1296, 198), (1289, 188), (1276, 188), (1270, 196), n=7
    )
    lobe(d, near, [9, 20, 24, 24, 22, 19, 19, 18, 16, 15, 13, 12, 11, 10, 9], 17)
    d.thread([(1227, 265), (1257, 254), (1288, 260), (1304, 220)], 1.3, "624361", 20, hd=True)
    d.shine(1273, 197, 29, 21, "ffdac5", 21, 0.54)
    d.shine(1156, 236, 183, 44, "ff7c44", 22, 0.4, 19)
    d.shine(1026, 338, 168, 44, "ff9753", 22, 0.69, 27)
    d.shine(1064, 262, 242, 148, "ff6426", 23, 0.32)
    d.shine(1005, 310, 142, 151, "ffa443", 23, 0.42)
    d.shine(1002, 329, 196, 43, "ff9e54", 24, 0.46, 27)
    d.sweep([(942, 360), (1014, 366), (1104, 279), (1161, 247)], [2.7, 0.6], "ffedb5", 25, n=10)
    d.sweep([(944, 354), (1011, 347), (1099, 278), (1160, 249)], [1.5, 0.35], SUN, 25, n=9, hd=True)


def animal(p, active=True):
    d = Ink(p)
    whip(p, d, active)
    wing = p.group() if active else None
    if active:
        axis = d.pin(1100, 269)
        for beat, a, n in [
            (80, -9, 2.8),
            (82.84, 11, 3.4),
            (86.26, -2, 4),
            (90.36, -11, 3.42),
            (93.8, 15, 3.62),
            (97.45, -7, 2.2),
        ]:
            p.rotate(beat, wing, axis, a, n, ease=1)
    with p.place(g=wing):
        quilt(p, d)
    with p.place(z=26):
        head(p, d)
    # Hold the warm edge even on displays where the stock glow falls away.
    with p.place(z=56):
        d.round(994, 302, 305, 108, ("ff7826", 0.066, True), 0, 19)
        d.round(1011, 300, 272, 73, ("ff8f27", 0.081, True), 1, 22, hd=True)
        d.round(1026, 302, 190, 44, ("ffba6b", 0.111, True), 2, 26, hd=True)
        d.sweep([(943, 359), (990, 379), (1078, 298), (1144, 253)], [4.1, 1.45], SUN, 3, n=7)
        d.shine(997, 311, 200, 123, "ff8239", 4, 0.236)
        d.shine(986, 341, 149, 35, "ffebae", 5, 0.48, 21)


def passage(p):
    with plane(
        p,
        "manta | swim",
        82.15,
        97.74,
        PEAK,
        cx=9,
        y=149,
        speed=-28,
        scale=S,
        z=-263,
        layer=23,
        fade=2.75,
    ):
        body = p.group("manta | soaring")
        p.alpha(78, body, 0.22)
        p.alpha(85.5, body, 1, 2.94)
        p.alpha(92, body, 0.34, 2.34)
        for beat, delta, n in [
            (80, -17, 2.92),
            (82.97, 29, 4.3),
            (87.32, -12, 2.96),
            (90.33, 16, 3.51),
            (93.91, -27, 2.86),
            (96.8, 32, 2.95),
        ]:
            p.move(beat, body, 0, delta, n, ease=1)
        with p.place(g=body):
            from .ember import light as carried_sun

            animal(p)
            carried_sun(p, "catch")
