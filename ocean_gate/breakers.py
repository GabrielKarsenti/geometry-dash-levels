"""The current folds into a crest at the dash. Shallows turn blue behind it."""

import itertools
from random import Random

from vectors import bezier, gem, mirrored

from .art import bubbles, plane
from .atelier import mist, path, pivot, poly, streak, taper
from .islands import shoal
from .manta import stroke
from .motifs import mon
from .spindrift import foam as foam_tips


def roller(p, cold=True):
    base = "093253" if cold else "462239"
    middle = "125071" if cold else "843249"
    light = "267799" if cold else "b6564d"
    top = "62bfbf" if cold else "f2a25a"
    foam = "b9e7ce" if cold else "ffd992"
    # A double curl with an open eye and an arcing spine. Flecks are attached
    # to the front lip, never to individual inputs.
    edge = stroke(
        (-321, -124),
        (-222, -126),
        (-126, -71),
        (-93, 18),
        (-23, 214),
        (146, 87),
        (92, 31),
        (64, 66),
        (26, 33),
        (33, -32),
        (39, -91),
        (127, -113),
        (226, -72),
        n=8,
    )
    poly(p, [*edge, (277, -187), (-340, -193)], base, 0)
    for i in range(4):
        pts = stroke(
            (-326 + i * 37, -120 - i * 9),
            (-212 + i * 42, -100 - i * 7),
            (-133 + i * 26, -53),
            (-89 + i * 24, 18),
            (-29 + i * 14, 126 - i * 14),
            (91 - i * 24, 138 - i * 18),
            (100 - i * 19, 58 - i * 12),
            n=6,
        )
        taper(
            p,
            pts,
            [0.1, 6, 9, 11, 15, 16, 18, 15, 11, 7, 5, 3, 0.3],
            middle if i % 2 == 0 else light,
            1,
            hd=i > 1,
        )
        path(p, pts, 1.77, "85d0c2" if cold else "f58955", 2, hd=True)
    taper(
        p,
        edge[1:21],
        [4, 5, 6, 7, 8, 8, 10, 13, 14, 17, 19, 21, 22, 25, 24, 23, 21, 18, 6, 0.61],
        top,
        3,
    )
    path(p, edge[:19], 2.76, foam, 4)
    for j in range(5):
        pts = bezier(
            (-17 + j * 9, 66 - j * 6),
            (-74 + j * 10, -73),
            (-1 + j * 10, -173),
            (218 + j * 12, -86 + j * 6),
            8,
        )
        path(
            p,
            pts,
            2.33 if j % 2 else 1.36,
            light if j % 2 else "54849d" if cold else "bd593f",
            2,
            hd=j > 1,
        )
    rng = Random(775)
    for i, (x, y) in enumerate(edge[7:19]):
        s = rng.uniform(3, 7.6)
        p.dot(x, y, s * 1.56, foam, 5, hd=bool(i % 2))
        for _ in range(3):
            p.dot(
                x + rng.uniform(-11, 10), y + rng.uniform(2, 22), rng.uniform(1.16, 5), foam, 5, hd=True
            )
    # Foam fingers break off the crest into the play direction.
    for j, (x, y, r) in enumerate(
        [(93, 62, 1), (62, 61, 0.52), (80, 79, 0.72), (4, 119, 0.62), (-39, 75, 0.57), (-93, 22, 0.66)]
    ):
        with p.place(x, y, s=r, z=6, hd=j != 0):
            a = stroke((-16, -2), (-12, 21), (21, 14), (19, -1), (18, -12), (4, -8), (8, -15), n=5)
            taper(p, a, [7, 8, 9, 10, 10, 9, 8, 6, 5, 4, 2], foam, 0)
            p.dot(8, -14, 6.1, foam, 1)
            p.dot(19, -21, 4.52, foam, 1)
            p.glow(7, 3, 58, 58, "76eeff" if cold else "ff8d43", 2, 0.28)
    foam_tips(p, cold)
    p.glow(-36, 54, 342, 211, "38b6d1" if cold else "ff662c", 7, 0.31)
    p.glow(62, 82, 228, 99, "72e2f1" if cold else "ffaf4a", 7, 0.26, -19, hd=True)
    mist(p, -14, -44, 803, 441, ("0b1632", 0.63), 8)


