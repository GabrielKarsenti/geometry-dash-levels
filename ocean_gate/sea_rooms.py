"""A trip out to sea and back. Nothing from a second shoreline is visible
until the outgoing sky has closed. Draw in editor units with +Y up.
"""

import math
from random import Random

from vectors import bezier, gem

from .art import plane
from .atelier import mist, poly, taper
from .bay import cloud, swallows
from .dissolve import location
from .inkshore import Brush


def plane_in(p, name, z, x=94, y=0, drift=3, layer=14, scale=1):
    a, b, _ = p.sets[p.showing]
    return plane(
        p,
        p.showing + " | " + name,
        a,
        b,
        (a + b) * 0.5,
        cx=x,
        y=y,
        speed=drift,
        z=z,
        layer=layer,
        scale=scale,
    )


def strata(p, y, shades, seed, *, high=72, shift=0):
    """Silhouette mountains recede towards the low saddle."""
    rnd = Random(seed)
    for j, c in enumerate(shades):
        with plane_in(p, "ridge " + str(j), -600 + j * 9, x=85 + shift, y=y, drift=1.65 + j * 2):
            pts = []
            for k in range(-16, 17):
                x = k * 42 + rnd.uniform(-16, 16)
                u = (0.79 - 0.21 * j) * min(1.0, abs(x + 47 * j - 38) / 202)
                d = (
                    high
                    * (0.27 * math.sin(x * 0.013 + seed + j * 0.9) + 1)
                    * max(0, u + rnd.uniform(-0.22, 0.22))
                )
                pts.append((x, d))
            poly(p, [(-725, -75), *pts, (725, -75)], c, 0)
            for k in range(3 + j, 31, 6):
                u, v = pts[k]
                with p.place(u, v):
                    taper(
                        p,
                        [(-37, -13), (0, 0), (56, -14)],
                        [0.1, 1.4, 0.12],
                        ("efb887", 0.13),
                        3,
                        hd=True,
                    )


def river(p, y, body, depths, light, high, seed, lamp, *, width=118, floor=-631):
    """One waterline with broken ribbons of reflected light at the landmark."""
    rnd = Random(seed)
    with plane_in(p, "anchorage", floor, x=lamp, y=y, drift=3.1):
        p.rect(0, -304, 1520, 608, body)
        mist(p, 0, -149, 1520, -297, (light, 0.71), 1)
        mist(p, 0, -194, 1520, 385, depths, 2)
        mist(p, 0, -253, 1520, 475, (depths, 0.72), 3)
        p.shape(1888, 0, -30, width * 2.3, 123, (high, 0.33), 4)
        for j in range(85):
            x = rnd.uniform(-445, 431)
            v = rnd.random() ** 1.52
            w = rnd.uniform(6, 92) * (1 + 0.44 * v)
            c = (light, 0.19) if j % 4 else (depths, 0.54)
            gem(p, x, -v * 161, w, rnd.uniform(0.54, 1.61), c, 5, hd=j % 7 != 0)
        for k in range(3):
            g = p.group()
            a, b, _ = p.sets[p.showing]
            for j in range(0, math.ceil((b - a) / 3.2)):
                start = a + j * 3.2 + 0.31 * k + 0.05
                if start + 1.53 > 185:
                    break
                sign = (-1) ** k
                p.move(start, g, 4.24 * sign, -0.74, 1.47, ease=1)
                p.move(start + 1.54, g, -4.24 * sign, 0.74, 1.49, ease=1)
            with p.place(g=g):
                for j in range(19):
                    f = (j + rnd.random()) / 19
                    v = width * (1.05 - 0.42 * f)
                    x = rnd.gauss(0, v * 0.18)
                    yh = -(f**1.45) * 109
                    gem(
                        p,
                        x,
                        yh,
                        rnd.uniform(0.12, 0.57) * v,
                        0.65 + 0.9 * rnd.random(),
                        (high, 0.73 - 0.58 * f),
                        6,
                        hd=(j + k) % 4 != 0,
                    )
                    if j % 5 == 0:
                        p.shape(1888, x, yh, 54, 8, (high, 0.39 - 0.26 * f), 7, hd=True)
        for j in range(11):
            x = rnd.uniform(-319, 316)
            gem(p, x, rnd.uniform(-3, 0), rnd.uniform(64, 146), 1.23, (high, 0.42), 9, hd=j % 2 == 1)


