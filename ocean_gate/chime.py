"""A drowned bronze temple bell. Its strike lifts the first crest."""

from random import Random

from vectors import bezier, gem

from .art import plane
from .atelier import mist, path, pivot, poly, streak
from .motifs import mon

BLACK = "06182a"
BRONZE = "9b7745"
PATINA = "155653"
BRIGHT = "d2bb73"
GILT = "f2d577"


def chased(p, y, w, depth, z):
    """Slight smile on the horizontal ribs for a view from below."""
    with p.place(0, y, z=z):
        arc = bezier((-w * 0.5, 0), (-w * 0.22, depth), (w * 0.27, depth), (w * 0.5, 0), 9)
        path(p, arc, 3.1, BLACK, 0)
        path(p, arc, 1.69, BRONZE, 1)
        path(p, arc[4:], 0.93, BRIGHT, 2, hd=True)


def bronze(p):
    for side in (-1, 1):
        with p.place(side * 6.5, 69):
            p.oval(0, 0, 19.4, 31, BLACK, 0, side * -28)
            p.oval(0, 0, 16, 30, BRONZE, 1, side * -28)
            p.oval(0, 0, 9, 19, "0d3a48", 2, side * -28)
            gem(p, side * 7.3, 1.86, 6.81, 20, "af9a56", 3, -side * 33)
            p.oval(side * 10, 2.8, 2, 2, GILT, 4, hd=True)
    p.oval(0, 56, 45, 21, BLACK, 3)
    p.oval(0, 55, 39, 20, "886841", 4)
    for j in range(-3, 4):
        p.oval(j * 4.92, 60 - j * j * 0.46, 4.6, 9.5, "284a42", 5, -j * 10)
        p.oval(j * 4.92 + 1, 61 - j * j * 0.46, 1.24, 6.74, BRIGHT, 6, -j * 10, hd=True)
    # Reverse drawn far lip, rounded shoulders, a subtly flaring mouth.
    pts = bezier((-65, -54), (-34, -28), (-60, 56), (-14, 57), 12)
    outline = pts + [(-x, y) for x, y in pts[::-1]]
    poly(p, outline, BLACK, 7)
    poly(p, [(x * 0.958, y - 0.34) for x, y in outline], PATINA, 8)
    for j, (lo, hi, shade) in enumerate(
        (
            (-0.98, -0.6, "093639"),
            (-0.63, -0.2, "0e4542"),
            (0.42, 0.96, "306856"),
            (0.54, 0.71, "467658"),
            (0.86, 0.91, "bc9c4c"),
        )
    ):
        joint = [(-lo * x, y) for x, y in pts] + [(-hi * x, y) for x, y in pts[::-1]]
        poly(p, joint, shade, 9 + j, hd=j == 3)
    path(p, [(-0.97 * x, y) for x, y in pts], 1.15, GILT, 13)
    # Offset rows of cast bosses in the upper resonator.
    for i in range(-4, 5):
        for j in range(3):
            x = 8.72 * i
            y = 33.84 - j * 7.2 - 0.18 * i * i
            p.oval(x, y, 4.54 - 0.25 * abs(i), 5.2, "0d302c", 14, hd=j == 1)
            p.oval(
                x + 0.2,
                y + 0.71,
                3.6 - 0.26 * abs(i),
                3.28,
                BRONZE if i >= 1 else "487361",
                15,
                hd=j == 1,
            )
            p.oval(x + 0.4, y + 1.71, 1.91, 0.86, BRIGHT, 16, hd=True)
    for k, (v, w) in enumerate(((38, 81), (9, 94), (4, 94), (-33, 104), (-49, 121))):
        chased(p, v, w, 4 if k < 3 else 7, 17)
    for x in (-39, -6, 6, 39):
        p.line(x, 7, x * 1.04, -31, 3.42, BLACK, 17)
        p.line(x + 0.57, 7, x * 1.04, -31, 1.24, BRONZE, 18)
    mon(p, 0, -11, 14.8, 21, dark=True, brass="c5984d")
    for k in (-1, 1):
        for j in range(4):
            a = k * (24 + 3.97 * j)
            b = -31 + 4.06 * j
            gem(p, a, b + 1.9, 2.41, 8.72, BRONZE, 22, -k * 26, hd=True)
        gem(p, k * 29, -8, 10.57, 20.23, BRONZE, 22, -k * 17)
        gem(p, k * 29, -8, 7.22, 14.75, "0f4744", 23, -k * 17)
    p.oval(0, -55, 136, 28, BLACK, 27)
    p.oval(0, -56, 131, 25, "416555", 28)
    p.oval(0, -57, 130, 20.7, BRONZE, 29)
    p.oval(0, -58, 127, 18.1, BLACK, 30)
    p.oval(0, -59, 116, 13.83, "112e38", 31, hd=True)
    p.oval(11, -59, 91, 4.74, "343936", 32, hd=True)
    p.oval(19, -66.76, 69, 1.06, BRIGHT, 32, 1, hd=True)
    p.glow(28, 26, 93, 164, "ffbc56", 33, 0.31, hd=True)
    p.glow(-33, -32, 102, 106, "0bbea8", 34, 0.23, hd=True)


