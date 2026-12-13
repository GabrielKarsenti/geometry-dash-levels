"""Stillwater, the two capes, the lit lens and long strands of clouds."""

from math import sin
from random import Random

from tide import drift
from vectors import at, gem, mirrored, mist, path, polar, poly, ring, star, tooth, tri


def vapour(p, seed, span=165, depth=1, back=False):
    """Layered scalloped banks breaking into horizontal ribbons on the wind."""
    c = p.ink["horizon" if back else "cloud"]
    rng = Random(seed)
    u = span / 2
    size = depth * span
    p.oval(0, 1, span * 0.99, 0.058 * size, c, 1)
    p.rect(0, 0, span, 1.4, c, 1)
    for i in range(6):
        x = u * (-0.82 + 0.302 * i)
        w = rng.uniform(0.15, 0.31) * span
        h = 0.027 * size + (0.045 + 0.093 * rng.random()) * size * (1 - abs(x / u))
        p.oval(x, h * 0.28, w, h, c, 2, hd=i in (0, 5))
        if i in (1, 2, 4):
            p.oval(x + w * 0.31, h * 0.28, w * 0.7, h * 0.64, c, 2)
    for i in range(6):
        xx = rng.uniform(-u, u)
        p.rect(xx, -2 - i * 2.1, rng.uniform(0.07, 0.5) * span, 2.9 if i < 2 else 1.3, c, 2, hd=i > 1)
    p.oval(-u * 0.39, 1, span * 0.39, 0.01 * size, ("fff0be", 0.33), 3, hd=True)


