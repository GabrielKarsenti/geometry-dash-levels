"""Camera-wide water, scenery silhouettes and the two animated memory tides.

The abyss is below the player. Fine gradients wipe out the cut-off bases
of distant islands without making a bar along the bottom of the viewport.
"""

import itertools
from math import cos, radians, sin
from random import Random

from .art import plane
from .atelier import mist
from .islands import shoal, shrine, wall
from .manta import PEAK


def inlet(p):
    """Stagger just two ridges, one school and a pagoda around the torii."""
    with plane(p, "cove | pass", 78.2, 101.1, PEAK, cx=0, speed=5.6, z=-543, layer=15, fade=2.18):
        far = [
            (-490, 128),
            (-412, 206),
            (-367, 201),
            (-292, 256),
            (-245, 215),
            (-187, 213),
            (-156, 227),
            (-137, 216),
            (-91, 211),
            (-49, 178),
            (-12, 163),
            (41, 107),
            (102, 83),
            (180, 98),
            (215, 132),
            (237, 150),
            (268, 158),
            (294, 176),
            (376, 237),
            (427, 222),
            (478, 236),
            (614, 184),
        ]
        wall(p, far, "0a3451", shade=("132447", 0.36), columns=7, miny=-214)
        shrine(p, -113, 192, 1.42, 4, levels=3, thin=False, wall="1c2441", roof="06182f")
        shrine(
            p, -39, 167, 0.71, 3, levels=2, thin=True, wall="12243a", roof="0c273e", hd=True, lit=False
        )
        p.shape(1888, 40, 48, 1645, 444, ("063456", 0.61), 45)
    with plane(p, "cove | inlet", 77.93, 100.02, PEAK, cx=0, speed=10.8, z=-338, layer=18, fade=1.62):
        bank = [
            (-536, 154),
            (-433, 181),
            (-375, 212),
            (-308, 154),
            (-238, 169),
            (-192, 176),
            (-171, 166),
            (-139, 177),
            (-73, 171),
            (-29, 149),
            (-4, 141),
            (20, 119),
            (93, 57),
            (140, 61),
            (218, 116),
            (255, 132),
            (303, 161),
            (327, 167),
            (352, 197),
            (406, 174),
            (448, 207),
            (559, 194),
            (676, 119),
        ]
        wall(p, bank, "061d37", rim="113353", shade=("02172e", 0.59), columns=8, miny=-240)
        shoreline(p, bank)
        # A gate in silhouette on the second headland.
        with p.place(-74, 170, z=8):
            for s in (-1, 1):
                p.rect(s * 10, 5.7, 2.62, 26, "061c31", 0, -5 * s)
                p.rect(s * 14.6, 18.8, 10.7, 2.51, "061c31", 0, 8 * s)
            p.rect(0, 13, 31, 1.86, "061c31")
            p.rect(0, 18.2, 31, 3.7, "061c31")
        p.shape(1888, 32, 24, 1831, 426, ("06385c", 0.49), 37)
    with plane(
        p, "cove | shoal", 80, 98.35, PEAK, cx=0, speed=9.7, z=-299, layer=19, fade=2.6, ld=True
    ):
        drift = p.group()
        p.move(82.3, drift, 0, 28, 8.02, ease=1)
        p.move(90.34, drift, 0, -16, 6.71, ease=1)
        with p.place(g=drift):
            shoal(p, 252, 171, 77, 16, 628, "205473", 0, h=7, rise=18, direction=-1, scale=0.85)


