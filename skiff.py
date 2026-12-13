"""Wake the last sun. A single physical ferry carries the player over open water."""

from random import Random

from route import X
from vectors import at, bezier, curve, gear, gem, path, polar, poly, ring, spoke, star, tooth, tri

NIGHT = "160f2c"
INK = "2c1939"
PLANK = "592947"
LAC = "8e4051"
COP = "bf6551"
AU = "f4af66"
IV = "fff0bf"
LIGHT = "fffcef"
GLASS = "55ece0"


def pennant(p, w, h, u):
    base = [
        (0, 0),
        (-w * 0.14, h * 0.33),
        (-w * 0.39, h * 0.49),
        (-w * 0.7, h * 0.32),
        (-w * 0.99, h * 0.43),
        (-w * 0.84, -h * 0.1),
        (-w, -h * 0.55),
        (-w * 0.71, -h * 0.56),
        (-w * 0.4, -h * 0.36),
        (-w * 0.09, -h * 0.51),
        (0, -h * 0.44),
    ]
    g = p.group()
    c = at(p, 0, 0)
    with p.place(g=g):
        poly(p, base, LAC, 0)
        path(p, base, 1.36, AU, 1, closed=True)
        gem(p, -w * 0.38, 0, h * 0.7, h * 0.67, IV, 2)
        gem(p, -w * 0.38, 0, h * 0.31, h * 0.40, COP, 3, hd=True)
    for i in range(6):
        p.rotate(161.19 + i * 1.1 + u, g, c, 9 if i % 2 == 0 else -9, 1.07, ease=1)


def sail(p):
    pivot = at(p, 0, 0)
    sail = p.group("ferry lateen")
    p.rotate(160, sail, pivot, -7, 0)
    p.rotate(163.76, sail, pivot, 9, 1.01, ease=3)
    p.rotate(164.84, sail, pivot, -4, 2.12, ease=1)
    p.rotate(166.99, sail, pivot, 2, 1.29, ease=1)
    with p.place(g=sail, z=-65):
        for a, r, col in [(0, 5.7, NIGHT), (0.7, 2.8, AU), (1.25, 0.8, IV)]:
            p.line(a, 0, a, 118, r, col, 0 if not a else 1)
        with p.place(0, 112, z=2):
            pennant(p, 43, 11, 0)
        p.dot(0, 118, 7, INK, 6)
        gem(p, 0, 119, 5, 12, AU, 7)
        for side in (-1, 1):
            reach = 56 if side < 0 else 72
            x = side * reach
            y = 15 if side < 0 else 33
            top = 103 if side < 0 else 96
            p.line(0, 114, x, y, 1.15, INK, 1)
            p.line(x, y, x + 12 * side, 1, 1.25, NIGHT, 2)
            curve(p, (0, 104), (x * 0.4, 92), (x * 0.86, 56), (x, y), 1.07, AU, 2, n=4, hd=True)
            heel = (side * 5, 20 if side < 0 else 36)
            winch = (x * 0.86, y)
            sweep = bezier((side * 3, top), (x * 0.21, top - 25), (x * 0.55, y + 15), winch, 5)
            low = bezier(winch, (x * 0.55, y + 3), (x * 0.35, heel[1] + 9), heel, 5)[1:]
            inside = bezier(heel, (10 * side, heel[1] + 22), (7 * side, top - 15), (3 * side, top), 4)[
                1:-1
            ]
            silk = [*sweep, *low, *inside]
            poly(p, silk, "dc8158" if side < 0 else "ffe3a2", 2)
            path(p, silk, 1.36, "733950", 4, closed=True)
            for i in (1, 2):
                left = sweep[i]
                down = low[4 - i]
                tri(p, left, down, sweep[i + 1], "fcb76c" if side < 0 else "f0b765", 3, hd=True)
            p.line(0, heel[1] - 1, x * 0.93, y - 2, 2.8, INK, 5)
            p.line(0, heel[1] - 1, x * 0.93, y - 2, 1.1, AU, 6)
        with p.place(17, 55, z=8):
            p.dot(0, 0, 13, INK)
            star(p, 0, 0, 12, 15, IV, 2)
            ring(p, 0, 0, 7.8, COP, 1, thin=True, hd=True)
        p.dot(0, 118, 3.5, IV, 7)
        p.glow(0, 118, 43, 43, "ffad41", 8, 0.5)
        star(p, 0, 118, 16, 14, IV, 8)


def paddle(p):
    c = at(p, 0, 0)
    g = p.group("stern wheel")
    p.dot(0, 0, 59, NIGHT, 0)
    ring(p, 0, 0, 28, COP, 2)
    with p.place(g=g, z=2):
        gear(p, 0, 0, 25.5, AU, INK, 1, n=12)
        for j in range(10):
            angle = j * 36
            spoke(p, 0, 0, 5, 21, angle, 2.4, COP, 3, hd=j % 2 == 1)
            a, b = polar(18, angle)
            p.dot(a, b, 2.6, IV, 4, hd=True)
        p.dot(0, 0, 18, AU, 5)
        p.dot(0, 0, 14, NIGHT, 6)
        star(p, 0, 0, 15, 14, IV, 7)
    p.rotate(162.33, g, c, 34, 1.9, ease=2)
    p.rotate(164.31, g, c, 516, 4.32)
    ch = p.color("724c53", key="paddle bearing")
    p.pulse(164.19, ch, "fff4c8", 1.32, up=0.083)
    p.dot(0, 0, 7, ch, 10)
    p.glow(0, 0, 45, 47, "ff7f41", 11, 0.24, hd=True)


