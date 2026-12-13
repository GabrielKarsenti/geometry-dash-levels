"""The lock chamber, its setting iris, and the tide rising through the harbor."""

from random import Random

from tide import drift
from vectors import arc, at, gear, gem, mist, polar, ring, spoke, star, tooth

IRON = "231c3e"
BULK = "33284c"
LAVENDER = "4a3757"
COPPER = "945363"
BRASS = "cd7f5d"
SUN = "f6be78"
LAMP = "ffdeb6"
MINT = "82ebdf"


def rose(p, x, y, r, focus):
    with p.place(x, y, s=r / 100):
        p.dot(0, 0, 202, BULK, 1)
        p.dot(0, 0, 196, COPPER, 2)
        p.dot(0, 0, 187, IRON, 3)
        p.dot(0, 0, 165, "734051", 4)
        ring(p, 0, 0, 77, BRASS, 5, thin=True)
        for a in range(0, 360, 15):
            spoke(p, 0, 0, 84, 92, a, 3, BRASS, 6, hd=bool(a % 45))
        p.dot(0, 0, 140, p.ink["ridge"], 6)
        for a in range(0, 360, 45):
            spoke(p, 0, 0, 23, 76, a, 7, IRON, 7)
            spoke(p, 0, 0, 30, 65, a, 1.4, BRASS, 8, hd=True)
            u, v = polar(55, a + 22.5)
            gem(p, u, v, 40, 17, p.ink["light"], 9, a + 22.5)
        c = at(p, 0, 0)
        with p.place(g=(g := p.group())):
            for a in range(0, 360, 90):
                spoke(p, 0, 0, 1, 89, a, 11, IRON, 10)
                spoke(p, 0, 0, 14, 85, a, 6, BRASS, 11)
                u, v = polar(81, a)
                gem(p, u, v, 17, 17, LAMP, 12, a)
        p.rotate(focus - 4.6, g, c, 65, 4.6)
        p.rotate(focus, g, c, 94, 1.57, ease=3)
        p.rotate(focus + 1.57, g, c, 27, 4)
        p.dot(0, 0, 52, COPPER, 13)
        p.dot(0, 0, 45, IRON, 14)
        star(p, 0, 0, 31, 37, p.ink["lit"], 15)
        p.glow(0, 0, 287, 287, "ff975e", 16, 0.26)
        p.glow(0, 0, 163, 165, p.aria, 17)


def hall(p):
    with drift(p, "under the aqueduct", 71.4, 0, 31, 22.4, layer=9, z=-443, fade=2.19):
        p.rect(0, 206, 1730, 676, ("291834", 0.64), -5)
        for j in range(-3, 4):
            with p.place(j * 221 + 46, 0):
                p.dot(0, 216, 198, p.ink["dusk"], 0)
                p.rect(0, 86, 198, 262, p.ink["dusk"], 0)
                p.dot(0, 217, 177, p.ink["ridge"], 1)
                p.rect(0, 88, 177, 260, p.ink["ridge"], 1)
                p.rect(0, 138, 162, 160, p.ink["sea"], 2)
                mist(p, 0, 108, 171, -217, ("ec9a66", 0.4), 3)
                for x in [-54, -32, -15, 0, 15, 32, 54]:
                    h = 180 - abs(x) * 1.3
                    p.rect(x, 18 + h * 0.5, 5, h, p.ink["dusk"], 5)
                    p.rect(x, 18 + h * 0.5, 2.1, h, COPPER, 6, hd=True)
                    p.rect(x, h + 18, 6.5, 5, p.ink["gold"], 7)
                    p.glow(x, h + 17, 24, 43, "ffb348", 8, 0.61, hd=True)
                rose(p, 0, 217, 78, 71.4 + j * 3.3)
                arc(p, 0, 217, 99, 0, 180, 5.5, COPPER, 6, n=14)
                arc(p, 0, 217, 104, 0, 180, 1.5, BRASS, 7, n=14, hd=True)
                for side in (-1, 1):
                    p.rect(side * 97, 78, 5, 280, COPPER, 6)
                    p.rect(side * 97, 200, 18, 8, IRON, 7)
                    for i in range(6):
                        p.rect(side * 97, 50 * i + 11, 13, 4, IRON, 7, hd=True)
                gem(p, 0, 322, 17, 29, BRASS, 8)
                p.dot(0, 323, 8, LAMP, 9)
                p.line(0, 334, 0, 475, 3, BULK, 6)