def cloudbanks(p):
    # Clouds are retained in low detail, with their finer windswept threads removed.
    rng = Random(720)
    for j, (focus, life, hei, count) in enumerate(
        [
            (8, 28, 120, 18),
            (29, 30, 160, 21),
            (49.8, 29, 194, 22),
            (60.5, 19, 95, 12),
            (137, 21, 238, 18),
            (153, 31, 147, 17),
            (165, 16, 120, 12),
        ]
    ):
        for k in range(2):
            speed = 8 + 20 * k
            with drift(
                p,
                f"winds {j}.{k}",
                focus,
                hei,
                speed,
                life,
                z=-555 + k * 18,
                layer=4,
                fade=2.62,
                hd=False,
                bob=2.7 * k,
            ) as mass:
                w = 360 + (life / 2 - 2) * speed
                for n in range(count // 2):
                    xx = w * 2 * ((n + rng.random() * 0.61) / ((count + 1) // 2) - 0.48)
                    y = rng.choice([rng.uniform(-65, 25), rng.uniform(53, 154)])
                    with p.place(xx, y, s=rng.uniform(0.74, 1.55), hd=n % 5 == 0):
                        vapour(
                            p,
                            rng.randrange(50000),
                            rng.randint(84, 199),
                            0.52 if k == 0 else 0.92,
                            not k,
                        )
                op = 0.31 if not k else 0.59
                start = max(0.023, focus - life / 2)
                # The moving group already fades at the two ends of its life.
                p.alpha(start + 0.015, mass, op, 2.71 if start > 1 else 0.03)


def disc(p, focus, life, mx, y, r, run, side=1):
    with drift(p, f"heliograph {focus}", focus, y, run, life, mx=mx, z=-608, layer=3, fade=2.2):
        p.glow(0, 0, r * 7.9, r * 7.9, "ffaf71", 1, 0.59)
        p.glow(0, 0, r * 3.82, r * 4.11, "ffd278", 2, 0.56)
        p.dot(0, 0, r * 2.05, ("fff0ac", 0.42), 3)
        p.dot(0, 0, r * 1.98, "ffebaf", 4)
        p.glow(0, 0, r * 2.02, r * 2.01, "ffefae", 5, 0.73)
        for j in range(6):
            h = -side * r * (0.24 + 0.132 * j)
            length = r * 2 * (1 - (h / r) ** 2) ** 0.5
            p.rect(0, h, length, 1.25 + j * 0.76, p.ink["cloud"], 6, hd=True)
        p.glow(0, 0, 5.4 * r, r * 0.32, "fff8ba", 7, 0.32)
        ring(p, 0, 0, r * 1.27, ("fffbcd", 0.15), 8, thin=True, hd=True)
        for n in range(12):
            u, v = polar(r * 1.55, 30 * n)
            gem(p, u, v, r * 0.46, 1.1, ("ffebae", 0.43), 9, n * 30, hd=True)


def island(p, seed, span, height, c, shade, light=None):
    # Faceted cliffs, lit from one side. Each spine has a long diagonal seam.
    rng = Random(seed)
    u = -span * 0.5
    last = (u, 0)
    for i in range(1, 11):
        x = span * (i * 0.1 - 0.5)
        v = sin(i * 0.1 * 3.141593) ** 0.84
        y = (v * rng.uniform(0.58, 1.18) * height) if i < 10 else 0
        if i == 6:
            y = height
        points = [(u, -3), last, (x, y), (x, -3)]
        poly(p, points, c, 1)
        if i > 4 or height > 75:
            tri(p, last, (x, y), (u + 0.018 * span, -1), shade, 2, hd=i % 3 == 2)
        if light and (y > last[1] or i == 8):
            p.line(last[0], last[1], x, y, 1.37, light, 4, hd=i % 2 == 1)
        u = x
        last = (x, y)
    p.rect(0, -1, span, 2, c, 2)


def cliffs(p):
    for j, (focus, life) in enumerate([(10.3, 30), (155, 31)]):
        for k in range(2):
            speed = 15 + 17 * k
            width = 380 + speed * (life / 2 - 1)
            with drift(
                p, f"the narrows {j}.{k}", focus, 74, speed, life, z=-519 + k * 19, layer=5, fade=2.6
            ):
                rng = Random(j * 16 + k + 191)
                x = -width
                while x < width:
                    w = rng.uniform(195, 383) if not k else rng.uniform(131, 260)
                    h = rng.uniform(41, 101) if not k else rng.uniform(16, 46)
                    with p.place(x + w * 0.5, 0):
                        island(
                            p,
                            rng.randrange(1800),
                            w,
                            h,
                            p.ink["ridge" if not k else "dusk"],
                            ("9c4c72", 0.26) if not k else ("573552", 0.45),
                            ("ffcc8d", 0.61) if k else None,
                        )
                    x += w * rng.uniform(0.56, 1.04)
                mist(p, 0, 46, 2 * width, 94, ("fadaac", 0.22), 7)
    with drift(p, "violet waterline", 7.9, 74, 43, 25, z=-456, layer=6, fade=2.17):
        for x in [-708, -421, 319, 610, 756]:
            with p.place(x, 0):
                island(p, x, 210, 35 if x < 0 else 42, "553955", "413253", "e59670")
                for j in range(12):
                    p.rect(13 * j - 63, 7 + 6 * sin(j * 8.1), 1.5, 2.4, p.ink["lit"], 7, hd=True)


def fir(p, x, y, h, ink, rim=None, z=0):
    p.rect(x, y + h * 0.24, h * 0.045, h * 0.45, ink, z)
    p.oval(x, y + h * 0.53, h * 0.24, h * 0.66, ink, z + 1)
    tooth(p, x, y + h * 0.801, h * 0.2, h * 0.41, 0, ink, z + 1)
    if rim:
        p.line(x - h * 0.068, y + h * 0.44, x - h * 0.076, y + h * 0.81, 0.84, rim, z + 3, hd=True)


def house(p, x, y, w, h, roof, c, side, win, style=0, z=1):
    with p.place(x, y, z=z):
        p.rect(0, h / 2, w, h, c, 1)
        p.rect(-0.341 * w, h / 2, 0.318 * w, h, side, 2)
        p.rect(-0.08 * w, h * 0.75, w * 0.12, h * 0.7, c, 2, hd=True)
        if style % 3 == 0:
            tooth(p, 0, h + w * 0.14, w * 1.18, w * 0.32, 0, roof, 3)
            p.line(-w * 0.59, h, 0, h + w * 0.3, 1, win, 4, hd=True)
        elif style % 3 == 1:
            p.oval(0, h, 0.92 * w, 0.96 * w, roof, 2)
            p.rect(0, h, w * 1.1, 1.8, side, 3)
            p.dot(0, h + w * 0.5, w * 0.149, side, 3, hd=True)
        else:
            p.rect(0, h, w * 1.19, 3, roof, 3)
            p.rect(w * 0.31, h + 1.3, w * 0.12, h * 0.29, c, 2, hd=True)
        for j in range(2):
            for k in range(1 + int(h > 21)):
                p.rect(
                    w * (j * 0.33 - 0.08),
                    h * (0.66 - k * 0.34),
                    w * 0.118,
                    min(h * 0.18, 4.9),
                    win,
                    4,
                    hd=k != 0,
                )


def beam(p, on):
    # Aligned with the glass lantern. The homeward beam grows and sweeps at the last downbeat.
    g = p.group()
    c = at(p, 0, 0)
    with p.place(g=g):
        for sign in [-1, 1]:
            with mirrored(p, horizontal=sign < 0):
                tri(
                    p,
                    (0, 0),
                    (1000, 77),
                    (1000, -42),
                    ("ffdb7d", 0.155 if on else 0.065, True),
                    3,
                    bleed=0,
                )
                tri(
                    p,
                    (0, 0),
                    (931, 29),
                    (931, -15.5),
                    ("fff1b4", 0.22 if on else 0.10, True),
                    4,
                    bleed=0,
                    hd=True,
                )
                p.line(1, 0.2, 910, 13.11, 1.25, ("ffe5a7", 0.56 if on else 0.23, True), 5, hd=True)
        p.glow(0, 0, 145, 125, "ffc043", 6, 0.57 if on else 0.25)
        p.glow(0, 0, 212, 126, p.aria, 7)
        p.glow(0, 0, 279, 22, "fff599", 6, 0.78 if on else 0.28)
    if on:
        p.alpha(151, g, 0)
        p.alpha(159.71, g, 0.98, 0.44)
        p.rotate(159.5, g, c, -23, 3.8, ease=1)
        p.rotate(163.4, g, c, 37, 3.5, ease=1)
        p.rotate(166.91, g, c, -14, 2.25, ease=1)
    else:
        p.rotate(0.1, g, c, -7, 5.35, ease=1)
        p.rotate(5.47, g, c, 19, 6.61, ease=1)
        p.alpha(6.5, g, 0, 1.38)


def beacon(p, on=False):
    # Sea stack with cut basalt and a sloping walk to the light keeper's house.
    shadow = "41314e" if not on else "323051"
    ink = "543755" if not on else "4f3960"
    face = "9c5867" if not on else "7c5773"
    roof = "87374f" if not on else "903d67"
    mid = "ef9363" if not on else "eb9664"
    pearl = "ffdab0"
    gold = p.ink["lit"]
    shore = [
        (-171, 1),
        (-135, 13),
        (-130, 23),
        (-113, 25),
        (-91, 50),
        (-70, 56),
        (-64, 67),
        (-44, 71),
        (-20, 81),
        (13, 82),
        (20, 71),
        (39, 68),
        (47, 42),
        (71, 33),
        (91, 21),
        (97, 2),
    ]
    poly(p, shore, ink)
    for n, pt in enumerate(shore[:-1]):
        x, y = pt
        x2, y2 = shore[n + 1]
        tri(p, pt, (x2, y2), (x2 + 14, -0.5), shadow if n % 2 else face, 1, hd=n % 3 == 0)
    path(p, shore[:10], 1.6, mid, 2)
    p.rect(-22, 1, 243, 3, shadow, 3)
    p.glow(-50, 1, 323, 29, "ffc271", 6, 0.27)
    rng = Random(3677)
    for n in range(6):
        house(
            p,
            -114 + n * 14,
            22 + n * 5.3,
            rng.uniform(13, 20),
            12 + n % 3 * 3,
            roof,
            face,
            mid,
            gold,
            n,
            3,
        )
    house(p, -34, 64, 35, 23, roof, mid, pearl, gold, 0, 6)
    house(p, 24, 63, 25, 17, roof, face, mid, gold, 0, 5)
    for i, (x, y, h) in enumerate(
        [
            (-119, 24, 26),
            (-70, 46, 36),
            (-53, 60, 31),
            (-47, 66, 14),
            (18, 65, 24),
            (42, 53, 38),
            (49, 40, 20),
        ]
    ):
        fir(p, x, y, h, shadow if i % 2 == 0 else ink, mid, 8)
    # The stair is a sequence of bands and newel posts, like the pier.
    for j in range(16):
        x = -101 + 5.76 * j
        y = 7 + j * 3.53
        p.rect(x, y, 6.3, 1.1, mid, 9, hd=True)
        if not j % 4:
            p.rect(x - 2, y + 4, 1.4, 8, mid, 9)
            p.dot(x - 2, y + 8, 2.7, gold, 10)
    p.line(-103, 15, -16, 68, 1.03, mid, 9)
    # A sailmaker's stripe spirals over a faceted conical stone wall.
    with p.place(0, 75, z=12):
        body = [(-18, 0), (18, 0), (10, 76), (-10, 76)]
        poly(p, body, face)
        poly(p, [(-18, 0), (-6, 0), (-3, 76), (-10, 76)], pearl, 1)
        poly(p, [(-6, 0), (6, 0), (2, 76), (-3, 76)], mid, 1)
        for u in [12, 41]:
            poly(
                p,
                [
                    (-16 + u * 0.1, u),
                    (16 - u * 0.1, u + 13),
                    (15 - u * 0.1, u + 22),
                    (-15 + u * 0.1, u + 10),
                ],
                roof,
                2,
            )
            p.line(-16 + u * 0.1, u + 10, 15 - u * 0.1, u + 22, 1.2, pearl, 3)
        for h in [10, 33, 62]:
            p.rect(2, h, 3, 6, ink, 4)
            p.oval(2, h + 3, 3, 4, ink, 4)
            p.rect(2, h + 1, 1.6, 4, gold, 5)
        p.rect(0, 70, 27, 5, ink, 5)
        p.rect(0, 73.5, 34, 3, mid, 6)
        p.rect(0, 76, 36, 3, shadow, 6)
        p.rect(0, 79, 35, 1.2, pearl, 7)
        for x in range(-16, 17, 4):
            p.rect(x, 81, 0.9, 6, ink, 9, hd=True)
        p.rect(0, 84, 34, 0.93, ink, 9, hd=True)
        p.rect(0, 87, 22, 18, ink, 6)
        p.rect(0, 87, 17, 14, gold if on else "fda663", 7)
        for x in (-5.4, 5.4):
            p.rect(x, 87, 1.1, 15, roof, 8)
        p.rect(0, 95, 27, 3, shadow, 8)
        tooth(p, 0, 101, 29, 11, 0, roof, 8)
        p.line(-14, 96, 0, 107, 1.5, mid, 9)
        p.rect(0, 112, 1.25, 17, shadow, 9)
        p.dot(0, 121, 3.2, gold, 10)
        p.rect(4.5, 116, 9, 3.3, roof, 9)
        with p.place(0, 87, z=10):
            beam(p, on)
            if on:
                star(p, 0, 0, 30, 51, "fffdce", 14)
                p.glow(0, 0, 77, 72, "ffef75", 15, 0.81)
            p.dot(0, 0, 7, "fff1b4", 14)
    for j in range(20):
        y = -j * 1.43
        p.rect(
            rng.uniform(-19, 6),
            y,
            rng.uniform(14, 62),
            rng.uniform(0.4, 1.62),
            ("ffda98", 0.54),
            5,
            hd=True,
        )


def gull(p, x, y, s, flap, start, end):
    with p.place(x, y, s):
        c = at(p, 0, 0)
        for side in (-1, 1):
            with mirrored(p, horizontal=side < 0), p.place(g=(g := p.group())):
                poly(p, [(-0.4, -1.6), (6, 4), (14, 3), (20, 1), (9, 2), (0.8, -2.4)], "443451", 4)
                p.line(4, 2, 8, 3.5, 1.16, "ffda9f", 5, hd=True)
            b = start
            while b < end:
                p.rotate(b, g, c, side * flap, 0.65, ease=1)
                p.rotate(b + 0.66, g, c, -side * flap, 0.79, ease=1)
                b += 1.76
        p.oval(0.2, -1.6, 4.3, 2.57, "43324f", 6)


def coast(p):
    cloudbanks(p)
    cliffs(p)
    disc(p, 7, 17.7, -23, 169, 62, 7)
    disc(p, 24, 16.8, 159, 211, 83, 12)
    disc(p, 46.7, 19, 125, 207, 95, 7)
    disc(p, 146.8, 14.6, -32, 143, 94, 9)
    with drift(p, "sleeping wick", 6.8, 74, 29, 21.6, mx=172, z=-423, layer=7, fade=1.61, s=0.86):
        beacon(p)
    with drift(p, "wake the wick", 162.2, 74, 19.6, 21, mx=-32, z=-419, layer=7, fade=2.12, s=0.87):
        beacon(p, True)
    for j, (b, y, spd) in enumerate(
        [(7.3, 212, 61), (13.8, 158, 74), (154.35, 210, 71), (163.8, 218, 69)]
    ):
        with drift(p, f"gulls {j}", b, y, spd, 13.87, mx=61, z=-287, layer=8, fade=1.37, bob=7):
            for k, (x, y0, sc) in enumerate(
                [(-41, 6, 0.62), (0, 0, 0.72), (35, 17, 0.39), (71, 24, 0.37)]
            ):
                gull(p, x, y0, sc, 29, max(0.004, b - 5.1 + 0.21 * k), min(167, b + 4.3))
