"""After the red palace, a cold interval. The song carries a whale and its calf upward."""

from math import sin
from random import Random

from vectors import arc, bezier, gem

from .art import bubbles, coral, kelp, plane, school
from .atelier import mist, path, pivot, poly, streak, taper
from .manta import stroke
from .motifs import GLINT


def whale(p, adult):
    back = "255071" if adult else "204568"
    mid = "3b7190" if adult else "2a567d"
    belly = "9fb8b7" if adult else "7aa1ae"
    glow = "a9e7dc" if adult else "87cae1"
    ink = "142d50"
    # Rounded left-hand rostrum, long tapered peduncle and the small dorsal.
    brow = stroke(
        (-179, 21),
        (-171, 41),
        (-118, 53),
        (-66, 54),
        (-3, 57),
        (63, 8),
        (94, -1),
        (133, -13),
        (158, 7),
        (172, 29),
        n=8,
    )
    bottom = stroke(
        (180, 20),
        (162, -8),
        (155, -26),
        (100, -23),
        (31, -28),
        (-16, -48),
        (-87, -34),
        (-115, -28),
        (-161, -17),
        (-179, 12),
        n=7,
    )
    poly(p, brow + bottom, back, 2)
    poly(p, stroke((8, 34), (41, 21), (51, 19), (58, 32), (55, 14), (68, 11), (79, 8), n=4), back, 2)
    poly(
        p,
        stroke((-25, -10), (14, -25), (-5, -57), (-29, -73), (-16, -41), (-58, -52), (-70, -17), n=5),
        ink,
        1,
    )
    # The flukes roll about the narrowest point of the tail. There is
    # enough overlap with the peduncle to keep the joint watertight.
    joint = pivot(p, 154, 1)
    fluke = p.group("pearl | fluke " + ("mother" if adult else "calf"))
    at = 126.58 if adult else 127.23
    for j, ang in enumerate((-7.5, 16, -17, 16, -15, 16, -16, 12)):
        p.rotate(at + j * 2.18, fluke, joint, ang, 2.16, ease=1)
    with p.place(g=fluke):
        # Two flukes crest in silhouette.
        tail = stroke(
            (150, 1),
            (194, 45),
            (158, 61),
            (190, 92),
            (183, 70),
            (205, 72),
            (201, 37),
            (212, 53),
            (233, 52),
            (241, 72),
            (239, 37),
            (214, 27),
            (181, 18),
            (163, 7),
            (166, -9),
            (142, -12),
            n=5,
        )
        poly(p, tail, back, 3)
        path(p, tail[1:12], 1.33, mid, 4)
        path(p, tail[12:22], 1.45, glow, 4, hd=True)
        streak(p, 202, 38, 175, 17, 2.43, glow, 4, hd=True)
        taper(p, stroke((189, 84), (186, 65), (200, 49), (184, 32), n=5), [0.4, 6], mid, 5, hd=True)
        p.glow(184, 61, 61, 81, "76ffec", 5, 0.21, hd=True)
        path(p, tail[1:8], 0.98, "7fc7ca", 6, hd=True)
        for ix in (5, 6, 7, 8, 13, 14, 15):
            a, b = tail[ix]
            streak(p, a, b, 176, 21, 1.22, "4c97a8", 6, hd=True)
    # Ventral wash with pale pleats.
    jaw = stroke(
        (-179, 20),
        (-162, 8),
        (-123, 21),
        (-99, 7),
        (-64, -13),
        (-20, -16),
        (49, -12),
        (110, -10),
        (135, -30),
        (171, 12),
        n=6,
    )
    poly(p, jaw + bottom[2:], belly, 3)
    path(p, bottom, 1.35, glow, 4)
    path(p, jaw, 2, ink, 4)
    taper(
        p,
        stroke((-169, 27), (-79, 77), (19, 23), (77, 6), n=9),
        [1, 4, 8, 10, 13, 12, 8, 6, 4, 0.32],
        mid,
        5,
    )
    taper(p, stroke((-156, 26), (-86, 49), (-41, 36), (55, -5), n=9), [0.1, 6], "346086", 5, hd=True)
    path(p, brow, 1.47, glow, 5)
    for j in range(6):
        pts = bezier(
            (-174 + j * 8, 13 - j * 1.37),
            (-119, -4 - j * 7),
            (-118 + j * 11, 18 - j * 11),
            (-68 + j * 4, -16 - j * 3.6),
            9,
        )
        path(p, pts, 0.84, "537794", 5, hd=(j % 2 != 0 or not adult))
    # A long white flipper rolls under the body, with scalloped tubercles.
    appendage = p.group()
    if adult:
        axis = pivot(p, -64, -5)
        p.rotate(128.41, appendage, axis, 14, 3.1, ease=1)
        p.rotate(131.55, appendage, axis, -21, 4.6, ease=1)
        p.rotate(136.17, appendage, axis, 16, 4.4, ease=1)
    else:
        axis = pivot(p, -64, -5)
        p.rotate(128.23, appendage, axis, -12, 2.8, ease=1)
        p.rotate(131.05, appendage, axis, 21, 3.32, ease=1)
        p.rotate(134.39, appendage, axis, -27, 2.88, ease=1)
        p.rotate(137.35, appendage, axis, 33, 3.76, ease=1)
    with p.place(g=appendage, z=6):
        fin = stroke((-74, -6), (-27, -10), (-14, -63), (42, -74), (3, -87), (-48, -51), (-74, -6), n=8)
        poly(p, fin, glow, 0)
        inner = stroke(
            (-74, -6), (-34, -12), (-13, -66), (39, -74), (1, -78), (-48, -42), (-74, -6), n=7
        )
        poly(p, inner, mid, 1)
        for j in range(2):
            q = stroke((-69, -11), (-47, -31 - j * 6), (-14, -71 + j * 4), (26, -72), n=6)
            path(p, q, 1, belly, 2, hd=True)
        for a, b in fin[9:15]:
            p.dot(a, b, 2.19, glow, 3, hd=True)
    p.oval(-99, 9, 11.83, 6.63, ink, 10, -12)
    p.dot(-99, 9, 5.16, "e8ac66", 11)
    p.dot(-98.83, 9.2, 3.65, ink, 12)
    p.dot(-99.8, 10.1, 1.5, GLINT, 13, hd=True)
    p.glow(-100, 10, 21, 19, "ffb140", 14, 0.34, hd=True)
    rng = Random(150)
    for j in range(38 if adult else 11):
        x = rng.uniform(-141, 69)
        y = 23 - 0.22 * x - 0.00169 * x * x + rng.uniform(-9, 8)
        p.oval(x, y, rng.uniform(0.89, 3.1), rng.uniform(0.6, 1.68), glow, 8, 10, hd=True)
    # Gold seam recalls the manta without giving the calf identical markings.
    if adult:
        for x, y, r in [(-116, 32, 11), (-33, 19, 7.7), (11, 16, 9.5), (76, -6, 5.8)]:
            arc(p, x, y, r, -24, 158, 1.1, "d5ae71", 9, n=7, hd=True)
            arc(p, x, y, r * 0.72, 38, 204, 0.71, "d5ae71", 9, n=6, hd=True)
            gem(p, x + r, y, 1.6, 4.3, GLINT, 10, hd=True)
        p.glow(-24, 26, 221, 74, "1fa99e", 13, 0.21, -14, hd=True)
        p.glow(-75, 49, 124, 14, "5bb6e1", 14, 0.41, hd=True)
    p.glow(97, -7, 183, 54, "52b9d2", 13, 0.28, hd=True)
    # A chain of refracted light travels down the back in the opposite
    # direction to the swim. Each narrow band is clipped to the brow.
    for j in range(6):
        section = brow[2 + j * 3 : 7 + j * 3]
        if len(section) < 2:
            continue
        g = p.group()
        p.alpha(123, g, 0)
        for t in (127.84, 132.05, 136.12) if adult else (130.29, 134.35, 138.31):
            mark = t + 0.38 * j
            p.alpha(mark, g, 0.95, 0.46)
            p.alpha(mark + 0.5, g, 0, 1.48)
        with p.place(g=g, z=15):
            a, b = section[1]
            p.glow(a, b, 117, 67, "19cbdc", 0, 0.68)
            p.glow(a, b - 1, 83, 17, "adfed9", 1, 0.59)
            path(p, section, 1.62, "c0ffe9", 2)
            for k, (x, y) in enumerate(section[:-1]):
                p.dot(x, y - 4 - k % 2 * 1.87, 1.74, "d7fff8", 3, hd=True)
                p.dot(x - 4, y - 10 - k % 3, 1.19, "c2f8c5", 3, hd=True)
                taper(
                    p,
                    bezier((x + 1, y - 0.6), (x + 3, y - 6), (x - 9, y - 7), (x - 5, y - 14), n=4),
                    [1.83, 0.2],
                    ("62ebe5", 0.49, True),
                    1,
                    hd=True,
                )
    if not adult:
        p.glow(0, 6, 479, 216, "17b8d4", 4, 0.42)
        p.glow(-89, 9, 122, 104, "8affeb", 6, 0.38)
        p.glow(-99, 7, 21, 15, "fbb959", 19, 0.57)