def air(p, color, rim, seed, n=5, x=90, y=230):
    rnd = Random(seed)
    with plane_in(p, "high cloud", -632, x=x, y=y, drift=2.86):
        for j in range(n):
            w = -353 + (j + 0.5) * 726 / n + rnd.uniform(-59, 48)
            cloud(p, w, rnd.uniform(-32, 46), rnd.uniform(0.96, 2.2), color, rim, 1, seed + j)


def caustics(p, seed, tint, white, y, ax, strength=0.45):
    """Directional light through the water. Brightest just under the waves."""
    a, b, _ = p.sets[p.showing]
    rng = Random(seed)
    with plane_in(p, "surface", -533, x=ax, y=y, drift=3.22, layer=14):
        for n in range(4):
            startx = rng.uniform(-90, 132)
            z = rng.uniform(50, 170)
            h = rng.uniform(254, 426)
            light = p.group()
            p.move(max(0.08, a - 0.01), light, (-1) ** n * rng.uniform(28, 68), 0, b - a, ease=1)
            with p.place(startx, 0, g=light):
                # Soft-edged, feathered rays with no visible end caps on a camera lift.
                p.glow(
                    -42, -h * 0.21, z * 1.52, h * 1.84, tint, 3, strength * (0.28 + 0.18 * (n % 3)), -18
                )
                p.glow(-66, -h * 0.37, z * 0.54, h * 1.57, white, 4, strength * 0.21, -18, hd=True)
                for i in (-1, 1):
                    p.glow(
                        -33 + i * z * 0.32,
                        -h * 0.187,
                        z * 0.19,
                        h * 1.51,
                        white,
                        4,
                        strength * 0.09,
                        -18,
                        hd=True,
                    )
        p.glow(5, -18, 586, 230, white, 5, strength * 0.59)
        for j in range(6):
            x = -490 + 172 * j + rng.uniform(-31, 26)
            for k in range(2):
                pts = bezier(
                    (x - 92, 18 + k * 9),
                    (x - 12, -17 - k * 3),
                    (x + 24, 13 + k * 4),
                    (x + 126, 8 + k * 5),
                    8,
                )
                taper(
                    p,
                    pts,
                    [0.11, 0.54, 1.3, 0.94, 0.46, 1.42, 2.72, 1.59, 0.14],
                    (white, 0.38 if not k else 0.24, True),
                    5,
                    hd=k == 1,
                )
    with plane_in(p, "deep snow", -221, x=85, y=y, drift=13.32, layer=19):
        g = p.group()
        p.move(a - 0.34, g, 13, 63.5, b - a + 0.46)
        with p.place(g=g, hd=True):
            for i in range(82):
                u = rng.uniform(-472, 498)
                v = -rng.uniform(32, 438)
                w = rng.uniform(0.31, 1.61)
                p.oval(u, v, w, w * 1.34, (white, 0.34, True), 2)
                if i % 6 == 0:
                    p.glow(u, v, w * 12, w * 11, tint, 2, 0.39)


def opening(p):
    from . import bay

    bay.overture(p)
    # A single shore stays in place while the sun goes into eclipse.
    with plane_in(p, "blue hour", -134, drift=0, layer=18):
        shade = p.group("eclipse | breath")
        p.alpha(0.01, shade, 0)
        p.alpha(3.11, shade, 0.62, 4.81)
        p.alpha(10.76, shade, 0.21, 4.27)
        mist(p, 0, -94, 1230, 342, ("0e1845", 0.66), 1, g=shade)
        mist(p, 0, 245, 1230, -397, ("0a1237", 0.46), 2, g=shade)


