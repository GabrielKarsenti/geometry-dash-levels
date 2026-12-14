"""Opening and ending share a horizon, a torii and a reflection.

The first image catches an eclipse. In the return the sun is outside
the glass and the same bay is bright enough to see the farther islands.
"""

from math import cos, radians
from random import Random

from vectors import arc, gem, mirrored, tri

from .art import coral, plane
from .atelier import mist, path, poly, streak, taper
from .islands import shrine, terrace, wall
from .manta import stroke
from .motifs import GILT, GLINT, HONEY, INK, WOOD, braid, lantern, mon, paper, smallgate, tassel


def inscription(p, x, y, s, z=0):
    """Hand-lettered small capitals in a single cut, tapered serif."""
    light = "ffedc4"
    gold = "ffb653"
    with p.place(x, y, s=s, z=z):

        def bar(a, b, u, v, w=1.4):
            p.line(a, b, u, v, w, light, 1)

        def tip(x, y, w=5):
            gem(p, x, y, w, 1.22, gold, 2)

        def upright(x, heavy=False, m=0.72):
            bar(x, 0, x, 20, 1.93 if heavy else m)
            tip(x, 20)
            tip(x, 0)

        def loop(a, b, w=1.29):
            arc(p, 0, 10, 7.8, a, b, w, light, 1, n=18, sy=1.307)
            for ang in [180] if b < 335 else [0, 180]:
                xx = 7.8 * cos(radians(ang))
                p.oval(xx, 10, 2.52, 11.25, light, 1)

        for c, dx in zip("OCEANGATE", [-99, -77, -56, -36, -15, 17, 39, 59, 79], strict=True):
            with p.place(dx, 0):
                if c == "O":
                    loop(0, 360)
                if c == "C" or c == "G":
                    loop(39, 316)
                    gem(p, 6.05, 17.55, 1.44, 6.45, light, 1, 4)
                    if c == "G":
                        bar(6, 2, 6, 9, 2)
                        bar(2, 9, 9, 9, 1.1)
                    else:
                        gem(p, 6, 2.62, 1.6, 4.6, light, 1, -19)
                if c == "E":
                    upright(-5.4, True)
                    for u, v in [(20, 5.9), (10, 3.4), (0, 5.94)]:
                        bar(-5.2, u, v, u, 0.9)
                        k = 1 if u == 0 else -1 if u == 20 else 0
                        gem(p, v, u + k * 1.64, 1.66, 4.8, light, 1, 13 * k)
                if c == "A":
                    bar(-7, 0, 0.05, 20, 0.83)
                    bar(-0.21, 19.7, 6.94, 0.23, 2.04)
                    gem(p, -0.07, 19.3, 2.61, 5.31, light, 1)
                    bar(-4.04, 7.68, 4.22, 7.68, 0.85)
                    tip(-7, 0)
                    tip(7, 0, 5.52)
                if c == "N":
                    upright(-6)
                    upright(6)
                    bar(-6, 20, 6, 0, 1.96)
                if c == "T":
                    bar(-7, 20, 7, 20, 1.21)
                    upright(0, True)
                    for t in (-1, 1):
                        gem(p, t * 7, 18.72, 1.57, 5, gold, 2, 12 * t)
        # The divided seal between the two tracing rules is also the bridge boss.
        mon(p, -10, -9, 4.5, 3, dark=True)
        for sign in (-1, 1):
            gem(p, sign * 54 - 10, -9, 92, 0.92, gold, 8)
            gem(p, sign * 103 - 10, -9, 4, 2, gold, 8)
            p.dot(sign * 108 - 10, -9, 1.33, light, 8)
        gem(p, -10, 28, 84, 0.77, GILT, 7)
        gem(p, -10, 28, 4.1, 4.1, HONEY, 8)
        p.glow(-7, 9, 270, 80, "ff9430", 9, 0.23, hd=True)