def whales(p):
    with plane(
        p,
        "pearl | cetaceans",
        126.2,
        144.66,
        135.2,
        cx=132,
        y=173,
        speed=20.1,
        z=-344,
        layer=19,
        fade=1.73,
    ):
        wake(p)
        school(p, 76, 14, 11, 23, "2d5985", 0, seed=421, direction=-1)
        school(p, -128, 63, 6.1, 24, "2c6880", 0, seed=210, direction=-1)
        g = p.group()
        p.move(126.65, g, 0, 38, 5.62, ease=1)
        p.move(132.4, g, 0, -33, 4.06, ease=1)
        p.move(136.51, g, 0, 56, 6.03, ease=1)
        with p.place(g=g):
            whale(p, True)
        h = p.group()
        p.move(128, h, 0, 29, 6.92, ease=1)
        p.move(135, h, 0, -18, 3.67, ease=1)
        p.move(127, h, -38, 0, 6.17, ease=1)
        p.move(133.25, h, 38, 0, 8.53, ease=1)
        with p.place(99, -90, z=16, s=0.479, g=h):
            whale(p, False)
        for i in range(4):
            bubbles(p, -120 + i * 10, 18, 3.66 - i * 0.34, 128 + i, 14, 32, dx=51, height=120)
        mist(p, 0, -76, 1419, 577, ("101c43", 0.22), 34)
        p.glow(12, 26, 461, 226, "1e70ac", 35, 0.19)
    with plane(
        p, "pearl | seabed", 125.83, 145.4, 135, cx=102, y=26, speed=10.2, z=-433, layer=14, fade=2
    ):
        # A cold light on the sheer rock behind the pair. The calf swims
        # through the negative space between two banks of kelp.
        for n in range(2):
            rng=Random(881+n)
            pts=[]
            heights=[]
            for j in range(-13,14):
                u=j*49+rng.random()*28
                h=11+52*abs(sin(u*.0097+.51*n))**3
                h=h * (.27+.73*min(1,abs(u)/163)) + rng.uniform(-14,11)-35*n
                heights.append((u,h))
                pts.extend([(u-6,h-8),(u,h),(u+9,h-rng.random()*3)])
            poly(p,[(-742,-359),*pts,(712,-359)],p.lights["ink" if n else "range"],n*3)
            for j,(x,h) in enumerate(heights):
                if abs(x)<72:continue
                if j%5==0:
                    coral(p,x,h-3,32,"293f6c","5086a3",1+n*3,j,n=5,hd=True)
                elif j%3==1:
                    kelp(p,x,h-1,26+10*n,p.lights["ink"],"368282",1+n*3,seed=412+j)
                if j%2:
                    p.glow(x,h,58,28,"167baa",1,.25,hd=True)
            taper(p,pts,[.76,.52],("2d7083",.38),1+n*3,hd=True)
        p.glow(71, 94, 733, 356, "2386cd", 6, 0.24)
        mist(p, 0, -37, 1395, 187, ("10122b", 0.75), 7)
    with plane(
        p,
        "pearl | flotsam",
        129.22,
        142.7,
        136,
        cx=90,
        y=0,
        speed=23,
        z=-199,
        layer=19,
        fade=2.02,
        ld=True,
    ):
        r = Random(762)
        for i in range(17):
            x = -617 + i * 76
            g = p.group()
            p.move(129.3 + i * 0.24, g, 0, 124, 8.28)
            with p.place(g=g):
                bubbles(p, x, -9, 2.8, r.randint(0, 618), 8, 0, dx=13, height=135)
                if i % 2:
                    y = r.uniform(-15, 173)
                    p.dot(x, y, 4.72, ("81efe9", 0.68), 2)
                    p.dot(x - 0.7, y + 0.71, 2.35, "e1fff0", 3)
                    p.glow(x, y, 31, 27, "2bc7e5", 4, 0.57)


