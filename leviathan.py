"""A deep-water clock in the shape of a whale. No imported meshes or pictures."""

from math import sin

from tide import drift
from vectors import (
    at,
    bezier,
    curve,
    gear,
    gem,
    path,
    polar,
    poly,
    ring,
    spoke,
    star,
    tri,
)

BONE = "ffeab7"
GILT = "e9ad67"
OXIDE = "b26464"
BRASS = "9e5851"
BLOOD = "ee6554"
GLASS = "63f4e2"
INDIGO = "1f2455"
SHADE = "111533"
PEACOCK = "227394"
SEA = "29486a"
LAV = "854e78"


def tail(p, a, end):
    # The taper ends under the external crank. Only the two flukes swivel.
    with p.place(134, 39):
        pivot = at(p, 0, 0)
        with p.place(g=(g := p.group())):
            pts = [
                (-6, 3),
                (-16, 19),
                (-26, 27),
                (-39, 47),
                (-60, 60),
                (-41, 62),
                (-22, 59),
                (-5, 53),
                (3, 42),
                (9, 26),
                (22, 36),
                (38, 37),
                (56, 34),
                (79, 22),
                (62, 19),
                (40, 14),
                (19, 1),
                (7, -6),
            ]
            poly(p, pts, SHADE, 1)
            poly(p, [(-50, 59), (-21, 56), (-4, 49), (5, 39), (9, 14), (-21, 30)], SEA, 2)
            tri(p, (-47, 58), (-10, 48), (-17, 40), PEACOCK, 3)
            poly(p, [(7, 8), (26, 31), (43, 33), (70, 23), (43, 18)], SEA, 2)
            tri(p, (10, 14), (34, 29), (63, 25), PEACOCK, 3)
            path(p, pts[4:10], 1.9, GILT, 4)
            path(p, pts[10:14], 1.5, GILT, 4)
            for j in range(4):
                curve(
                    p,
                    (-5, 3),
                    (-16, 24),
                    (-22 + j * 8, 39),
                    (-44 + j * 10, 56 - j * 1.5),
                    1.2,
                    GILT,
                    5,
                    n=4,
                    hd=j % 2 == 0,
                )
                curve(
                    p,
                    (6, 3),
                    (22, 17),
                    (21 + j * 10, 16 + j * 3),
                    (32 + j * 10, 32 - j * 3),
                    1.28,
                    GILT,
                    5,
                    n=4,
                    hd=j % 2 == 0,
                )
            p.dot(0, 0, 19, BRASS, 6)
            p.dot(0, 0, 15, SHADE, 7)
            gem(p, 0, 0, 7, 12, GLASS, 8)
        while a < end:
            p.rotate(a, g, pivot, 18, 1.57, ease=1)
            p.rotate(a + 1.6, g, pivot, -28, 2.18, ease=1)
            p.rotate(a + 3.81, g, pivot, 10, 1.22, ease=1)
            a += 5.16