def postgate(p, x, y, s, z=0, *, lit=False, black=False, ropes=True, hd=None):
    """A framing torii in perspective, with a black ridge and tied shimenawa."""
    shade = "261733" if not lit else "46172d"
    outer = "091627" if not lit else "1b1325"
    red = "862f27" if not lit else "bf3720"
    if black:
        shade = red = outer
    with p.place(x, y, s=s, z=z, hd=hd):
        p.rect(0, 50.5, 83, 4.6, outer, 0)
        p.rect(0, 51.2, 81, 2.34, red, 1)
        p.rect(0, 56.5, 6, 11, shade, 2)
        for i in (-1, 1):
            with mirrored(p, horizontal=i < 0):
                p.rect(27, 29, 8.38, 63, outer, 3, 5.06)
                p.rect(26.2, 29, 5.1, 62, shade, 4, 5.06)
                p.rect(24.8, 29, 1.43, 62, red, 5, 5.06)
                p.rect(23.4, 29, 0.51, 62, GILT if lit else "a15532", 6, 5.06, hd=True)
                p.rect(29.5, 5, 11.4, 12.2, outer, 5)
                p.rect(29.5, 10, 11.76, 2.6, shade, 6)
                p.rect(29.5, 11.57, 11.82, 0.7, "a96541", 7, hd=True)
                p.rect(24, 56.91, 10.4, 4.11, outer, 8)
                p.rect(24, 55.76, 10.24, 0.91, GILT, 9, hd=True)
                p.rect(27, 46.75, 9.3, 0.95, "9f5135", 7, hd=True)
                p.rect(27, 48.5, 9.83, 1.52, outer, 7, hd=True)
                if ropes:
                    braid(p, 23, 47, 0, 49, 5, 1.32, 8, steps=8, gold="ba783e")
                    for j in (7, 14, 20):
                        paper(p, j, 42.75 + 0.46 * (j % 4), 0.539, 10, col="ce985f", hd=True)
                    tassel(p, 24, 44, 0.41, 10, mode=0, hd=True)
        p.rect(0, 60.7, 86, 6, outer, 10)
        p.rect(0, 60.73, 84, 3, red, 11)
        p.rect(0, 58, 80, 0.7, "c17346", 12, hd=True)
        ridge = stroke((-49, 70), (-31, 64), (31, 64), (49, 70), n=8)
        poly(p, ridge + [(45, 62), (33, 61), (-33, 61), (-45, 62)], outer, 13)
        path(p, ridge, 0.68, "ffad5c" if lit else "965044", 14)
        streak(p, -34, 63, 34, 63, 0.87, "693236", 15, hd=True)
        mon(p, 0, 58, 4.26, 16, dark=True, small=black)
        if lit:
            p.glow(0, 47, 57, 52, "ff8327", 25, 0.35)
            for side in (-1, 1):
                p.glow(22 * side, 31, 13, 57, "ff6714", 26, 0.4, 4.4 * side)


def swallows(p, x, y, dx, dy, n, s, seed, col, z=0, *, hd=True):
    rng = Random(seed)
    with p.place(x, y, s=s, z=z, hd=hd):
        for j in range(n):
            a = dx * (j / n) + rng.uniform(-4, 5)
            b = dy * (j / n) + rng.uniform(-7, 7)
            w = rng.uniform(3, 8)
            f = rng.random()
            streak(p, a, b, a - w, b + 1 + w * 0.43 * f, 1.63, col, 0)
            streak(p, a, b, a + w * 0.81, b + w * 0.8 * (f - 0.35), 1.73, col, 0)
            p.oval(a, b + 0.25, 2, 1.3, col, 0)


def cloud(p, x, y, s, c, rim, z, seed, *, hd=True):
    rng = Random(seed)
    with p.place(x, y, s=s, z=z, hd=hd):
        p.oval(0, 0, 94, 3.54, c)
        for j in range(7):
            a, b = -32 + j * 11, rng.uniform(1.45, 4.17)
            w = rng.uniform(11, 25)
            h = rng.uniform(3.7, 7.41) * (1.1 - abs(a) * 0.019)
            p.oval(a, b, w, h, c, 1)
            streak(p, a - w * 0.39, b + h * 0.27, a + w * 0.31, b + h * 0.445, 0.65, rim, 2)
        gem(p, 6, -0.34, 119, 0.78, rim, 2)