def veil(p):
    # Joined gradients cover the abrupt lower edge of every painted backdrop.
    deck = p.group("water | continuous depth")
    depth = p.group("water | intensity")
    p.move(0.011, deck, 0, 0, 190.059, lock=True)
    # From the first draw to the first jump the surface catches the light.
    # Reach the settled colors before the camera leaves the pier at 1.16.
    p.alpha(0.004, depth, 0.47, 0.91)
    events = [
        (5, 0.81, 3),
        (15.6, 0.63, 1.86),
        (25, 0.89, 4.3),
        (40, 0.82, 1.6),
        (48, 0.58, 0.6),
        (53, 0.98, 4.12),
        (63, 0.83, 2),
        (80, 0.96, 1.9),
        (96, 0.59, 0.42),
        (102, 0.90, 4.1),
        (111, 0.64, 1.38),
        (126, 0.91, 2.3),
        (144, 0.79, 1.06),
        (157, 0.94, 2.15),
        (165, 0.59, 2.47),
        (173, 0.25, 2.83),
        (176, 0.09, 1.59),
    ]
    for b, v, t in events:
        p.alpha(b, depth, v, t)
    with p.place(90, 0, layer=9, z=-176, g=[deck, depth]):
        p.rect(0, -110, 1120, 860, ("041936", 0.051))
        # Each gradient blends from a matching deep field below the screen.
        # No free edge can line up with a landing or a moving camera.
        for k, (y, h, col, alpha) in enumerate(
            [
                (-113, 393, "073a64", 0.70),
                (-135, 306, "031637", 0.88),
                (-185, 275, "010f23", 0.97),
                (-92, 243, "065078", 0.26),
            ]
        ):
            mist(p, 0, y + h / 2, 1128, h, (col, alpha), 1 + k)
            p.rect(0, y - 235, 1128, 470, (col, alpha * 0.96), 1 + k)
        # Let the corners recede, preserving one light pool above the route.
        mist(p, -306, 129, 846, 325, ("040d25", 0.61), 6, -90)
        mist(p, 312, 129, 846, 326, ("020e20", 0.56), 6, 90)
    with p.place(91, 0, g=deck, layer=9, z=-683):
        # Color changes are shared with the lacquer in the solids.
        p.shape(1888, -5, 175, 790, 690, p.lights["panel"], 1)
    # Music-driven light in the central void.
    wave = p.group("water | crest")
    p.alpha(0.006, wave, 0, 0.92)
    for beat, a, n in [
        (9, 0.26, 0.95),
        (16, 0.47, 1.4),
        (24, 0.31, 1.68),
        (28, 0.22, 1),
        (39.5, 0.44, 0.44),
        (47.32, 0.81, 0.68),
        (48, 0.26, 2.82),
        (55.09, 0.51, 0.91),
        (56, 0.19, 3.8),
        (63, 0.08, 1),
        (72.04, 0.42, 0.47),
        (77, 0.06, 2.03),
        (79.54, 0.29, 0.46),
        (84, 0.46, 2.72),
        (90, 0.22, 1),
        (95.29, 0.62, 0.71),
        (96, 0.13, 1.68),
        (102.56, 0.42, 1.44),
        (110, 0.08, 1.66),
        (111.27, 0.32, 0.73),
        (117, 0.13, 2.42),
        (127, 0.52, 1),
        (129, 0.15, 1.85),
        (143, 0.09, 0.97),
        (151.47, 0.42, 0.53),
        (153, 0, 2.7),
        (158, 0.43, 2),
        (163, 0.09, 3.7),
        (175, 0, 1.12),
    ]:
        p.alpha(beat, wave, a, n)
    with p.place(95, 0, layer=12, z=-453, g=[deck, wave]):
        p.shape(1888, 42, 214, 710, 525, p.lights["upper"], 0)
        p.glow(34, 229, 665, 181, "43b3f5", 1, 0.27)


