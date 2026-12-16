"""The only images that can survive on top of a color cut.

Motifs stay on the back side of the player and the guardian. The four
rests to black really are rests, with no additional visual activity.
"""

from math import cos, pi, sin
from random import Random

from vectors import gem

from .atelier import mist, path, pivot


def envelope(p, at, attack, release, power=1, hold=0.04):
    g = p.group()
    p.alpha(0.021, g, 0)
    p.alpha(at - attack, g, power, attack - 0.008)
    p.alpha(at + hold, g, 0, release)
    return g


def tide(p, x, y, at, pearl, deep):
    """Carry an expanding echo of the bell across the cut."""
    with p.place(x, y):
        o = pivot(p)
        for k in range(2):
            t = at + k * 0.24
            g = envelope(p, t, 0.18, 1.07 if k else 1.26, 0.53 if k else 0.84)
            p.scale(t - 0.066, g, o, 6.28 if k else 7.32, 1.47, ease=3)
            with p.place(g=g):
                p.shape(1888, 0, 0, 164, 46, (deep, 0.34), 0)
                for j in range(4):
                    pts = [
                        (54 * cos(q * pi / 24), 12 * sin(q * pi / 24))
                        for q in range(j * 12, (j + 1) * 12 + 1)
                    ]
                    path(p, pts, 0.58 if not k else 0.29, (pearl, 0.70), 2, hd=k == 1)
        g = envelope(p, at, 0.32, 0.54)
        with p.place(g=g):
            p.shape(1888, 0, 0, 335, 69, (pearl, 0.68), 3)
            gem(p, 0, 0, 235, 1.63, pearl, 4)


def veil(p, c):
    if c.ink == "000000":
        return
    b = c.cut
    if c.tag == "bloom":
        tide(p, -20, 0, b, "faeb9e", "44b7ba")
        return
    if c.tag == "sanctum":
        g = envelope(p, b, 0.29, 0.78, 0.77)
        with p.place(44, 0, g=g):
            p.shape(1888, 0, 0, 89, 634, ("4fceb5", 0.61), 1)
            p.shape(1888, 0, 0, 14, 576, ("ffefe0", 0.52), 3)
            for s in (-1, 1):
                op = p.group()
                p.move(b + 0.02, op, 244 * s, 0, 0.98, ease=2)
                with p.place(g=op):
                    p.rect(0, 0, 0.97, 700, ("fffede", 0.69), 4)
                    p.shape(1888, s * 7, 0, 78, 635, ("9cacfe", 0.24), 3)
        return
    # Long, thin reflection of the landing sun. Reappears, brighter,
    # at the very last passage. It is not a second horizon.
    if c.tag in ("ferry", "sunset"):
        back = c.tag == "sunset"
        x, y = (54, -39) if back else (33, -39)
        g = envelope(p, b, 0.47, 0.63, 0.94 if back else 0.66)
        with p.place(x, y, g=g):
            d = p.group()
            p.move(b - 0.44, d, 0, -46, 0.43, ease=2)
            p.shape(1888, 0, 46, 102, 113, ("ffcf7f", 0.62), 1, g=d)
            p.oval(0, 46, 8, 8, ("ffeeae", 0.8), 2, g=d)
            p.shape(1888, 0, 0, 724, 172, ("ff844e", 0.63), 1)
            p.shape(1888, 0, 1, 459, 44, ("ffb767", 0.7), 2)
            p.shape(1888, 0, 1, 253, 12, ("fffed1", 0.66), 2)
            gem(p, 0, 1, 296, 1.34, "fffab8", 4)
            for j in range(8):
                gem(
                    p,
                    15 * sin(j * 19),
                    -1.2 - j * j * 0.38,
                    53 + 34 * sin(j * 3.84),
                    0.94,
                    ("ffeec7", 0.67 - j * 0.071),
                    3,
                    hd=j > 3,
                )
        return
    if c.tag == "pearl":
        g = envelope(p, b, 0.51, 0.38, 0.61)
        p.move(b - 0.46, g, -77, 109, 0.92, ease=1)
        with p.place(98, 112, g=g):
            mist(p, 0, 0, 774, -318, ("2286ae", 0.52), 1, -17)
            for x, w in ((-116, 71), (-97, 24), (0, 201), (85, 25)):
                mist(p, x, 0, w, -318, ("72e1cf", 0.29), 3, -17)
            p.shape(1888, 5, 17, 386, 229, ("bfede4", 0.62), 5)
        return
    rng = Random(int(b))
    x, y, col, hue, ang = {
        "carp": (-15, 12, "ff8d90", "ffd094", 24),
        "palace": (33, 74, "ff6524", "ffc259", -58),
        "harbor": (85, -52, "e37339", "ffe1a1", -26),
    }[c.tag]
    key = envelope(p, b, 0.43, 0.7, 0.85)
    p.move(b - 0.42, key, -52, 43, 1.17)
    with p.place(x, y, g=key):
        p.shape(1888, 0, 0, 543, 145, (col, 0.4), 0, ang)
        p.shape(1888, 0, 0, 241, 62, (hue, 0.36), 1, ang)
        for i in range(3):
            g = p.group()
            side = -1 if c.tag == "carp" else 1
            p.move(b - 0.6, g, -51 - 70 * i, (61 + 53 * i) * side, 1.52, ease=3)
            with p.place(25 + i * 35, -side * (38 + 45 * i), g=g, hd=i == 1):
                for j in range(9):
                    u = rng.uniform(-238, 241)
                    v = rng.uniform(-84, 87)
                    s = (i + 1) * rng.uniform(0.7, 1.92)
                    p.oval(u, v, s * 0.72, s * 2.5, (hue, 0.7), 4, -43 * side + j)
                    if j % 2:
                        p.shape(1888, u, v, s * 12, s * 10, (col, 0.67), 2, hd=True)
