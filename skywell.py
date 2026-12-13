"""Reversed waterfalls and the hanging gardens. An orrery unfolds into a flower."""

from random import Random

from farshore import fir, house
from quay import dome
from tide import drift
from vectors import (
    arc,
    at,
    gem,
    mirrored,
    mist,
    path,
    polar,
    poly,
    ring,
    rot,
    star,
    tri,
)

INK = "112d44"
DARK = "11405b"
TEAL = "226269"
SEA = "398879"
LEAF = "63bb88"
DEW = "bded92"
CORAL = "fc9971"
CREAM = "ffdb98"
BARK = "764854"


def falls(p, x, y, width, up, seed):
    rng = Random(seed)
    with p.place(x, y), mirrored(p, vertical=up):
        # Streams turn into a mist. Descending and ascending beads keep the direction legible.
        p.rect(0, -224, width, 445, ("60ede0", 0.22), -3)
        mist(p, 0, -180, width, -364, ("80ffdd", 0.48), -2)
        for j in range(7):
            xx = width * (j / 6 - 0.5)
            p.rect(xx, -207, rng.uniform(1, 5), 418, ("cdfff8", 0.26), -1, hd=j % 2 == 1)
            p.rect(
                xx,
                -rng.uniform(7, 38),
                rng.uniform(1.39, 3.9),
                rng.uniform(42, 87),
                ("c1fff1", 0.51),
                2,
                hd=j % 3 == 2,
            )
        for j in range(2):
            sign = 1 if up else -1
            g = p.group()
            p.move(114.76 + j * 0.14, g, 0, sign * (413 - 98 * j), 26)
            with p.place(g=g):
                for i in range(14):
                    xx = width * rng.uniform(-0.47, 0.47)
                    yy = rng.uniform(-430, 161)
                    p.rect(
                        xx,
                        yy,
                        rng.uniform(0.5, 2.35),
                        rng.uniform(7, 42),
                        ("e1ffef", 0.52),
                        3,
                        hd=i % 3 == 2,
                    )
        p.glow(0, -125, width * 2.11, 566, "8afff1", 1, 0.27)
        p.glow(0, -8, width * 1.91, 65, "79ffdf", 6, 0.47)
        p.glow(0, -9, width * 1.5, 64, p.aria, 7, hd=True)


