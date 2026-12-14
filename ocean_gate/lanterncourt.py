"""Tiered sunlight and scalloped gilt tiles in the Hall of the Sun."""

from random import Random

from vectors import bezier, gem, mirrored

from .atelier import mist, path, streak, taper


def screens(p, i):
    # Shoji panes receive the running light from the broken sun. Send it
    # across the music in three phrases, then bleed the heat into the sea.
    key = f"sun hall | floor {i + 1}"
    frame = p.group(key)
    beat = (112, 114, 116)[i]
    p.alpha(102, frame, 0)
    p.alpha(beat, frame, 1, 1.36)
    p.alpha(121.23 + i * 0.48, frame, 0, 2)
    with p.place(g=frame):
        p.glow(0, 13, 349, 104, "ef4617", 3, 0.73)
        p.rect(0, 13, 222, 22, "f45d25", 5)
        mist(p, 0, 13, 219, 22, "ffe497", 6)
        p.glow(0, 12, 230, 19, "ffe181", 7, 0.69)
        p.glow(0, 0, 132, 92, "ff7216", 13, 0.42)
        p.glow(0, -15, 268, 21, "ff7d14", 13, 0.48)
        for j in range(4):
            light = p.group()
            at = beat + 0.5 * j
            p.alpha(104, light, 0)
            p.alpha(at, light, 1, 0.16)
            p.alpha(at + 0.24, light, 0, 1.11)
            with p.place(g=light):
                for d in [-1, 1]:
                    x = d * (14.8 + 30 * j)
                    p.glow(x, 13, 76, 73, "ff7b1b", 12, 0.66)
                    p.glow(x, 10, 47, 18, "fff199", 13, 0.77)
                    p.glow(x, -5, 34, 81, "ff671a", 12, 0.39)
    for j in range(-7, 7):
        x = 15 * j + 7.5
        p.rect(x, 14, 0.8, 18, "7d2e20", 7, hd=True)
        p.rect(x, 19, 12, 0.82, "8f2e20", 7, hd=True)
        p.rect(x, 8, 12, 0.82, "a04b25", 7, hd=True)
    p.rect(0, 0, 215, 2, "2c1529", 8)
    p.rect(0, -3, 211, 1.03, "e6833c", 8, hd=True)
    for j in range(-7, 8):
        gem(p, 15 * j, -8, 3.1, 4.2, "cc7b40", 9, hd=True)
    for side in (1, -1):
        with mirrored(p, horizontal=side < 0):
            # Snow light on the curved verge. Tile folds converge at the ridge.
            for j in range(12):
                x = 6 + 11 * j
                ya = 87 - 0.603 * x + 0.0027 * x * x
                yb = 37 - 0.082 * x + 0.00052 * x * x
                ev = bezier((x, ya - 3), (x + 8, ya - 7), (x + 16, yb + 2), (x + 21, yb + 2), n=4)
                path(p, ev, 1.25, "643040", 11, hd=True)
                p.dot(x + 21, yb + 0.4, 2.51, "ee9842", 12, hd=True)
            tip = bezier((127, 48), (158, 50), (172, 58), (173, 75), n=5)
            taper(p, tip, [8.1, 7.5, 4.4, 3.3, 2.9, 0.14], "4e1b2b", 11)
            path(p, tip, 1.1, "ffba64", 12)
            p.glow(166, 60, 31, 27, "f65b15", 13, 0.39, hd=True)
            streak(p, 118, 38, 154, 45, 1.91, "ffc666", 12, hd=True)
            # A suspended votive bell on each of the six roof corners.
            p.line(150, 45, 150, 24, 0.92, "c78846", 11)
            p.oval(150, 23, 5, 7, "6f3b37", 11)
            p.rect(150, 21, 7, 1.4, "ffb861", 12)
            p.dot(150, 19, 2, "f6953f", 12)
            p.line(150, 18, 150, 9, 1.5, "af3427", 12, hd=True)


def channel(p):
    # The central molten path goes gold on the last note of the ascent.
    gold = p.group("sun hall | river of gold")
    p.alpha(102, gold, 0)
    p.alpha(112, gold, 1, 5.3)
    p.alpha(122.5, gold, 0, 3.22)
    r = Random(333)
    with p.place(g=gold, z=64):
        p.glow(0, 104, 370, 334, "fa5a1b", 2, 0.21)
        for k in range(3):
            p.glow(0, 40 + k * 51, 294 - 50 * k, 24, "ffa021", 2, 0.34)
    with p.place(g=gold, z=345):
        p.glow(0, -27, 355, 136, "fa6820", 3, 0.32)
        p.glow(0, -12, 109, 212, "ff851c", 4, 0.48)
        for i in range(82):
            u = r.random() ** 1.6
            x = r.gauss(0, 66 + u * 93)
            y = 11 - 94 * u
            c = ("ffc26e", 0.39, True) if i % 3 else ("f0852b", 0.41, True)
            gem(p, x, y, r.uniform(4, 56), r.uniform(0.24, 1.65), c, 4, hd=i % 4 != 0)
            if i % 9 == 0:
                p.glow(x, y, 77, 11, "ff7122", 5, 0.37, hd=True)
        for i in range(-6, 7):
            p.rect(i * 19, -27, 4 if i % 3 else 6, 71, ("340d2d", 0.22), 2, hd=True)
