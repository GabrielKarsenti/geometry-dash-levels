"""Two painted gates, each sealed by a different memory phrase."""

import itertools

from layout import X
from vectors import bezier, gem, mirrored

from .art import bubbles, plane
from .atelier import center, mist, path, pivot, streak
from .banks import echo
from .koi import ripple
from .motifs import GILT, GLINT, HONEY, INK, lantern, mon, tassel


def scrollwork(p, box, j):
    # Everything is attached to the source banner. No additional O/X symbols
    # and no persistent graphic at the reveal point or the failure scene.
    width = 43 * len(box.notes) + 125
    g = p.labels[box.name + " memory"]
    if j:
        # The high dash and a six-symbol card share the frame. Set the size
        # before the lock starts and allow some headroom for the progress bar.
        with p.place(layer=37):
            center_id = pivot(p, X(box.reveal) + 88, 284)
        p.scale(141.2, g, center_id, 0.89, 0.33)
        p.move(142.78, g, 0, -17, 0.46)
        p.zoom(144.001, 0.678, 0.42)
        p.zoom(148.22, 0.82, 1.15)
    with p.place(X(box.reveal) + 88, 283 + j, z=148, layer=37, g=g):
        p.rect(0, 0, width + 5.3, 53, "060918", 0)
        p.rect(0, 0, width + 3.5, 51, HONEY, 1)
        for k in (-1, 1):
            p.rect(0, k * 25.6, width + 5, 0.84, "f9b760", 4)
            x = (width / 2 + 5.82) * k
            p.rect(x, 0, 9.4, 55, "311828", 6)
            p.rect(x, 0, 6.45, 53, "b4422a", 7)
            p.rect(x, 0, 2.95, 51, "ec7034", 8)
            for a in (-1, 1):
                p.rect(x, a * 24, 13, 6, INK, 13)
                p.rect(x, a * 25, 10, 1.02, GILT, 14)
                gem(p, x, a * 30, 4, 6.54, GLINT, 15, hd=True)
            if not j:
                tassel(p, x, -25, 0.784, 14, mode=0, hd=True)
            mon(p, x, 0, 6.41, 15, dark=True, small=True)
            p.glow(x, 0, 29, 68, "ff893c", 23, 0.24, hd=True)
        # Fine brass dividers are outside the strokes of the original symbols.
        for k in range(1, len(box.notes)):
            x = 43 * (k - len(box.notes) / 2)
            p.rect(x, 0, 0.66, 33, "947247", 14, hd=True)
        gem(p, 0, 25, 16, 3, GLINT, 14, hd=True)


def lattice(p, side, late):
    ink = "1e1231" if late else "0b1931"
    wood = "672035" if late else "35203e"
    edge = "a85235" if late else "365176"
    with mirrored(p, horizontal=side < 0):
        p.rect(188, 0, 374, 491, ink, 0)
        p.rect(203, 0, 339, 452, wood, 1)
        mist(p, 165, 0, 499, 355, ("05142c", 0.75), 2, 90)
        for k in range(10):
            x = 47 + 33 * k
            p.rect(x, 0, 24.8, 451, ink, 3, hd=k % 3 == 2)
            p.rect(x + 8, 0, 1.3, 451, edge, 4, hd=True)
            p.rect(x + 6, 0, 1.4, 451, ("091021", 0.76), 4, hd=True)
        for y in (-155, -104, 104, 155):
            p.rect(190, y, 378, 19, wood, 5)
            p.rect(190, y + 7, 374, 1.2, edge, 6)
            p.rect(190, y - 6, 374, 2.9, ink, 6, hd=True)
            for k in range(7):
                gem(p, 35 + k * 51, y, 9, 6.6, edge, 7, hd=True)
        p.rect(12, 0, 25, 529, "0d0d26", 8)
        p.rect(10, 0, 14, 515, wood, 9)
        p.rect(17, 0, 2, 519, edge, 10)
        p.rect(2, 0, 1.3, 519, GILT, 10)
        p.rect(0, 0, 1.62, 519, HONEY, 11)
        for a in (-1, 1):
            p.line(16, 73 * a, 129, 150 * a, 7.5, ink, 8)
            p.line(16, 74 * a, 129, 151 * a, 2.3, edge, 9, hd=True)
            p.line(16, 73 * a, 123, 147 * a, 1.03, GILT, 10, hd=True)
            for k in (0, 1):
                mon(p, 160 + k * 143, 104 * a, 8.37, 10, dark=True, small=True, hd=True)
        for k in (1, 2):
            x = 156 * k + 31
            p.rect(x, 0, 34, 473, "0e1430", 11)
            p.rect(x, 0, 26, 472, wood, 12)
            p.rect(x, 0, 19, 470, ink, 13)
            gem(p, x, 0, 12, 155, edge, 14)
            gem(p, x, 0, 9, 120, ink, 15)
            mon(p, x, 0, 11, 17, small=True, dark=True, hd=True)
            p.glow(x, 0, 51, 318, "ff6936" if late else "6640ba", 22, 0.36, hd=True)
        p.glow(10, 0, 58, 455, "ff8f4e", 19, 0.32)
        p.glow(95, 136, 316, 199, "ff7437" if late else "b66277", 20, 0.16, hd=True)


