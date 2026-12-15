"""A passenger sequence between the last dash and Aura's next drop.

The last hard gate still ends on 186.58. The player's own ship is visible
in the guardian's fins all the way across the disc. A flare hides the cut
to a chase angle. All scenery downstream of the gate is non-interactive.
"""

import itertools
from math import cos, pi, sin
from random import Random

from layout import X
from vectors import bezier, gem

from .atelier import mist, pivot, poly, streak, taper
from .bay import cloud, swallows
from .islands import wall

CATCH = 186.49
START = 184.5
BLOOM = 187.953
CUT = 188.36
STOP = 207.47
HORIZON = 159
CENTER = 96
INK = "100e25"
VERMILION = "d35d39"
GILT = "ffce76"
MILK = "fff5c6"


def keys(p, g, frames):
    """Absolute positions on the score. Easing belongs to the incoming stroke."""
    for (t, x, y, _), (b, a, v, easing) in itertools.pairwise(frames):
        if x != a or y != v:
            p.move(t, g, a - x, v - y, b - t - 0.002, ease=easing)


def cycle(p, name, colors, op=1):
    """Dusk travels from the mountains to the water at four different rates."""
    first, evening, twilight, blue = colors.split()
    channel = p.locked("voyage | " + name, first, op)
    for beat, tint, time in [(189.41, evening, 4.5), (195.12, twilight, 4.35), (199.5, blue, 5.82)]:
        p.tint(beat, channel, tint, time, op=op)
    return channel


def extend(p, *layers):
    """Continue sky and water past both headlands for wider screens.

    A second strip reproduces the vertical shading in its own local frame.
    Keep all the existing layers the same width on the central canvas.
    """
    start = len(p.ob)
    for x, y, w, h, color, z, shader in layers:
        for side in (-1, 1):
            extra = 1190 - w / 2
            center = x + side * (w / 2 + extra / 2)
            if shader:
                mist(p, center, y, extra + 0.28, h, color, z)
            else:
                p.rect(center, y, extra + 0.28, h, color, z)
    p.panoramic_rows.update(range(start, len(p.ob)))


def match(p):
    # Drawn in the same moving coordinate system as the dash. Its position
    # is the intersection of the ship with the OLD bay, not screen center.
    flash = p.group("voyage | sun through glass")
    # Arm the wipe before its left edge can enter even a panoramic view.
    p.alpha(162.25, flash, 0)
    p.alpha(BLOOM, flash, 0.12, 0.105)
    p.alpha(188.06, flash, 1, 0.24)
    p.alpha(188.43, flash, 0, 0.73)
    with p.place(-CENTER, 39.3, g=flash, z=826, layer=47):
        p.rect(96, 0, 1340, 855, "ffd08a", 1)
        extend(p, (96, 0, 1340, 855, "ffd08a", 1, False))
        p.shape(1888, 0, 0, 771, 849, ("fffeed", 0.98), 2)
        p.glow(5, 0, 605, 503, "ffae42", 0, 0.77)
        p.glow(0, 0, 801, 25, "ffd777", 1, 0.75)
        group = p.group("voyage | caustic iris")
        axis = pivot(p)
        p.scale(188.02, group, axis, 2.07, 0.77, ease=2)
        with p.place(g=group):
            for side in (-1, 1):
                curve = bezier(
                    (-128, 2 * side), (-64, -16 * side), (2, 10 * side), (123, side * 26), 11
                )
                taper(
                    p,
                    curve,
                    [0.1, 4.9, 6, 7, 6, 4, 3, 2, 2, 1.5, 0.61, 0.02],
                    ("fffef3", 0.71),
                    3,
                    hd=True,
                )
            gem(p, 0, 0, 349, 3.7, "ffffea", 5)
            gem(p, 0, 0, 5, 99, "fffdec", 4, 12)