def wakes(p, x, y, s, z, *, late, hd=None):
    """Paper boat, the tiny repeated motif in the reflection."""
    with p.place(x, y, s=s, z=z, hd=hd):
        a = "ffe1ab" if late else "ffd283"
        poly(p, [(-14, 3), (-5, 2), (11, 4), (8, 0), (-8, 0)], INK, 1)
        p.rect(0, 11, 0.72, 21, INK, 1)
        poly(p, [(-1, 4), (-12, 4.8), (-10, 9), (-1, 20)], a, 2)
        tri(p, (1, 14), (1, 5), (7.3, 6), a, 2)
        streak(p, -1, 20, -7, 6, 1, "bf6645", 3, hd=True)
        gem(p, 8, -0.91, 39, 1.12, GILT, 3)
        p.glow(-2, 8, 36, 29, "ff8e37", 4, 0.39)
        p.glow(-1, -4, 18, 9, "ffab43", 5, 0.44)


def pine(p, x, y, s, z=0, *, side=1, seed=5, flowers=False):
    rng = Random(seed)
    ink = "081225" if not flowers else "201329"
    edge = "204664" if not flowers else "b8534c"
    with p.place(x, y, s=s, z=z), mirrored(p, horizontal=side < 0):
        arm = [(-14, 48), (3, 14), (18, -3), (41, -8), (57, -15), (99, -23), (121, -21)]
        taper(p, arm, [26, 21, 13, 9, 7, 3, 0.37], ink, 1)
        for k in range(5):
            a, b = arm[k + 1]
            c, d = a + rng.uniform(16, 28), b + rng.uniform(5, 20) * (-1) ** k
            streak(p, a, b, c, d, 4.85, ink, 1)
            streak(p, a, b + 3, c, d, 0.98, "814a41", 2, hd=True)
            p.oval(c, d + 1, 32, 11, ink, 1)
            for j in range(10):
                u = c + rng.uniform(-19, 19)
                v = d + rng.gauss(0, 3.45)
                t = ink if j % 2 == 0 else edge
                if flowers and j % 3 == 0:
                    t = "ef8e73"
                p.oval(
                    u,
                    v,
                    rng.uniform(2, 12),
                    rng.uniform(1.32, 6.27),
                    t,
                    2,
                    rng.randint(-38, 38),
                    hd=True,
                )
                if j % 5 == 0:
                    gem(p, u + 2, v - 3, 8, 1, GILT, 3, hd=True)
        if flowers:
            for j in range(3):
                mon(p, 23 + 32 * j, -12 - j * 8, 2.35, 4, small=True, hd=True)
        if not flowers:
            braid(p, -2, 6, 69, -14, 19, 2.27, 4, gold="aa6939", steps=14, twist=True)
            tassel(p, 13, -13, 1.42, 7)
            tassel(p, 56, -21, 0.73, 7)
            lantern(p, 38, -47, 1.65, 7, cord=8)


def sea(p, x, y, *, late=False):
    """A ruled reflection. Gold threads drift away from a vertical band of sky."""
    seed = 397 if late else 10
    rng = Random(seed)
    wave = "542745" if late else "102946"
    edge = "ffb678" if late else "53bad7"
    spark = "ffe59a" if late else "e69d50"
    with p.place(x, y, z=0):
        p.rect(0, -100, 1572, 200, wave, 0)
        mist(p, 0, -47, 1571, -94, p.lights["horizon"], 1)
        p.glow(0, -17, 222, 145, "ff803a", 3, 0.78 if late else 0.49)
        p.glow(0, -3, 132, 33, "ffa436", 4, 0.6)
        p.rect(0, 0, 1558, 1.8, "ffb873" if late else "559ab7", 4)
        mist(p, 0, -109, 1570, 202, ("09213b", 0.85), 5)
        ripple = p.group()
        for j in range(5 if late else 4):
            at = (171.58 if late else 0.03) + 3.37 * j
            p.move(at, ripple, (-1) ** j * 7, 0, 3.35, ease=1)
        for j in range(117):
            yy = rng.random() ** 1.5
            a, b = rng.uniform(-508, 417), -yy * 107 - 1
            length = rng.uniform(11, 64) * (1 - yy * 0.46)
            c = edge if j % 3 == 1 else ("3a1839" if late else "0a1931")
            gem(
                p,
                a,
                b,
                length,
                rng.uniform(0.35, 1.6),
                c,
                6,
                hd=j % 3 != 0,
                g=ripple if j % 4 else None,
            )
        for j in range(51):
            t = j / 51
            a = rng.uniform(-1, 1) * (45 - t * 25)
            w = rng.uniform(11, 86) * (1 - 0.51 * t)
            yy = -1 - t * 95
            gem(
                p,
                a,
                yy,
                w,
                rng.uniform(0.3, 2.11),
                GLINT if not j % 4 else spark,
                7,
                g=ripple if j % 2 else None,
                hd=j % 3 == 1,
            )
            if j % 5 == 3:
                p.glow(a, yy, 72, 12, "ff7839", 8, 0.64, hd=True)
        p.glow(0, -46, 69, 131, "ff9032", 8, 0.49)
        p.glow(0, -14, 175, 15, "ffbb45", 8, 0.51, hd=True)


