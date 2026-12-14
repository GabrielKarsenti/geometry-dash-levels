"""Paired currents for the first dual. Two mirror carp turn around a single pearl."""

from random import Random

from vectors import arc, bezier, gem, mirrored

from .art import plane, school
from .atelier import center, mist, path, pivot, poly, streak, taper
from .manta import stroke
from .motifs import GILT, GLINT, mon


def carp(p, copper):
    scale, skin, fin, rim, ink, mark = (
        ("be6147", "d87b56", "a34a4b", "ffd18c", "582639", "b63e32")
        if copper
        else ("3a89a0", "7cb8c8", "317490", "93f4ef", "143154", "155478")
    )
    # Flow of the back, the main fan, the inner fin and the far whisker.
    a = stroke((-54, 29), (-31, 78), (32, 80), (51, 39), (59, 22), (56, 3), (67, -2), n=7)
    far = stroke(
        (57, 11),
        (79, 19),
        (80, 6),
        (102, 13),
        (91, 7),
        (88, 2),
        (80, 2),
        (102, -3),
        (92, -23),
        (111, -24),
        (80, -31),
        (83, -6),
        (59, 3),
        n=4,
    )
    poly(p, far, fin, 1)
    path(p, far, 0.86, rim, 2)
    for j in range(6):
        pts = bezier((62, 6), (78 + j * 2, 15 - j * 3), (83 + j, 1 - 5 * j), (100 - j, 11 - 7 * j), 5)
        path(p, pts, 0.72, scale if j % 2 else rim, 3, hd=True)
    upper = stroke((-23, 53), (-19, 79), (0, 79), (8, 94), (-17, 88), (-27, 90), (-43, 56), n=6)
    poly(p, upper, fin, 2)
    path(p, upper, 0.92, rim, 3)
    torn = stroke(
        (-36, 44),
        (-21, 45),
        (-7, 31),
        (5, 38),
        (-2, 24),
        (-20, 19),
        (-31, 24),
        (-33, 29),
        (-37, 38),
        (-36, 44),
        n=3,
    )
    poly(p, torn, fin, 1)
    for j in range(4):
        streak(p, -32, 41, -12 + j * 4, 26 + j * 2, 0.81, rim, 3, hd=True)
    path(p, torn, 0.85, rim, 3)
    # Fine feelers at the mouth fold back in the flow.
    f = stroke((-54, 24), (-72, 9), (-79, 31), (-84, 16), n=7)
    path(p, f, 1.27, rim, 3, hd=True)
    p.dot(-84, 16, 2.3, rim, 3, hd=True)
    f = stroke((-50, 24), (-47, 12), (-62, 14), (-56, -2), n=6)
    path(p, f, 1.04, skin, 3)
    widths = [8, 25, 37, 41, 38, 31, 24, 19, 13, 10, 7.6, 6.7, 7.6, 7.5, 3.2]
    taper(p, a, widths, rim, 4)
    taper(p, a, [w * 0.93 for w in widths], skin, 5)
    taper(
        p,
        [(x + 0.19 * w, y + 0.09 * w) for (x, y), w in zip(a, widths)],
        [w * 0.53 for w in widths],
        scale,
        6,
    )
    p.oval(-46, 39, 26, 32, skin, 6, -33)
    p.oval(-46.5, 39, 22, 27, scale, 7, -33)
    p.oval(-49.5, 35, 21, 23, skin, 8, -33)
    p.oval(-43, 43, 18, 23, mark, 9, -25)
    p.oval(-17, 66, 24, 20, mark, 9, 6)
    p.oval(-3, 55, 20, 15, mark, 9, 4)
    p.oval(24, 67, 17, 14, mark, 9, -9)
    p.oval(52, 39, 12, 16, mark, 9, 34)
    for side in (-1, 1):
        x, y = -49 + side * 7.82, 35 - side * 4.68
        p.dot(x, y, 5.67, rim, 11)
        p.dot(x, y, 4.02, ink, 12)
        p.dot(x - 0.47, y + 0.63, 1.46, GLINT, 13)
    arc(p, -51, 29, 7, 213, 305, 1.13, ink, 13, n=4, hd=True)
    arc(p, -44, 46, 14.24, 5, 109, 0.94, rim, 13, n=6)
    # Two different scallop rows and a rake of iridescent gilt spots.
    rng = Random(344 if copper else 722)
    for j in range(14):
        angle = 127 - 7.2 * j
        a1, a2 = center(59.3 + rng.uniform(-4, 4), angle)
        b1, b2 = center(66 + rng.uniform(-2.8, 3), angle)
        p.oval(a1, a2, 2.37, rng.uniform(1.37, 3.66), rim, 13, angle, hd=True)
        if j % 2:
            gem(p, b1, b2, 4.2, 1.17, rim, 13, angle + 90, hd=True)
        if j % 3 == 0:
            arc(p, a1, a2, 3.18, angle - 201, angle - 65, 0.6, rim, 13, n=4, hd=True)
    dorsal = stroke((-34, 59), (-13, 68), (3, 76), (34, 57), (1, 66), (-10, 52), (-34, 59), n=6)
    poly(p, dorsal, fin, 14, hd=True)
    path(p, dorsal, 0.96, rim, 15)
    p.glow(-37, 38, 57, 71, "ff8533" if copper else "69c4e2", 16, 0.32, -43, hd=True)