def pine_shore(p):
    """The channel opens behind the sail. Two shorelines break up the faceted hills."""
    rnd = Random(4257)
    with plane_in(p, "pine islands", -559, x=112, y=102, drift=5.15):
        for side in (-1, 1):
            top = [
                (side * x, y)
                for x, y in (
                    (103, -3),
                    (132, 4),
                    (168, 6),
                    (214, 21),
                    (238, 27),
                    (293, 24),
                    (340, 35),
                    (399, 58),
                    (478, 68),
                    (690, 42),
                )
            ]
            poly(p, [*top, (side * 690, -6), (side * 103, -6)], "092837", 1)
            for i, (a, b) in enumerate(zip(top[:-1], top[1:])):
                if i > 6:
                    break
                for k in range(3):
                    t = rnd.uniform(0.08, 0.92)
                    x = a[0] * (1 - t) + t * b[0]
                    y = a[1] * (1 - t) + t * b[1] - 1.6
                    h = rnd.uniform(8, 17) * (1 + i * 0.08)
                    p.rect(x, y + h * 0.38, 1.25, h * 0.83, "0a2635", 2, hd=True)
                    for j in range(1 + (k == 1)):
                        p.shape(
                            3628,
                            x + j,
                            y + h * (0.53 + 0.27 * j),
                            h * (0.77 - 0.2 * j),
                            h * (0.7 - 0.13 * j),
                            "0a2635",
                            3,
                            hd=True,
                        )
            taper(
                p,
                [(x, y + 0.2) for x, y in top],
                [0.3, 0.52, 1, 1.28, 0.64, 0.55, 1, 0.48, 0.48, 0.25],
                ("72b4a1", 0.42),
                4,
            )
            for k in range(12):
                x = rnd.uniform(155, 375) * side
                p.rect(x, rnd.uniform(1, 4.7), rnd.uniform(0.5, 2.3), 1, ("ffca8a", 0.8), 5, hd=True)


def ferry(p):
    from .river import lantern_ferry

    strata(p, 103, ("286572", "134058", "0c3041"), 43, high=108)
    pine_shore(p)
    air(p, "48788a", "c09470", 967, y=242)
    river(p, 103, "0a4252", "041325", "1e7977", "f9aa5f", 16, 125, width=78, floor=-550)
    with plane_in(p, "between hills", -566, x=57, y=109, drift=4):
        swallows(p, -31, 102, 87, -21, 7, 1.25, 675, "102c40", 9)
    lantern_ferry(p)


def bridge(p):
    from . import koi, w14_bridge

    air(p, "793f6a", "ffc092", 312, y=289)
    strata(p, 123, ("753f65", "522955"), 269, high=133)
    river(p, 123, "482657", "140e31", "844061", "ffdba2", 35, 86, width=209, floor=-571)
    with plane_in(p, "arched drum bridge", -463, x=97, y=123, drift=5.58, scale=1.46):
        w14_bridge.paint(Brush(p), "140f26 301836 642444 954059 a12c36 d97c4a ffd295 da9b86".split())
        p.glow(-6, 29, 224, 85, "f08441", 40, 0.41)
        for side in (-1, 1):
            p.shape(1888, side * 91, -8, 79, 37, ("9f4746", 0.53), 51)
        # Broken column reflections tie each spring of the bridge to the river.
        rng = Random(6157)
        for k in (-1, 1):
            with p.place(x=133 * k):
                for i in range(16):
                    t = i / 15
                    gem(
                        p,
                        rng.uniform(-17, 16),
                        -4 - t * 49,
                        rng.uniform(11, 46),
                        1 + t * 1.6,
                        ("d66455", 0.38 - 0.29 * t),
                        48,
                        hd=True,
                    )
                p.shape(1888, 0, -11, 58, 39, ("7c2742", 0.63), 46)
    koi.twin(p)


def ruins(p):
    from . import chime, w14_reef

    caustics(p, 26, "2398bb", "aaeada", 328, 160, 0.58)
    with plane_in(p, "long descent", -478, x=75, y=13, drift=5.4, scale=2.07):
        w14_reef.paint(Brush(p), "05152a 0b253b 0d384f 235b68 702d48 d27349 fdc47d 38958d".split())
        mist(p, 0, 7, 618, 81, "041932", 49)
        p.rect(0, -102, 660, 219, "041932", 50)
    chime.bronze_toll(p)


def medusa(p):
    from .breakers import bloom

    caustics(p, 173, "8065f6", "ffb0ea", 286, 135, 0.32)
    bloom(p)