def island(p, x, y, s, z=0, *, left=True, seed=0, lit=False):
    with p.place(x, y, z=z, s=s), mirrored(p, horizontal=not left):
        color = "3e1f36" if lit else "101c34"
        wall(
            p,
            [
                (-182, 8),
                (-155, 23),
                (-137, 22),
                (-128, 41),
                (-116, 28),
                (-91, 31),
                (-61, 51),
                (-37, 45),
                (-22, 29),
                (3, 15),
                (16, 14),
                (21, 5),
                (42, 0),
            ],
            color,
            rim="994946" if lit else "2b4354",
            shade="57273d" if lit else "1a3249",
            columns=16,
            seed=seed,
            miny=-1,
        )
        shrine(p, -58, 48, 1.324, 4, levels=3, roof="120f22" if lit else "071429", wall="372032")
        shrine(p, -106, 32, 0.681, 3, levels=2, thin=True)
        shrine(p, -20, 24, 0.75, 5, levels=2, roof="160e26" if lit else "0a162a")
        terrace(p, -47, 43, 57, -30, 11, INK, 13)
        smallgate(p, 4, 13, 0.66, 16, col=WOOD, ink="140f20")
        for j in range(5):
            gem(
                p,
                -67,
                -0.69 + j * 0.68,
                208 - j * 8,
                1.51,
                "824140" if lit else "253e57",
                35,
                hd=True,
            )


