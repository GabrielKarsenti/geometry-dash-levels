"""The last lift, in the existing 12-degree dash.

The lower lip of the saddle, the two folding fins, a turning wing and a
gold seam all meet under the player's real ship. The bay stops with the
last gate. Every movement starts before the last original object.
"""

from random import Random

from canvas import T
from layout import X
from layout_sunset import CATCH, HORIZON
from vectors import bezier

from .atelier import path, pivot, poly, streak, taper
from .brocade import engrave, wake
from .manta import stroke

NAVY = "191832"
INDIGO = "24234b"
BLUE = "35406a"
RUSSET = "934356"
AMBER = "ff9a45"
SILK = "ffe3a1"
IVORY = "fff6ca"


def feather(p, points, radii, tint, z, **kw):
    curve = bezier(*points, n=7)
    taper(p, curve, radii, tint, z, **kw)
    return curve


def tail(p):
    # Hinge at the narrowed base so the body never detaches from its tail.
    aft = p.group("flight | ribbon tail")
    mount = pivot(p, -48, -34)
    p.rotate(183.67, aft, mount, -10, 1.57, ease=1)
    p.rotate(185.28, aft, mount, 23, 1.18, ease=1)
    p.rotate(186.5, aft, mount, -28, 1.86, ease=1)
    with p.place(g=aft):
        a = stroke(
            (-44, -33), (-92, -41), (-116, -86), (-177, -76), (-224, -68), (-259, -44), (-309, -66), n=8
        )
        taper(p, a, [13, 11, 9, 8, 7, 6, 5, 4.5, 3.8, 3.3, 3.1, 2.9, 2.7, 2.4, 2, 1.4, 0.13], NAVY, 0)
        path(p, [(x, y + min(2.45, (1 - j / 16) * 2.75)) for j, (x, y) in enumerate(a)], 0.84, AMBER, 2)
        feather(p, [(-81, -49), (-99, -53), (-134, -68), (-189, -37)], [5.8, 0.12], BLUE, 1, hd=True)
        streak(p, -90, -52, -159, -49, 1.3, SILK, 3, hd=True)


def wings(p):
    # The far pectoral lifts first, followed by the long, closer fin.
    for far in (True, False):
        fin = p.group("flight | " + ("far" if far else "near") + " wing")
        post = pivot(p, -17, -31)
        sign = 1 if far else -1
        for b, turn, t in [
            (183.2, sign * 19, 1.47),
            (184.7, -sign * 41, 1.35),
            (186.1, sign * 25, 1.74),
        ]:
            p.rotate(b, fin, post, turn, t, ease=1)
        with p.place(g=fin, z=3 if far else 18):
            if far:
                sweep = stroke(
                    (-46, -32),
                    (-79, -12),
                    (-120, 77),
                    (-162, 59),
                    (-115, 96),
                    (-90, 11),
                    (-6, -16),
                    (6, -26),
                    (13, -44),
                    (-46, -32),
                    n=8,
                )
                edge = bezier((-162, 59), (-115, 96), (-90, 11), (-6, -16), 11)
                tint = stroke(
                    (-137, 65), (-92, 44), (-94, 18), (-37, -12), (-68, -7), (-88, 32), (-137, 65), n=6
                )
            else:
                sweep = stroke(
                    (-56, -34),
                    (-96, -43),
                    (-124, -147),
                    (-170, -115),
                    (-129, -169),
                    (-65, -73),
                    (-12, -51),
                    (6, -47),
                    (16, -25),
                    (25, -20),
                    (-11, -12),
                    (-36, -33),
                    (-56, -34),
                    n=8,
                )
                edge = stroke(
                    (-170, -115),
                    (-129, -169),
                    (-65, -73),
                    (-12, -51),
                    (6, -47),
                    (16, -25),
                    (25, -20),
                    n=8,
                )
                tint = stroke(
                    (-138, -124),
                    (-110, -98),
                    (-70, -80),
                    (-52, -63),
                    (-71, -88),
                    (-119, -116),
                    (-138, -124),
                    n=5,
                )
            poly(p, sweep, INDIGO if far else BLUE, 0)
            poly(p, tint, "47547a" if far else "6a4b67", 1, hd=True)
            path(p, sweep, 1.28, "f2a85e", 2)
            path(p, edge, 1.87, IVORY, 3)
            engrave(p, sweep, far)
            # Spots turn with the wing. Light follows the actual leading edge.
            rng = Random(727 if far else 327)
            for k in range(13):
                t = 0.21 + 0.65 * k / 13
                a = int(t * (len(edge) - 1))
                x, y = edge[a]
                u, v = edge[a + 1]
                d = rng.uniform(1.21, 3.07)
                x, y = x + (u - x) * rng.random() - 4, y + (v - y) * 0.44 - 4 * sign
                p.oval(x, y, d * 1.21, d, SILK, 4, 16 * sign, hd=k % 3 != 1)
                if not k % 4:
                    p.glow(x, y, 18, 15, "ff8a44", 5, 0.41, hd=True)
            if far:
                p.glow(-78, 12, 105, 39, "ff7338", 6, 0.24, -36, hd=True)
            else:
                p.glow(-51, -75, 141, 48, "ff8732", 6, 0.43, 35, hd=True)