def wake(p):
    from .islands import shoal

    # Three schools wheel away from the fluke stroke, their upper edges
    # catching the columns of light above the arches.
    for j in range(3):
        glide = p.group()
        p.move(126.51, glide, -168 + j * 28, 35 - j * 39, 16.5, ease=1)
        with p.place(101 + j * 89, -58 + j * 83, z=-7, g=glide):
            c = ("54e9cf", 0.32, True) if j != 1 else ("8cbfc9", 0.32, True)
            pts = stroke(
                (-402, -26),
                (-192, 13),
                (-184, -81),
                (-36, -45),
                (74, -20),
                (195, 54),
                (293, 48),
                (378, 39),
                (464, 117),
                (537, 60),
                n=9,
            )
            p.glow(118, 16, 433, 122, "14b3c6", 1, 0.29, 24)
            taper(p, pts, [0.24, 3.02], c, 1, hd=True)
            for q in (0, 1, 2):
                section = pts[5 + q * 6 : 14 + q * 6]
                for k, (x, y) in enumerate(section):
                    p.dot(x, y + 1.9 * (k % 3), 1.74, c, 2, hd=True)
            shoal(p, 101, 5, 382, 46, 1131 + j, c, 3, h=16, rise=118, scale=1.08, direction=-1)
            shoal(p, -208, -28, 191, 27, 1276 + j, c, 4, h=16, rise=-47, scale=0.82, direction=-1)
