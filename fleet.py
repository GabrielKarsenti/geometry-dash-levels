"""Nacre Line. A ribbed lighter-than-air vessel, tiny sister ships and blown vapor trails."""

from random import Random

from farshore import vapour
from tide import drift
from vectors import at, bezier, curve, gear, gem, mirrored, mist, path, polar, poly, ring, star, tri

NIGHT = "353458"
EDGE = "523e68"
TAR = "3c3250"
PAINT = "9c5364"
CREAM = "ffebb9"
GOLD = "f4af67"
BRASS = "c47559"
PEARL = "ffe8c3"


def airship(p, focus, small=False):
    # A long shell envelope wrapped in brass meridians and pearl panels.
    ink = p.ink["dusk"] if small else NIGHT
    warm = p.ink["cloud"] if small else PEARL
    shade = p.ink["ridge"] if small else PAINT
    lamp = p.ink["lit"]
    center = at(p, -143, -25)
    with p.place(g=(rotor := p.group())):
        for a in range(0, 360, 120):
            u, v = polar(22, a)
            p.oval(u - 143, v - 25, 38, 9, ink, 3, a - 10)
            p.oval(u - 143, v - 25, 31, 5, GOLD, 4, a - 10, hd=True)
            p.line(-143, -25, u - 143, v - 25, 2.4, ink, 4)
    p.rotate(focus - 7, rotor, center, 1010 if not small else 620, 14)
    p.dot(-143, -25, 18, ink, 5)
    p.dot(-143, -25, 10, lamp, 6)
    p.line(-143, -25, -87, -25, 6, ink, 2)
    for x in (-115, -92, -69, -46, -24, 12, 48, 79, 108):
        p.line(x, 11, x * 0.58, -67, 1.3, ink, 3, hd=x % 2 == 1)
    for sign in [1, -1]:
        with mirrored(p, vertical=sign == -1):
            poly(p, [(-98, 4), (-133, 36), (-177, 42), (-159, 11), (-119, 4)], ink, 5)
            tri(p, (-130, 32), (-172, 38), (-157, 14), shade, 6)
            p.line(-172, 38, -128, 13, 1.6, GOLD, 7)
            tri(p, (-137, 26), (-165, 33), (-150, 23), warm, 7, hd=True)
    # Seven slices of silk, asymmetrical keel and quilted panels.
    p.oval(-12, 0, 278, 86, ink, 8)
    p.oval(26, 3, 238, 99, ink, 9)
    p.oval(-10, 1, 264, 79, shade, 10)
    p.oval(21, 3, 239, 95, shade, 10)
    p.oval(16, 13, 251, 76, warm, 11)
    p.oval(3, 6, 264, 56, GOLD if not small else warm, 12)
    p.oval(-12, -5, 255, 41, BRASS if not small else shade, 13)
    p.oval(44, 0, 181, 36, "ffc872" if not small else warm, 14)
    if not small:
        p.oval(21, 22, 204, 44, "fff5d4", 15)
        p.oval(18, 18, 216, 34, PEARL, 16)
        for i, (x, dx, top, bot) in enumerate(
            [
                (-111, -26, 31, -32),
                (-78, -21, 39, -37),
                (-43, -13, 46, -38),
                (-7, -5, 51, -42),
                (28, 5, 52, -46),
                (62, 12, 50, -44),
                (93, 14, 44, -37),
                (121, 12, 32, -25),
            ]
        ):
            curve(p, (x, top), (x + dx, top * 0.46), (x + dx, bot * 0.42), (x, bot), 3.8, EDGE, 17, n=6)
            curve(
                p,
                (x + 1, top),
                (x + dx + 1, top * 0.46),
                (x + dx + 1, bot * 0.42),
                (x + 1, bot),
                1.33,
                GOLD,
                18,
                n=6,
                hd=True,
            )
        path(p, bezier((-144, -0.5), (-106, -9), (98, -13), (141, 5), 11), 5, EDGE, 19)
        path(p, bezier((-144, 2), (-106, -7), (98, -11), (141, 7), 11), 1.65, PEARL, 20)
        for x in [-76, -57, -13, 42, 69, 89]:
            p.dot(x, -26, 7.4, EDGE, 20)
            p.dot(x, -26, 3.5, lamp, 21)
        with p.place(8, 1, z=22):
            p.dot(0, 0, 57, NIGHT, 1)
            ring(p, 0, 0, 26, GOLD, 2)
            ring(p, 0, 0, 21, BRASS, 3, thin=True)
            star(p, 0, 0, 27, 42, CREAM, 4)
            p.dot(0, 0, 11, PAINT, 4)
            p.dot(0, 0, 8, lamp, 5)
        p.oval(146, 6, 17, 19, NIGHT, 15)
        p.dot(151, 6, 8, lamp, 16)
        p.glow(153, 6, 34, 32, "ffe496", 16, 0.46)
        p.glow(153, 6, 71, 74, p.aria, 17)
        p.glow(0, 0, 212, 102, p.aria, 17, hd=True)
        p.line(86, 40, 99, 58, 1.45, ink, 13)
        p.line(62, 49, 99, 58, 1.26, ink, 13)
        p.line(99, 53, 99, 69, 1.4, ink, 14)
        poly(p, [(99, 68), (63, 68), (72, 65), (69, 61), (99, 63)], PAINT, 16)
    # Cabins, windows, deck railing, two smoke stacks and a small vane.
    poly(p, [(-76, -62), (79, -60), (63, -77), (14, -87), (-61, -77)], ink, 17)
    p.rect(4, -59, 125, 15, ink, 18)
    p.rect(0, -68, 118, 5, shade, 19)
    p.line(-65, -64, 70, -64, 2.6, GOLD, 19)
    for x in range(-48, 59, 12):
        p.rect(x, -58, 8, 7, lamp, 20)
        if not small:
            p.rect(x, -55, 5, 5, CREAM, 21, hd=True)
    if not small:
        p.oval(3, -80, 60, 10, ink, 17)
        p.oval(3, -81, 41, 6, PAINT, 18)
        p.rect(67, -55, 1.6, 23, ink, 17)
        p.line(53, -54, 67, -45, 2, ink, 17)
        p.line(67, -53, 106, -25, 1.5, ink, 17)
        for x in (-76, -65):
            p.rect(x, -48, 6.8, 25, ink, 14)
            p.rect(x, -53, 7, 4, GOLD, 16)
        for x in [-26, 39]:
            with p.place(x, -71, z=22, g=(g := p.group())):
                gear(p, 0, 0, 10, NIGHT, GOLD, 1, n=8, hd=True)
                p.dot(0, 0, 6, ink, 4, hd=True)
            p.rotate(focus - 6, g, at(p, x, -71), 620, 12)
        for i in range(3):
            p.line(
                -179 - i * 22, 10 + i * 7, -235 - i * 25, 10 + i * 7, 1.6, ("ffdec2", 0.49), 1, hd=True
            )


