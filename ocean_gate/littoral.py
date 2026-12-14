"""The strip below the playing surface is a second, slower world.

Broken ink washes at the inlet. The water gets deep enough to see
iridescent eelgrass under the dive, and the second chamber has the
warm reflections of the fire at the same depth. Nothing covers the route.
"""

from math import cos, pi, sin
from random import Random

from vectors import bezier, gem

from .art import plane
from .atelier import mist, path, poly, streak, taper
from .coast import runner
from .islands import shoal


def ripplepatch(p, x, y, w, h, z, seed, hot=False, *, detail=True):
    rnd = Random(seed)
    cool = (("6eebdf", 0.29, True), ("038abb", 0.33, True), ("159ebf", 0.41, True))
    warm = (("ffa966", 0.37, True), ("f14d28", 0.27, True), ("fb9164", 0.32, True))
    colors = warm if hot else cool
    for j in range(int(w / 6)):
        u = rnd.uniform(-0.5, 0.5)
        v = rnd.uniform(-0.5, 0.5)
        k = cos(pi * u) * 0.8 + 0.2
        m = cos(pi * v) * 0.65 + 0.35
        xx = x + w * u + v * h * 0.18
        yy = y + h * v * k
        a = rnd.uniform(5, w * 0.34) * k * m
        d = rnd.uniform(0.4, 1.94) * k
        c = colors[j % len(colors)] if j % 4 else ("021528", 0.6)
        gem(p, xx, yy, a, d, c, z, hd=detail or j % 5 != 0)
        if j % 7 == 0:
            gem(p, xx + 0.35 * a, yy + 3.3, 0.91 * a, d * 0.66, c, z + 1, hd=True)


def tidal(p):
    with plane(
        p,
        "inlet | below the pier",
        0.013,
        8.72,
        3.88,
        cx=88,
        y=0,
        speed=12,
        fade=2.85,
        z=-113,
        layer=25,
    ):
        p.glow(120, -36, 356, 163, "fc8645", 0, 0.17)
        p.glow(-108, -71, 509, 185, "1788b3", 0, 0.39)
        for x, y, w, h in (
            (-239, -38, 175, 39),
            (-87, -55, 195, 66),
            (37, -47, 152, 79),
            (101, -28, 121, 94),
            (254, -46, 211, 74),
        ):
            ripplepatch(p, x, y, w, h, 2, 158 + x, hot=40 < x < 213)
        for j in range(3):
            g = p.group()
            p.move(0.06, g, 31 + 4 * j, 4 - 2 * j, 4.86, ease=1)
            p.move(4.96, g, -33, 2 * j - 4, 3.31, ease=1)
            with p.place(-82 + j * 147, -79 + j * 7, g=g, hd=True):
                for k in range(3):
                    a = bezier((-223, 21 + k * 4), (-96, 66), (-43, -8 - 5 * k), (101, 25), 9)
                    taper(p, a, [0.21, 1.65 - k * 0.25], ("3880a3", 0.43, True), 5 + k)
    with plane(
        p,
        "lanterns | reflected gold",
        12.79,
        29.32,
        21,
        cx=88,
        y=0,
        speed=14,
        fade=1.81,
        z=-114,
        layer=25,
    ):
        for i, (x, y) in enumerate(
            ((-302, 19), (-175, -31), (-40, -7), (108, 11), (178, -19), (335, 2))
        ):
            p.glow(x, y - 6, 93, 202, "ff983d" if i % 2 else "28cfd9", 0, 0.16)
            ripplepatch(p, x, y - 3, 97, 132, 2, 554 + i, hot=i % 2, detail=False)
            ripplepatch(p, x - 49, y - 14, 162, 62, 2, 43 + i, hot=False)
    with plane(
        p, "palace | spill", 110.5, 128.8, 119, cx=106, y=8, speed=12.4, fade=1.71, z=-112, layer=25
    ):
        for i in range(7):
            x = -362 + i * 129
            p.glow(x, 1, 140, 175, "ff4624", 0, 0.19)
            ripplepatch(p, x - 21, -8, 163, 133, 2, 844 + i, hot=True, detail=False)
            streak(p, x, -53, x + 27, 29, 3.84, ("dc4a34", 0.16, True), 3, hd=True)
    with plane(
        p,
        "morning | sea turns gold",
        153.1,
        176.6,
        164,
        cx=121,
        y=-21,
        speed=10.15,
        fade=3.6,
        z=-113,
        layer=25,
    ):
        rng = Random(521)
        for j in range(9):
            x = -431 + j * 115
            y = rng.uniform(-43, 32)
            p.glow(x, y, 159, 127, "fe8d30" if j % 3 else "d45731", 1, 0.21, hd=True)
            ripplepatch(p, x, y, 148, 71, 4, 428 + j, hot=True)


