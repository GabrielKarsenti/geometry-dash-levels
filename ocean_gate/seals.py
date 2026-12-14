"""Two painted gates, each sealed by a different memory phrase."""

import itertools

from layout import X
from vectors import bezier, gem

from .art import bubbles, plane
from .atelier import mist, path, pivot, streak
from .banks import echo
from .lantern import lantern as beam
from .lantern import wader
from .motifs import GILT, GLINT, HONEY, INK, lantern, mon, tassel
from .nightwater import wall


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


def seal(p, index):
    late = bool(index)
    extra = 80 * index
    t = 72.12 + extra
    spot = 70.3 + extra
    box = p.route.musicboxes[index]
    scrollwork(p, box, index)
    beam(p, box, late)
    name = "daybreak" if late else "undertide"
    with plane(
        p,
        name + " | chamber",
        61.67 + extra,
        79.76 + extra,
        spot,
        cx=102,
        y=149 + 17 * index,
        speed=3.85,
        z=-451,
        layer=17,
        fade=2.15,
    ):
        # A carved swell faces the guardian. Two horizontal leaves meet
        # on one fine, gilt seam. Each spent beat extends that seam. This
        # post-slot light has no advance information about the double taps.
        burn = p.group(name + " | returned light")
        p.alpha(t - 12, burn, 0.09)
        p.alpha(t - 1.72, burn, 0.54, 1.65)
        p.alpha(t - 0.07, burn, 1, 0.13)
        p.alpha(t + 2.05, burn, 0, 3.36)
        edge = "ffae50" if late else "7ee7e9"
        lamps = []
        for key in box.notes:
            lamp = p.group()
            lamps.append(lamp)
            p.alpha(t - 11, lamp, 0)
            p.alpha(key.b + 0.16, lamp, 0.83, 0.27)
        for side in (-1, 1):
            gate = p.group(name + " | half " + str(side))
            p.move(61.96 + extra, gate, 0, -154 * side, 3.31, ease=1)
            p.move(t - 0.14, gate, 0, 312 * side, 2.91, ease=3)
            with p.place(0, 154 * side, g=gate, z=7):
                wall(p, side, late)
                for k, lamp in enumerate(lamps):
                    step = 454 / len(lamps)
                    x = (0.5 + k - len(lamps) / 2) * step
                    with p.place(x, side * 1.5, g=lamp, z=38):
                        p.rect(0, 0, step + 0.07, 2.3, edge, 0)
                        p.glow(0, 0, step * 2, 31, edge, 1, 0.47, hd=True)
        with p.place(g=burn, z=1):
            p.glow(0, 0, 545, 578, "ff8f34" if late else "159ecc", 0, 0.61)
            if late:
                p.dot(0, 0, 113, "ef753c", 1)
                p.dot(0, 0, 108, "ffb957", 2)
                p.glow(0, 0, 336, 234, "ffbc57", 4, 0.55)
            else:
                echo(p, 0, 0, 1.08, 2, "092646")
            p.glow(0, 0, 731, 78, edge, 38, 0.53)
            gem(p, 0, 0, 772, 4.2, edge, 39, hd=True)
        mist(p, 0, -48, 1157, 498, ("060c25", 0.52), 77)
        mist(p, 0, 124, 1091, -175, ("140e28", 0.38), 78)
        # The horizon lives on a real pair of splitting silk doors. Keep
        # the mountain tops in silhouette through the memory prompt.
        dusk = p.group(name + " | reading light")
        p.alpha(t - 13, dusk, 0.87)
        p.alpha(t - 4.57, dusk, 0.21, 1.03)
        p.alpha(t - 0.34, dusk, 0, 0.49)
        with p.place(g=dusk):
            mist(p, 0, 202, 1264, -359, ("050c22", 0.64), 79)
        wader(p, t, late, name)
    with plane(
        p,
        name + " | ebb",
        70.15 + extra,
        81.96 + extra,
        76 + extra,
        cx=87,
        y=147,
        speed=16,
        z=-292,
        layer=18,
        fade=1.87,
    ):
        for k in range(4):
            x = -384 + k * 247
            for h in (-1, 1):
                u, v = x + h * 41, h * 97
                if late:
                    lantern(p, u, v, 1.63, 0, lit=True, cord=21, hd=k % 3 == 2)
                    p.glow(u, v, 114, 119, "ff8837", 12, 0.41, hd=True)
                else:
                    # Distant mantas presage the larger one.
                    echo(p, u, v, 0.42 if k % 3 else 0.71, 0, "071d33", hd=k % 2 == 0, reverse=h < 0)
                    bubbles(p, u, v, 1.81, 451 + k + h, 10, 7, dx=25, height=66)
        for k in range(2):
            offset = k * 13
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