def piston(p, x, focus, direction, height):
    with p.place(x, 0):
        for dx in [-14, 14]:
            p.rect(dx, 173, 3.8, 578, IRON, 1)
            p.rect(dx, 173, 1.25, 575, COPPER, 2)
            for j in range(16):
                p.rect(dx, 34 * j - 91, 7, 6, BULK, 4, hd=True)
        with p.place(g=(lift := p.group())):
            for t in [0, 1]:
                y = -113 + t * 345 + height
                p.rect(0, y, 43, 211, IRON, 3)
                p.rect(0, y, 34, 208, LAVENDER, 4)
                p.rect(0, y, 28, 209, BULK, 5)
                p.rect(0, y, 11, 193, IRON, 6)
                for sign in [-1, 1]:
                    p.rect(sign * 16, y, 2.5, 194, BRASS, 6)
                    p.rect(0, y + sign * 89, 48, 8, COPPER, 7)
                for j in range(-3, 4):
                    tooth(p, 0, y + j * 21, 11, 8, 180 if t else 0, p.ink["gold"], 9, hd=j % 2 == 0)
                p.rect(0, y + (-1 if t else 1) * 102, 42, 4, BRASS, 8)
        p.move(focus - 4.1, lift, 0, 51 * direction, 2.2, ease=1)
        p.move(focus - 1.88, lift, 0, -116 * direction, 2.58, ease=1)
        p.move(focus + 0.71, lift, 0, 65 * direction, 2.5, ease=1)
        for z in [51, 259]:
            c = at(p, 0, z)
            gear(p, 0, z, 39, IRON, LAVENDER, 11, 13, rim=COPPER, g=(w := p.group()))
            p.rotate(focus - 4.1, w, c, 163 * direction, 2.2, ease=1)
            p.rotate(focus - 1.88, w, c, -294 * direction, 2.58, ease=1)
            p.rotate(focus + 0.71, w, c, 131 * direction, 2.5, ease=1)
            p.dot(0, z, 36, BULK, 14)
            p.dot(0, z, 17, COPPER, 15)
            gem(p, 0, z, 11, 17, p.ink["lit"], 16)


def machines(p):
    with drift(p, "pumping gallery", 71.5, 0, 65, 20, layer=9, z=-365, fade=1.72):
        for n, x in enumerate([-846, -675, -406, -188, 26, 270, 459, 704, 891]):
            piston(p, x, 71.5 + x / 65, 1 if n % 2 else -1, 70 + 18 * (n % 3))
    # The water front rises when the first music box rings.
    with drift(p, "incoming tide", 71, 0, 16, 26, layer=9, z=-261, fade=1.72):
        with p.place(0, -53, g=(tide := p.group())):
            p.rect(0, -325, 1498, 651, ("14405a", 0.56), 1)
            mist(p, 0, -185, 1488, -371, ("249f9e", 0.66), 2)
            p.rect(0, 0, 1498, 3, ("73e5d3", 0.66), 3)
            p.glow(0, 1, 1499, 68, "64fff4", 4, 0.22)
            rng = Random(99003)
            for j in range(129):
                x = rng.uniform(-601, 605)
                v = -(rng.random() ** 2) * 73
                p.rect(
                    x,
                    v,
                    rng.uniform(3, 65),
                    rng.uniform(0.61, 1.88),
                    ("94ebcd", 0.49),
                    4,
                    hd=j % 3 != 0,
                )
            for sign in [-1, 1]:
                with p.place(g=(bubbles := p.group())):
                    for j in range(66):
                        x = rng.uniform(-659, 659)
                        y = rng.uniform(-464, -132)
                        d = rng.uniform(1.4, 8.8)
                        ring(p, x, y, d * 0.5, ("a5ffdf", 0.4), 6, hd=j % 3 != 0)
                        p.dot(x - d * 0.25, y + d * 0.21, d * 0.17, LAMP, 7, hd=True)
                p.move(68.8, bubbles, 53 * sign, 86 if sign == 1 else 125, 13.2, ease=1)
        p.move(65.5, tide, 0, 34, 3.4, ease=2)
        p.move(68.91, tide, 0, 163, 4.02, ease=1)
        p.move(72.94, tide, 0, 262, 7.3, ease=1)


def make(p):
    hall(p)
    machines(p)