def surge(p):
    with plane(
        p,
        "surf | flood crest",
        46.83,
        55.26,
        51.89,
        cx=102,
        y=128,
        speed=31,
        z=-385,
        layer=17,
        fade=1.43,
    ):
        crest = p.group("surf | breathing wave")
        distance = p.group("surf | breaking")
        # Hold the crest for a phrase. Its curl dips left as the school rises.
        p.move(44.67, crest, 0, -34, 1.81, ease=1)
        p.move(46.51, crest, 0, 74, 1.88, ease=3)
        p.move(48.42, crest, 0, -33, 3.83, ease=1)
        p.move(52.29, crest, 0, 12, 1.59, ease=1)
        p.move(53.92, crest, -40, -99, 5.98, ease=1)
        with p.place(g=crest):
            axis = pivot(p, -84, -103)
            p.scale(53.85, distance, axis, 0.826, 5.8, ease=1)
        with p.place(g=[crest, distance], s=0.89):
            roller(p)
    with plane(
        p,
        "surf | spray",
        46.88,
        58.97,
        50.87,
        cx=84,
        y=130,
        speed=25.3,
        z=-234,
        layer=20,
        fade=1.01,
        ld=True,
    ):
        rng = Random(8456)
        for j in range(7):
            seg = p.group()
            at = 47.72 + j * 1.73
            p.alpha(45, seg, 0)
            p.alpha(at, seg, 0.74, 0.43)
            p.move(at, seg, 46, 121, 4.27, ease=3)
            p.alpha(at + 1.98, seg, 0, 2.06)
            with p.place(j * 51 - 114, -29, g=seg):
                for k in range(9):
                    x, y = rng.uniform(-155, 122), rng.uniform(-76, 34)
                    d = rng.uniform(1, 4.21)
                    p.oval(x, y, d * 1.37, d, "62bfbf", 1, 25)
                    if k % 4 == 0:
                        p.glow(x, y, 16, 15, "67ffff", 2, 0.34)
        shoal(p, -178, 26, 195, 28, 76, "08415c", 2, h=13, rise=-48)
        shoal(p, 213, -46, 199, 26, 198, "164265", 2, h=12, rise=68)
    with plane(
        p, "surf | downstream", 47, 65.5, 56, cx=80, y=173, speed=11.2, z=-471, layer=15, fade=1.23
    ):
        for k in (-1, 1):
            with mirrored(p, vertical=k < 0, horizontal=k < 0):
                for j in range(5):
                    pts = stroke(
                        (-723, -44 - 5 * j),
                        (-275, -212 - j * 12),
                        (-17, 164 + j * 14),
                        (371, 85 + j * 4),
                        (464, 59 + j * 4),
                        (512, 86),
                        (624, 105 + j * 9),
                        n=8,
                    )
                    path(p, pts, 1.63 if j == 0 else 0.91, ("5cdad1", 0.32), 2, hd=j >= 2)
                    if j % 2 == 0:
                        for a, b in itertools.pairwise(pts[::2]):
                            streak(p, *a, *b, 2.52, ("87fff2", 0.37), 3, hd=True)
        for j in range(7):
            bubbles(p, -426 + j * 139, -136, 1.75, 361 + j, 5, 6, dx=-43, height=169)