def greatbay(p, late=False):
    prefix = "sunset" if late else "inlet"
    begin, end, beat = (168.42, 190, 185.06) if late else (0.012, 12.3, 0.4)
    x, y = (209, 102) if late else (183, 84)
    with plane(
        p,
        prefix + " | mountains",
        begin,
        end,
        beat,
        cx=x,
        y=y,
        speed=4.21 if late else 4.9,
        moor=186.89 if late else None,
        fade=7.56 if late else 5.46,
        z=-621,
        layer=11,
    ):
        # Far sky darkens toward the zenith. Gold moves up from the sea line.
        p.rect(0, 152, 1392, 338, "332850" if late else "071b37", 0)
        mist(p, 0, 163, 1392, 346, "c26065" if late else "35658c", 1)
        mist(p, 0, 66, 1392, 142, "ff9450" if late else "6a6179", 2)
        mist(p, 0, 10, 1392, 47, "ffca78" if late else "f08f59", 3)
        p.glow(0, 72, 574, 388, "ff8636" if late else "407cc6", 4, 0.67)
        p.glow(0, 5, 376, 118, "ff9127", 4, 0.56)
        # Decouple light from the pulse on the path.
        if not late:
            g = p.group("inlet | last reflected warmth")
            p.alpha(0.01, g, 0.06)
            p.alpha(2, g, 0.83, 2.65)
            p.alpha(5, g, 0, 3)
            p.glow(0, 43, 641, 343, "ff7839", 5, 0.74, g=g)
        else:
            g = p.group("sunset | last held light")
            p.alpha(168, g, 0)
            p.alpha(180.5, g, 0.5, 4.4)
            p.alpha(185, g, 1, 1.3)
            p.glow(0, 83, 762, 510, "ff8143", 5, 0.68, g=g)
        rng = Random(295 if late else 552)
        for j in range(74):
            a = rng.uniform(-531, 386)
            b = rng.uniform(59, 264)
            p.dot(a, b, rng.uniform(0.45, 1.26), ("ffedc2", 0.65), 6, hd=True)
            if j % 9 == 0:
                p.glow(a, b, 9, 10, "fff6cb", 7, 0.43, hd=True)
        for j in range(7):
            u = rng.uniform(-514, 119)
            v = rng.uniform(34, 192)
            c = "ac5463" if late else "263958"
            cloud(p, u, v, rng.uniform(0.6, 2.3), c, "ffc07c" if late else "976276", 8, j + 50)
        # Steep island volcano and its snow cap. Also visible at the resolution.
        with p.place(-205, 0, z=13):
            poly(
                p,
                [(-155, 0), (-89, 37), (-58, 47), (-18, 81), (7, 79), (65, 34), (114, 23), (153, 0)],
                "74394f" if late else "252545",
                0,
            )
            poly(
                p, [(-5, 78), (7, 79), (64, 34), (135, 4), (41, 26)], "bc5654" if late else "4a3f5d", 1
            )
            poly(
                p,
                [
                    (-18, 81),
                    (7, 79),
                    (36, 56),
                    (12, 66),
                    (16, 55),
                    (-2, 70),
                    (-19, 57),
                    (-15, 68),
                    (-45, 59),
                ],
                "ffc795" if late else "95819a",
                2,
            )
            streak(p, -20, 80, -90, 31, 2.1, "c57664", 3, hd=True)
        wall(
            p,
            [
                (-646, 71),
                (-417, 47),
                (-291, 26),
                (-269, 31),
                (-217, 47),
                (-176, 26),
                (-137, 42),
                (-81, 20),
                (-54, 12),
                (-37, 0),
                (19, -4),
                (56, 11),
                (88, 11),
                (136, 37),
                (193, 34),
                (249, 61),
                (272, 39),
                (383, 71),
                (620, 62),
            ],
            "642941" if late else "24243e",
            18,
            shade="933c48" if late else "1f2846",
            rim="d56553" if late else "573850",
            miny=-21,
        )
        # The evening disc rises clear of the distant roofs and settles again
        # as the carrier passes the gate. The wall is now out at sea, so
        # the last dash follows its true slope all the way to the match cut.
        g = p.group(prefix + " | sun")
        if late:
            p.move(171.4, g, 0, 82, 6.2, ease=1)
            p.move(177.78, g, 0, 54, 5.73, ease=1)
            p.move(184.8, g, 0, -49.7, 3.2, ease=1)
        else:
            p.move(0.1, g, 0, -7.3, 6.15, ease=1)
        with p.place(0, 10 if late else 66, z=10, g=g):
            r = 65 if late else 42
            p.glow(0, 0, r * 5.9, r * 5.35, "ff972f", 0, 0.92 if late else 0.48)
            p.glow(0, 0, r * 3.87, r * 3.81, "ffbe59", 1, 0.75)
            p.dot(0, 0, r * 2.06, "ffeaac", 2)
            p.dot(0, 0, r * 2, "ffba4b" if late else "ff7425", 3)
            if late:
                p.dot(0, 4, r * 1.82, "ffe986", 4)
                p.shape(1888, 0, 5, 127, 126, ("fffac2", 0.84), 5)
                mist(p, 0, -18, 97, 21, ("ffd36b", 0.39), 6)
                p.glow(0, 14, 134, 126, "fffbae", 5, 0.8)
                p.glow(0, -17, 204, 89, "ff8222", 6, 0.82)
                for j in range(6):
                    gem(p, rng.uniform(-6, 6), -16 - 5 * j, 105 - 7 * j, 1.42, "ffedb8", 8, hd=True)
            else:
                # Leave a warm crescent in the glass. Sunlight drains into
                # the water with the first four notes, like a tide mark.
                p.dot(0.26, 1.6, r * 1.868, "2c314b", 4)
                p.dot(1, 2, r * 1.789, "203155", 5)
                p.glow(0, -22, 121, 91, "ed5a23", 6, 0.67)
                p.glow(-9, 17, 72, 79, "479fc6", 6, 0.24)
                dawn = p.group("inlet | fading spark")
                p.alpha(0.042, dawn, 1)
                p.alpha(0.81, dawn, 0.21, 2.49)
                p.alpha(3.3, dawn, 0, 2.44)
                with p.place(g=dawn, z=10):
                    p.glow(0, 4, 172, 155, "fc6e16", 0, 0.95)
                    p.glow(3, 0, 338, 201, "ff7215", 0, 0.51)
                    p.dot(0, 0, r * 1.973, "ff9d33", 1)
                    p.dot(0, 1.1, r * 1.786, "ffcd6f", 2)
                    p.shape(1888, 0, 4, 87, 78, ("fffbc9", 0.73), 3)
                    p.glow(0, 3, 113, 88, "fff89f", 3, 0.84)
                    for j in range(4):
                        line_y = 6 * j - 5
                        gem(
                            p,
                            9.1 * cos(j * 0.7),
                            line_y,
                            57 + 5 * cos(j),
                            0.75 + j * 0.51,
                            "ffe4a4",
                            4,
                            hd=True,
                        )
                    p.glow(0, -27, 86, 26, "ffb53b", 1, 0.88)
                    p.glow(0, -30, 218, 13, "ffca66", 1, 0.55)
                    for j in range(6):
                        caustic_y = -7 - j * 5.05
                        a = 32.8 - j * 2.1
                        gem(p, 3.5 * cos(j), caustic_y, a * 1.78, 1.18 + j * 0.19, "fff3c7", 5, hd=True)
                for j in range(3):
                    cloud(p, 47 - 50 * j, 4 + 10 * j, 0.63, "865352", "edad6a", 18, 813 + j)
                p.glow(0, -r * 0.92, r * 2.4, r * 0.76, "ff861b", 7, 0.94)
                p.glow(0, -r, r * 0.94, r * 0.42, "ffdb63", 8, 0.83)
                arc(p, 0, 0, r * 0.87, 9, 139, 1, "5c6581", 6, n=12, hd=True)
                p.oval(-21, 25, 10, 3.6, ("d9c8be", 0.42), 7, 33, hd=True)
                gem(p, 0, r, 3.8, 14.2, GLINT, 8)
                gem(p, 0, r, 24, 1, GLINT, 8)
        swallows(p, -136, 83, 112, 33, 7, 0.93, 214, "171931", 24)
        swallows(p, -202, 44, 83, 13, 5, 0.51, 891, "190f21", 24)
        if late:
            swallows(p, 39, 113, 97, -33, 8, 1.05, 630, "321433", 24)
        with p.place(z=28):
            sea(p, 0, 0, late=late)
    with plane(
        p,
        prefix + " | islands",
        begin,
        end + 0.5,
        beat,
        cx=x,
        y=y,
        speed=8.5,
        moor=187.26 if late else None,
        fade=6.93 if late else 4.8,
        z=-540,
        layer=14,
    ):
        island(p, -210 if late else -293, -13, 0.82 if late else 0.847, 4, seed=9, lit=late)
        island(p, 152 if late else 170, -5, 0.91, 3, left=False, seed=75, lit=late)
        mist(p, 0, 2, 1291, 55, ("ff9452", 0.23, True), 45)
        p.glow(0, -6, 360, 42, "ff7527", 46, 0.37)
        if not late:
            wakes(p, -102, -23, 0.79, 44, late=False)
        else:
            wakes(p, 82, -23, 0.91, 44, late=True)
    with plane(
        p,
        prefix + " | archway",
        begin,
        end + 0.63,
        beat,
        cx=x,
        y=y - 15,
        speed=22 if late else 13.4,
        moor=186.83 if late else None,
        fade=6.88 if late else 3.95,
        z=-436,
        layer=16,
    ):
        if late:
            # The ship glides past the uprights and into daylight.
            postgate(p, -223, -21, 3.06, 0, lit=True)
            seawall(p, -223, -21, 89, True)
            with p.place(-223, -22, z=32):
                for i in (-1, 1):
                    p.glow(i * 88, 0, 108, 31, "ffad54", 1, 0.41)
                    for j in range(8):
                        gem(p, 88 * i, -j * 2.22, 75 - j * 7.61, 1.6, "f98e4d", 2, hd=True)
        else:
            postgate(p, 0, 0, 2.315, 0, lit=False)
            seawall(p, 0, 0, 68, False)
            for i in (-1, 1):
                p.glow(i * 68, 1, 82, 17, "ff9b47", 27, 0.51)
                for j in range(8):
                    gem(
                        p,
                        68 * i,
                        -j * 2,
                        52 - j * 4.6,
                        1.74,
                        "ac6047" if j % 2 else "19203b",
                        28,
                        hd=True,
                    )
        p.glow(0, -12, 459, 17, "ffab57", 35, 0.32)
        mist(p, 0, -76, 1221, 144, ("07142b", 0.71), 37)


