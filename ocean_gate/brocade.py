"""The guardian's original woodblock scroll returns on its turning fins."""

import math
from random import Random

import shapely
from shapely.geometry import LineString, Polygon

from vectors import bezier

from .atelier import path, streak


def engrave(p, boundary, far):
    # Engrave on the local fin, including the animation's anchor.
    # Offset into the silhouette so no loose fleck can escape at the tips.
    skin = Polygon(boundary).buffer(0).buffer(-2.12)

    def carve(coords, color, w, hd=False):
        pieces = shapely.get_parts(skin.intersection(LineString(coords)))
        for part in pieces:
            if part.geom_type == "LineString" and part.length > 2.15:
                path(p, list(part.coords), w, color, 0, hd=hd)

    gild = "ffbf64"
    pearl = "ffedbf"
    r = Random(514 if far else 137)
    with p.place(z=7):
        for j in range(4):
            if far:
                pts = bezier(
                    (-168, 65 + j * 6), (-99, 80 - 4 * j), (-104, 16 - j * 5), (-11, -23 - j * 8), n=16
                )
            else:
                pts = bezier(
                    (-155, -124 + j * 7),
                    (-94, -133 + 9 * j),
                    (-74, -44 - j * 5),
                    (4, -38 + 7 * j),
                    n=16,
                )
            carve(pts, (gild, 0.73 if j == 0 else 0.37, True), 1.26 if j == 0 else 0.86, hd=j > 0)
        for j, (x, y, radius) in enumerate(
            ((-103, 28, 11), (-76, 9, 5), (-58, -6, 8))
            if far
            else ((-120, -110, 8.6), (-94, -88, 6.7), (-77, -71, 12.1), (-58, -57, 8), (-40, -44, 10.1))
        ):
            pts = []
            for i in range(23):
                u = i / 22
                angle = u * math.pi * 2.39 - 0.42
                q = (1 - u * 0.93) * radius
                pts.append((x + q * math.sin(angle), y + q * math.cos(angle)))
            carve(pts, (gild, 0.91), 1.02, hd=j % 2 == 0)
            carve([(a, b + 2.5) for a, b in pts[1:11]], (pearl, 0.55), 0.67, hd=True)
            for _ in range(6):
                a, b = x + r.uniform(-17, 12), y + r.uniform(-11, 17)
                if shapely.contains_xy(skin, a, b):
                    size = r.uniform(0.65, 1.78)
                    p.oval(a, b, size, size * 0.68, pearl, 1, 15, hd=True)
            if j % 2:
                p.glow(x, y, 34, 16, "ff9b37", 1, 0.26, -39 if far else 41, hd=True)


def wake(p):
    gilt = p.group("flight | trail of foam")
    p.alpha(179, gilt, 0)
    p.alpha(184.79, gilt, 0.86, 1.24)
    p.alpha(186.53, gilt, 0.37, 1.82)
    rng = Random(534)
    with p.place(g=gilt, z=-27):
        for j in range(3):
            g = p.group()
            t = 184.36 + 0.56 * j
            p.alpha(181, g, 0)
            p.alpha(t, g, 1, 0.53)
            p.move(t, g, -141 - j * 22, -17 + j * 12, 2.47, ease=3)
            p.alpha(t + 1.05, g, 0, 1.42)
            with p.place(g=g):
                pts = bezier(
                    (-14, -26 - j * 3),
                    (-36, -50 - j * 5),
                    (-109, -64 + j * 14),
                    (-183, -67 + j * 8),
                    n=16,
                )
                path(p, pts, 0.89, ("ffc268", 0.77, True), 1, hd=True)
                for i, (a, b) in enumerate(pts):
                    x = a + rng.uniform(-4, 4)
                    y = b + rng.uniform(-9, 10)
                    streak(p, x, y, x + rng.uniform(4, 14), y + 2, 1.41, "fff2c9", 2, hd=i % 2 == 0)
                    if i % 3 == 1:
                        p.glow(x, y, 30, 21, "ff9c20", 3, 0.45, hd=True)