def jelly(p, x, y, s, z, name, b, color="f4859c", small=False, *, hd=None):
    # Bell contracts and glides. A separate trigger rocks the two outer arms.
    g = p.group(name)
    rise = p.group(name + " | surfacing")
    # Start below the old curling lip, then drift up in separate eddies.
    p.move(
        51.18 + min(3, (b - 52) * 0.32), rise, -16 if x > 0 else 11, 78 if small else 93, 7.9, ease=1
    )
    p.move(62.23, rise, 32, 44, 5.71, ease=1)
    dy = 13 if not small else 18
    p.move(b, g, 0, dy, 1.48, ease=3)
    p.move(b + 1.51, g, 0, -dy, 2.89, ease=1)
    p.move(b + 4.45, g, 0, dy, 1.97, ease=3)
    p.move(b + 6.51, g, 1, -dy * 0.70, 2.18, ease=1)
    p.move(b + 8.91, g, -1, dy * 0.66, 1.42, ease=1)
    p.move(b + 10.51, g, 0, -dy * 0.91, 2.85, ease=1)
    p.move(b + 13.53, g, 0, dy, 1.53, ease=1)
    with p.place(x, y, s=s, z=z, g=[g, rise], hd=hd):
        p.glow(0, 0, 151, 123, color, 0, 0.39)
        n = 3 if small else 6
        for j in range(n):
            t = (j - (n - 1) / 2) / n
            d = (1.41 - abs(t) * 1.15 + (0, 0.2, -0.05)[j % 3]) * 72
            sway = (1 if j % 2 else -1) * (6.1 + abs(t) * 12)
            pts = stroke(
                (t * 45, 0),
                (t * 60, -d * 0.18),
                (t * 91 + sway, -d * 0.22),
                (t * 85 + sway * 0.48, -d * 0.415),
                (t * 79 - sway * 0.72, -d * 0.6),
                (t * 120 - sway * 0.23, -d * 0.82),
                (t * 131 + 9 + sway * 0.82, -d),
                n=5 if small else 10,
            )
            root = pivot(p, *pts[0])
            strand = p.group()
            # The current lags the thrust of the bell. Keep each root
            # pinned to a different pleat so there is no rigid pendulum.
            for offset in (0.16, 4.51, 8.98, 13.59):
                tm = b + offset + 0.063 * j
                if tm >= 65.76:
                    break
                turn = 4.4 + 6.7 * t + (2.0 if j % 2 else 0.0)
                p.rotate(tm, strand, root, turn, 1.22, ease=1)
                p.rotate(tm + 1.26, strand, root, -turn, 2.7, ease=1)
            with p.place(g=strand):
                tints = (color, "79bad1", "9c79bc") if not small else (color, color, "bc8aba")
                width = 1.3 if small else (1.24 if j % 2 else 0.93)
                taper(
                    p,
                    pts,
                    [width * (1.6 - 1.51 * (i / (len(pts) - 1)) ** 1.26) for i in range(len(pts))],
                    (tints[j % 3], 0.72),
                    0,
                    hd=bool(j % 2) or p.high,
                )
                if (j == 1 or j == n - 2) and not small:
                    taper(
                        p,
                        [(x - 0.84, y) for x, y in pts[:14]],
                        [
                            6.8,
                            5.1,
                            3.96,
                            4.63,
                            3.52,
                            3.82,
                            2.74,
                            3.3,
                            1.95,
                            2.3,
                            1.54,
                            1.18,
                            0.92,
                            0.26,
                        ],
                        ("a693ce", 0.38),
                        1,
                        hd=True,
                    )
                if j % 2:
                    for i in range(1, len(pts) - 1, 3):
                        p.dot(*pts[i], 2.44 - 2.1 * i / len(pts), (color, 0.74), 1, hd=True)
                if j % 3 == 0 and not small:
                    path(p, [(a + 0.6, d - 1.4) for a, d in pts[:-2]], 0.69, "ecb5fb", 1, hd=True)
                    p.glow(*pts[3], 13, 18, "dc56fc", 2, 0.43, hd=True)
        shell = p.group()
        axis = pivot(p)
        flash = p.group()
        p.alpha(46, flash, 0)
        for hold in (b, b + 4.45, b + 8.9, b + 13.45):
            if hold > 65.75:
                break
            p.scale(hold, shell, axis, 0.868, 0.73, ease=1)
            p.scale(hold + 0.78, shell, axis, 1 / 0.868, 2.65, ease=1)
            p.alpha(hold - 0.3, flash, 1, 0.53)
            p.alpha(hold + 0.28, flash, 0.06, 2.37)
        with p.place(g=shell):
            # The weight of the crown is borne by two curving ribs.
            bell = bezier((-31, 0), (-31, 31), (31, 31), (31, 0), n=13 if small else 24)
            poly(p, bell, ("402963", 0.89), 3)
            path(p, bell, 1.6, color, 4)
            p.oval(0, 6, 57, 14, ("c689a1", 0.35), 4, hd=True)
            for k in (-1, 1):
                path(
                    p,
                    bezier((0, 23), (k * 17, 23), (k * 15, 10), (k * 19, 1), 5),
                    1.15,
                    "c689a1",
                    4,
                    hd=True,
                )
                gem(p, k * 28, 0, 4.5, 15, color, 3)
            p.oval(0, 0.4, 62, 9, "372941", 5)
            p.oval(0, -0.63, 56, 5, color, 6)
            p.shape(1888, 0, 10, 64, 24, (color, 0.41), 6, hd=True)
            for j in range(7):
                x = (j - 3) * 7.56
                p.oval(x, -2.4, 7.76, 9.43 - j % 2 * 3, color, 7, hd=True)
            p.glow(0, 4, 82, 89, color, 7, 0.55)
            p.glow(0, -1, 77, 18, "ffe4a6", 8, 0.38)
            for j in range(5):
                p.dot((j - 2) * 7, 9 + 3 * (j % 2), 1.87, "ffe9bd", 8, hd=True)
            if not small:
                mon(p, 0, 8, 4, 9, dark=True, small=True)

            with p.place(g=flash, z=14):
                p.glow(0, 7, 143, 110, "f36aac", 0, 0.47)
                p.glow(0, 3, 82, 27, "ffbe8d", 0, 0.46)
                path(p, bell, 1.57, "ffcdaf", 1)
                for sign in (-1, 1):
                    segment = bezier((0, 22), (12 * sign, 22), (23 * sign, 17), (26 * sign, 6), n=6)
                    taper(p, segment, [0.35, 0.72, 1.42, 1.59, 2, 1.91, 0.28], "ffd3ab", 2, hd=True)
                for q in range(5):
                    p.dot(q * 7 - 14, 7.4 - 0.42 * (q - 2) ** 2, 1.78, "ffdfaa", 1, hd=True)
            # Thin curved radial filaments below the cap.
            for q in (-2, -1, 1, 2):
                seg = bezier((0, 22), (q * 7, 22), (q * 3, 12), (q * 6, 3), n=5)
                path(p, seg, 0.72, "c189c3", 5, hd=True)
                p.dot(*seg[-1], 2.12, "ffb7b2", 7, hd=True)


def bloom(p):
    with plane(
        p,
        "jellies | first bloom",
        54.96,
        65.49,
        56,
        cx=122,
        y=96,
        speed=13.86,
        z=-424,
        layer=16,
        fade=1.97,
    ):
        for j, (x, y, s) in enumerate(
            [
                (-238, 34, 0.87),
                (-82, 109, 0.62),
                (64, 58, 2.18),
                (228, 109, 0.81),
                (311, 38, 1.12),
            ]
        ):
            jelly(
                p,
                x,
                y,
                s,
                1,
                "jellies | bell " + str(j),
                45.34 + 0.89 * j,
                color="b56edc" if j % 2 else "53cbc9",
                small=s < 1.05,
                hd=s < 0.72,
            )
        mist(p, 0, -58, 1149, 418, ("061535", 0.56), 28)
        mist(p, 0, 167, 997, -256, ("121d42", 0.26), 29)
