"""Common brass work and textiles. Local y is up. A rosette is a family crest."""

from math import atan2, degrees

from vectors import gem

from .atelier import blade, center, path, streak

GILT = "db9153"
HONEY = "ffcc79"
GLINT = "ffedb5"
BURNT = "743943"
WOOD = "8b3027"
PAINT = "cd4c2d"
INK = "101a2c"
BLACK = "090d1e"


def mon(p, x, y, r, z=0, *, dark=False, small=False, hd=None, light=True, brass=GILT):
    """Eight rice-grain petals around a riveted boss."""
    with p.place(x, y, s=r, z=z, hd=hd):
        p.dot(0, 0, 2.1, BLACK)
        p.dot(0, 0, 2, brass, 1)
        p.dot(0, 0, 1.8, INK if dark else "803e2c", 2)
        if small:
            p.dot(0, 0, 1.56, HONEY, 3)
            gem(p, 0, 0, 1.35, 0.27, BURNT, 4, 25, hd=True)
            gem(p, 0, 0, 1.35, 0.27, BURNT, 4, -25, hd=True)
            p.dot(-0.21, 0.32, 0.47, GLINT, 5, hd=True)
        else:
            for j in range(8):
                a = 45 * j
                p.oval(*center(0.51, a), 0.74, 0.338, brass if j % 3 else HONEY, 3, a)
                if light:
                    gem(p, *center(0.54, a), 0.56, 0.081, GLINT, 4, a, hd=True)
            p.dot(0, 0, 0.5, BURNT, 4)
            p.dot(0, 0, 0.38, HONEY, 5)
            p.dot(-0.04, 0.05, 0.18, GLINT, 6, hd=True)
        if light:
            gem(p, 0, 0.951, 0.72, 0.105, GLINT, 6, hd=True)


def tassel(p, x, y, s, z=0, *, mode=1, hd=None):
    # Coordinates measured from the top knot down to the weighted hem.
    with p.place(x, y, s=s, z=z, hd=hd):
        p.rect(0, -5, 1.2, 10, INK)
        p.dot(0, -4, 4.1, "763d2c", 1)
        p.dot(-0.23, -3.7, 2.63, HONEY, 2)
        p.dot(0, -8, 4, "ab5a36", 1)
        blade(p, 0, -15, 8.5, 16, "623028", 0)
        blade(p, 0.52, -15.2, 6.7, 15.1, GILT, 1)
        p.oval(0, -12.1, 4.1, 7.1, "e5a057", 2, hd=True)
        p.rect(0, -9, 4.5, 1, "502b24", 3)
        p.rect(0, -9.7, 4.7, 0.5, HONEY, 4)
        if mode:
            streak(p, -1, -9, -2.15, -23, 0.86, GLINT, 5, hd=True)
            streak(p, -0.57, -9, -0.7, -22, 1, GLINT, 5, hd=True)
            streak(p, 1, -9, 1.9, -23, 1, BURNT, 5, hd=True)
            p.oval(-1.1, -5, 1.2, 2.4, GLINT, 5, hd=True)


def braid(p, x, y, u, v, sag, w, z=0, *, gold=GILT, steps=10, hd=None, twist=False):
    pts = []
    with p.place(z=z, hd=hd):
        for j in range(steps + 1):
            a = j / steps
            pts.append((x + (u - x) * a, y + (v - y) * a - 4 * sag * a * (1 - a)))
        path(p, pts, w, "4d2d30", 0)
        path(p, [(a, b + 0.06 * w) for a, b in pts], 0.66 * w, gold, 1)
        for j, (a, b) in enumerate(pts[1:]):
            c, d = pts[j]
            if j % 2 == 0 or twist:
                streak(p, c, d + 0.24 * w, a, b + 0.24 * w, 0.36 * w, HONEY, 2, hd=True)
                angle = degrees(atan2(b - d, a - c))
                if twist:
                    p.rect(a, b, w * 0.16, w * 0.88, "83422c", 2, angle + 31, hd=True)
                    # One short interlaced thread is enough at distance.
                    gem(p, (a + c) * 0.5, (b + d) * 0.5, w * 0.27, w, GILT, 3, angle - 43, hd=True)


def paper(p, x, y, s, z=0, *, col="ffdc9f", hd=None):
    with p.place(x, y, s=s, z=z, hd=hd):
        p.line(0, 0, -1.3, -3.4, 1.45, col)
        p.line(-1.3, -3.4, 1.5, -3, 1.32, col)
        p.line(1.5, -3, -0.37, -7.6, 1.42, col)
        gem(p, -0.37, -8.2, 2.8, 3.8, col, 1)


def lantern(p, x, y, s=1, z=0, *, hd=None, lit=True, c="f05e31", cord=8, tails=True):
    with p.place(x, y, s=s, z=z, hd=hd):
        if cord:
            p.rect(0, cord / 2 + 6, 1, cord, INK)
        if lit:
            p.glow(0, 0, 49, 54, "ff692f", 0, 0.46)
        p.oval(0, 0, 12.7, 17.5, INK, 1)
        p.oval(0, 0, 11.2, 16.5, c, 2)
        p.oval(-0.3, 1, 8.1, 12.7, "ffa14f", 3)
        p.oval(-1, 1, 4.6, 11, HONEY, 4, hd=True)
        if tails:
            tassel(p, 0, -7, 0.42, 2, mode=0, hd=True)
        for k in (-1, 1):
            p.rect(0, k * 7.7, 8.6, 2.8, INK, 5)
            p.rect(0, k * 7.4, 7.8, 0.6, GILT, 6, hd=True)
            p.rect(0, k * 4, 10.6, 0.5, BURNT, 6, hd=True)
            p.rect(k * 3, 0, 0.55, 13, "ae4326", 6, hd=True)
        if lit:
            p.glow(0, 0, 23, 24, "ff8d37", 7, 0.47)
            gem(p, 0, 0.4, 2.8, 7.6, p.lights["ward"], 8, hd=True)


def smallgate(p, x, y, s, z=0, *, col=None, rim=None, ink=None, hd=None, detail=True):
    """Flat silhouette of a distant torii with upswept black ends."""
    ink = ink or p.lights["ink"]
    rim = rim or p.lights["range"]
    col = col or ink
    with p.place(x, y, s=s, z=z, hd=hd):
        for t in (-1, 1):
            p.rect(12.8 * t, 15, 3.64, 31, col, 0, 4.5 * t)
            p.rect(13.7 * t, 3, 4.9, 6.2, ink, 1)
            p.rect(18.7 * t, 30.85, 8.7, 3.6, ink, 3, t * 12)
            if detail:
                p.rect(11.67 * t, 17, 0.6, 25, rim, 2, t * 4.5, hd=True)
                p.rect(18.7 * t, 32.28, 8.9, 0.58, rim, 4, t * 12, hd=True)
        p.rect(0, 23, 36, 2.37, col, 1)
        p.rect(0, 26.2, 3.6, 6, col, 2)
        p.rect(0, 28.6, 38, 2.6, col, 2)
        p.rect(0, 30, 31.4, 3.8, ink, 3)
        if detail:
            p.rect(0, 31.6, 31.35, 0.54, rim, 4, hd=True)
            gem(p, 0, 26.5, 2.6, 4.3, GILT, 4, hd=True)