def overture(p):
    greatbay(p)
    with plane(p, "inlet | shore", 0.012, 7.67, 0.41, cx=0, speed=19, fade=1.9, z=-158, layer=24):
        wall(
            p,
            [(-286, 127), (-196, 114), (-160, 94), (-117, 58), (-77, 42), (-57, 13), (-19, 7)],
            "071328",
            1,
            shade="0e263b",
            rim="1c3652",
            columns=13,
        )
        shrine(p, -151, 82, 0.9, 3, lit=True, levels=2)
        smallgate(p, -92, 48, 0.84, 33, col="65262b", rim="895040", ink="090e1e")
        terrace(p, -123, 67, 59, -46, 9, INK, 29)
        kel = "183147"
        for i in range(4):
            coral(
                p, -183 + i * 35, 31 - i * 8, 48 + i * 4, kel, "8a4145", 23, seed=141 + i, n=4, hd=True
            )
    with plane(
        p,
        "inlet | inscription",
        0.012,
        3.18,
        0.04,
        cx=-12,
        y=192,
        speed=10.6,
        fade=0.89,
        z=-109,
        layer=27,
    ):
        p.shape(1888, -4, 5, 296, 127, ("030b20", 0.61), 1)
        inscription(p, 0, 0, 1.012, 2)
    with plane(p, "inlet | dive", 5.9, 17.99, 10.75, cx=66, speed=11.2, fade=2.12, z=-342, layer=17):
        wall(
            p,
            [
                (-660, 139),
                (-430, 78),
                (-278, 154),
                (-209, 119),
                (-174, 147),
                (-115, 89),
                (-52, 83),
                (15, 46),
                (132, 66),
                (170, 111),
                (197, 151),
                (228, 138),
                (289, 195),
                (357, 142),
                (467, 182),
                (663, 142),
            ],
            p.lights["ink"],
            rim="245073",
            shade="10263e",
            columns=21,
        )
        shrine(p, -170, 139, 1.63, 6, levels=3, roof="071428")
        shrine(p, 192, 144, 1.46, 6, levels=3)
        shrine(p, 286, 186, 1.19, 5, levels=2)
        terrace(p, -119, 90, 122, -40, 17, p.lights["ink"], 15)
        smallgate(p, -70, 84, 1.06, 24, col="542436")
        with p.place(-49, 63, z=8):
            postgate(p, 0, 0, 2.011, 0, black=True)
        mist(p, 0, 62, 1200, 230, ("062040", 0.75), 74)
        p.glow(21, 124, 448, 167, "1b7daf", 75, 0.49)


