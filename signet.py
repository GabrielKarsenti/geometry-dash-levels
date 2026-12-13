"""An engraved title and the brass sun that unwinds at the end of the score."""

from math import cos, radians, sin

from tide import drift
from vectors import at, bezier, gem, mirrored, path, polar, ring, spoke, star, tooth, tri


def face():
    # Cap height 32, nominal 21 wide, cut specifically for the two title cards.
    hook = (
        bezier((20, 26), (16, 37), (0.5, 33), (1, 24), 5)
        + bezier((1, 24), (1, 15), (20, 16), (20, 8), 6)[1:]
        + bezier((20, 8), (20, -1), (5, -5), (0, 6), 5)[1:]
    )
    round_c = (
        bezier((20.5, 25), (18, 36), (1, 35), (0.5, 20), 7)
        + [(0.5, 12)]
        + bezier((0.5, 12), (0.5, -0.5), (15, -5), (20, 5), 6)[1:]
    )
    font = {
        "T": [[(0, 28), (0, 32), (22, 32), (22, 28)], [(11, 32), (11, 0)], [(7, 0), (15, 0)]],
        "I": [[(5, 32), (15, 32)], [(10, 32), (10, 0)], [(5, 0), (15, 0)]],
        "D": [
            [(0, 0), (9, 0)]
            + bezier((9, 0), (16, 0), (20, 6), (20, 12), 4)[1:]
            + [(20, 20)]
            + bezier((20, 20), (20, 27), (15, 32), (9, 32), 4)[1:]
            + [(0, 32)],
            [(3, 0), (3, 32)],
        ],
        "E": [
            [(20, 28), (20, 32), (0, 32)],
            [(3, 32), (3, 0)],
            [(0, 0), (20, 0), (20, 4)],
            [(3, 16), (15, 16)],
        ],
        "G": [round_c + [(20, 14), (12, 14)]],
        "L": [[(0, 32), (8, 32)], [(3, 32), (3, 0)], [(0, 0), (20, 0), (20, 5)]],
        "A": [[(0, 0), (10.5, 32.5), (21, 0)], [(4.5, 12), (16.5, 12)]],
        "S": [hook],
        "C": [round_c],
        "R": [
            [(3, 0), (3, 32)],
            [(0, 32), (12, 32)] + bezier((12, 32), (23, 32), (23, 15), (12, 15), 6)[1:] + [(3, 15)],
            [(10, 15), (21, 0)],
        ],
        "O": [
            [(10.5 + 10.1 * cos(radians(a)), 16 + 16.3 * sin(radians(a))) for a in range(0, 361, 15)]
        ],
        "U": [[(1, 32), (1, 10)] + bezier((1, 10), (1, -4), (20, -4), (20, 10), 7)[1:] + [(20, 32)]],
    }
    return font


def word(p, text, x, y, scale, stroke, ink, z, spread=9, shadow=None, arrival=None):
    font = face()
    w = sum(12 if l == "I" else 21 for l in text) + (len(text) - 1) * spread
    pen = -w / 2
    for j, l in enumerate(text):
        g = None
        if arrival is not None:
            g = p.group()
            p.move(0.003, g, 0, 11 if j % 2 else -11, 0)
            p.move(arrival + abs(j - len(text) * 0.5) * 0.045, g, 0, -11 if j % 2 else 11, 0.69, ease=3)
        with p.place(x + (pen - (4 if l == "I" else 0)) * scale, y - scale * 16, scale, z, g=g):
            for points in font[l]:
                if shadow:
                    path(p, [(u + 1.35, v - 2.3) for u, v in points], stroke + 1.2, shadow, 0, hd=True)
                path(p, points, stroke, ink, 1)
                for u, v in points[1:-1]:
                    p.dot(u, v, stroke, ink, 1, hd=True)
            if l in "TDIELR":
                u = {"I": 10, "T": 11}.get(l, 3)
                p.rect(u - 0.55, 16, 2.6, 32, ink, 2)
            if l == "A":
                tri(p, (10.5, 32.5), (21, 0), (18.75, 0), ink, 2)
                gem(p, 10.5, 6, 3.3, 5.8, "efb067", 3)
        pen += (12 if l == "I" else 21) + spread