def body(p):
    mantle = stroke(
        (-82, -41),
        (-55, -32),
        (-36, -17),
        (-10, -16),
        (17, -17),
        (23, 0),
        (61, 0),
        (94, 1),
        (80, -20),
        (59, -29),
        (7, -55),
        (-24, -43),
        (-82, -41),
        n=8,
    )
    belly = stroke(
        (-70, -40),
        (-15, -34),
        (10, -17),
        (69, -11),
        (81, -18),
        (58, -34),
        (18, -42),
        (-12, -50),
        (-41, -42),
        (-70, -40),
        n=7,
    )
    edge = stroke((-65, -40), (-12, -42), (43, -53), (77, -16), n=11)
    poly(p, mantle, NAVY, 11)
    poly(p, belly, "c26c62", 12)
    path(p, mantle, 1.65, "ffc36e", 13)
    feather(
        p,
        [(-50, -40), (6, -46), (43, -40), (79, -11)],
        [0.43, 8.2, 9, 10.2, 11, 10.3, 8.4, 1.13],
        "ffbb72",
        14,
    )
    path(p, edge, 1.6, IVORY, 15)
    p.glow(14, -37, 155, 38, "ff823a", 16, 0.71, 11)
    p.glow(28, -34, 72, 18, "ffe599", 17, 0.64, 17)
    # The two little cephalic lobes echo the guardian at the mid-level torii.
    for j in (0, 1):
        x = 58 + j * 17
        y = -12 + j * 3
        f = stroke(
            (x - 4, y - 6),
            (x + 13, y - 4),
            (x + 40, y + 25),
            (x + 20, y + 31),
            (x + 11, y + 34),
            (x + 8, y + 27),
            (x + 13, y + 26),
            n=6,
        )
        taper(
            p,
            f,
            [9, 10, 10, 10, 8, 7, 6, 5, 4.2, 4, 3, 2.2, 0.35],
            "bf6873" if not j else "f4aa80",
            18 + j,
        )
        path(p, [(x1 + 1.4, y1 - 1.8) for x1, y1 in f[:8]], 1.12, SILK, 20)
    # The eye looks into the sun.
    p.oval(53, -7, 28, 12, "3a2f4d", 23, 11)
    p.oval(54.2, -6.2, 10, 8.6, "ffc46d", 24, 14)
    p.oval(55, -5.8, 7.15, 6.75, "110e24", 25, 12)
    p.dot(56.6, -4.6, 2.6, IVORY, 26)
    p.glow(55, -6, 26, 18, AMBER, 27, 0.36, hd=True)
    for k in range(5):
        x = 49 - k * 4
        streak(p, x, -14 - k * 1.21, x + 3, -23 - k * 0.75, 1.81, "663451", 21, hd=k % 3 == 0)
    feather(p, [(14, -12), (57, 2), (72, -1), (79, -8)], [1.18, 1.86], SILK, 24)
    p.glow(64, -6, 73, 17, "fa9b54", 25, 0.31, 10, hd=True)