def convoy(p):
    with drift(
        p, "the Nacre", 43.52, 212, -3.8, 14.6, mx=104, s=1.33, layer=8, z=-353, bob=11, fade=1.37
    ):
        airship(p, 43.52)
    with drift(
        p,
        "two mail ships",
        47.2,
        116,
        46,
        15.85,
        mx=125,
        s=0.35,
        z=-470,
        layer=7,
        bob=3,
        fade=1.6,
        hd=True,
    ):
        for j, x in enumerate([0, 501]):
            with p.place(x, -64 * j, s=0.79 if not j else 1):
                airship(p, 47.2, True)
    with drift(
        p, "little sister", 51.3, 281, 13, 12, mx=106, s=0.47, z=-457, layer=7, bob=4, fade=1.01
    ):
        airship(p, 51.3, True)
    # A slipstream running much faster than the clouds crosses under the player.
    rng = Random(79933)
    for j, focus in enumerate([42, 48.2, 54.3]):
        with drift(p, f"jet stream {j}", focus, 0, 96, 11.5, z=-277, layer=8, fade=1.85):
            for y in [44, 79, 302, 347]:
                for k in range(6):
                    x = rng.uniform(-761, 761)
                    yy = y + rng.uniform(-39, 39)
                    p.rect(
                        x,
                        yy,
                        rng.uniform(33, 208),
                        rng.uniform(0.58, 1.8),
                        ("f5eace", 0.27),
                        1,
                        hd=k % 2 == 0,
                    )
                    if k % 2 == 1:
                        gem(p, x, yy, rng.uniform(34, 98), 2.9, ("fff7de", 0.46), 2, hd=True)
            for k in range(10):
                x = -800 + 160 * k
                with p.place(x, rng.uniform(-26, 67), s=rng.uniform(0.7, 1.5)):
                    vapour(p, rng.randint(1, 8000), 170, 1.75)
            mist(p, 0, 49, 1621, 218, ("392257", 0.37), 5)