def reprise(p):
    greatbay(p, True)
    with plane(
        p,
        "sunset | nearer cliff",
        171.8,
        190,
        187.8,
        cx=0,
        speed=12.8,
        fade=2.0,
        z=-189,
        layer=26,
        moor=187.54,
    ):
        wall(
            p,
            [
                (208, 2),
                (236, 18),
                (252, 21),
                (272, 50),
                (313, 77),
                (345, 79),
                (361, 112),
                (381, 105),
                (451, 154),
                (516, 127),
                (765, 93),
            ],
            "17152b",
            1,
            shade="36162b",
            rim="bb5742",
            columns=17,
        )
        shrine(p, 363, 108, 1.42, 10, lit=True, roof="130f23")
        smallgate(p, 293, 66, 0.99, 4, col=WOOD, ink=INK, rim=GILT)
        lantern(p, 248, 28, 0.9, 12)
        lantern(p, 278, 47, 0.8, 12)
        terrace(p, 249, 22, 165, 107, 14, "11132a", 10)
        mist(p, 436, -12, 555, 123, ("130c23", 0.6), 36)
    # Warm winds rise around the last catch. Petal groups float above or
    # below the line of the dash, always behind the ship and its green orb.
    with plane(
        p,
        "sunset | last lanterns",
        174.5,
        187.42,
        184,
        cx=0,
        speed=0,
        fade=2,
        z=-214,
        layer=25,
        moor=186.02,
    ):
        rng = Random(227)
        for k in range(2):
            g = p.group()
            p.move(177.16, g, -131 - 38 * k, 90 + 56 * k, 13)
            with p.place(g=g):
                for j in range(7):
                    x, y = rng.uniform(-407, 552), rng.uniform(-114, 183)
                    if j % 3:
                        p.oval(x, y, 5.2, 1.82, "ffcf8d" if j % 2 else "ff8f73", 1, -38, hd=True)
                        p.glow(x, y, 14, 12, "ffb94f", 2, 0.33, hd=True)
                    else:
                        lantern(p, x, y, 0.69 + k * 0.19, 1, hd=True, cord=0, tails=False)
        for j in range(1):
            g = p.group()
            p.move(184.76 + j * 0.43, g, 48 + j * 18, 21 + 13 * j, 4.56)
            with p.place(g=g):
                swallows(p, 17 + 21 * j, 275 + (j % 2) * 21, 97, 17, 4, 0.47, 991 + j, "39182d", 3)
    # Foreground birds cross the side of the frame in silhouette.
    with plane(
        p,
        "sunset | release",
        182.98,
        190,
        186.5,
        cx=0,
        speed=44,
        fade=1.25,
        z=-139,
        layer=26,
        moor=186.11,
    ):
        swallows(p, 260, 251, 93, 31, 4, 1.18, 741, "39182d", 1, hd=False)
        swallows(p, 323, 279, 75, 44, 3, 1.01, 742, "39182d", 1, hd=False)
        p.glow(217, 156, 427, 149, "ff9648", 3, 0.16)