def hull(p):
    # Swept back, softly angular chin, copper seams following the head and throat.
    back = bezier((-189, 6), (-179, 57), (-98, 76), (-24, 60), 10)
    aft = bezier((-24, 60), (65, 44), (99, 4), (138, 45), 10)
    tummy = bezier((139, 33), (107, -2), (2, -63), (-82, -53), 12)
    cheek = bezier((-82, -53), (-143, -48), (-199, -23), (-189, 6), 9)
    poly(p, back + aft[1:] + tummy + cheek[1:-1], SHADE, 3)
    path(p, back + aft[1:], 2.6, GILT, 6)
    path(p, tummy + cheek[1:-1], 1.3, BRASS, 6, hd=True)
    crown = (
        bezier((-184, 10), (-162, 59), (-77, 67), (-24, 55), 9)
        + bezier((-24, 55), (25, 44), (64, 18), (95, 23), 6)[1:]
    )
    poly(p, crown + [(125, 31), (91, 15), (25, 7), (-58, 37), (-92, 33), (-123, 18), (-161, 9)], SEA, 4)
    poly(
        p, [(-128, 44), (-100, 54), (-68, 56), (-50, 49), (-77, 48), (-90, 42), (-108, 42)], PEACOCK, 6
    )
    poly(
        p,
        [
            (-181, -5),
            (-145, -6),
            (-122, -3),
            (-94, 4),
            (-76, 14),
            (-27, 9),
            (38, -7),
            (-53, -44),
            (-108, -40),
            (-142, -32),
            (-169, -20),
        ],
        INDIGO,
        5,
    )
    # Pleats under a curled mouth. Their rays fan away from the copper keel.
    bed = bezier((-179, -16), (-107, -19), (-75, -3), (-64, -29), 9)
    base = bezier((-64, -29), (-24, -41), (-51, -66), (-152, -29), 10)
    poly(p, bed + base[1:], BRASS, 6)
    poly(p, [(-171, -20), (-142, -25), (-107, -40), (-91, -47), (-121, -42)], OXIDE, 6)
    for j in range(11):
        u, _v = bed[min(8, j * 7 // 10)]
        x = -172 + j * 10
        h = -21 - 29 * sin((j + 1) * 0.126)
        curve(
            p,
            (x, -17 + j * 0.44),
            (x + 11, -26),
            (x + 18, h + 6),
            (x + 36, h),
            1.6,
            GILT,
            7,
            n=4,
            hd=j % 3 == 1,
        )
    path(p, bezier((-187, -4), (-164, -25), (-99, 9), (-73, -15), 10), 5, SHADE, 9)
    path(p, bezier((-186, -3), (-153, -20), (-115, 12), (-73, -12), 11), 1.72, GILT, 10)
    # A segmented brow and tiny constellations cut into blue enamel.
    for x, y in [
        (-171, 17),
        (-156, 24),
        (-144, 27),
        (-116, 36),
        (-84, 55),
        (-16, 49),
        (19, 37),
        (45, 28),
        (98, 15),
    ]:
        p.dot(x, y, 6.1, SHADE, 7)
        p.dot(x, y, 3.3, GILT, 8)
        p.dot(x - 0.3, y + 0.55, 1.86, BONE, 9, hd=True)
    for x in [-165, -154, -141]:
        u = (x + 165) * 0.26
        p.oval(x, 6 + u, 4.77, 2.45, GLASS, 11, 25)
    poly(p, [(-72, 62), (-57, 71), (-34, 76), (-49, 65), (-20, 58)], SHADE, 5)
    p.line(-69, 64, -38, 75, 1.42, GILT, 6)
    # Sliding plate seams follow the flex of the tail.
    for j in range(6):
        x = 39 + j * 15
        top = (33, 28, 23, 20, 20, 24)[j]
        bot = (-21, -14, -8, -2, 6, 16)[j]
        shape = [
            (x, top),
            (x + 12, top - 1 if j < 3 else top + 2),
            (x + 16, (top + bot) / 2),
            (x + 10, bot + 4),
            (x, bot),
        ]
        poly(p, shape, SEA if j % 2 else INDIGO, 8)
        path(p, [shape[0], (x + 7, (top + bot) * 0.5), shape[-1]], 2.6, GILT, 9)
        gem(p, x + 10, top * 0.62 + bot * 0.38, 3, 5, GLASS, 9, -22)
    p.glow(-52, -7, 278, 69, "a87157", 10, 0.2)


def flipper(p, start, end):
    c = at(p, -55, -24)
    with p.place(-55, -24, g=(g := p.group()), z=13):
        shape = [
            (-9, 0),
            (18, 3),
            (49, -9),
            (84, -46),
            (104, -54),
            (93, -60),
            (82, -59),
            (62, -54),
            (39, -40),
            (13, -33),
            (-1, -22),
        ]
        poly(p, shape, SHADE, 1)
        poly(p, [(0, -7), (42, -14), (80, -47), (93, -54), (70, -51), (32, -33), (14, -28)], SEA, 2)
        path(p, shape[2:8], 2, GILT, 4)
        for j in range(3):
            curve(
                p,
                (16, -12 - 6 * j),
                (41, -8 - 14 * j),
                (60, -42 - 7 * j),
                (88, -53 - j),
                1.2,
                GILT,
                5,
                n=5,
                hd=j % 2 == 1,
            )
            p.oval(36 + j * 10, -18 - j * 6, 8, 3, GLASS, 6, -23)
    p.dot(-55, -24, 30, BRASS, 20)
    p.dot(-55, -24, 25, SHADE, 21)
    ring(p, -55, -24, 10, GILT, 22)
    p.dot(-55, -24, 8, GLASS, 23)
    while start < end:
        p.rotate(start, g, c, -28, 2.09, ease=1)
        p.rotate(start + 2.11, g, c, 28, 3.85, ease=1)
        start += 6.03


def engine(p, a, b, big=False):
    with p.place(-8, 14, z=20):
        c = at(p, 0, 0)
        p.dot(0, 0, 84, SHADE, 0)
        p.dot(0, 0, 81, GILT, 1)
        p.dot(0, 0, 77, INDIGO, 2)
        g = p.group()
        with p.place(g=g):
            gear(p, 0, 0, 35, BRASS, SHADE, 3, n=16, rim=GILT)
            for j in range(12):
                x, y = polar(19, j * 30)
                gem(p, x, y, 5, 12, GLASS if j % 3 == 0 else OXIDE, 6, j * 30 - 90, hd=j % 2 == 1)
        p.rotate(a, g, c, -191, b - a)
        ring(p, 0, 0, 14, GILT, 9)
        star(p, 0, 0, 15, 22, BONE, 10)
        p.glow(0, 0, 122, 119, "fe7650" if big else "78fafa", 10, 0.37)
        p.glow(0, 0, 81, 81, p.aria, 11)
    # The eye is a little tide clock on the hull. Its alarm drives a sonic wake.
    with p.place(-107, 11, z=22):
        c = at(p, 0, 0)
        p.dot(0, 0, 54, SHADE, 0)
        p.dot(0, 0, 50, BRASS, 1)
        p.dot(0, 0, 47, INDIGO, 2)
        ring(p, 0, 0, 22, GILT, 3, thin=True)
        with p.place(g=(iris := p.group())):
            for j in range(12):
                spoke(p, 0, 0, 17, 21, j * 30, 1.7, BONE if not j % 3 else GILT, 4, hd=j % 3 == 1)
        p.rotate(a, iris, c, 187, b - a)
        p.dot(0, 0, 29, SHADE, 5)
        p.oval(0, 0, 27, 4, GILT, 6)
        with p.place(g=(light := p.group())):
            p.oval(0, 0, 29, 20, BLOOD if big else GLASS, 7)
            p.dot(0, 0, 18, BONE, 8)
            gem(p, 0, 0, 6, 17, SHADE, 9)
            p.dot(-2, 4, 3, BONE, 10)
            p.glow(0, 0, 103, 89, "ff7054" if big else "55fff3", 10, 0.55)
            p.glow(0, 0, 192, 8, "ffb65a" if big else "5fffdf", 11, 0.64)
        if not big:
            p.alpha(a, light, 0)
            p.alpha(93.55, light, 1, 0.43)
            p.scale(93.51, light, c, 0.35, 0.01)
            p.scale(93.54, light, c, 2.85, 0.51, ease=3)
        for j in range(3 if big else 2):
            t = (96 if big else 94) + j * (1 if big else 0.75)
            g = p.group()
            ring(p, 0, 0, 23, ("ffcd89" if big else "80fffe", 0.58, True), 12, thin=True, g=g)
            p.alpha(a, g, 0)
            p.alpha(t, g, 0.82, 0.068)
            p.alpha(t + 0.14, g, 0, 1.81)
            p.scale(t, g, c, 5.37, 2.08, ease=3)


def pass_by(p):
    for j, (focus, life, spd, s, y, mx) in enumerate(
        [(90.125, 11.83, 52, 1.04, 176, 287), (104.71, 17.96, 63, 2.68, 130, -27)]
    ):
        a = focus - life / 2
        b = focus + life / 2
        with drift(
            p,
            f"whale pass {j}",
            focus,
            y,
            spd,
            life,
            mx=mx,
            s=s,
            layer=13,
            z=-326 if not j else -362,
            bob=12,
            fade=0.61 if not j else 0.43,
        ):
            tail(p, a, b - 3.81)
            hull(p)
            flipper(p, a, b - 4.45)
            engine(p, a, b, j == 1)
            for l in range(4):
                x = 128 + l * 24
                v = 2 + l * 3
                curve(
                    p,
                    (x, v),
                    (x + 55, v + 13),
                    (x + 87, v - 3),
                    (x + 144, v + 31),
                    1.41,
                    ("a9f9ef", 0.36),
                    1,
                    hd=True,
                )