def ripple(p, x, y, r, z, chrom, *, hd=None):
    # A pair of fine broken arcs. The GD quarter pieces aren't oriented
    # consistently with the vector mock-up, so engrave these explicitly.
    for a in (20,200):
        arc(p,x,y,r,a,a+134,max(.85,r*.019),chrom,z,n=9 if r>58 else 6,hd=hd)


def twin(p):
    with plane(
        p,
        "twin | two carp",
        26.3,
        42.38,
        34.9,
        cx=121,
        y=162,
        speed=15.83,
        z=-383,
        layer=16,
        fade=1.55,
        scale=1.06,
    ):
        p.glow(0, 0, 449, 420, "9158bf", 0, 0.41)
        p.dot(0, 0, 244, ("141f38", 0.67), 1)
        pivotid = pivot(p)
        rotor = p.group("twin | orbit")
        p.rotate(26.31, rotor, pivotid, 168, 8.57, ease=1)
        p.rotate(34.91, rotor, pivotid, 192, 7.32, ease=1)
        with p.place(g=rotor):
            # Opposite handed currents coil around a common point.
            for k in range(2):
                with mirrored(p, horizontal=bool(k), vertical=bool(k)):
                    with p.place(z=9):
                        carp(p, k == 0)
                    arc(p, 0, 0, 111, -24, 112, 1.2, "dda85e" if not k else "55cacc", 8, n=18)
                    arc(p, 0, 0, 106, -39, 64, 0.63, GILT, 7, n=14, hd=True)
                    for j in range(12):
                        u, v = center(116.3, 15 * j)
                        gem(
                            p,
                            u,
                            v,
                            5.1,
                            1.58,
                            "ba844f" if not k else "4476af",
                            8,
                            15 * j,
                            hd=j % 3 != 0,
                        )
        for j in range(3):
            x = p.group()
            s = 1 + j * 0.06
            ripple(p, 0, 0, 33 * s, 4, "476693", hd=bool(j))
            beat = 28.5 + j * 4
            p.alpha(25, x, 0)
            p.alpha(beat, x, 0.7, 0.27)
            p.scale(beat, x, pivotid, 2.62, 3.28, ease=3)
            p.alpha(beat + 0.3, x, 0, 2.84)
            with p.place(g=x):
                ripple(p, 0, 0, 61, 6, ("eeb66f", 0.49), hd=True)
        p.dot(0, 0, 22, "302649", 25)
        mon(p, 0, 0, 10, 27, dark=True)
        p.glow(0, 0, 65, 65, "ff7849", 35, 0.38)
        mist(p, 0, 109, 663, 484, ("121432", 0.53), 38)
    with plane(
        p, "twin | eddies", 26.64, 43, 34, cx=99, y=177, speed=29.32, z=-254, layer=18, fade=2.05
    ):
        for side in (-1, 1):
            with mirrored(p, horizontal=side < 0, vertical=side < 0):
                for j in range(6):
                    a = bezier(
                        (-581, 46 - 7 * j),
                        (-251, -147 + 6 * j),
                        (-144, 221 + 12 * j),
                        (339, 107 + j * 9),
                        13,
                    )
                    path(
                        p,
                        a,
                        1.71 if j == 0 else 0.67,
                        ("6396cc", 0.37) if side > 0 else ("df8e6e", 0.26),
                        1,
                        hd=j > 1,
                    )
                    if not j:
                        for k in (5, 8, 11):
                            streak(p, *a[k - 1], *a[k], 2.11, "74688b", 3, hd=True)
                school(
                    p,
                    -168,
                    -6,
                    6.8,
                    13,
                    "6e4968" if side < 0 else "355478",
                    3,
                    seed=451,
                    direction=-1,
                    hd=True,
                )
