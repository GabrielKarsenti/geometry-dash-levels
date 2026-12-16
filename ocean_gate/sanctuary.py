"""After the memory choice the shrine doors part on a flooded stairway.

Stone foxes guard the same chamber during both visits. The first is
moonlit and asleep. The second is awake in the reflected dawn.
"""

from math import cos, pi
from random import Random

from vectors import gem, mirrored

from .art import plane
from .atelier import mist, poly, streak
from .bay import postgate
from .foxstatue import sentinel
from .islands import shrine
from .motifs import lantern, smallgate


def steps(p, late):
    """The gold line disappears into water, following a one-point projection."""
    light = "ffae4d" if late else "61edf8"
    tint = "bb4433" if late else "197398"
    low = "1f1028" if late else "06172b"
    rail = "622234" if late else "0c374b"
    rng = Random(127 + late)
    p.glow(0, 79, 622, 588, tint, 0, 0.66)
    p.glow(0, 106, 398, 255, light, 1, 0.41)
    # Receding pair of roofs, the central gate, its reflection and walk.
    for s in (-1, 1):
        for j in range(3):
            x = s * (84 + 82 * j)
            shrine(
                p,
                x,
                39 - j * 6,
                1.26 + j * 0.43,
                3,
                levels=2 + j % 2,
                roof=low,
                wall=rail,
                thin=j > 0,
                hd=j > 0,
            )
            p.glow(x, 68 - j * 2, 148, 127, tint, 29, 0.32, hd=True)
    postgate(p, 0, 44, 1.98, 31, lit=late, ropes=True)
    smallgate(p, 0, 43, 1.78, 32, col=rail, rim=light, ink=low, hd=True)
    p.rect(0,-126,1460,284,low,60)
    mist(p,0,86,1460,142,(low,.81),66)
    # The top of each riser is visible between the foreshortened rails.
    poly(p, [(-709,-436),(-305, -139), (-30, 45), (30, 45), (305, -139),(709,-436)], low, 68)
    for k in range(28):
        t = (k / 18) ** 2
        a = 30 + t * 267
        y = 45 - 183 * t
        h = 1.5 + 10 * t
        p.rect(0, y, a * 2, h, rail, 69, hd=k % 2 != 0)
        p.rect(0, y + h * 0.5, a * 1.96, 0.77 + t * 1.33, tint, 70, hd=k % 2 != 0)
        gem(p, 0, y + 0.5 * h, rng.uniform(11, 53) + t * 105, 1.34, light, 71, hd=True)
        for j in range(2):
            x = rng.uniform(-a * 0.87, a * 0.87)
            gem(p, x, y + 0.5 * h, rng.uniform(6, 24), 0.62, light, 71, hd=True)
    for side in (-1, 1):
        p.line(29 * side, 45, 666 * side, -382, 12, low, 72)
        p.line(29 * side, 45, 666 * side, -382, 5, rail, 73)
        p.line(29 * side, 46, 666 * side, -381, 0.96, light, 74)
        for i in (0, 1, 2, 4, 6):
            t = (i / 6) ** 2
            x = side * (36 + t * 192)
            y = 40 - 129 * t
            h = 11 + 36 * t
            p.rect(x, y + h * 0.37, 4.5 + t * 6, h, low, 75)
            lantern(
                p,
                x,
                y + h,
                0.48 + 0.83 * t,
                76,
                lit=True,
                cord=0,
                tails=False,
                c="e65c21" if late else "2289a3",
                hd=i == 2,
            )
            p.glow(x, y + h, 38 + t * 25, 45 + t * 33, light, 96, 0.33)
    p.glow(0, 44, 231, 102, light, 98, 0.37)
    p.glow(0, 42, 394, 18, "fff4a9" if late else "8cdceb", 99, 0.48, hd=True)


