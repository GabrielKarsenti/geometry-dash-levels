"""Submerged heat, pumping turbine, tide bells and a little steam tram."""

import itertools
from random import Random

from rails import palettes
from vectors import at, gem, polar, poly, ring, star, tooth


def bonnet(p, w, k):
    sh, d, _m, _q, br, iv, _co, hot = palettes[k]
    warm = p.spark[k]
    with p.place(s=w.radius / 20):
        # Rounded ionized edge corresponds to the radius of the hitbox.
        p.dot(0, 0, 40, iv, 2)
        p.dot(0, 0, 37.4, sh, 3)
        with p.place(g=w.rotor):
            for a in range(0, 360, 45):
                x, y = polar(18.1, a)
                tooth(p, x, y, 10.5, 8.5, a - 90, iv, 4)
                x, y = polar(17.35, a)
                tooth(p, x, y, 8.2, 6.4, a - 90, warm, 5)
            ring(p, 0, 0, 17.2, warm, 5)
        p.oval(0, -16.7, 9.7, 9, iv, 6)
        p.oval(0, -16.7, 6.5, 6.33, warm, 7)
        p.rect(0, 12, 8, 8, br, 5)
        p.oval(0, 3.34, 22.4, 18.29, br, 6)
        poly(p, [(-10.9, 5), (-12, -5), (-16.6, -10), (16.6, -10), (12, -5), (10.9, 5)], br, 6)
        p.oval(0, -11, 32.2, 5.75, sh, 7)
        p.oval(-2, 2, 16, 20, warm, 7)
        p.rect(0, -4, 24, 7.5, warm, 8)
        p.oval(0, 0, 14, 15, d, 9)
        p.line(-14, -7.3, 14, -7.3, 1.6, iv, 10)
        p.line(-15, -10.6, 15, -10.6, 2.14, br, 10)
        p.oval(-5, 8, 6.1, 2.41, iv, 11, 43, hd=True)
        star(p, 0, 0.47, 9.7, 13.6, iv, 13)
        p.glow(0, 0, 55, 51, hot, 16, 0.27, hd=True)


def brine(p, w, k):
    # A rising crown of incandescent spray, one per round body.
    sh, d, _m, _q, br, iv, _co, hot = palettes[k]
    col = p.spark[k]
    r = w.radius
    p.rect(0, -r * 0.98, r * 2.55, r * 1.67, sh, 1)
    with p.place(s=r / 20):
        p.dot(0, 0, 41, iv, 2)
        p.dot(0, 0, 37, col, 3)
        p.dot(0, -3, 37, d, 4)
        with p.place(g=w.rotor):
            for j in range(5):
                a = 360 * j / 5
                x, y = polar(12, a)
                gem(p, x, y, 14, 5, br, 5, a - 27)
                x, y = polar(6, a + 21)
                p.dot(x, y, 3.6, iv, 6, hd=True)
        p.dot(0, 0, 12, col, 7)
        p.dot(0, 0, 8, sh, 8)
        p.glow(0, 10, 67, 52, hot, 10, 0.32)
        p.rect(0, -15, 43, 11, d, 8)
        for sign in (-1, 1):
            p.line(sign * 5, -16, sign * 15, -6, 3, col, 9, hd=True)
        gem(p, 0, 17, 10, 11, iv, 10)


def paddle(p, w, k):
    sh, d, _m, _q, br, iv, co, hot = palettes[k]
    bright = p.spark[k]
    with p.place(s=w.radius / 20):
        p.dot(0, 0, 39, iv, 1)
        p.dot(0, 0, 36, d, 2)
        p.dot(0, 0, 29, sh, 3)
        with p.place(g=w.rotor):
            for j in range(8):
                a = j * 45
                x, y = polar(14.3, a)
                p.oval(x, y, 15.2, 7.34, br, 5, a - 21)
                p.oval(x, y, 12.6, 5.88, bright, 6, a - 21)
                p.dot(x, y, 2.3, iv, 7, hd=True)
                p.line(x, y, 0, 0, 2.12, br, 6, hd=True)
        p.dot(0, 0, 17, iv, 8)
        p.dot(0, 0, 14, d, 9)
        gem(p, 0, 0, 9, 11, co, 10)
        p.glow(0, 0, 37, 35, hot, 13, 0.29, hd=True)