def garden(p, length, seed):
    rng = Random(seed)

    # Soft, irregular dunes and a streak of light in the water above.
    def floor(x):
        return -82 + 14 * sin(x * 0.027) + 21 * cos(x * 0.014) - 6 * sin(x * 0.059)

    ridge = []
    for j in range(62):
        x = j * length / 61
        ridge.append((x, floor(x) + rng.uniform(-1.9, 1.9)))
    for j in range(13):
        x = length * (j + 0.51) / 13
        y = floor(x)
        p.glow(x, y + 29, 228, 150, "096c97", 0, 0.42, hd=j % 3 == 0)
        if j in (1, 3, 6, 7, 10):
            shoal(
                p,
                x + 15,
                y + 65,
                103,
                14,
                687 + j,
                "176a82",
                1,
                h=8,
                rise=21 if j % 2 else -18,
                direction=-1,
                scale=0.81,
            )
    for j in range(9):
        x = (j + 0.51) * length / 9 + rng.uniform(-24, 24)
        y = floor(x) - 4
        h = min(rng.uniform(49, 91), 14 - y)
        ty = (j + seed) % 3
        if ty != 0:
            for i in range(7):
                q = i / 6
                a = x + 14 * (q - 0.5)
                top = h * (0.63 + 0.39 * sin(pi * q)) * rng.uniform(0.61, 1)
                drift = h * (q - 0.37) * 0.96
                ctrl = (
                    (a, y - 4),
                    (a - 16 + drift * 0.42, y + top * 0.39),
                    (a + 14 + drift * 0.66, y + top * 0.76),
                    (a + drift + 4, y + top),
                )
                curve = bezier(*ctrl, 6)
                w0 = rng.uniform(5, 11)
                widths = [w0 * k for k in (0.36, 0.67, 0.92, 1, 0.64, 0.32, 0.03)]
                tint = ["052341", "083755", "10445c", "095267", "073052", "074355", "041c36"][i]
                taper(p, curve, widths, tint, 2, hd=i % 2 != 0)
                path(p, curve[2:], 0.67, "257285" if i % 2 else "216080", 3, hd=True)
        else:
            # Sponge tubes and their gold mouths. Keep them small enough
            # that none of these features can be mistaken for a usable orb.
            for k in range(13):
                a = x + rng.uniform(-32, 32)
                b = y - 5
                dy = h * rng.uniform(0.21, 0.62)
                v = dy * (a - x) * 0.019
                w = rng.uniform(4.4, 10)
                p.line(a, b, a + v, b + dy, w, "511e3d" if k % 3 else "332145", 2, hd=k % 3 != 0)
                p.oval(a + v, b + dy, w * 1.18, w * 0.39, "99444e", 3, -v * 0.6, hd=k % 3 != 0)
                p.oval(a + v, b + dy, w * 0.74, w * 0.26, "1d192f", 4, -v * 0.6, hd=True)
        for k in range(8):
            a = x + rng.uniform(-54, 54)
            b = y + rng.uniform(7, h * 1.5)
            p.dot(a, b, rng.uniform(0.69, 1.94), ("5be3df", 0.43, True), 5, hd=True)
            if k in (0, 4):
                p.glow(a, b, 12, 12, "61eee7", 6, 0.32, hd=True)
    poly(p, [(0, -213), *ridge, (length, -213)], "04162c", 7)
    path(p, ridge, 1.64, "0c3348", 8, hd=True)
    for j in range(1, len(ridge) - 1, 2):
        x, y = ridge[j]
        p.oval(x, y - 1.35, rng.uniform(8, 42), rng.uniform(4, 16), "051a32", 9, hd=True)
        p.oval(x + 2, y + 0.9, 11.5, 2.76, "082841", 10, hd=True)
    mist(p, length * 0.5, -82, length + 0.2, 154, ("041328", 0.83), 11)


def shelf(p):
    tidal(p)
    runner(
        p,
        "neritic | glass garden",
        1220,
        (
            (4.04, 16.53, 0.87),
            (24.73, 44.44, 0.69),
            (47.08, 63.29, 0.89),
            (75.78, 102.62, 0.93),
            (125.15, 144.79, 0.87),
            (155.87, 171.98, 0.69),
        ),
        575,
        -114,
        25,
        garden,
    )
    # Tiny schools crossing the negative spaces at different depths are a
    # measure of scale. They trail the two turns in the music independently.
    for j, (a, stop, x, y, v) in enumerate(
        (
            (5.62, 15.82, 142, 94, 49),
            (28.57, 40.58, 135, 32, -39),
            (42.18, 55.7, 80, 37, 46),
            (56.29, 63.78, 73, 78, -52),
            (79.08, 96.66, 106, 42, 32),
            (97.42, 112.92, 101, 116, 37),
            (127.87, 143.17, 111, 62, -38),
            (156.81, 168.32, 82, 62, -44),
        )
    ):
        with plane(
            p,
            f"shoal | turn {j}",
            a,
            stop,
            (a + stop) * 0.5,
            cx=x,
            y=y,
            speed=v,
            bob=11 if j % 2 else -23,
            fade=1.78,
            z=-156,
            layer=25,
        ):
            shoal(
                p,
                0,
                0,
                187,
                28,
                207 + j,
                "30849b" if j not in (5, 7) else "ac6e68",
                1,
                h=11,
                rise=41 * (-1) ** j,
                scale=1.1,
                direction=-1 if v > 0 else 1,
            )
            shoal(
                p,
                -63,
                45,
                113,
                12,
                944 + j,
                "225984",
                0,
                h=7,
                rise=-24,
                scale=0.75,
                direction=-1 if v > 0 else 1,
            )