def sky(p):
    top = cycle(p, "ink", "482a59 312655 181b40 071128")
    sky = cycle(p, "sky", "dc6766 ba4961 643058 152652")
    orange = cycle(p, "cloud light", "ffab56 ff7a42 e75343 955067")
    edge = cycle(p, "sunset", "ffd98a ffb953 ff853f ff8a66")
    thin = cycle(p, "clouds", "ac4752 773755 4e2447 182343")
    far = cycle(p, "distant islands", "c85448 a5404b 70284b 2c2240")
    shade = cycle(p, "far cliffs", "a9474a 73344a 3f2342 171832")
    rim = cycle(p, "haze", "ffa04d ff9758 ce5766 704467")
    p.rect(0, 10, 1220, 852, top)
    mist(p, 0, 160, 1220, 320, sky, 1)
    mist(p, 0, 91, 1219, 182, orange, 2)
    mist(p, 0, 32, 1220, 64, edge, 3)
    extend(
        p,
        (0, 10, 1220, 852, top, 0, False),
        (0, 160, 1220, 320, sky, 1, True),
        (0, 91, 1219, 182, orange, 2, True),
        (0, 32, 1220, 64, edge, 3, True),
    )
    p.glow(0, 45, 865, 316, "ff8437", 4, 0.32)
    # The stars emerge behind the cloud shelf, never over the island props.
    stars = p.group("voyage | first stars")
    p.alpha(184, stars, 0)
    p.alpha(194.35, stars, 0.44, 3.56)
    p.alpha(199.01, stars, 1, 4.43)
    rng = Random(1139)
    with p.place(g=stars, z=7):
        for j in range(98):
            x, y = rng.uniform(-355, 355), rng.uniform(48, 241)
            d = rng.uniform(0.31, 1.21)
            p.oval(x, y, d, d * 1.14, ("ffe8c6", 0.75), 1, hd=j % 4 != 0)
        for j, (x, y) in enumerate(
            ((-132, 136), (-40, 159), (96, 125), (159, 63), (199, 167), (-229, 83))
        ):
            spark = p.group()
            p.alpha(195, spark, 0.12)
            p.alpha(197.15 + j * 1.57, spark, 1, 0.6)
            p.alpha(197.81 + j * 1.57, spark, 0.21, 0.85)
            with p.place(x, y, g=spark):
                gem(p, 0, 0, 7, 1.32, MILK, 2)
                gem(p, 0, 0, 1.2, 9.9, MILK, 2)
                p.glow(0, 0, 20, 18, "ffb976", 2, 0.38)
    drift = p.group("voyage | cirrus")
    p.move(187, drift, -63, -8, 21)
    with p.place(g=drift, z=11):
        for j, (x, y, r) in enumerate(
            [
                (-310, 79, 1.5),
                (-161, 124, 1.81),
                (-93, 111, 0.82),
                (73, 141, 0.71),
                (208, 162, 1.6),
                (233, 149, 1.34),
                (337, 88, 2.41),
                (159, 74, 1.25),
            ]
        ):
            cloud(p, x, y, r, thin, rim, 0, 3451 + j, hd=j % 3 == 0)
    # A narrow Fuji cone and two rock spurs. Rest the valley at the sun.
    field = p.group("voyage | far bank")
    p.move(188.55, field, -17, 0, 19.35)
    with p.place(g=field, z=62):
        ridge = [
            (-465, 53),
            (-256, 43),
            (-230, 52),
            (-184, 64),
            (-143, 89),
            (-128, 103),
            (-118, 104),
            (-110, 99),
            (-92, 76),
            (-68, 54),
            (-51, 42),
            (-7, 24),
            (20, 19),
            (56, 19),
            (103, 24),
            (127, 46),
            (150, 40),
            (187, 57),
            (241, 39),
            (397, 49),
        ]
        wall(p, ridge, far, 0, shade=shade, rim=rim, miny=-4)
        poly(
            p,
            [
                (-159, 79),
                (-143, 89),
                (-128, 103),
                (-118, 104),
                (-110, 99),
                (-94, 78),
                (-108, 90),
                (-106, 84),
                (-122, 96),
                (-131, 89),
                (-128, 94),
                (-144, 86),
                (-139, 91),
            ],
            edge,
            3,
        )
        streak(p, -196, 83, -100, 84, 1.4, "ffb268", 4, hd=True)
        for side in (-1, 1):
            terrain = [
                (26, 0),
                (59, 12),
                (78, 13),
                (101, 21),
                (123, 35),
                (142, 34),
                (158, 38),
                (216, 55),
                (287, 52),
                (363, 81),
            ]
            bank = sorted((side * x, y * (1 if side < 0 else 0.74)) for x, y in terrain)
            wall(p, bank, shade, 7, rim=far, miny=-5)
    # Birds make the relative motion of the very slow horizon legible.
    flock = p.group("voyage | homebound")
    p.move(188, flock, 208, 57, 15.77, ease=1)
    with p.place(g=flock, z=72):
        swallows(p, -161, 48, 52, 16, 5, 0.91, 812, "3c1c35", 1)
        swallows(p, -198, 63, 31, -4, 3, 0.67, 661, "391f38", 1)