def urchin(p, w, k):
    sh, d, _m, q, _br, iv, _co, hot = palettes[k]
    with p.place(s=w.radius / 20):
        p.dot(0, 0, 38, sh, 1)
        with p.place(g=w.rotor):
            for j in range(10):
                a = 36 * j
                u, v = polar(16, a)
                gem(p, u, v, 14, 7, iv, 2, a + 8)
                gem(p, u, v, 10, 5, p.spark[k], 3, a + 8, hd=True)
            p.dot(0, 0, 30, p.spark[k], 4)
            p.dot(0, 0, 25, d, 5)
            for j in range(5):
                u, v = polar(7, 72 * j)
                p.oval(u, v, 10, 4, q, 6, 72 * j)
        p.dot(0, 0, 10, p.spark[k], 8)
        p.dot(0, 0, 6, iv, 9)
        p.glow(0, 0, 43, 51, hot, 10, 0.37, hd=True)


def machinery(p, r):
    # Working trusses carry the three paddle shafts off the first pool. The edge
    # nearest the player is always a bright blade, never a support.
    jewels = [w for w in r.wheels if w.kind == "axle" and 124 < w.b < 125.3]
    for j, w in enumerate(jewels):
        with p.place(w.x, w.y, g=w.g, z=-42, layer=27):
            p.rect(0, -33, 21, 71, "0e2636", 1)
            p.rect(0, -35, 15, 69, "376868", 2)
            p.rect(0, -35, 8, 68, "12324d", 3)
            p.rect(0, -33, 3, 69, "eda564", 4)
            for sign in (-1, 1):
                p.line(sign * 11, -44, sign * 24, -65, 6, "1b434e", 1)
                p.dot(sign * 6, -34, 3, "edd47b", 5)
        p.glow(w.x, w.y - 13, 93, 69, "ffbf55", -45, 0.28, hd=True)
    # Three shafts coupled with a braced drive link and sliding carriage.
    for w, v in itertools.pairwise(jewels):
        for idx, (h, wid, col) in enumerate([(0, 14, "081f35"), (0, 8, "8e5c53"), (2, 1.6, "ffd289")]):
            p.line(w.x, w.y + h - 5, v.x, v.y + h - 5, wid, col, -53 + idx)
            p.line(w.x, w.y + h - 34, v.x, v.y + h - 34, wid, col, -53 + idx)
        g = p.group()
        for n in range(1, max(2, round((v.x - w.x) / 11) - 1)):
            f = n * 11.0 / (v.x - w.x)
            x = w.x + n * 11
            y = (1 - f) * w.y + f * v.y
            p.rect(x, y - 20, 4.9, 23, "173347", -55, 24, g=g, hd=True)
            p.dot(x, y - 5, 4.3, "ffbd77", -49, g=g, hd=True)
        p.move(122.91, g, 10, 0, 1.82, ease=1)
        p.move(124.76, g, -10, 0, 1.82, ease=1)
    entrance = next(w for w in r.wheels if abs(w.b - 123.44) < 0.001)
    for arm, opp in [(entrance, jewels[0]), (jewels[0], entrance)]:
        with p.place(arm.x, arm.y, g=arm.g, z=-55, layer=27):
            dx, dy = (opp.x - arm.x) * 0.50, (opp.y - arm.y) * 0.50
            pivot = at(p, 0, 0)
            with p.place(g=(hinge := p.group())):
                p.line(0, 0, dx, dy, 13, "11273e", 2)
                p.line(0, 0, dx, dy, 8, "569983", 3)
                p.line(0, 1, dx, dy + 1, 2, "fac379", 4)
                gem(p, dx, dy, 17, 17, "11273e", 5)
                gem(p, dx, dy, 9, 9, p.ink["lit"], 6)
            p.rotate(122.68, hinge, pivot, -124.5, 0.73, ease=1)
            p.rotate(124.49, hinge, pivot, 124.5, 0.86, ease=1)
    # A low steam-powered trolley races the dash into the second switch house.
    hubs = [w for w in r.wheels if 145.8 < w.b < 147 and w.kind == "axle"]
    assert len(hubs) == 3
    x0 = hubs[0].x
    outer, skin, en, edge, light = "271629", "682d44", "a34b46", "dd8753", "ffdf89"
    g = p.group("home line traction")
    p.move(142.07, g, 0, -71, 0)
    p.move(143.46, g, 0, 71, 1.74, ease=3)
    p.move(147.42, g, 0, -78, 1.81, ease=2)
    with p.place(x0, 0, g=g, z=-47, layer=27):
        p.rect(95, 82, 258, 32, outer, 1)
        p.rect(95, 83, 247, 22, en, 2)
        p.rect(95, 82, 246, 16, skin, 3)
        p.rect(95, 91, 251, 3, light, 4)
        p.rect(0, 105, 56, 65, outer, 3)
        p.rect(0, 128, 45, 21, en, 4)
        for u in [-14, 0, 14]:
            p.rect(u, 129, 9, 13, light, 5)
        p.rect(0, 140, 64, 6, outer, 5)
        p.rect(0, 142, 60, 2, edge, 6)
        p.rect(112, 111, 186, 31, outer, 4)
        p.rect(112, 111, 181, 25, en, 5)
        p.oval(121, 115, 128, 22, skin, 6)
        p.rect(112, 118, 134, 1.7, edge, 7)
        p.rect(112, 103, 161, 2.1, edge, 7)
        for x in range(36, 190, 23):
            p.rect(x, 112, 4, 29, outer, 7)
            p.rect(x - 2, 111, 1.7, 24, edge, 8, hd=True)
        for x in [38, 119, 134]:
            p.rect(x, 130, 12, 31, outer, 6)
            p.rect(x - 1, 131, 6, 30, edge, 7)
            p.rect(x, 145, 19, 7, outer, 8)
            p.rect(x, 143, 17, 1.31, light, 9, hd=True)
        for sign in [-1, 1]:
            x = 212 + sign * 11
            p.line(x, 88, x + 4, 71, 3, outer, 7)
            p.rect(x, 75, 11, 3, light, 8)
        p.dot(222, 110, 19, outer, 7)
        p.dot(224, 110, 12, light, 8)
        p.glow(226, 110, 58, 53, "ffa255", 9, 0.72)
        # Low-pressure steam trails behind the carriage.
        rng = Random(362)
        for j in range(4):
            with p.place(g=(steam := p.group())):
                for n in range(5):
                    x = (38 if j % 2 else 127) - n * 6
                    y = 145 + n * 6
                    p.oval(
                        x + rng.uniform(-4, 4), y, 9 + n * 6, 9 + n * 3, ("ffd698", 0.21), 2, hd=True
                    )
            t = 143.51 + j * 0.63
            p.alpha(142.3, steam, 0)
            p.alpha(t, steam, 1, 0.31)
            p.alpha(t + 0.45, steam, 0, 1.11)
            p.move(t, steam, -74, 46, 1.96)
    strut = p.group()
    with p.place(z=48, g=[strut, g], layer=27):
        for l, w in itertools.pairwise(hubs):
            p.line(l.x, l.y, w.x, w.y, 8, outer, 0)
            p.line(l.x, l.y, w.x, w.y, 4, edge, 1)
        for w in hubs:
            p.dot(w.x, w.y, 14, outer, 2)
            p.dot(w.x, w.y, 9, edge, 3)
            p.dot(w.x, w.y, 6, light, 4)
    # Movement is limited to 8 units, so the rod never escapes a hub.
    t = 143.87
    p.alpha(142.1, strut, 0)
    p.alpha(145.3, strut, 1, 0.63)
    p.alpha(146.94, strut, 0, 0.59)
    for v in range(9):
        x, y = polar(8, v * 90)
        xx, yy = polar(8, (v + 1) * 90)
        p.move(t + 0.47 * v, strut, xx - x, yy - y, 0.47, ease=1)
