"""The sunken torii. Glazed vermilion, lead roof, carved brass chrysanthemum and kintsugi."""

from random import Random

from vectors import arc, gem, tri

from .art import Ink, plane
from .atelier import center, mist, path, pivot, streak
from .manta import PEAK, S, stroke
from .motifs import GILT, GLINT, HONEY, braid, mon, paper, tassel


def pillars(p, d):
    r = Random(480)
    for side in (-1, 1):

        def pt(dx, dy, side=side):
            return 1088 + side * (151 + (dy - 78) * 0.109 + dx), dy

        def slab(l, r, top, bottom, c, z, **opt):
            d.fill([pt(l, top), pt(r, top), pt(r, bottom), pt(l, bottom)], c, z, **opt)

        def thin(h, w, t, c, z, side=side, **kw):
            d.box(*pt(0, h), w, t, c, z, -side * 5, **kw)

        slab(-24, 24, 74, 653, "16182a", 1)
        slab(-21, 21, 81, 571, "923633", 2)
        slab(10, 23, 83, 510, "522636", 3)
        slab(0, 9, 99, 521, "ae402e", 3)
        slab(-19, -8, 95, 540, "d3552f", 3)
        slab(-16, -13, 118, 512, "fc8142", 4, hd=True)
        slab(-22, -19, 113, 490, "ffbd65", 5)
        d.shine(*pt(-13, 248), 84, 434, "ff692b", 6, 0.43, side * 6)
        # Lacquer follows the grain, with small patches worn through to indigo.
        for j in range(7):
            x = r.uniform(-19, 20)
            y = r.uniform(104, 492)
            c = r.choice(["4b2532", "803536", "f58746", "57303c"])
            w = r.uniform(1.2, 4.3)
            d.slash(*pt(x, y), *pt(x + r.uniform(-4, 4), y + r.uniform(8, 64)), w, c, 7, hd=True)
            if j % 3 == 0:
                d.stud(*pt(x, y), w * 2.8, w * 3.6, c, 7, 32, hd=True)
        for h, w, t, c in [
            (87, 53, 28, "182031"),
            (89, 50, 15, "4b3540"),
            (91, 51, 4, "aa754c"),
            (99, 51, 4, "582f2d"),
            (101, 48, 2, "dfa263"),
            (499, 57, 17, "231d2a"),
            (49 * 10 + 2, 57, 3, "bd834d"),
            (515, 63, 30, "18304b"),
            (522, 67, 4, "b76c39"),
            (575, 79, 107, "16243b"),
            (531, 78, 12, "27334a"),
            (536, 79, 2, "f29955"),
        ]:
            thin(h, w, t, c, 8)
        d.box(*pt(-17, 574), 16, 104, "21324a", 9, side * 6, hd=True)
        d.box(*pt(-29, 575), 6, 104, "384357", 9, side * 6, hd=True)
        thin(542, 71, 2, "4b3e41", 10, hd=True)
        # Raised sun fittings, and winding flame inlay below.
        mon(p, *d.at(*pt(0, 88)), 10, 9, dark=True, small=True)
        for j in range(4):
            x, y = pt(-8 + 6 * (j % 2), 130 + 32 * j)
            d.thread(
                [(x - 8, y - 10), (x + 18, y - 14), (x - 13, y + 20), (x + 7, y + 21)],
                1.75,
                GILT,
                10,
                n=4,
                hd=True,
            )
            d.stud(x - 2, y + 4, 7, 12, HONEY, 11, -18, hd=True)
        x, y = pt(8, 200)
        d.thread(
            [(x, y), (x - 24 * side, y + 21), (x + 7 * side, y + 37), (x - 19 * side, y + 62)],
            1.7,
            GILT,
            11,
            n=6,
            hd=True,
        )
        d.shine(*pt(-18, 186), 47, 181, "ff9f34", 11, 0.41, side * 6)
        # The backs of the sunk posts go cold in water shadow.
        mist(p, *d.at(*pt(0, 444)), 86, 265, ("091a32", 0.88), 12, side * 6)
        mist(p, *d.at(*pt(0, 581)), 148, 198, ("0d2037", 0.95), 13, side * 6)