def sun(p):
    sinking = p.group("voyage | setting sun")
    keys(
        p,
        sinking,
        [
            (188.26, -55, 98, 0),
            (192, 0, 80, 3),
            (196, 0, 66, 1),
            (200.35, 0, 47, 1),
            (204, 0, 20, 1),
            (207.5, 0, -27, 2),
        ],
    )
    gold = p.locked("voyage | light", "fff099")
    for b, t in [
        (190, "fff9db"),
        (192, "fffee4"),
        (196, "fff9dc"),
        (198, "fff7c5"),
        (200, "fff8da"),
        (204, "ffebbb"),
    ]:
        p.pulse(b, gold, t, 1.18, up=0.08)
    with p.place(-55, 98, z=25, g=sinking):
        g = p.group("voyage | afterglow")
        p.alpha(198.41, g, 0.52, 2.83)
        p.alpha(201.31, g, 0.15, 4.51)
        p.alpha(206, g, 0, 1.1)
        with p.place(g=g):
            # Normal blending keeps the narrow sun contour visible at dusk.
            p.shape(1888, 0, 0, 390, 360, ("ffae40", 0.56), 1)
            p.shape(1888, 0, -7, 263, 201, ("ffd560", 0.45), 2)
            rays = p.group("voyage | climb through light")
            axis = pivot(p)
            p.rotate(188.11, rays, axis, 23, 7.7)
            with p.place(g=rays):
                for a, w, h in (
                    (-74, 31, 290),
                    (-46, 22, 183),
                    (-15, 9, 250),
                    (8, 30, 306),
                    (47, 15, 231),
                    (76, 45, 327),
                    (127, 24, 188),
                ):
                    t = a * pi / 180
                    mist(
                        p, -h * 0.44 * sin(t), h * 0.44 * cos(t), w, h, ("fff6ac", 0.094), 4, a, hd=True
                    )
        p.dot(0, 0, 128.3, "ffa735", 6)
        p.dot(0, 0, 124.2, gold, 7)
        p.dot(0, 5, 111, "fffad0", 8)
        p.glow(0, 0, 392, 314, "ff963c", 8, 0.52, g=g)
        p.glow(-3, -21, 216, 112, "ff8545", 8, 0.49, g=g)
        for j in range(7):
            gem(p, 7 * cos(j * 2.3), -29 - j * 4.7, 118 - 10 * j, 1.17, "ffd08a", 9, hd=j % 2 == 0)
        p.shape(1888, 0, -6, 194, 118, ("fff9cd", 0.64), 10)
    # Very thin atmospheric layers cross the disk with the wind.
    rim = p.group("voyage | sun streamer")
    p.move(188.5, rim, -68, 3, 19)
    with p.place(g=rim, z=48):
        for x, y, w in [(-24, 101, 93), (-65, 96, 87), (98, 65, 87), (119, 62, 101), (37, 35, 109)]:
            gem(p, x, y, w, 1.36, ("ffbd70", 0.68), 0)
            gem(p, x + 2, y + 2, w * 0.73, 1.29, ("fff4c5", 0.68), 1, hd=True)