def orchard(p, x, y, h, seed):
    rng = Random(seed)
    p.line(x - 3, y, x + 1, y + h * 0.76, 4.2, INK, 3)
    p.line(x - 3, y, x + 1, y + h * 0.76, 1.6, SEA, 4, hd=True)
    for j, side in enumerate([-1, 1, -1, 1]):
        xx = x + side * (0.16 * h + (-1) ** (j // 2) * 0.061 * h)
        yy = y + h * (0.54 + 0.092 * j)
        p.line(x, y + h * 0.34, xx, yy, 2.84, INK, 2)
        p.oval(xx, yy, h * 0.53, h * 0.43, TEAL, 4)
        p.oval(xx, yy + 3, h * 0.49, h * 0.41, SEA, 5)
        p.oval(xx - 1, yy + 6, h * 0.42, h * 0.31, LEAF, 6)
        p.oval(xx, yy + h * 0.23, h * 0.22, h * 0.073, DEW, 7, hd=True)
        for _ in range(4):
            p.dot(
                xx + h * rng.uniform(-0.18, 0.19),
                yy + h * rng.uniform(0.02, 0.20),
                h * rng.uniform(0.041, 0.078),
                p.ink["lit"],
                7,
                hd=True,
            )


def island(p, x, y, w, h, seed, up=False, city=False):
    rng = Random(seed)
    with p.place(x, y), mirrored(p, vertical=up):
        deck = [
            (-w * 0.58, 0),
            (-w * 0.49, -13),
            (-w * 0.21, -h * 0.68),
            (-w * 0.16, -h * 0.54),
            (-w * 0.05, -h),
            (0.08 * w, -h * 0.64),
            (0.16 * w, -h * 0.7),
            (0.42 * w, -18),
            (0.58 * w, 0),
        ]
        poly(p, deck, TEAL, 1)
        for j, (u, v) in enumerate(deck[1:-1]):
            tri(p, (u, v), deck[j + 2], (u - 11, 0), INK if j % 2 == 0 else DARK, 2, hd=j % 3 == 1)
        p.rect(0, -1, w * 1.08, 11, TEAL, 7)
        p.rect(0, 4, w + 6, 5, SEA, 8)
        p.rect(0, 6, w + 4, 2.4, DEW, 9)
        for j in range(9):
            xx = w * rng.uniform(-0.52, 0.52)
            length = rng.uniform(8, 52)
            p.rect(xx, -length / 2, 1.5, length, LEAF, 11)
            for n in range(int(length // 10)):
                p.oval(
                    xx + (-1) ** n * 1.62,
                    -n * 10 - 7,
                    3.4,
                    9.2,
                    LEAF if n % 3 else SEA,
                    12,
                    (-1) ** n * -31,
                    hd=n % 2 == 1,
                )
            gem(p, xx, -length, 4, 7, p.ink["lit"], 13, hd=True)
        if city:
            with p.place(z=10):
                for j in range(4):
                    house(
                        p,
                        x=w * (j - 2) * 0.21,
                        y=5,
                        w=w * 0.24,
                        h=rng.uniform(29, 61),
                        roof=INK,
                        c=TEAL,
                        side=SEA,
                        win=CREAM,
                        style=j,
                    )
                dome(p, 5, 8, 0.89, DARK, SEA, TEAL, CREAM)
        else:
            orchard(p, 0, 2, rng.uniform(26, 76), seed)
        for j in range(6):
            u = (-1) ** j * w * (0.25 + 0.036 * j)
            fir(p, u, 4, rng.uniform(16, 49), SEA if j % 2 else TEAL, LEAF, 14)
            p.oval(u, 7, rng.uniform(15, 25), rng.uniform(8, 13), LEAF, 16)
        p.glow(-14, 1, 1.3 * w, 36, "7fffb9", 18, 0.31)


def aqueduct(p):
    # Channelling through archways both above and below the route.
    with drift(p, "jade aqueduct", 126.51, 0, 21, 25.54, z=-512, layer=11, fade=1.72):
        for j in range(-4, 5):
            x = 165 * j
            with p.place(x, 134):
                arc(p, 0, 0, 79, 0, 180, 12, TEAL, 1, n=12)
                arc(p, 0, 0, 79, 0, 180, 3, SEA, 2, n=12)
                p.rect(-81, -75, 13, 165, TEAL, 2)
                p.rect(-81, -75, 3, 163, SEA, 3, hd=True)
                p.rect(-81, 46, 5, 88, TEAL, 2)
                p.rect(-81, 48, 1.5, 88, CREAM, 3, hd=True)
                p.rect(0, 86, 166, 13, TEAL, 3)
                p.rect(0, 93, 166, 4, LEAF, 4)
                gem(p, -81, 92, 21, 29, DARK, 6)
                gem(p, -81, 92, 11, 19, DEW, 7)
                if j % 2:
                    falls(p, 8, 92, 76, False, 900 + j)
                else:
                    x = -81
                    c = at(p, x, 10)
                    with p.place(x, 10, g=(wheel := p.group()), z=4):
                        ring(p, 0, 0, 64, DARK, 0)
                        ring(p, 0, 0, 57, LEAF, 1, thin=True)
                        ring(p, 0, 0, 51, TEAL, 2)
                        for a in range(0, 360, 30):
                            u, v = polar(69, a)
                            p.rect(u, v, 24, 8, DARK, 2, a + 18)
                            p.rect(u, v, 21, 3, SEA, 3, a + 18, hd=True)
                            p.line(0, 0, u * 0.84, v * 0.84, 4, TEAL, 1)
                        p.dot(0, 0, 16, DARK, 3)
                        p.dot(0, 0, 7, DEW, 4)
                    p.rotate(113.83, wheel, c, -292, 25.49)
        mist(p, 0, 48, 1471, 315, ("57a89e", 0.37), 9)


def gardens(p):
    with drift(p, "inverse gardens", 126.92, 0, 36, 23, z=-367, layer=12, fade=2.31):
        for j, (x, y, w, h, up, city) in enumerate(
            [
                (-560, 45, 126, 81, False, True),
                (-386, 292, 157, 89, True, False),
                (-271, 65, 132, 77, False, False),
                (-104, 249, 197, 131, True, True),
                (12, 64, 142, 92, False, False),
                (152, 297, 138, 95, True, False),
                (299, 147, 183, 148, False, True),
                (428, 273, 96, 81, True, False),
                (601, 62, 187, 90, False, True),
            ]
        ):
            falls(p, x + w * 0.34, y, w * 0.19, up, j * 69)
            island(p, x, y, w, h, 69 + j, up, city)
    with drift(p, "foliage", 127.71, 0, 57, 20, z=-246, layer=13, fade=2.41):
        for j, (x, y) in enumerate(
            [(-645, 193), (-349, 119), (-245, 290), (143, 210), (424, 55), (611, 169)]
        ):
            with p.place(x, y, s=0.76, g=(c := p.group())):
                island(p, 0, 0, 73, 50, 416 + j, False)
            p.move(117.76, c, 0, (-1) ** j * 73, 9, ease=1)
            p.move(126.91, c, 0, (-1) ** j * -88, 10.4, ease=1)


def bloom(p):
    # At the inversion point a dial opens into a many-layered water lily.
    with drift(p, "heliotrope", 137.45, 184, 8, 13.78, mx=116, z=-282, layer=13, bob=7, fade=1.89):
        pivot = at(p, 0, 0)
        p.glow(0, 0, 565, 529, "faf0bd", 1, 0.42)
        ring(p, 0, 0, 152, ("ffe9a8", 0.27), 1, thin=True)
        with p.place(g=(orbit := p.group())):
            for j in range(24):
                x, y = polar(125, j * 15)
                gem(p, x, y, 26 if j % 3 else 53, 6, ("fff3ba", 0.62), 2, j * 15, hd=j % 2 == 1)
                if not j % 3:
                    u, v = polar(150, j * 15)
                    p.dot(u, v, 10, TEAL, 2)
                    p.dot(u, v, 6, p.ink["lit"], 3)
        p.rotate(130.7, orbit, pivot, -103, 13)
        p.scale(134, orbit, pivot, 0.74, 1.73, ease=1)
        p.scale(135.77, orbit, pivot, 1.41, 0.71, ease=3)
        for j in range(12):
            angle = 30 * j + 10

            def petal(coordinates, a=angle):
                return [rot(x, y, a) for x, y in coordinates]

            with p.place(g=(leaf := p.group())):
                poly(p, petal([(0, 0), (62, -21), (98, -13), (120, 0), (90, 17), (67, 22)]), TEAL, 3)
                poly(p, petal([(13, 0), (60, -13), (95, -10), (116, 0), (80, 15), (63, 15)]), LEAF, 4)
                poly(p, petal([(41, 0), (94, -9), (116, 0), (75, 7)]), DEW, 5)
                path(p, petal([(20, 0), (90, 1), (115, 0)]), 1.27, "fff8c4", 6, hd=True)
                path(p, petal([(38, -2), (73, -14), (108, -4)]), 1.32, SEA, 6, hd=True)
            a = 135.67 + j * 0.034
            p.scale(129.13, leaf, pivot, 0.38, 0)
            p.scale(a, leaf, pivot, 2.54, 1.12, ease=3)
            p.rotate(133.6, leaf, pivot, -10, 1.5)
            p.rotate(a, leaf, pivot, 52, 3.58, ease=1)
        with p.place(g=(petals := p.group())):
            for i in range(12):
                a = i * 30 + 25
                x, y = polar(45, a)
                p.oval(x, y, 73, 31, INK, 7, a)
                p.oval(x, y, 69, 27, "ce6653", 8, a)
                p.oval(x, y, 60, 23, CORAL, 9, a)
                u, v = polar(61, a)
                gem(p, u, v, 33, 14, CREAM, 10, a)
                p.dot(u, v, 6, "fff3be", 11, hd=True)
        p.rotate(133.7, petals, pivot, -122, 8.68, ease=1)
        p.dot(0, 0, 77, TEAL, 12)
        p.dot(0, 0, 70, "86495c", 13)
        ring(p, 0, 0, 31, CREAM, 14)
        p.dot(0, 0, 42, p.ink["lit"], 15)
        star(p, 0, 0, 55, 77, "fffec0", 16)
        p.glow(0, 0, 164, 164, "ffd07a", 17, 0.61)
        p.glow(0, 0, 196, 131, p.aria, 18)
        for t in (136, 138, 140):
            g = p.group()
            ring(p, 0, 0, 32, ("f6ffc6", 0.48, True), 18, g=g, thin=True)
            p.alpha(130, g, 0)
            p.alpha(t, g, 0.73, 0.085)
            p.alpha(t + 0.15, g, 0, 1.46)
            p.scale(t, g, pivot, 5.75, 1.72, ease=3)