def gate(p):
    d = Ink(p)
    d.shine(1079, 174, 910, 815, "2877aa", -3, 0.29)
    beam = stroke((839, 144), (999, 141), (1189, 119), (1347, 110), n=3)
    d.pen(beam, [35, 35], "181a2a", -1)
    d.pen(beam, [28, 28], "833635", 0)
    d.ink([(x, y + 11) for x, y in beam], 2, "e57b45", 1)
    d.ink([(x, y + 7) for x, y in beam], 4, "52212d", 1)
    d.box(1088, 105, 33, 69, "772b32", 2)
    d.box(1088, 107, 28, 66, "c45334", 3)
    d.box(1088, 105, 3, 61, HONEY, 4)
    # Weathered kibana beams and short hanging ropes.
    pillars(p, d)
    left = stroke((794, 12), (933, 46), (1258, 18), (1384, -18), n=8)
    low = stroke((1343, 78), (1179, 96), (988, 106), (844, 107), n=6)
    d.fill(left + low, "151e32", 14)
    d.fill(
        [(833, 45), (1351, 15), (1346, 61), (1274, 70), (1178, 76), (1004, 87), (887, 91), (839, 89)],
        "6b3234",
        15,
    )
    d.ink([(838, 88), (932, 87), (1174, 74), (1347, 60)], 2.6, "cf703a", 16)
    d.fill([(833, 42), (1349, 15), (1347, 26), (1101, 48), (923, 60), (837, 60)], "4a2a37", 16)
    band = stroke((1368, 22), (1213, 60), (945, 61), (805, 48), n=8)
    d.fill(left + band, "172335", 17)
    d.ink(left, 3.6, "ffcf84", 18)
    d.ink(band, 2.5, "a87553", 18)
    d.ink([(793, 12), (800, 46), (815, 80), (834, 81)], 2.4, "836249", 18)
    d.ink([(1384, -17), (1377, 22), (1355, 52), (1348, 53)], 2.4, "836249", 18)
    # Gold threads in the three panels of the lintel.
    rng = Random(401)
    for a, b, u in [(866, 74, 91), (1198, 48, 115), (983, 61, 72), (845, 153, 60), (1282, 112, 54)]:
        for j in range(2):
            dx = a + j * u / 2
            d.thread(
                [(dx, b), (dx + u * 0.25, b - 29), (dx + u * 0.36, b + 18), (dx + u / 2, b - 3)],
                1.75,
                "c38953",
                18,
                n=5,
                hd=True,
            )
            d.stud(dx + u * 0.2, b, 12.2, 9.4, "d38949", 19, 20, hd=True)
        for j in range(6):
            x, y = a + rng.uniform(0, u), b + rng.uniform(-9, 7)
            d.slash(x, y, x + 6, y - 1, 2, "c6723c", 19, hd=True)
    for i in range(9):
        x = rng.uniform(822, 1342)
        y = 55 - (x - 822) * 0.066 + rng.uniform(-12, 16)
        d.stud(x, y, rng.uniform(5, 22), rng.uniform(1.6, 3.6), "412a36", 18, 6, hd=True)
    # One lit crest, with a twisted shimenawa and paper streamers.
    mon(p, *d.at(1088, 77), 27, 21, brass="e29549")
    d.shine(1088, 76, 178, 145, "ff902d", 28, 0.42)
    for side in (-1, 1):
        ax, ay = d.at(1088 + side * 148, 105 + side * -7)
        bx, by = d.at(1088 + side * 16, 106)
        braid(p, ax, ay, bx, by, 21, 17, 18, gold="e59143", steps=9, twist=True)
        braid(p, ax, ay, *d.at(1088 + 220 * side, 162 - side * 10), -4, 8, 18, gold="bd713a", steps=6)
        tx = 1088 + side * 119
        tassel(p, *d.at(tx, 120), 2.52, 21, hd=True)
        for k in (1, 2):
            paper(p, *d.at(1088 + side * (131 + 28 * k), 112 + 17 * k), 3.28, 20, col="c3874a", hd=True)
        d.shine(1088 + side * 88, 132, 174, 64, "ff8548", 25, 0.42, 12 * side, hd=True)
    d.shine(1048, 14, 613, 125, "ffa762", 31, 0.36)
    d.shine(1052, 5, 255, 77, "ffc98c", 32, 0.65)