def rivet(p, x, y, r):
    p.dot(x, y, r * 2, NIGHT, 7)
    p.dot(x, y, r * 1.7, AU, 8)
    p.dot(x, y, r * 1.34, INK, 9)
    p.dot(x, y, r * 0.92, "61c4b8", 10)
    p.dot(x - r * 0.14, y + r * 0.14, r * 0.54, IV, 11)


def body(p, w):
    # Gold gunwale and a long turned bow. The playing surface matches the brass deck.
    bow = bezier((7, -8), (95, -8), (88, 11), (115, 6), 7)
    keel = bezier((115, 6), (94, -14), (83, -53), (47, -54), 8)
    aft = bezier((-43, -54), (-69, -52), (-72, -26), (-94, -18), 5)
    poly(p, [*bow, *keel[1:], *aft, (-90, -5), (-78, -3)], NIGHT)
    path(p, [*bow, *keel[1:]], 2.6, NIGHT, 2)
    poly(p, [(-88, -8), (32, -5), (64, -1), (102, 2), (84, -20), (66, -39), (-59, -40)], PLANK, 2)
    poly(p, [(-42, -34), (73, -32), (50, -51), (-39, -51), (-59, -43)], INK, 3)
    for j in range(4):
        y = -14 - j * 9
        p.line(-68 + 5 * j, y, 82 - 6 * j, y + 0.2, 2.1, LAC, 4, hd=j % 2 != 0)
    for i in range(5):
        x = 2 + i * 13.1
        rivet(p, x, -21.5, 5.1 if i != 2 else 6.5)
    for y, h, col in [
        (-6, 5.1, INK),
        (-9, 2.4, COP),
        (-34, 5.3, NIGHT),
        (-34, 1.7, AU),
        (-42, 1.5, COP),
    ]:
        curve(p, (-68, y), (-26, y - 1), (55, y - 8), (86 + (y + 25) * 0.65, y + 10), h, col, 7, n=6)
    for i in [-1, 1]:
        dx = i * w / 2
        p.line(dx, -9, dx, 3, 6, NIGHT, 12)
        p.dot(dx, 2, 6, AU, 13)
        p.dot(dx, 2, 2.6, IV, 14)
    p.rect(0, -4.4, w, 10, NIGHT, 12)
    p.rect(0, -3.3, w, 6.1, GLASS, 13)
    p.rect(0, -1.1, w, 2.6, LIGHT, 14)
    for i in range(8):
        p.rect((i - 3.5) * 17, -7, 9, 1.5, AU, 14, hd=True)
    with p.place(-33, -27, z=18):
        paddle(p)
    # A bird-shaped prow with a filigree throat.
    neck = bezier((64, -32), (105, -15), (76, 23), (110, 21), 7)
    for r, col, z in [(11, NIGHT, 13), (7, AU, 14), (3, LAC, 15)]:
        path(p, neck, r, col, z, rounded=True)
    for j in range(4):
        gem(p, 76 + j * 4, -22 + j * 4, 6, 17, AU, 16, 35)
    p.oval(108, 21, 21, 12, NIGHT, 16)
    p.oval(108, 22, 18, 9, AU, 17)
    tooth(p, 121, 21, 6, 14, -90, AU, 18)
    p.dot(111, 22, 4, NIGHT, 18)
    p.dot(111, 23, 1.7, LIGHT, 19)
    gem(p, 99, 28, 5, 19, IV, 19, 53)
    p.glow(111, 24, 31, 31, "ffc763", 20, 0.42)
    p.glow(111, 24, 75, 62, p.aria, 21)
    for x in [-70, 67]:
        p.line(x, 0, x, 19, 2.3, NIGHT, 0)
        gem(p, x, 17, 10, 14, NIGHT, 1)
        gem(p, x, 17, 7, 9, "ffcb65", 2)
        p.glow(x, 17, 29, 29, "ff972e", 3, 0.52)
        p.dot(x, 17, 3, IV, 4)


def wake(p):
    rng = Random(129)
    p.oval(0, -50, 210, 15, ("291b38", 0.41), 1)
    for side in [-1, 1]:
        for j in range(13):
            t = rng.uniform(0, 3.4)
            g = p.group()
            x = side * (36 + rng.uniform(0, 47))
            y = -48 + rng.uniform(-10, 4)
            with p.place(x, y, g=g, hd=j % 3 != 0):
                p.oval(0, 0, rng.uniform(44, 88), rng.uniform(0.8, 2.9), "ffdda5", 3)
                p.dot(-15, 3, 2.9, "fffae5", 4)
            b = 163.41 + t
            p.alpha(b - 4.4, g, 0)
            p.alpha(b, g, 0.81, 0.17)
            p.alpha(b + 0.38, g, 0, 0.97)
            p.move(b, g, -rng.uniform(105, 185), -rng.uniform(2, 14), 1.37)
    for j in range(12):
        x = rng.uniform(-76, 63)
        p.rect(x, -56 - rng.uniform(0, 8), rng.uniform(15, 64), 1.2, ("edc799", 0.84), 3, hd=j % 3 != 0)


def launch(p, a):
    with p.place(a.x, a.y, g=a.g, z=-30, layer=46):
        with p.place(x=-47, y=0):
            sail(p)
        body(p, a.w)
        with p.place(z=60):
            wake(p)
    # The last musical event is a glint reflected beyond the hull.
    g = p.group("last reflection")
    with p.place(X(168), -10, g=g, z=-126, layer=46):
        star(p, 0, 0, 18, 37, "ffefd6", 0)
        p.glow(0, 0, 49, 49, "ffce76", 1, 0.5)
        p.rect(0, 0, 48, 1.2, "ffddae", 0)
    p.alpha(163.5, g, 0)
    p.alpha(166.361, g, 1, 0.39)
    p.alpha(167.397, g, 0, 0.55)