def rays(p):
    """Breathing shafts of refracted light above the action."""
    rng = Random(88)
    with plane(
        p, "underwater | shafts", 0.018, 175.64, 0, cx=93, y=496, speed=0, z=-466, layer=12, fade=2.92
    ):
        # Beams enter from above even at the widest zoom. Neighboring rays
        # run in loose parallel bundles and dissolve before the bottom decks.
        for direction in (-1, 1):
            g = p.group()
            for n in range(11):
                p.move(0.062 + 16 * n, g, (-1) ** n * direction * 31, (-1) ** n * 9, 15.96, ease=1)
            with p.place(g=g):
                for j in range(9):
                    bundle = j // 3
                    x = (8 + bundle * 62) * direction + rng.uniform(-35, 32)
                    a = -direction * (4 + bundle * 7.5 + rng.uniform(-2.2, 3.2))
                    h = rng.uniform(372, 576)
                    dx = 0.5 * h * sin(radians(a))
                    dy = -0.5 * h * cos(radians(a))
                    w = rng.uniform(9, 43) if j % 3 != 1 else rng.uniform(3, 10)
                    tint = "74d5ff" if j % 3 else "4caeef"
                    strength = (0.08, 0.095, 0.048)[j % 3]
                    mist(p, x + dx, dy, w, -h, (tint, strength, True), 4, a, hd=bool(j % 3))
                    if not j % 3:
                        mist(p, x + dx, dy, w * 2.75, -h * 1.08, (tint, 0.028, True), 4, a, hd=True)
    # A loose spray leaving the top corners, punctuated by a few larger bubbles.
    with plane(
        p,
        "underwater | float",
        3,
        177.04,
        0,
        cx=91,
        y=125,
        speed=0,
        z=-145,
        layer=20,
        fade=1.6,
        ld=True,
    ):
        for k in range(3):
            g = p.group()
            for n in range(8):
                p.move(4 + 0.42 * k + 22 * n, g, (-1) ** n * 49, (-1) ** n * 88, 21.97, ease=1)
            with p.place(g=g):
                for j in range(26):
                    x, y = rng.uniform(-350, 339), rng.uniform(-265, 225)
                    d = rng.uniform(0.52, 1.76)
                    p.dot(x, y, d, ("69bbe0", 0.40, True), 0)
                    if j % 6 == 1:
                        p.glow(x, y, 9, 10, "6bcfff", 1, 0.24)
                        p.oval(x, y + 1.2, d * 0.86, d * 0.51, "86aeb8", 2)


def shoreline(p, bank):
    """Relief and villages on the sloping pass, lit by the captive sun."""
    from vectors import gem

    from .art import coral
    from .atelier import streak
    from .islands import terrace

    rng = Random(922)
    for j, ((x, y), (u, v)) in enumerate(itertools.pairwise(bank)):
        w = u - x
        for k in range(max(1, int(w * 0.23))):
            t = rng.random()
            a, b = x + t * w, y + t * (v - y)
            depth = rng.uniform(23, 82)
            streak(
                p,
                a,
                b,
                a + 4,
                b - depth,
                rng.uniform(2, 10),
                "092840" if k % 2 else "020e25",
                2,
                hd=True,
            )
            p.oval(a, b + 1, rng.uniform(4, 23), rng.uniform(1.24, 6.3), "071e34", 3, hd=True)
            if k % 4 == 1:
                streak(p, a - 6, b + 1, a + 5, b + 4, 1.43, "224556", 4, hd=True)
        if j in (5, 7, 8, 9, 15, 16, 17, 18):
            # Broken arcades follow the ground. Nothing projects from an edge.
            terrace(p, x, y + 2, w, v - y, max(2, round(w / 8)), "051a2d", 6)
        if j in (7, 8, 14, 17, 18):
            for k in range(4):
                a = x + rng.random() * w
                b = y + (v - y) * (a - x) / w + rng.uniform(-4, 5)
                p.rect(a, b, 2.14, 3.17, "f3aa60", 8, hd=True)
                p.glow(a, b, 19, 14, "f98732", 9, 0.48, hd=True)
        if j in (6, 9, 11, 14, 16, 18):
            coral(
                p,
                x,
                y - 6,
                21 if j == 11 else 32,
                "422540",
                "b6454a",
                9,
                j + 671,
                n=5,
                sg=-1 if j % 2 else 1,
                hd=True,
            )
        if j in (5, 8, 17, 19):
            layer = p.group()
            p.alpha(75, layer, 0.17)
            p.alpha(84 + 0.19 * j, layer, 0.87, 1.26)
            p.alpha(94.51, layer, 0.13, 1.42)
            with p.place(g=layer):
                for k in range(3):
                    gem(p, x + 4 * k, y - 7 - k * 5, (3 + k) * 2, 0.92, "e9844b", 16, hd=True)
    shrine(p, 327, 162, 1.06, 10, levels=2, thin=False, wall="261731", roof="031125", hd=True)
    shrine(p, -19, 146, 0.76, 10, levels=2, thin=False, wall="181730", roof="061731", hd=True)
    shoal(p, -48, 113, 127, 24, 615, "1c5373", 31, h=4, rise=-49, direction=1, scale=1.17, hd=True)
    shoal(p, 236, 92, 86, 21, 749, "285b74", 31, h=8, rise=45, scale=0.93, hd=True)