def torii(p):
    with plane(
        p,
        "sanctum | red torii",
        79.3,
        101.24,
        PEAK,
        cx=1,
        y=144,
        speed=14.2,
        scale=S,
        z=-430,
        layer=21,
        fade=2.1,
    ):
        gate(p)


def gilded(p, x, y, s, z=0, *, fill=True):
    """Two bent strips of cloud cross the imprisoned sun."""
    with p.place(x, y, z=z, s=s):
        q = [
            (-51, -6),
            (-36, -5),
            (-32, -2),
            (-22, 0),
            (-19, 3),
            (-8, 3),
            (0, 1),
            (25, 1),
            (29, 4),
            (46, 4),
        ]
        for j in range(2):
            path(p, [(u, v + 2.75 * j) for u, v in q], 1.3, GLINT, j)
        if fill:
            for a, b, r in [(-27, 1, 5.9), (-19, 5, 7.6), (-13, 3, 3.8), (29, 4, 3.5)]:
                arc(p, a, b, r, 18, 177, 1.12, GLINT, 2, n=7, hd=True)
                arc(p, a, b, r * 0.56, 22, 168, 0.97, GLINT, 2, n=5, hd=True)


def splinter(p, j, angle, lo, hi, g):
    """A shard begins on the kintsugi seam, then falls into a different current."""
    rng = Random(161 + j)
    a = angle + rng.uniform(-8, 8)
    x, y = center(hi * 0.8, a)
    ax, ay = center(rng.uniform(90, 236), a)
    pivot_id = pivot(p, x, y)
    small = p.group()
    trigger = 95.88 + j % 3 * 0.042
    p.alpha(87, small, 0)
    p.alpha(trigger - 0.105, small, 1, 0.125)
    p.move(trigger, small, ax, ay, 3.18 + j % 5 * 0.34, ease=3)
    p.rotate(trigger, small, pivot_id, (-1) ** j * (52 + 12 * (j % 7)), 3.4, ease=3)
    p.alpha(97.16 + 0.13 * (j % 5), small, 0, 1.45)
    with p.place(x, y, z=37, g=small):
        a1 = center(43, a - 11)
        b1 = center(23, a + 92)
        c1 = center(28, a + 171)
        tri(p, a1, b1, c1, ("c0fff1", 0.55), 0)
        path(p, [a1, b1, c1], 2.45, GLINT, 1)
        streak(p, *a1, *c1, 2.35, HONEY, 1)
        gem(p, *a1, 6, 31, "ffeab4", 3, hd=True)
        p.glow(0, 0, 79, 92, "ffbd78", 2, 0.5, hd=True)


