"""The color score, painted sky and stage movement for Tideglass."""

from contextlib import contextmanager
from math import sin
from random import Random

from route import X
from vectors import mist, star

# upper air, cloud band, horizon, far shadows, near silhouette, warm light,
# cool light, cloud body, water, lantern, amber metal
PALETTES = [
    (0, "312856 80659c f8a775 c46b73 684766 ffe8a5 63c5d1 eba785 47446a fff1c3 d28a50"),
    (9, "43396f bc6e86 ffd494 da8779 804b63 ffedac 89d5d2 ffbc8a 875878 ffda82 eb9d54"),
    (16, "942952 ef645c ffc667 e09755 99415b fff2b0 3cdfd2 ffaf6e 81405a ffda77 e49a48"),
    (24, "c43c55 e56754 ffd877 db8561 973859 fff7c0 6ee4df ffc869 8e415e fff099 ec9048"),
    (30, "502366 954179 f97e69 9b5576 4e2a57 ffcc74 39e7e5 db6a7b 51305a fff1ae d07848"),
    (38, "412369 8c4993 ffad7b 95597f 513879 fff295 7fe5ef ee9391 53275e ffeaae d38662"),
    (41, "13507b 3194aa 98ecdf 499bab 20628e ffe398 98fff3 b0eade 17457c f3de94 c97853"),
    (48, "273876 526eae f4a7a2 6774ae 344684 ffb674 81f6f4 e4adba 17326c ffe59a e58c53"),
    (51, "272058 75508f e5698b 654787 30225e ff9472 80eef4 d07caf 28265b ffd1a0 ca7058"),
    (56, "271539 543664 d1697a 654171 352649 ff9760 65f3f8 bd717f 311e48 ffc68c c77151"),
    (63, "271638 4a3361 c74e66 52315a 321d42 ff985e 49ebd9 a45a68 281a3c ffc279 b55d47"),
    (66, "161734 323062 b16759 462d54 2b2444 fba25e 56f8e3 894e5f 1b1a31 ffd881 b66050"),
    (73, "221b3b 2c456c 41a3a4 264668 1d213e ff8361 4fe0dd 3b7395 142541 ffcb8c cf8057"),
    (80, "0b1834 144a6b 339d99 164b68 142b4c f78f85 48fbe1 4e999c 0d2741 9bffe9 bc6167"),
    (88, "231745 15466b 287ca2 343a69 1c204b ff81bd 72fff4 28587e 131037 a8fdfd ad577d"),
    (94, "090d30 212449 43507f 2d2859 140f39 c75d82 45cddb 393d69 0c1232 89ebfc a34c60"),
    (96, "231245 432768 b54469 592752 311939 ff6c56 43fff4 a04c87 171337 ffda99 ca6858"),
    (101, "29134c 4b3383 9e527d 4c3975 2a1e52 ff7458 63fdee f56380 1f1642 ffea92 ed7653"),
    (105, "320b36 6b1945 cd3843 8a234e 351135 ff9850 55fff9 9f2c50 230d37 ffdc88 d0654a"),
    (112, "172653 2f6284 54999f 356486 172e52 ff8147 74ffea 5295ad 151b3f ffe7af ce7250"),
    (119, "172348 125373 459f99 2e6385 0c3347 ffba6d 73fff0 4d8f9d 113049 ffde91 cc8359"),
    (121, "064759 158184 78ceae 328987 104f62 ffc772 87ffef 9ae3ce 10495d ffefae d5935a"),
    (130, "143e5a 21707b 94d69e 568e89 225265 ffc771 8ffff0 84d4b8 0b4256 ffe099 d0875d"),
    (136, "346392 4790a6 f9d58b 79aeb5 3f7288 ffb569 b4ffef f5e6ae 235068 ffdf93 d38454"),
    (143, "694078 c97182 f6c07c a96b86 5e476c ffa967 afffeb f3b18f 693763 ffe693 d5825b"),
    (145, "a93749 ed7d56 ffd484 d08763 893c52 ffec91 4ae9da ffbe6e 803753 ffe98a c97e41"),
    (152, "5c2b57 c04656 f77c4b 975369 633750 ffdf88 61ffd9 ef985c 582f53 ffdf89 d3754b"),
    (157, "9d3d55 e57359 ffc286 d67b5b 7e4059 ffdc80 82ecdf ffbb89 60365c ffffbc de8d59"),
    (161, "445387 9e799d ffc48c c1737a 724569 fff497 8ff7e0 f6c695 555582 fffac4 dd9752"),
    (166, "2a2b57 5b5989 f4a475 895578 3c355b ffe891 9cecef e7957d 28305a fff9c9 c0895c"),
]
NAMES = ["zenith", "air", "horizon", "ridge", "dusk", "light", "cool", "cloud", "sea", "lit", "gold"]