def moon(p):
    from .seals import seal
    from .sanctuary import threshold

    threshold(p, False)
    seal(p, 0)


def sanctum(p):
    from . import openwater, shrine, manta

    caustics(p, 742, "217fb8", "bcecff", 273, 162, 0.55)
    openwater.inlet(p)
    shrine.torii(p)
    shrine.sunset(p)
    manta.passage(p)


def eruption(p):
    """A stream of fire falls through the clouds and runs down the island."""
    from . import w14_crater

    air(p, "42183c", "e85c55", 321, n=5, y=260)
    strata(p, 48, ("5b1c38", "33152e"), 424, high=152)
    river(p, 48, "55192d", "160922", "a33034", "ff9054", 50, 96, width=94, floor=-561)
    with plane_in(p, "volcanic island", -451, x=85, y=48, drift=4.52, scale=1.89):
        w14_crater.paint(Brush(p), "180d24 2d132d 561b38 8e2b40 be332e ff7228 ffd88b c96b59".split())
        p.glow(20, 92, 224, 134, "ff4c0e", 39, 0.32)
        p.glow(10, 3, 132, 72, "ff9d35", 39, 0.37)
        firelight = p.locked("embers | mouth", "ee6129")
        p.shape(1888, 21, 90, 111, 48, firelight, 43)
        for b in (96, 100, 104, 108):
            p.pulse(b, firelight, "ffb430", 1.32, up=0.027)
        rng = Random(555)
        for j in range(4):
            pts = bezier(
                (17 + j * 2, 92), (-22 + 12 * j, 127), (66 + j * 4, 119 - j * 3), (32 * j - 53, 181), 12
            )
            taper(p, pts, [2.57 + 0.9 * j, 0.1], ("ff7748", 0.18, True), 36, hd=j > 1)
        for j in range(6):
            g = p.group()
            p.move(93.75 + j * 0.4, g, -21 - 9 * j, 96, 17)
            with p.place(g=g, z=35, hd=j > 2):
                for k in range(12):
                    x = rng.uniform(-160, 205)
                    y = rng.uniform(-38, 121)
                    h = rng.uniform(0.79, 2.19)
                    p.oval(x, y, h * 0.4, h, "ffb063", 2, -31)
                    if k % 4 == 0:
                        p.glow(x, y, h * 8, h * 8, "ff772c", 4, 0.58)


def inferno(p):
    from . import palace

    strata(p, 42, ("ac4337", "642039", "411734"), 54, high=155)
    river(p, 37, "621a33", "210c28", "bd4429", "ffca6d", 127, 55, width=212, floor=-554)
    palace.furnace(p)


def whalesong(p):
    from . import pearl

    caustics(p, 200, "269da8", "c4f4dc", 304, 152, 0.43)
    pearl.whales(p)


def dawn(p):
    from .seals import seal
    from .sanctuary import threshold

    threshold(p, True)
    seal(p, 1)


def town(p):
    from . import w14_ports, release

    air(p, "875064", "f9ac85", 437, y=237)
    foothills(p)
    river(p, 57, "503453", "170f2a", "a1464c", "ffc984", 989, 153, width=159, floor=-569)
    with plane_in(p, "lantern town", -466, x=117, y=57, drift=5.53, scale=1.89):
        w14_ports.paint(Brush(p), "170e28 2a1730 54263c 8e4654 b54035 ffa644 ffe7a0 c77972".split())
        streets(p)
        p.glow(30, 19, 284, 62, "f69550", 45, 0.25)
        for x in (-98, -30, 46, 65, 83, 102, 135):
            p.glow(x, -5, 35, 22, "ff8532", 49, 0.34, hd=True)
    release.returning(p)


def flight(p):
    from . import bay, soaring

    bay.reprise(p)
    soaring.flight(p)


def compose(p):
    from . import seals
    from .curtains import wings

    p.shots = []
    p.section(seals.signals)
    pieces = (
        opening,
        ferry,
        bridge,
        ruins,
        medusa,
        moon,
        sanctum,
        eruption,
        inferno,
        whalesong,
        dawn,
        town,
        flight,
    )
    for key, artist in zip(p.sets, pieces, strict=True):
        with location(p, key):
            p.section(artist)
            if key in ("ruins", "bloom", "sanctum"):
                wings(p)