def heart(p):
    """Let the light travel through staggered cracks before releasing the disc."""
    cage = p.group("sanctum | glass skin")
    light = p.group("sanctum | returning sun")
    p.alpha(80.9, light, 0.11)
    p.alpha(84, light, 0.44, 2.5)
    p.alpha(87.2, light, 1, 2.69)
    p.alpha(94.1, light, 0.54, 1.45)
    p.alpha(95.54, light, 1, 0.46)
    p.alpha(97.45, light, 0, 2.24)
    p.alpha(95.97, cage, 0, 0.195)
    rng = Random(883)
    with p.place(g=light):
        for j, (d, a) in enumerate(
            (
                (564, 0.034),
                (416, 0.043),
                (342, 0.051),
                (291, 0.066),
                (216, 0.092),
                (176, 0.13),
                (144, 0.18),
            )
        ):
            p.dot(0, 0, d, ("ff6a16", a, True), 3, hd=j in (0, 2, 4))
        p.glow(0, 0, 816, 750, "fc6628", 0, 0.28)
        p.glow(0, 16, 554, 468, "ff631c", 1, 0.43)
        sunbeams = p.group()
        axis = pivot(p)
        p.rotate(80.71, sunbeams, axis, 12, 9.56)
        p.rotate(90.32, sunbeams, axis, -18, 8.23)
        with p.place(g=sunbeams):
            for j in range(0, 17, 2):
                length = rng.uniform(212, 458)
                a = 216 + j * 6.15 + rng.uniform(-1.7, 1.7)
                wide = rng.uniform(9, 56)
                x, y = center(0.48 * length, a)
                sx, sy = center(0.65 * length, a)
                mist(p, sx, sy, wide, length * 0.64, ("ff7f3a", 0.07, True), 2, a - 90, hd=bool(j % 3))
                p.glow(x, y, length, wide * 1.9, "ff5b27", 3, 0.105, a, hd=bool(j % 3 == 1))
        p.glow(0, 0, 278, 280, "ff6718", 3, 0.55)
        p.dot(0, 0, 135, "ff7b29", 5)
        p.dot(0, -6, 122, "ff9836", 6)
        p.dot(0, -13, 101, "ffab43", 7)
        p.dot(0, -22, 81, "ffd363", 7)
        p.glow(-5, -25, 206, 156, "ff892d", 7, 0.28)
        p.glow(6, -8, 126, 149, "ff8534", 8, 0.25)
        p.glow(7, -32, 224, 29, "fff8b6", 9, 0.59)
        gilded(p, 1, 3, 1, 9)
        gilded(p, -18, -20, 0.64, 9, fill=False)
        streak(p, -55, -14, 57, -14, 2, GLINT, 10)
        p.glow(-1, -27, 212, 67, "ff9453", 12, 0.45)
        p.glow(2, -19, 316, 263, "ff4b26", 13, 0.17)
        p.glow(-29, -19, 187, 202, "ff9a41", 14, 0.12)
    with p.place(g=cage):
        p.dot(0, 0, 232, ("ff985a", 0.055, True), 15)
        arc(p, 0, 0, 116.8, 0, 360, 2.6, "f7b571", 16, n=42)
        for a, b, c, w in [
            (34, 93, "ffce96", 3.2),
            (120, 159, "fee7c7", 3.7),
            (170, 212, "fb8c57", 3.3),
            (242, 298, "ffdfab", 4.1),
            (9, 22, "ffce96", 5.25),
        ]:
            arc(p, 0, 0, 116.6, a, b, w, c, 17, n=7)
            arc(p, 0, 0, 110, a + 3, b - 1, 1.1, c, 17, n=7, hd=True)
        for a, direction in [(46, -1), (131, 1), (283, 1)]:
            u, v = center(104, a)
            p.glow(u, v, 78, 52, "60cffd", 18, 0.53, a + 90, hd=True)
            p.oval(u, v, 39, 8, ("c1eeff", 0.35, True), 19, a + 90)
            gem(p, u, v, 28, 4.3, "fff0be", 19, a + 90)
            p.glow(u, v, 52, 36, "fffabf", 20, 0.4)
            for j in range(6):
                u, v = center(rng.uniform(87, 113), a + rng.uniform(-9, 10))
                streak(p, u, v, u + 5 * direction, v - 11, 2.2, "b0edff", 20, hd=True)
    for j in range(7):
        a = 360 * j / 7 + 12
        blow = p.group()
        p.alpha(80, blow, 0)
        p.alpha(86 + j % 4 + (0.45 if j % 2 else 0), blow, 1, 0.42)
        p.alpha(95.95, blow, 0, 0.19)
        with p.place(g=blow, z=23):
            prev = center(116, a)
            theta = a
            for k in range(rng.randint(5, 7)):
                theta += rng.uniform(-9, 9)
                nxt = center(104 - k * 12, theta)
                p.line(*prev, *nxt, 1.5 if k < 3 else 1.1, "ffdc99", 0, hd=k > 3)
                if k == 2 or k == 4:
                    p.glow(*nxt, 25, 29, "ffab56", 1, 0.6, hd=True)
                    p.dot(*nxt, 3.6, GLINT, 2)
                    side = center(104 - k * 9, theta + 16)
                    streak(p, *nxt, *side, 1.37, GLINT, 1, hd=True)
                prev = nxt
        splinter(p, j, a, 42, 122, blow)
    for j in range(0, 14, 2):
        u, v = center(124, j * 25.71 + 3.3)
        dust = p.group()
        p.alpha(84, dust, 0)
        p.alpha(95.48 + (j % 3) * 0.15, dust, 1, 0.18)
        p.alpha(96.5 + (j % 4) * 0.19, dust, 0, 1.54)
        p.move(95.92, dust, u * 1.3, v * 1.2, 2.8, ease=3)
        with p.place(u, v, g=dust, z=40, hd=True):
            gem(p, 0, 0, 7.15, 22, GLINT, 0, -j * 25.71)
            gem(p, -8, 15, 2.2, 9, "fcc687", 0, 22)
            p.glow(0, 0, 61, 100, "ff8d3a", 1, 0.39)
    # A short, local breath of warm light, never an opaque white flash.
    release = p.group("sanctum | fracture")
    p.alpha(79.75, release, 0)
    p.alpha(95.6, release, 0.68, 0.395)
    p.alpha(96, release, 0, 1.3)
    # The same release refracts across the guardian before it leaves.
    with p.place(z=198, g=light):
        p.oval(-31, -39, 206, 85, ("ff8239", 0.084, True), 1, 14)
        p.glow(0, -30, 287, 264, "ff9340", 2, 0.23)
    with p.place(z=57, g=release):
        p.glow(0, 0, 910, 860, "ffbc74", 0, 0.65)
        p.glow(0, 0, 1417, 137, "ffcb88", 1, 0.57)
        p.glow(0, 0, 508, 515, "ff9c35", 2, 0.63)
        gem(p, 0, 0, 1331, 13, "fff5b5", 3)