def catch(p):
    # The ends pivot in *toward* the saddle as the hull reaches the back.
    # The tips stop to either side of the icon. The face never crosses it.
    fingers = []
    for side in (-1, 1):
        fin = p.group("flight | clasp " + str(side))
        root = pivot(p, side * 9, -23)
        p.rotate(181.05, fin, root, side * 59, 0.24, ease=1)
        p.rotate(185.42, fin, root, -side * 59, 1.07, ease=3)
        fingers.append((fin, root))
        with p.place(g=fin, z=34):
            arc = bezier((1.5 * side, -19), (23 * side, -15), (31 * side, -5), (21 * side, 13), 9)
            taper(p, arc, [10.7, 11.4, 10.25, 9.7, 8.83, 7.7, 6.36, 5.06, 3.18, 0.41], "471d36", -2)
            taper(
                p,
                [(x + 0.27 * side, y) for x, y in arc],
                [8.51, 9.71, 9.03, 8.4, 7.4, 6.08, 5.2, 4.3, 2.19, 0.37],
                "a63827",
                -1,
            )
            taper(p, arc, [7.1, 8.3, 7.2, 6.6, 5.9, 4.8, 4.2, 3.3, 1.8, 0.2], "ec8749", 0)
            path(p, [(x - side * 1.06, y + 0.3) for x, y in arc], 1.57, IVORY, 1)
            p.glow(side * 21, -10, 36, 47, "ffac43", 2, 0.58, hd=True)
    hot = p.group("flight | lift")
    p.alpha(179, hot, 0)
    p.alpha(186.08, hot, 1, 0.39)
    p.alpha(186.51, hot, 0.22, 1.28)
    with p.place(g=hot, z=41):
        p.glow(0, -14, 166, 77, "ffbf43", 0, 0.71)
        p.glow(-2, -15, 90, 14, IVORY, 1, 0.95)
        p.oval(0, -15, 45, 2.35, IVORY, 2)
        for s in (-1, 1):
            streak(p, 0, -16, s * 53, -10, 2.4, IVORY, 2, hd=True)
    path(p, bezier((-18, -9), (-9, -18), (10, -18), (19, -8), 8), 2.28, IVORY, 39)
    return fingers


def crossing(p):
    # All visible elements are part of the level. The color and scale of the
    # ship are wholly the player's. No hiding, new portals or player triggers.
    p.tide_out = p.group("flight | spent obstacles")
    p.gate_out = p.group("flight | open gate")
    p.alpha(186.4, p.tide_out, 0, 0.29)
    p.alpha(186.57, p.gate_out, 0, 0.37)
    start = 180.62
    mount = p.group("flight | follow x")
    swim = p.group("flight | rise")
    slope = p.group("flight | follow y")
    p.move(start, mount, 0, 0, 10.6, lock=True)
    p.alpha(176.3, mount, 0)
    # Let the rider see the ray travelling just under the last ledge.
    # Its leading edge remains behind the runway until the dash begins.
    p.alpha(181.68, mount, 0.62, 1.72)
    p.alpha(184.58, mount, 1, 1.22)
    p.move(181.41, swim, 52, 57, 1.74, ease=1)
    p.move(183.17, swim, 61, 8, 1.81, ease=1)
    p.move(185, swim, 93, 53, 1.49, ease=3)
    # Start on the flat landing, before the last input. The ship carries
    # the guardian in Y, so any small drift in the angle or the launch beat
    # carries the whole saddle with it. No trigger targets the player.
    p.trigger(CATCH - 0.21, 901, {51: slope, 28: 0, 29: 0, 10: 4.16 * T, 30: 0, 85: 2, 58: 0, 59: 1}, 1)
    origin = (X(start) - 206, HORIZON - 118)
    with p.place(*origin, g=[mount, swim, slope], z=-96, layer=24):
        first = len(p.ob)
        wake(p)
        tail(p)
        wings(p)
        body(p)
        from .oath import profile

        profile(p)
        from .ember import light as carried_sun

        fingers = catch(p)
        carried_sun(p, "release")
        # A warm veil of sunlight slides over the markings as the creature
        # and its passenger reach the disc. It never paints over the ship.
        eclipse = p.group("flight | sunlit underside")
        p.alpha(181, eclipse, 0)
        p.alpha(186.43, eclipse, 0.84, 1.16)
        with p.place(g=eclipse, z=43):
            p.glow(27, -5, 217, 109, "ff7628", 0, 0.36)
            p.glow(-29, -28, 150, 38, "ffae2b", 0, 0.56, 7, hd=True)
        p.carry = (mount, swim, slope, origin, fingers, first, len(p.ob))