def seal(p, b0, end, scale, unwind=False):
    """Three coaxial brass rings, a toothed astrolabe, compass and a square pearl."""
    with p.place(s=scale):
        center = at(p, 0, 0)
        rim, iv, shadow = "e3a162", "ffe4a3", "291937"
        p.glow(0, 0, 366, 347, "ffc067", -3, 0.31)
        for size, fill, dp in [
            (210, ("402342", 0.38), 0),
            (203, rim, 1),
            (199, shadow, 2),
            (185, "875062", 3),
            (183, "372340", 4),
            (162, "aa6363", 5),
            (158, "211b39", 6),
            (152, "392140", 6),
        ]:
            p.dot(0, 0, size, fill, dp)
        ring(p, 0, 0, 98, ("f9c775", 0.63), 5, thin=True)
        with p.place(g=(rot := p.group())):
            for j in range(60):
                a = 6 * j
                if j % 5 == 0:
                    u, v = polar(94, a)
                    gem(p, u, v, 5, 10, iv, 8, a - 90)
                else:
                    spoke(p, 0, 0, 87.5, 92, a, 1.35, rim, 8, hd=True)
            for j in range(8):
                u, v = polar(99, 45 * j)
                p.rect(u, v, 11, 9, shadow, 9, 45 * j)
                gem(p, u, v, 7.6, 10.7, iv, 10, 45 * j)
        p.rotate(b0, rot, center, -(120 if unwind else 30), end - b0)
        with p.place(g=(compass := p.group())):
            for j in range(8):
                a = 45 * j
                sn, cs = sin(radians(a)), cos(radians(a))
                endr = 83 if j % 2 == 0 else 63
                u, v = polar(endr, a)
                left = (-sn * 9, cs * 9)
                right = (sn * 9, -cs * 9)
                tri(p, (u, v), left, (0, 0), iv, 9)
                tri(p, (u, v), right, (0, 0), "be7159", 9)
                spoke(p, 0, 0, 20, 61, a + 22.5, 1.23, "dd9456", 9, hd=True)
                u, v = polar(69, a + 22.5)
                gem(p, u, v, 4.8, 6.1, "ffdd93", 9, a - 67.5, hd=True)
        p.rotate(b0, compass, center, 145 if unwind else 47, end - b0, ease=1)
        p.dot(0, 0, 63, "ce8961", 11)
        p.dot(0, 0, 59, "3d2949", 12)
        p.dot(0, 0, 46, "181931", 14)
        ring(p, 0, 0, 26, iv, 15, thin=True)
        star(p, 0, 0, 33, 52, iv, 16)
        if unwind:
            p.glow(0, 0, 129, 129, "ffbf47", 16, 0.44)
            with p.place(g=(bead := p.group())):
                p.dot(0, 0, 29, "fff5ba", 17)
                p.glow(0, 0, 119, 120, "ffb561", 19, 0.7)
                star(p, 0, 0, 142, 166, "fff8bd", 18)
            p.scale(163.54, bead, center, 1.47, 2.4, ease=1)
            p.alpha(159, bead, 0)
            p.alpha(163, bead, 1, 1.08)


def front(p):
    # Nearly two seconds over an empty stretch of the pier. All ink clears before cue one.
    with drift(p, "title card", 1.61, 146, 0, 4.21, mx=86, z=125, layer=53, fade=0.67):
        seal(p, 0.021, 4.1, 0.89)
        for side in (-1, 1):
            with mirrored(p, horizontal=side < 0):
                for j in range(4):
                    length = (110, 100, 86, 62)[j]
                    x1 = 53
                    end = x1 + length
                    y = 33 + j * 6
                    p.line(x1, y, end, y, 1.25, "ffdf96", 21, hd=j not in (0, 2))
                    p.line(x1, -y, end, -y, 1.25, "ffdf96", 21, hd=j not in (0, 2))
                    gem(p, end, y, 8, 3.8, "ffdf96", 22, hd=True)
                    gem(p, end, -y, 8, 3.8, "ffdf96", 22, hd=True)
                for yy in (-1, 1):
                    p.line(88, 0, 133, yy * 48, 2, "ffd991", 21)
                    p.line(98, 0, 143, yy * 48, 1.15, "ffe8a3", 21)
                    gem(p, 144, 48 * yy, 6, 10, "ffe8a3", 22)
                p.line(146, 0, 223, 0, 1.3, "ffeda9", 23)
                star(p, 222, 0, 13, 27, "fff5cd", 24)
                p.glow(223, 0, 47, 51, "ffe489", 24, 0.49)
                tooth(p, 174, 0, 59, 62, -90, "ffc070", 24)
                tooth(p, 171, 0, 56, 62, -90, "251b39", 25)
                gem(p, 181, 0, 11, 16, "ffe1a6", 27)
                gem(p, 169, 0, 5, 8, "ffc875", 28)
        for h, w, c, depth in [
            (62, 286, "ffc070", 24),
            (58, 285, "201b38", 25),
            (50, 285, "713852", 26),
            (48, 285, "291c39", 27),
        ]:
            p.rect(0, 0, w, h, c, depth)
        p.glow(-7, 0, 278, 94, "fd765e", 29, 0.17)
        word(p, "TIDEGLASS", 0, 0, 1.02, 2.13, "fff0be", 44, 10.9, shadow="120f2c", arrival=0.034)
        for j in (-1, 1):
            p.rect(0, 47 * j, 68, 19, "312040", 41)
            for i in [-1, 1]:
                gem(p, i * 34, 47 * j, 18, 19, "312040", 42)
                gem(p, i * 33, 47 * j, 4, 7, "f1b974", 43)
            word(p, ("AURA" if j == 1 else "CREO"), 0, 47 * j, 0.37, 2.65, "ffdf98", 45, 15)
        p.glow(-78, 29, 152, 16, "ffae50", 48, 0.41)
        p.glow(78, -29, 152, 16, "ffae50", 48, 0.41)
        star(p, -80, 31, 13, 18, "fff4ce", 50)
        star(p, 80, -31, 13, 18, "fff4ce", 50)
    # The same emblem reappears as the ship's sun.
    with drift(p, "return spring", 164.28, 171, 9, 13.37, mx=133, z=-587, layer=4, fade=1.3) as gs:
        seal(p, 159.67, 168.93, 0.81, True)
        p.alpha(167.44, gs, 0.78, 1.33)


def make(p):
    front(p)