def sunset(p):
    with (
        plane(
            p,
            "sanctum | captured light",
            79.3,
            101.24,
            PEAK,
            cx=1,
            y=144,
            speed=14.2,
            scale=S,
            z=-394,
            layer=22,
            fade=2.1,
        ),
        p.place(*Ink(p).at(1088, 225)),
    ):
        heart(p)
        gilded_rays(p)


def gilded_rays(p):
    """Late, low-angled light comes through the opening in the glass."""
    live = p.group("sanctum | spill")
    p.alpha(75, live, 0)
    p.alpha(84.55, live, 0.65, 3.34)
    p.alpha(88.17, live, 1, 2.07)
    p.alpha(91.45, live, 0.77, 1.44)
    p.alpha(95.45, live, 1, 0.49)
    p.alpha(96.07, live, 0, 0.66)
    with p.place(g=live, z=33):
        p.glow(0, 9, 347, 331, "ff6122", 0, 0.57)
        p.glow(-18, -30, 539, 311, "ff8526", 1, 0.28)
        p.glow(0, -19, 241, 76, "ffbc52", 2, 0.68)
        for k in (-1, 1):
            for j in range(3):
                x = k * (123 + j * 8)
                p.glow(x, -47, 18, 356, "ffb148", 1, 0.48, -k * (6 + j * 0.47), hd=True)
        for j in range(7):
            a = 213 + 12 * j
            x, y = center(262, a)
            p.glow(x, y, 486, 24 if j % 2 else 51, "ff9826", 3, 0.24, a, hd=True)
            x1, y1 = center(31, a)
            x2, y2 = center(544, a)
            streak(p, x1, y1, x2, y2, 3.6, ("ffd480", 0.19, True), 4, hd=True)