def paint(p):
    # Never reuse a scenic channel for an interactive, even if its initial RGB matches.
    p.ink = {name: p.color(c, key=name) for name, c in zip(NAMES, PALETTES[0][1].split())}
    start = 0
    for b, row in PALETTES[1:]:
        n = min(
            b - start, 1.15 if b in [16, 41, 51, 66, 80, 96, 105, 112, 121, 145, 161] else b - start
        )
        for ca, c in zip(p.ink.values(), row.split()):
            p.tint(b - n, ca, c, n)
        start = b
    # Beat pulses leave interactive cues untouched.
    for b in (
        16,
        24,
        32,
        40,
        48,
        56,
        64,
        72,
        80,
        88,
        96,
        100,
        104,
        108,
        112,
        116,
        120,
        128,
        136,
        144,
        148,
        152,
        156,
        160,
    ):
        p.pulse(
            b,
            p.ink["cloud"],
            "ffdaa7" if b in [16, 24, 32, 40, 144, 148, 152, 156, 160] else "8bf1df",
            1.21,
            0.031,
        )
    for b in [16, 24, 32, 40, 48, 56, 64, 72]:
        for d in [0, 3.5, 4, 7]:
            p.pulse(b + d, p.ink["lit"], "ffffe4", 0.48)
    for b in [*range(96, 120), *range(120, 144, 2), *range(144, 160)]:
        p.pulse(b, p.ink["lit"], "fffff2", 0.41)


@contextmanager
def drift(p, name, focus, y, speed, life, *, mx=89, z=-250, layer=10, fade=0.82, s=1, hd=False, bob=0):
    """Scroll a little stage from right to left. A lock and drift share the same local time."""
    a = max(0.013, focus - life / 2)
    e = min(172, focus + life / 2)
    g = p.group(name)
    run = p.group()
    p.move(a, g, 0, 0, e - a, lock=True)
    p.move(a, run, -speed * (e - a), 0, e - a)
    if a > 0.03:
        p.alpha(max(0.003, a - 5), g, 0)
        p.alpha(a, g, 1, fade)
    if e < 170:
        p.alpha(e - fade, g, 0, fade)
    if bob:
        u = p.group()
        k = a
        direction = 1
        while k < min(e, 167.6):
            p.move(k, u, 0, bob * direction, 2.3, ease=1)
            direction *= -1
            k += 2.3
    with p.place(
        X(a) + mx + speed * (focus - a),
        y,
        s=s,
        g=[g, run] + ([u] if bob else []),
        z=z,
        layer=layer,
        hd=hd,
    ):
        yield g


def sky(p):
    # One fixed screen-wide sky. Suits both the flying ceiling and grounded framing.
    p.shape_id.update({1011: 30, 1830: 15, 1835: 30, 1837: 30, 3629: 30})
    i = p.ink
    belt = p.group("atmosphere")
    p.move(0.008, belt, 0, 0, 173, lock=True)
    with p.place(91, 0, g=belt, z=-674, layer=2):
        p.rect(0, 107, 1180, 866, i["air"], 0)
        mist(p, 0, 260, 1176, -427, i["zenith"], 1)
        mist(p, 0, 270, 1176, 418, i["horizon"], 2)
        mist(p, 0, -125, 1176, -372, i["horizon"], 2)
        mist(p, 0, 7, 1176, 358, i["dusk"], 3)
        p.glow(61, 119, 773, 237, "ffdab7", 4, 0.17)
        # Haze and vignetting frame the lens. The horizontal bands lift when the tide rises.
        with p.place(z=10):
            p.glow(13, 145, 870, 302, "ffdda1", 1, 0.125)
    # Low-frequency sparkles with a gently offset second field.
    rng = Random(4457)
    with drift(p, "night skies", 83, 0, 1.15, 182, z=-621, layer=2) as g:
        for j in range(145):
            x = rng.uniform(-575, 615)
            y = rng.uniform(15, 496)
            d = rng.uniform(0.7, 2.15)
            if j % 15 == 0:
                star(p, x, y, d * 3.4, d * 5, ("fffae4", 0.47), 4)
            else:
                p.dot(x, y, d, ("fff6f5", 0.31), 2, hd=True)
    # Soft full-height vignette. Keep the center free.
    with p.place(91, 0, g=belt, z=223, layer=60):
        mist(p, 0, -85, 1070, 220, ("0d0c20", 0.58))
        mist(p, 0, 425, 1070, -164, ("120b24", 0.57))
        for a in (-1, 1):
            mist(p, a * 378, 153, 755, 240, ("0c0e27", 0.62), a=90 * a)
    # A subtle aperture answers only the four main cuts.
    flash = p.group("aperture")
    white = p.color("ffeaca", 0, True, key="first light")
    with p.place(91, 0, g=[belt, flash], layer=60):
        p.rect(0, 125, 1090, 880, white, 250)
    p.alpha(0.004, flash, 0)
    p.tint(0.62, white, "ffeaca", 0.25, 0.31, True)
    for b in (16, 40, 64, 80, 96, 112, 120, 144, 160):
        p.alpha(b - 0.07, flash, 0.54 if b in (16, 96) else 0.27 if b in (112, 144) else 0.37, 0.069)
        p.alpha(b + 0.01, flash, 0, 0.54)
    for a in [1, -1]:
        g = p.group()
        with p.place(91, 0, g=[belt, g], z=245, layer=61):
            p.rect(0, 108 + a * 239, 1000, 184, "100f24", 0)
            p.rect(0, 108 + a * 147, 1000, 1.4, "c68d65", 1)
        p.move(1.9, g, 0, 186 * a, 2.12, ease=1)
        p.move(162.89, g, 0, -189 * a, 2.31, ease=1)