def threshold(p, late):
    extra = 80 if late else 0
    name = "dawn" if late else "moon"
    t = 72.12 + extra
    with plane(
        p,
        name + " | stone stair",
        t - 2.94,
        t + 10.51,
        t + 3.1,
        cx=101,
        y=101,
        speed=9.3,
        z=-572,
        layer=16,
        fade=2.29,
    ):
        steps(p, late)
        p.glow(0, 65, 487, 367, "ff9234" if late else "19b6d3", 106, 0.29)
    # The paired sculptures are part of the court rather than the puzzle.
    # Wake them only after the last switch. A quiet silhouette stays behind
    # the puzzle while the player is still reading the original choices.
    with plane(
        p,
        name + " | guardians",
        t - 9.38,
        t + 9.29,
        t + 1,
        cx=106,
        y=51,
        speed=3.76,
        z=-277,
        layer=17,
        fade=1.72,
    ):
        figures = p.group(name + " | still stone")
        p.alpha(t - 13, figures, 0)
        p.alpha(t - 5.51, figures, 0.42 if not late else 0.34, 1.81)
        p.alpha(t - 1.08, figures, 0.41, 0.99)
        p.alpha(t - 0.06, figures, 1, 1.13)
        p.alpha(t + 4.11, figures, 0.72, 2.43)
        for sign in (-1, 1):
            slip = p.group()
            p.move(t - 0.1, slip, sign * 54, 0, 3.16, ease=1)
            p.move(t + 3.21, slip, sign * 72, -29, 4.82, ease=2)
            eye = p.group()
            p.alpha(t - 11, eye, 0)
            p.alpha(t - 0.54 + sign * 0.12, eye, 1, 0.46)
            p.alpha(t + 0.43, eye, 0.17 if not late else 0.67, 1.63)
            p.alpha(t + 4, eye, 0, 1.82)
            with (
                p.place(x=sign * 113, z=1, s=1.01, g=[slip, figures]),
                mirrored(p, horizontal=sign > 0),
            ):
                p.glow(8, 102, 248, 305, "f97c36" if late else "1d8ca5", -3, 0.38)
                p.glow(35, 149, 109, 134, "ffa245" if late else "2ce3dd", -2, 0.49)
                stone="190f27" if late else "061529"
                block="361125" if late else "0d2336"
                metal="9b4830" if late else "1d536b"
                poly(p,[(-69,-385),(-49,-36),(-62,-21),(-62,3),(62,3),(62,-21),(49,-36),(69,-385)],stone,0)
                poly(p,[(-44,-384),(-39,-35),(39,-35),(42,-384)],block,1)
                p.rect(0,-8,129,5,block,1)
                p.rect(0,-14,119,1.2,metal,1)
                p.rect(0,-38,98,1.5,metal,2,hd=True)
                for d in (-1,1):
                    p.line(d*35,-42,d*43,-382,2.3,stone,2)
                    p.line(d*33,-42,d*41,-382,.97,metal,3,hd=True)
                sentinel(p, lit=late)
                with p.place(z=48, g=eye):
                    hue = "ff9924" if late else "44eede"
                    p.glow(44, 146, 72, 43, hue, 0, 0.46)
                    p.glow(49, 146, 32, 13, hue, 1, 0.86)
                    streak(p, 41, 145, 55, 147, 2.32, "ffe499" if late else "a7fff7", 2)
                    p.glow(32, 104, 57, 51, hue, 1, 0.44)
                    p.glow(64, 180, 102, 177, hue, 2, 0.18, hd=True)
                p.shape(1888,0,16,262,238,(stone,.61),53)
                if late:
                    p.glow(0, 63, 206, 213, "ff5e23", 54, 0.29, hd=True)
        # Gold or aqua reflects in the water only as the doors separate.
        curtain = p.group()
        p.alpha(t - 13, curtain, 0)
        p.alpha(t - 0.22, curtain, 0.52, 0.36)
        p.alpha(t + 0.17, curtain, 0, 1.96)
        with p.place(g=curtain, z=60):
            p.glow(0, 102, 452, 155, "ffb429" if late else "33deef", 0, 0.69)
            for k in range(23):
                x = -221 + k * 20.6
                v = 98 + 16 * cos(k * pi / 6)
                gem(p, x, v, k % 7 * 14 + 8, 1.63, "ffe49a" if late else "84c5e3", 1, hd=True)
            p.glow(0, 100, 27, 380, "ffc743" if late else "93fdf2", 2, 0.58, hd=True)


def courtyard(p):
    threshold(p, False)
    threshold(p, True)