def seal(p, index):
    late = bool(index)
    extra = 80 * index
    t = 72.12 + extra
    spot = 70.3 + extra
    box = p.route.musicboxes[index]
    scrollwork(p, box, index)
    name = "daybreak" if late else "undertide"
    with plane(
        p,
        name + " | chamber",
        61.67 + extra,
        79.76 + extra,
        spot,
        cx=133,
        y=149 + 17 * index,
        speed=4.8,
        z=-451,
        layer=17,
        fade=2.15,
    ):
        # The twin leaves first come together, and the image behind them
        # peels them apart at the resolution of the memory phrase.
        burn = p.group(name + " | returned light")
        p.alpha(t - 12, burn, 0.05)
        p.alpha(t - 1.65, burn, 0.67, 1.4)
        p.alpha(t - 0.23, burn, 1, 0.28)
        p.alpha(t + 2.55, burn, 0, 3.25)
        for side in (-1, 1):
            gate = p.group(name + " | half " + str(side))
            p.move(61.96+extra,gate,0,-154*side,3.31,ease=1)
            p.move(t-.14,gate,0,312*side,2.91,ease=3)
            with p.place(0,154*side,g=gate,z=7,s=1.52):
                first=len(p.ob)
                lattice(p,side,late)
                for q in p.ob[first:]:
                    q[2],q[3]=round(p.ox-(q[3]-p.oy),3),round(p.oy+(q[2]-p.ox),3)
                    q[6]=q.get(6,0)-90
        with p.place(g=burn, z=1):
            p.glow(0, 0, 528, 530, "ff8742" if late else "4cb3d5", 0, 0.73)
            if late:
                p.dot(0, 0, 106, "ef783e", 1)
                p.dot(0, 0, 98, "ffbd5c", 2)
            else:
                p.dot(0, 0, 98, "122644", 1)
                echo(p, 4, -1, 0.67, 2, "0a1e38")
            for k in range(4):
                ripple(p, 0, 0, 68 + k * 16, 7, GILT if late else "4986ae", hd=k > 1)
            p.glow(0, 0, 301, 390, "ff9d42" if late else "4da1bf", 5, 0.63)
            p.glow(0, 0, 649, 113, "ffcc72" if late else "75ffdc", 38, 0.37)
            gem(p, 0, 0, 828, 5.3, "ffe192" if late else "b0ffef", 39, hd=True)
        rotor = p.group(name + " | rotating lock")
        centerid = pivot(p)
        p.rotate(62 + extra, rotor, centerid, -112 if late else 79, 5.95, ease=3)
        p.rotate(68 + extra, rotor, centerid, 112 if late else -79, 3.94, ease=1)
        p.rotate(t, rotor, centerid, 152, 2.73, ease=3)
        p.alpha(t - 0.09, rotor, 0, 1.5)
        with p.place(g=rotor, z=42):
            p.dot(0, 0, 188, "11132b", 0)
            p.dot(0, 0, 179, "5b2138" if late else "1f304b", 1)
            p.dot(0, 0, 166, "1a1734", 2)
            for i, r in enumerate([90, 84, 76, 69, 38]):
                ripple(p, 0, 0, r, 3, GILT if i % 2 == 0 else "794846", hd=i % 2 == 1)
            for j in range(16):
                a = j * 22.5
                x, y = center(61, a)
                p.oval(*center(41, a), 54, 14, "75283c" if late else "333755", 4, a)
                gem(p, *center(42, a), 47, 6, "ae5040" if late else "396088", 5, a, hd=True)
                p.dot(x, y, 5.6, GILT, 7, hd=True)
                gem(p, *center(77, a), 9.47, 5.6, GILT, 7, a)
                if j % 2 == 0:
                    mon(p, *center(90, a), 6.3, 7, small=True, hd=True)
            mon(p, 0, 0, 27, 11, dark=True)
            p.glow(0, 0, 139, 117, "ff7438" if late else "cd6350", 23, 0.24)
            # One light comes on after each time slot, independent of whether
            # it was a hold or a skip. Nothing in the image gives the code away.
            for k, key in enumerate(box.notes):
                lamp = p.group()
                p.alpha(t - 11, lamp, 0)
                p.alpha(key.b + 0.16, lamp, 1, 0.19)
                a = 90 - k * 360 / len(box.notes)
                with p.place(*center(57, a), g=lamp, z=26):
                    gem(p, 0, 0, 9.4, 16.7, p.lights["ward"], 0, a - 90)
                    p.glow(0, 0, 55, 55, "ff873c", 1, 0.68)
        mist(p, 0, -48, 1157, 498, ("090e29", 0.66), 77)
        mist(p, 0, 124, 1091, -175, ("1b0f27", 0.42), 78)
    with plane(
        p,
        name + " | ebb",
        70.15 + extra,
        81.96 + extra,
        76 + extra,
        cx=87,
        y=147,
        speed=37,
        z=-292,
        layer=18,
        fade=1.87,
    ):
        for k in range(6):
            x = -414 + k * 179
            for h in (-1, 1):
                u, v = x + h * 41, h * 97
                if late:
                    lantern(p, u, v, 1.63, 0, lit=True, cord=21, hd=k % 3 == 2)
                    p.glow(u, v, 114, 119, "ff8837", 12, 0.41, hd=True)
                else:
                    # Distant mantas presage the larger one.
                    echo(p, u, v, 0.42 if k % 3 else 0.71, 0, "071d33", hd=k % 2 == 0, reverse=h < 0)
                    bubbles(p, u, v, 1.81, 451 + k + h, 10, 7, dx=25, height=66)
        for k in range(4):
            offset = k * 12
            pts = bezier(
                (-527, -116 + offset),
                (-88, 186 + offset),
                (196, -165 + offset),
                (572, 144 + offset),
                21,
            )
            path(p, pts, 1.32, ("b27046", 0.63) if late else ("3784a5", 0.54), 10, hd=k > 0)
            if k % 2:
                for a, b in itertools.pairwise(pts[::2]):
                    streak(p, *a, *b, 2.4, ("fbc585", 0.38), 11, hd=True)
        mist(p, 0, -6, 1106, 418, ("0b122d", 0.32), 14)


def locks(p):
    seal(p, 0)
    seal(p, 1)