def foothills(p):
    """Three overlapping terraces look back toward the pass at the first seal."""
    from .nightwater import pine

    ridges = (
        (
            (-780, 27),
            (-485, 107),
            (-342, 115),
            (-276, 176),
            (-223, 137),
            (-174, 114),
            (-125, 87),
            (-57, 60),
            (6, 55),
            (79, 44),
            (154, 99),
            (194, 104),
            (235, 157),
            (266, 135),
            (339, 173),
            (410, 178),
            (780, 186),
        ),
        (
            (-780, 60),
            (-514, 93),
            (-330, 116),
            (-259, 99),
            (-203, 72),
            (-156, 86),
            (-131, 71),
            (-73, 51),
            (-36, 29),
            (22, 34),
            (76, 21),
            (131, 58),
            (142, 82),
            (158, 73),
            (197, 69),
            (217, 97),
            (279, 95),
            (380, 145),
            (780, 100),
        ),
        (
            (-780, 41),
            (-362, 97),
            (-310, 69),
            (-271, 71),
            (-215, 44),
            (-191, 46),
            (-168, 39),
            (-164, 27),
            (-117, 25),
            (-99, 16),
            (-74, 10),
            (-26, 8),
            (41, 0),
            (111, 19),
            (218, 30),
            (275, 73),
            (335, 79),
            (349, 68),
            (488, 149),
            (780, 20),
        ),
    )
    for i, pts in enumerate(ridges):
        with plane_in(p, "ridge " + str(i), -612 + i * 12, x=52, y=56, drift=1.55 + i * 1.66):
            c = ("895367", "69374f", "43243e")[i]
            poly(p, [(-790, -26), *pts, (790, -26)], c, 1)
            for j in (3, 4, 13, 14) if not i else (5, 6, 12, 15):
                x, y = pts[j]
                u, v = pts[j + 1]
                poly(
                    p,
                    [
                        (x, y),
                        (x * 0.18 + u * 0.82, y * 0.18 + v * 0.82),
                        (x + (u - x) * 0.11, y * 0.481),
                    ],
                    ("f4b27f", 0.069),
                    2,
                    hd=True,
                )
            if i == 2:
                for j, h in [(4, 21), (5, 15), (6, 12), (8, 9), (14, 13), (16, 18)]:
                    x, y = pts[j]
                    pine(p, x - 1, y - 1, h, 0.056, "422239", 3, hd=True)
            if i != 2:
                mist(p, 0, 42, 1575, 92, ("e29579", 0.17), 4)
                for x, y, w in ((-199, 80, 278), (243, 108, 132), (-117, 63, 153)):
                    gem(p, x + 22 * i, y - 24 * i, w, 3.8, ("fac49c", 0.13), 5, hd=True)


def streets(p):
    """Lantern walk, trees and an interrupted reflection below the hillside houses."""
    from .nightwater import pine

    for x, y, h in (
        (-97, 2, 9),
        (-58, 10, 10),
        (-23, 21, 6),
        (6, 24, 11),
        (34, 30, 18),
        (48, 37, 9),
        (68, 49, 11),
        (100, 47, 10),
        (126, 33, 15),
    ):
        pine(p, x, y - 1, h, -0.136, "21122b", 27, hd=True)
    for x, y in ((-57, 4), (-27, 10), (5, 18), (35, 27), (57, 33)):
        for k in range(5):
            p.rect(x + 1.44 * k, y + k * 0.72, 2.84, 0.47, "794052", 17, hd=True)
        p.rect(x, y + 4.5, 0.51, 8, "1e1423", 19, hd=True)
        p.rect(x, y + 6.46, 1.25, 1.79, "ffce83", 20, hd=True)
        p.glow(x, y + 7, 13, 12, "ec6628", 22, 0.55, hd=True)
    for x, y in ((-68, 13), (-17, 26), (85, 84)):
        for j in range(5):
            gem(
                p,
                x + math.sin(j + x),
                -5.74 - j**1.18 * 1.52,
                4.62 + 2.11 * math.cos(j),
                0.59,
                ("ff9d57", 0.45 - 0.07 * j),
                24,
                hd=True,
            )
