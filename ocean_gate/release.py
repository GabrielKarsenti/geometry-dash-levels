"""Twilight returns. The ray clears the last torii and joins its shoal."""

from random import Random

from vectors import arc, bezier

from .art import bubbles, plane
from .atelier import mist, path, pivot, poly, streak, taper
from .banks import echo
from .bay import postgate
from .islands import shoal, shrine, terrace, wall
from .manta import stroke
from .motifs import GLINT, HONEY, INK, lantern, smallgate


def following_water(p, tail):
    """A disturbance travels from the narrow base to the flexible tip.

    Each downstream joint is drawn inside its upstream joint, so the two
    ends at a bend share one moving point. The surrounding scenery keeps
    its much slower independent current.
    """
    widths = [12, 10, 9.6, 6.1, 5, 4.2, 3.3, 3, 2.8, 2.6, 2.3, 1.72, 1.49, 1, 0.1]
    p.return_joints = []
    groups = []
    for n, (i, j) in enumerate(((0, 5), (5, 10), (10, 14))):
        with p.place(g=groups):
            joint = pivot(p, *tail[i])
        g = p.group()
        groups.append(g)
        p.return_joints.append((g, joint))
        for m, da in enumerate((4, -9, 11, -12, 10, -6)):
            p.rotate(161.96 + 0.39 * n + 1.87 * m, g, joint, da * (1 + 0.31 * n), 1.854, ease=1)
        with p.place(g=groups):
            taper(p, tail[i : j + 1], widths[i : j + 1], "354366", 1)
            path(p, tail[i : j + 1], 0.72, "ce7f66", 2, hd=True)


def freed(p, turn):
    """The rear fin presses down half a beat after the gold wing rises."""
    tail = stroke((-30, -5), (-113, 0), (-129, -22), (-185, -5), (-216, 6), (-251, 11), (-282, 7), n=7)
    following_water(p, tail)
    right = stroke(
        (-87, -4),
        (-35, -8),
        (-37, -42),
        (-51, -56),
        (-28, -54),
        (-5, -30),
        (19, -26),
        (48, -30),
        (79, -3),
        (55, 0),
        n=5,
    )
    back = p.group()
    joint = pivot(p, -7, -10)
    p.return_joints.append((back, joint))
    p.rotate(turn + 0.48, back, joint, 8, 3.12, ease=1)
    p.rotate(turn + 3.64, back, joint, -15, 3.01, ease=1)
    p.rotate(turn + 6.67, back, joint, 19, 3.82, ease=1)
    p.rotate(turn + 10.54, back, joint, -12, 1.8, ease=1)
    with p.place(g=back):
        poly(p, right, "31344e", 1)
        path(p, right[2:], 1.11, "e5986d", 2)
    body = stroke(
        (-76, -3),
        (-16, -5),
        (37, 31),
        (108, 7),
        (95, -20),
        (37, -24),
        (0, -26),
        (-36, -31),
        (-29, -3),
        (-76, -3),
        n=7,
    )
    poly(p, body, "87455c", 4)
    path(p, body, 1.1, "ec9f62", 5)
    taper(
        p,
        stroke((5, -26), (51, -18), (69, -22), (107, 6), n=8),
        [0.5, 5, 7, 11, 12, 12, 9, 7, 1.4],
        "ed9267",
        6,
    )
    p.glow(54, -14, 115, 32, "ff7b34", 8, 0.73, 11)
    p.glow(22, -22, 114, 19, "ffad3e", 9, 0.47, 6, hd=True)
    g = p.group()
    axis = pivot(p, 8, 0)
    p.return_joints.append((g, axis))
    p.rotate(turn, g, axis, -14, 3.12, ease=1)
    p.rotate(turn + 3.16, g, axis, 22, 3.01, ease=1)
    p.rotate(turn + 6.19, g, axis, -29, 4.05, ease=1)
    p.rotate(turn + 10.31, g, axis, 15, 2.77, ease=1)
    with p.place(g=g, z=9):
        rim = stroke(
            (-114, 74),
            (-76, 109),
            (1, 4),
            (59, 14),
            (17, 8),
            (19, -29),
            (-7, -27),
            (-79, -6),
            (-62, 53),
            (-114, 74),
            n=8,
        )
        poly(p, rim, "344768", 0)
        path(p, rim, 1.36, "efaf7a", 2)
        tint = stroke(
            (-81, 57),
            (-22, 14),
            (-29, 16),
            (16, 7),
            (38, 1),
            (-2, -41),
            (-30, -7),
            (-61, 15),
            (-54, 29),
            (-81, 57),
            n=5,
        )
        poly(p, tint, "77516d", 1)
        edge = stroke((-10, -22), (-61, -8), (-48, 45), (-101, 69), n=8)
        path(p, edge, 1.29, HONEY, 3)
        for i in (1, 3, 5):
            x, y = edge[i]
            arc(p, x + 3.4, y + 2, 4.4, 23, 205, 0.96, HONEY, 4, n=6, hd=True)
        rng = Random(933)
        for j in range(32):
            t = rng.random() * 0.55 + 0.21
            x, y = bezier((-114, 74), (-76, 109), (1, 4), (59, 14), 32)[round(t * 32)]
            p.oval(x, y - rng.uniform(3, 13), 1.21, 1.11, HONEY, 4, hd=True)
        p.glow(-21, 1, 96, 70, "ff7741", 5, 0.38, -41)
        p.glow(-12, -18, 67, 21, "ffaf66", 6, 0.59, -18)
    p.oval(72, 8, 61, 15, "37344b", 17, -5)
    p.dot(76, 9, 8, HONEY, 18)
    p.dot(76, 9, 6, INK, 19)
    p.dot(77, 10, 2.2, GLINT, 20)
    for j in range(2):
        a = (100 - j * 14, 4 - j * 3)
        q = bezier(a, (134 - j * 16, 11), (122 - j * 15, 36), (108 - j * 15, 25), 10)
        taper(p, q, [10, 8, 7, 7, 7, 6, 6, 6, 5, 4, 2], "edb18b", 19)
        path(p, q, 1.43, "ffe39a", 20, hd=True)
    for j in range(6):
        x = 72 - 4 * j
        streak(p, x, 3, x - 3, -7, 1.32, INK, 21, hd=True)
    p.glow(73, 10, 52, 22, "ff8126", 20, 0.49)