def seawall(p, cx, base, spacing, warm):
    """The two lacquer posts enter the same sea, with separate reflections
    at their true projected feet. Water covers the toes of the pilings."""
    from vectors import bezier

    from .iwato import heron

    ink = "211126" if warm else "07152b"
    tile = "572038" if warm else "112036"
    brass = "ec9855" if warm else "967568"
    edge = "ffe2a0" if warm else "8ecbd1"
    k = spacing / 88
    with p.place(cx, base, z=30):
        for u in (-1, 1):
            with p.place(u * spacing, 0, s=k):
                # Slightly splayed stone contacts. Step at the water line.
                poly(p, [(-15.8, 6), (15.8, 6), (20.3, -7), (21.5, -10), (-21, -10), (-18, -7)], ink, 0)
                p.rect(0, 3.8, 34.46, 4.81, tile, 1)
                p.rect(0.4, 6, 34.68, 1.24, brass, 2)
                p.rect(u * 11, -1, 2.27, 8.4, brass, 2, 8.1 * u)
                p.rect(0, -5, 40.46, 3.91, tile, 3)
                gem(p, -0.7, -7.1, 93, 3.17, ink, 4)
                for s in (-1, 1):
                    wake = bezier((0, -7), (s * 12, -5), (s * 24, -2), (s * (45 + 5 * u), -8), 8)
                    taper(p, wake, [1.74, 0.22], edge, 5)
                    taper(p, [(x, y - 1.92) for x, y in wake], [2.1, 0.16], brass, 4)
                for i in range(5):
                    v = -10.61 - 3.9 * i
                    gem(
                        p,
                        -u * 3 * i,
                        v,
                        54 - 6 * i,
                        2.38 - i * 0.23,
                        (ink, 0.77 - 0.12 * i),
                        5,
                        hd=i > 1,
                    )
                    gem(
                        p,
                        u * (17 - 5 * i),
                        v + 1,
                        42 - 5.5 * i,
                        1.21,
                        (edge, 0.85 - 0.1 * i),
                        6,
                        hd=i > 1,
                    )
        # The bird at the entrance has its head bowed. On the return it
        # looks out over the water just as the other bird takes flight.
        with p.place(-spacing - 57, 1 if warm else -1, s=0.82 if warm else 0.69, z=9):
            poly(p, [(-42, -8), (-35, -3), (-13, 1), (11, 1), (18, -4), (27, -2), (36, -9)], ink, 0)
            gem(p, -1, -9, 93, 1.72, edge, 1)
            gem(p, 6, -13, 53, 1.3, (edge, 0.54), 2)
            taper(p, [(-31, -3), (-6, 0.56), (11, 0.3)], [0.22, 1.18], brass, 2)
            with p.place(0, 0.7, z=3):
                heron(p, warm, 0 if warm else 1)
            p.shape(1888, 0, -14, 27, 41, (edge, 0.14, True), 0, hd=True)
