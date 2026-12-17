"""The light from the dark sun leaves the bay by lantern boat."""

from random import Random

from vectors import bezier, gem

from .art import plane
from .atelier import mist, streak, taper
from .ferry import ferry


def stream(p):
    # Cool jade behind hot paper lamps. The glow and reflected bands are
    # independent of the little free lanterns within the temple causeway.
    with plane(
        p, "ferry | river light", 12.38, 29.7, 21, cx=87, y=103, speed=5.86, z=-357, layer=16, fade=2.71
    ):
        p.glow(17, 107, 1093, 440, "0fd4c7", 0, 0.32)
        p.glow(-66, 51, 721, 233, "4de1d6", 1, 0.15)
        p.shape(1888, 0, 60, 960, 249, ("278d98", 0.32), 2)
        mist(p, 0, -121, 1078, -240, ("163754", 0.53), 3)
        p.glow(-77, 29, 639, 86, "4795b4", 4, 0.42)
    with plane(
        p, "ferry | river smoke", 13.1, 29.1, 20.3, cx=97, y=102, speed=9.7, z=-283, layer=17, fade=2.1
    ):
        rng = Random(1234)
        for j in range(145):
            x = rng.uniform(-430, 454)
            u = rng.random() ** 1.64
            y = -u * 122
            light = j % 5 == 0
            c = (
                ("97ffea", 0.37, True)
                if light
                else ("1089ac", 0.29, True)
                if j % 3
                else ("050e28", 0.37)
            )
            gem(
                p, x, y, rng.uniform(18, 91), rng.uniform(0.43, 1.53) * (1 + u), c, j % 4, hd=j % 6 != 0
            )
        for j in range(6):
            u = rng.uniform(-450, 401)
            y = rng.uniform(8, 135)
            p.oval(u, y, rng.uniform(106, 305), rng.uniform(3, 12), ("52ddcf", 0.057, True), 4, hd=True)
        p.glow(0, -34, 1062, 163, "0f8ab4", 5, 0.37, hd=True)


def reflections(p):
    rng = Random(8720)
    # Each flame reflects independently, breaking up in the wavelets.
    for x, m, w in (
        (-137, 0.51, 16),
        (-60, 0.39, 25),
        (-18, 0.73, 51),
        (46, 0.59, 34),
        (137, 0.81, 15),
    ):
        p.glow(x, -20, 1.8 * w, 84, "ff8d39", 3, m * 0.56)
        for j in range(10):
            d = (j + rng.random()) / 10
            u = x + rng.uniform(-6, 6) * (1 + d)
            y = -4 - d * 64
            c = ("ffb05e", 0.41, True) if j < 4 else ("dd896b", 0.26, True)
            gem(p, u, y, (0.58 + d) * w * rng.uniform(0.45, 1.21), 2.53 - 1.7 * d, c, 4, hd=j >= 3)
            if j % 3 == 0:
                gem(p, u - 12, y + 2, w * 0.55, 1.04, ("ffa54c", 0.4, True), 4, hd=True)
    for j in range(6):
        y = -5 - j * 2
        gem(p, -26 + j * 5, y, 285 - j * 15, 2.64, ("04162d", 0.38), 2, hd=True)
    for j in (-1, 1):
        for i in range(3):
            y = -1 - i * 1.8
            k = j * (84 - i * 12)
            u = k + j * (31 - i * 5)
            v = k + j * (43 - i * 7)
            q = bezier((k, y - 3), (u, y - 4), (v, y + 3), (v + j * (13 + i * 12), y + 1), 6)
            taper(p, q, [2.13 - i * 0.47, 0.12], ("92f7e7", 0.67), 6, hd=i != 0)
    streak(p, -259, -1, -99, 2, 1.86, "7fc8ca", 7, hd=True)


def lantern_ferry(p):
    stream(p)
    with plane(
        p,
        "ferry | homeward",
        13.64,
        29.08,
        48.0,
        cx=104,
        y=104,
        speed=-21.4,
        z=-269,
        layer=17,
        fade=1.86,
        scale=0.85,
    ):
        reflections(p)
        hull = p.group("ferry | breathing")
        for j in range(16):
            b = 15.88 + j * 4
            p.move(b, hull, 0, 3.95, 1.97, ease=1)
            p.move(b + 2.0, hull, 0, -3.95, 1.97, ease=1)
        with p.place(g=hull, z=9):
            p.glow(-21, 64, 326, 218, "ff923d", -2, 0.38)
            ferry(p)
            # A little light is thrown back onto the deck and bronze.
            p.glow(-19, 36, 144, 65, "f78621", 46, 0.68, hd=True)
            p.glow(136, 86, 42, 49, "ffb034", 46, 0.55)
            p.glow(-138, 63, 41, 44, "ff942d", 46, 0.5, hd=True)
            p.glow(25, 81, 133, 96, "ffb465", 46, 0.38, hd=True)
        # Released from the prow on the way into the dual current.
        light = p.group("ferry | ember leaves the mast")
        p.alpha(11.9, light, 0)
        p.alpha(23.39, light, 1, 0.47)
        p.move(23.6, light, -82, 25, 1.97, ease=2)
        p.move(25.6, light, -134, -72, 2.23, ease=1)
        p.alpha(27.43, light, 0, 0.84)
        with p.place(136, 86, g=light, z=59):
            p.glow(0, 0, 57, 50, "ff872a", 0, 0.65)
            p.oval(0, 0, 5, 8, "ffcd79", 1, 18)
            p.oval(-0.44, 0.5, 2.4, 4.8, "fff7b2", 2, 18, hd=True)