def echo(p, beat, first):
    axis = pivot(p)
    g = p.group()
    p.alpha(43, g, 0)
    p.alpha(beat, g, 0.78 if first else 0.55, 0.127)
    p.alpha(beat + 0.17, g, 0, 1.73)
    p.scale(beat, g, axis, 5.91, 2.11, ease=3)
    with p.place(g=g, z=13):
        for sign in (-1, 1):
            pts = bezier((-65.8, 0), (-51, sign * 12.1), (54, sign * 12.1), (65.8, 0), 10)
            path(p, pts[0:5], 0.92, "86eede", 0)
            path(p, pts[5:], 0.54, "ffdd8d", 0, hd=True)
        p.glow(0, 0, 145, 29, "fdb442", 1, 0.29, hd=True)


def bronze_toll(p):
    # The bell rings with the held dash, on the first full downbeat.
    with plane(
        p,
        "dive | bell",
        43.84,
        51.13,
        47.98,
        cx=53,
        y=218,
        speed=61.1,
        z=-365,
        layer=19,
        fade=1.29,
        scale=0.91,
    ):
        swing = p.group("dive | resonance")
        axis = pivot(p, 0, 74)
        p.rotate(43.85, swing, axis, 4.12, 3.8, ease=1)
        p.rotate(47.91, swing, axis, -10.18, 0.72, ease=3)
        p.rotate(48.66, swing, axis, 8.37, 1.02, ease=1)
        p.rotate(49.73, swing, axis, -4.14, 1.25, ease=1)
        p.glow(7, 20, 311, 297, "2df5e7", 0, 0.41)
        with p.place(g=swing, z=1):
            bronze(p)
            strike = p.group("dive | gold peal")
            p.alpha(40, strike, 0)
            p.alpha(47.27, strike, 0.28, 0.49)
            p.alpha(47.79, strike, 1, 0.21)
            p.alpha(48.07, strike, 0, 1.86)
            with p.place(g=strike, z=36):
                p.glow(0, -14, 128, 201, "ff7c1d", 0, 0.65)
                p.glow(2, -56, 190, 31, "f8a92a", 0, 0.78)
                p.glow(0, -53, 107, 27, "ffec8d", 1, 0.71)
                p.oval(0, -56, 125, 5.6, "fffad4", 2)
                for k in (-1, 1):
                    streak(p, k * 7, 31, k * 8, -46, 1.85, GILT, 3, hd=True)
        for j in range(3):
            with p.place(y=-59):
                echo(p, 47.94 + j * 0.31, j == 0)
        rng = Random(476)
        for j in range(15):
            shift = p.group()
            dx = (-1) ** j * rng.uniform(40, 202)
            dy = rng.uniform(8, 146)
            b = 47.9 + rng.random() * 0.37
            p.alpha(43, shift, 0)
            p.alpha(b, shift, 1, 0.11)
            p.move(b, shift, dx, dy, rng.uniform(1.71, 2.53), ease=3)
            p.alpha(b + 0.46, shift, 0, 1.27)
            with p.place(rng.uniform(-52, 52), -56, g=shift, z=46, hd=True):
                p.oval(0, 0, 2.77, 1.19, "ffeab7", 0, j * 61)
                p.glow(0, 0, 18, 17, "ffd456", 1, 0.45)
        mist(p, 0, -91, 632, 283, ("092039", 0.63), 53)