def returning(p):
    with plane(
        p,
        "return | light wells",
        157.3,
        173.56,
        166.23,
        cx=43,
        y=41,
        speed=11.23,
        z=-498,
        layer=14,
        fade=2.3,
    ):
        wall(
            p,
            [
                (-649, 144),
                (-415, 92),
                (-267, 123),
                (-171, 74),
                (-131, 98),
                (-36, 33),
                (82, 27),
                (159, 51),
                (215, 113),
                (265, 94),
                (306, 105),
                (392, 161),
                (520, 92),
                (654, 65),
            ],
            p.lights["ink"],
            1,
            shade=p.lights["range"],
            rim="384262",
            seed=531,
        )
        postgate(p, 63, 16, 3.05, 5, lit=True)
        p.glow(62, 147, 341, 325, "e66a34", 38, 0.47)
        p.glow(62, 86, 154, 306, "ff7628", 39, 0.49)
        mist(p, 0, -4, 1411, 285, ("101e33", 0.84), 40)
        for k in range(5):
            x = (-287, -151, 238, 296, 390)[k]
            y = (111, 87, 101, 99, 149)[k]
            shrine(p, x, y, 0.86 + k % 3 * 0.26, 4, levels=2 + k % 2, thin=k % 3 == 2)
            p.glow(x, y + 16, 73, 42, "ff7724", 30, 0.22, hd=True)
        smallgate(p, -68, 61, 0.91, 6, ink="0b172a", col="4b2036")
        terrace(p, -149, 81, 148, -56, 12, INK, 6)
    with plane(
        p,
        "return | last swim",
        157.72,
        174.32,
        166.55,
        cx=124,
        y=172,
        speed=-37,
        z=-279,
        layer=22,
        fade=2.51,
    ):
        body = p.group()
        p.first_return = body
        p.alpha(142.63, body, 0)
        from .dissolve import ramp

        ramp(p, body, 162.13, 164.45, 0, 1)
        p.move(158.14, body, 0, -32, 4, ease=1)
        p.move(162.18, body, 0, 34, 4, ease=1)
        p.move(166.2, body, 0, 38, 4.2, ease=1)
        with p.place(g=body):
            from .ember import light as carried_sun

            freed(p, 161.68)
            carried_sun(p, "return")
            from .oath import marks

            with p.place(z=27):
                marks(p, "lantern")
            shoal(p, -86, -68, 233, 25, 640, "365474", 4, h=10, rise=44)
            echo(p, -199, -75, 0.51, 7, "0d2036", hd=True)
            echo(p, -255, -49, 0.31, 7, "0d2036", hd=True)
            bubbles(p, -44, -27, 1.87, 814, 24, 8, dx=-91, height=73, c="ffd471")
    with plane(
        p,
        "return | festival",
        157.3,
        175.11,
        165.61,
        cx=87,
        y=65,
        speed=15.2,
        z=-181,
        layer=21,
        fade=2.43,
    ):
        rng = Random(1012)
        for j in range(23):
            x = -575 + j * 55.5
            y = rng.uniform(-92, 138)
            g = p.group()
            p.move(157.39 + j * 0.25, g, 0, rng.uniform(92, 232), 11)
            with p.place(x, y, s=rng.uniform(0.44, 1.15), g=g, hd=j % 4 != 0):
                lantern(p, 0, 0, 0.99, 1, lit=True, cord=0, tails=False)
        mist(p, 0, 46, 1484, 411, ("0c1c3a", 0.23), 30)