def ocean(p):
    deep = cycle(p, "deep", "2d2955 292248 141932 041831")
    surf = cycle(p, "surface", "d75b51 bb4852 6c2a53 133457")
    tide = cycle(p, "line", "ffa04b f68b52 e35a47 a5545b")
    gleam = cycle(p, "streak", "ffc26b ffaf69 9c4662 214d6e")
    p.rect(0, -188, 1220, 376, deep, 93)
    mist(p, 0, -110, 1219, -220, surf, 94)
    mist(p, 0, -37, 1219, -74, tide, 95)
    mist(p, 0, -6, 1218, -12, "ffb965", 96)
    extend(
        p,
        (0, -188, 1220, 376, deep, 93, False),
        (0, -110, 1219, -220, surf, 94, True),
        (0, -37, 1219, -74, tide, 95, True),
        (0, -6, 1218, -12, "ffb965", 96, True),
    )
    p.glow(0, 1, 574, 43, "ff9438", 1, 0.74)
    rng = Random(79239)
    for side in (-1, 1):
        for i in range(4):
            rip = p.group()
            p.move(188.1, rip, side * (18 + 12 * i), -3 - i, 19.37)
            with p.place(g=rip, z=99):
                for j in range(14):
                    y = -(rng.random() ** 1.65) * 197 - 1
                    x = side * rng.uniform(8, 389)
                    length = rng.uniform(8, 96) + abs(y) * 0.11
                    gem(
                        p,
                        x,
                        y,
                        length,
                        rng.uniform(0.81, 3.91),
                        gleam if j % 3 == 1 else deep,
                        0,
                        hd=j % 3 != 1,
                    )
    # The highlight shortens with the sun. The last notch catches the boat.
    flame = p.group("voyage | path of gold")
    p.alpha(198.9, flame, 0.48, 1.68)
    p.alpha(201, flame, 0.17, 2.7)
    p.alpha(204, flame, 0, 2.9)
    p.move(188.26, flame, 55, 0, 3.74, ease=3)
    with p.place(-55, 0, z=115, g=flame):
        p.shape(1888, 0, -48, 167, 180, ("ff9d43", 0.72), 1)
        p.glow(0, -44, 103, 214, "ffbb37", 1, 0.61)
        p.glow(1, -6, 217, 34, "ffc463", 2, 0.89)
        for i in range(6):
            run = p.group()
            for j in range(6):
                p.move(188.23 + i * 0.12 + j * 3.03, run, (-1) ** j * (4 + i), 0, 3.02, ease=1)
            with p.place(g=run):
                for j in range(13):
                    u = (i + 6 * j + 1) / 78
                    w = rng.uniform(0.36, 1) * (104 - u * 62)
                    x = rng.uniform(-1, 1) * (29 - u * 13)
                    y = -(u**1.6) * 144
                    col = rng.choice(["ffd264", "fff0a6", "ffffdc"]) if u < 0.65 else "ffa958"
                    gem(p, x, y, w, 0.86 + u * 1.1, col, 2, hd=i % 2 != 0)
                    if i == 0 and j % 3 == 0:
                        p.glow(x, y, w * 1.9, 13, "fff2a0", 3, 0.68, hd=True)


def end_title(p):
    """The printed title rises out of the last band of sunlight."""
    from .bay import inscription

    # Once the rider has crossed, bring up one letter at a time. The
    # lanterns continue to travel on the sea while the title rests.
    p.credit_letters = []
    for n, char in enumerate("OCEANGATE"):
        g = p.group(f"voyage | letter {n} {char}")
        t = 199.20 + 0.276 * n + (0.29 if n >= 5 else 0)
        p.alpha(179, g, 0)
        p.move(179, g, 0, -7.5, 0)
        p.alpha(t, g, 1, 0.84)
        p.move(t, g, 0, 7.5, 0.94, ease=1)
        p.credit_letters.append(g)
    key = p.group("voyage | title")
    p.alpha(179, key, 0)
    p.alpha(198.74, key, 1, 1.33)
    with p.place(0, 114, g=key, layer=47, z=743):
        p.shape(1888, 0, 14, 461, 113, ("100e27", 0.78), 0)
        inscription(p, 13, 0, 1.33, z=2, letters=iter(p.credit_letters))


def homecoming(p):
    """A single camera track shared by the four sheets and their moving joints."""
    p.alpha(188.31, p.carry[0], 0, 0.28)
    p.coda = p.group("voyage | after the last gate")
    p.hide_at = CUT
    lock = p.group("voyage | tracking")
    p.move(START, lock, 0, 0, STOP - START + 1, lock=True)
    p.alpha(162, p.coda, 0)
    p.alpha(CUT - 0.07, p.coda, 1, 0.11)
    with p.place(X(START) + CENTER, HORIZON, g=lock):
        match(p)
        from .waterroad import journey

        # Lift the viewer's gaze as the traveller vanishes. The sun, temple,
        # sea, lantern and their reflections descend together into the lower
        # frame, opening up a quiet band of sky for the printed name.
        tilt = p.group("voyage | last horizon")
        p.move(195.1, tilt, 0, -35, 4.92, ease=1)
        with p.place(g=p.coda):
            with p.place(g=tilt):
                with p.place(z=116, layer=44):
                    sky(p)
                    sun(p)
                    ocean(p)
                journey(p)
            end_title(p)
    p.trigger(CUT, 33, {}, 2)
    p.trigger(CUT, 1612, {}, 3)
    # A single neutral finish point in open air. Stop before the next full
    # downbeat. No touches, hazard groups, speed or mode changes in the coda.
    target = p.group("voyage | end")
    with p.place(layer=47):
        o = p.dot(X(STOP) + 319, 151, 1, ("ffffff", 0), 211, g=target, hd=False)
        p.finish_x = o[2]
    p.trigger(STOP, 3600, {71: target, 460: 1, 487: 1}, 5)