def sea(p):
    # Flecks of specular light on the two views over the water.
    for j, (b, life) in enumerate([(8.5, 27), (159, 26)]):
        with drift(p, f"mirror water {j}", b, 74, 23, life, z=-493, layer=5, fade=3.25):
            p.rect(0, -120, 1600, 240, p.ink["sea"])
            mist(p, 0, -53, 1590, -106, ("ffc38e", 0.40), 1)
            p.rect(0, 0, 1580, 1.9, ("ffe0a5", 0.66), 2)
            rng = Random(344 + j)
            for k in range(108):
                x = rng.uniform(-725, 725)
                y = -(rng.random() ** 1.6) * 102
                p.rect(
                    x,
                    y,
                    rng.uniform(7, 72),
                    rng.uniform(0.45, 1.65),
                    ("ffe5aa", 0.32 if k % 4 else 0.63),
                    3,
                    hd=k % 3 != 0,
                )
            for n in range(33):
                y = -n * 1.8
                x = 60 + sin(0.61 * n) * 16
                p.rect(
                    x,
                    y,
                    31 + rng.random() * 34 + n * 1.64,
                    rng.uniform(0.34, 1.84),
                    ("ffedb6", 0.61, True),
                    5,
                    hd=n % 2 == 0,
                )


def velvet(p):
    """A subtle color veil between the port and the click plane. Its contrast follows the two registers."""
    belt = p.labels["atmosphere"]
    shade = p.group("distance haze")
    air = p.color("331c47", 0.17, key="distance")
    with p.place(91, 0, g=[belt, shade], z=-151, layer=18):
        p.rect(0, 166, 974, 764, air)
    p.alpha(0.006, shade, 0.24)
    for b, k, n in [
        (13, 1.0, 2.73),
        (26.41, 1, 2),
        (39.11, 0.8, 1),
        (64, 0.71, 1.5),
        (79.4, 0.32, 0.6),
        (94, 1, 0.85),
        (120, 0.74, 1.2),
        (144, 1, 0.8),
        (158, 0.22, 2.5),
    ]:
        p.alpha(b, shade, k, n)
    for b, hue, k in [
        (15, "442143", 0.19),
        (27, "291635", 0.27),
        (40, "282557", 0.18),
        (50, "282047", 0.21),
        (64, "1f153a", 0.18),
        (81, "0b3351", 0.16),
        (96, "210e35", 0.25),
        (112, "11183b", 0.23),
        (121, "0e3555", 0.20),
        (144, "3e1637", 0.19),
        (160, "401844", 0.12),
    ]:
        p.tint(b - 1.2, air, hue, 1.18, k)
    with p.place(91, 0, g=[belt, (reg := p.group("open the lower register"))], z=-149, layer=18):
        mist(p, 0, 31, 952, 239, ("21122f", 0.47))
        mist(p, 0, 334, 952, -166, ("1e133a", 0.27))
    p.alpha(0.005, reg, 0)
    p.alpha(27, reg, 1, 1)
    p.alpha(38.9, reg, 0, 0.88)
