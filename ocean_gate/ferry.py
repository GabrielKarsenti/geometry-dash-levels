"""The lantern ferry: a soul carrying a light into the ocean.

ferry(p) draws a ceremonial river ferry in side view, bound to the RIGHT, as if
gliding just above the mist of the lantern causeway: a long flared lacquer hull
with gilt gunwale and a curved dark-vermilion stripe; a small curtained pavilion
lit from within, where a seated passenger holds a tiny light; a ferryman at the
stern oar under a lantern pole; a lantern leading from the bow; and a raked mast
carrying a dark coral silk sail painted with a flying crane, gilt edged, its
long pennant streaming ahead from the yard.

Local waterline y=0. Art stays inside x -146..146, y -19..139, relative z 0..44.
Primitives: 211, 3621, 3624, 3628, 693 and small 1888 lantern glows only.
"""

from math import pi, sin

from vectors import bezier, gem

from .atelier import blade, path, poly, streak, taper

INK = "071629"
HULL = "0a1d2f"
FLANK = "11293e"
BEVEL = "2a5a63"
PLANK = "153349"
GOLD = "c8964c"
GILT = "e6bd72"
BRASS = "8a6a3e"
POLE = "3a3024"
VERM = "8a3226"
VERM2 = "a8412d"
LACQ = "5e2420"
AMBER = "e29a4c"
HONEY = "f2c27a"
CREAM = "e4d5b5"
CREAM_SHADE = "b8aa92"
CREAM_LINE = "cbbd9f"
FEATHER = "2c2229"
BEAK = "c49a58"
CORAL = "7a3238"
CORAL_LIT = "98463f"
CORAL_SHEEN = "a8524a"
CORAL_DEEP = "57232f"
SEAM = "66292f"
WOOD = "1b2230"
ROPE = "2c4b55"
ROOF = "131c28"
ROOF_LIT = "1d2b38"
FIGURE = "0e2131"
STRAW = "5a4630"

SHEER = bezier((-140, 28), (-78, 10), (58, 8), (142, 46), 16)
BOW = bezier((142, 46), (130, 30), (124, 10), (108, -6), 6)
KEEL = bezier((108, -6), (64, -19), (-48, -19), (-112, -6), 12)
STERN = bezier((-112, -6), (-124, 2), (-132, 14), (-140, 28), 6)

SAIL_TOP = bezier((6, 128), (28, 131), (50, 134), (72, 133), 6)
LEECH = bezier((72, 133), (88, 108), (90, 66), (76, 38), 8)
FOOT = bezier((76, 38), (56, 32), (26, 30), (8, 34), 6)
LUFF = bezier((8, 34), (0, 62), (0, 100), (6, 128), 8)

ROOF_LOW = bezier((-92, 51), (-70, 43), (-26, 43), (-4, 51), 6)
ROOF_TOP = bezier((-82, 56), (-64, 66), (-32, 66), (-14, 56), 6)


def drop(pts, f):
    """Lower a curve by f(t), t running 0..1 along it."""
    n = len(pts) - 1
    return [(x, y - f(i / n)) for i, (x, y) in enumerate(pts)]


def between(a, b, t):
    return [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(a, b)]


def lantern(p, x, y, s, z, alpha=0.32):
    """A paper lantern: warm shell, honey core, dark caps, a gilt tassel."""
    p.glow(x, y, 16 * s, 19 * s, "ff9a48", z, alpha)
    p.oval(x, y, 6.4 * s, 8.4 * s, "a9502c", z + 1)
    p.oval(x - 0.3 * s, y + 0.2 * s, 4.8 * s, 7.4 * s, AMBER, z + 2)
    p.oval(x - 0.7 * s, y + 0.5 * s, 2 * s, 5.4 * s, HONEY, z + 3)
    for k in (-1, 1):
        p.rect(x, y + k * 4.1 * s, 3.8 * s, 1.1 * s, "24161a", z + 4)
        p.line(
            x + k * 1.6 * s, y - 3.3 * s, x + k * 1.6 * s, y + 3.3 * s, 0.35, "b4602f", z + 4, hd=True
        )
    p.line(x, y - 4.6 * s, x, y - 7.6 * s, 0.5, GOLD, z + 4, hd=True)
    gem(p, x, y - 8.4 * s, 1.1 * s, 2.2 * s, GOLD, z + 4, hd=True)


def rigging(p):
    p.line(38, 135, 136, 46, 0.6, ROPE, 1, hd=True)
    p.line(38, 135, -128, 30, 0.6, ROPE, 1, hd=True)
    p.line(80, 38, 98, 30, 0.6, ROPE, 1, hd=True)
    p.line(5, 33, -6, 17, 0.6, ROPE, 1, hd=True)


def mast(p):
    p.line(24, 14, 38.2, 136.5, 2.6, WOOD, 3)
    p.line(25.4, 16, 38.9, 134, 0.7, BRASS, 4, hd=True)
    gem(p, 38.3, 137.4, 2.2, 3, GOLD, 4)


def sail(p):
    outline = SAIL_TOP + LEECH[1:] + FOOT[1:] + LUFF[1:-1]
    poly(p, outline, CORAL, 6)
    left, right = LUFF[::-1], LEECH

    def seam(t):
        return between(left, right, t)

    # Few large planes: shade at the luff, the belly catching light, a sheen.
    poly(p, seam(0) + seam(0.16)[::-1], CORAL_DEEP, 7)
    poly(p, seam(0.46) + seam(0.9)[::-1], CORAL_LIT, 7)
    poly(p, seam(0.6) + seam(0.78)[::-1], CORAL_SHEEN, 8, hd=True)
    for t in (0.2, 0.36, 0.52, 0.68, 0.84):
        path(p, seam(t), 0.7, SEAM, 9, hd=True)
    path(p, outline, 1.5, GOLD, 15, closed=True)
    path(p, LEECH, 0.6, GILT, 16, hd=True)
    # Yard, boom and the pennant streaming ahead from the yard arm.
    p.line(1, 128.6, 77, 134.6, 2, WOOD, 14)
    p.line(4, 33.2, 81, 38.2, 1.8, WOOD, 14)
    for x, y in ((1, 128.6), (77, 134.6), (4, 33.2), (81, 38.2)):
        gem(p, x, y, 1.6, 2.6, GOLD, 15, hd=True)
    pen = bezier((76, 134), (94, 138), (108, 124), (130, 128), 10)
    taper(p, pen, [4.2, 0.8], VERM, 12)
    path(p, pen[1:-2], 0.6, GILT, 13, hd=True)
    streak(p, 128, 128, 137, 131, 1.1, VERM, 12)
    streak(p, 128, 127.5, 136, 123.5, 1.1, VERM, 12)


def crane(p):
    """A hand drawn crane flying ahead across the sail, wings raised."""
    far = bezier((40, 84), (38, 96), (28, 104), (14, 108), 5)
    poly(p, far + [(12, 103), (17, 101), (13, 96), (20, 93), (28, 86), (34, 82)], CREAM_SHADE, 9)
    poly(p, [(14, 108), (12, 103), (17, 101), (13, 96), (19, 99), (20, 104)], FEATHER, 10)
    gem(p, 27.5, 77.5, 3.4, 10, FEATHER, 9, 108)
    p.line(30, 77.5, 12, 71, 0.9, BEAK, 9)
    p.line(31, 76, 13, 68.5, 0.9, BEAK, 9)
    p.oval(40, 81, 24, 9.5, CREAM, 10, 14)
    p.oval(38.5, 79.2, 18, 4, "c6b799", 10, 14, hd=True)
    taper(p, bezier((48, 84), (56, 88), (62, 95), (70, 97), 6), [5, 2.4], CREAM, 10)
    p.oval(71, 97.2, 5.4, 3.8, CREAM, 11, -5)
    gem(p, 70.4, 99, 2.4, 1.4, "9e3226", 12)
    streak(p, 73.4, 96.8, 81, 95, 1.4, BEAK, 11)
    p.oval(72.2, 97.6, 0.9, 0.9, FEATHER, 12, hd=True)
    near = bezier((47, 86), (53, 102), (42, 116), (26, 124), 6)
    trailing = [(20, 119), (25, 116), (18, 111), (24, 108), (19, 102), (27, 97), (32, 90), (38, 85)]
    poly(p, near + trailing, CREAM, 11)
    poly(p, [(26, 124), (20, 119), (25, 116), (18, 111), (24, 108), (30, 112), (33, 119)], FEATHER, 12)
    for a, b in (((44, 90), (31, 116)), ((40, 88), (25, 109)), ((46, 96), (37, 118))):
        streak(p, *a, *b, 0.6, CREAM_LINE, 12, hd=True)


def hull(p):
    outline = SHEER + BOW[1:] + KEEL[1:] + STERN[1:-1]
    poly(p, outline, HULL, 14)
    inner = SHEER[1:-1]
    poly(p, inner + drop(inner, lambda t: 4 + 13 * sin(pi * t))[::-1], FLANK, 15)
    path(p, drop(inner, lambda t: 9 + 10 * sin(pi * t))[1:-1], 0.8, BEVEL, 16, hd=True)
    for ctrl in (
        ((-128, 12), (-70, -4), (50, -6), (122, 24)),
        ((-118, 2), (-60, -11), (40, -12), (112, 8)),
    ):
        path(p, bezier(*ctrl, 10), 0.7, PLANK, 15, hd=True)
    # The curved vermilion stripe with gilt edges and rivets.
    top = drop(inner, lambda t: 3.2)
    bot = drop(inner, lambda t: 6.2 + 3.5 * sin(pi * t))
    poly(p, top + bot[::-1], VERM, 17)
    path(p, drop(inner, lambda t: 4.2 + 1.2 * sin(pi * t))[2:-2], 0.9, VERM2, 18, hd=True)
    path(p, top, 0.8, GOLD, 18, hd=True)
    path(p, bot, 0.8, GOLD, 18)
    for x, y in drop(inner, lambda t: 4.7 + 1.75 * sin(pi * t))[2:-2:2]:
        gem(p, x, y, 1.3, 1.3, GILT, 19, hd=True)
    path(p, SHEER, 2, GOLD, 19)
    path(p, drop(SHEER, lambda t: -0.6)[1:-1], 0.7, GILT, 20, hd=True)
    # Gilt wave carving at the bow, upswept stem and stern posts.
    for ctrl in (
        ((104, 24), (110, 30), (118, 29), (121, 24)),
        ((110, 20), (116, 25), (124, 24), (126, 19)),
    ):
        path(p, bezier(*ctrl, 5), 0.8, GILT, 18, hd=True)
    stem = bezier((132, 38), (139, 46), (142, 54), (140, 61), 5)
    taper(p, stem, [4.2, 1.6], HULL, 14)
    path(p, stem, 0.8, GOLD, 15, hd=True)
    gem(p, 140.2, 62.2, 2, 3.2, GOLD, 16)
    sternpost = bezier((-134, 24), (-139, 28), (-142, 33), (-142, 38), 4)
    taper(p, sternpost, [3.6, 1.4], HULL, 14)
    path(p, sternpost, 0.7, GOLD, 15, hd=True)


def pavilion(p):
    p.glow(-48, 30, 96, 40, "ff9a4a", 21, 0.26)
    p.rect(-48, 17.5, 72, 5, "1a1820", 22)
    p.rect(-48, 20.2, 72, 0.8, GOLD, 23, hd=True)
    p.rect(-48, 31.5, 60, 23, AMBER, 22)
    p.rect(-48, 26.5, 56, 11, HONEY, 23)
    # The passenger: a seated silhouette holding a tiny light.
    blade(p, -36, 26, 9, 11, "3a1c20", 24)
    p.oval(-36, 33.2, 3.6, 4, "3a1c20", 24)
    gem(p, -31.5, 27, 1.8, 2.6, "ffd894", 25)
    p.glow(-31.5, 27, 10, 10, "ffb35a", 25, 0.5, hd=True)
    for x in (-80, -48, -16):
        p.rect(x, 32.5, 2.6, 25, LACQ, 26)
        gem(p, x, 21.6, 3.4, 1.4, GOLD, 27, hd=True)
    for x0, x1 in ((-78.7, -49.3), (-46.7, -17.3)):
        xc = (x0 + x1) / 2
        hem = bezier((x0, 39), (x0 + 8, 34.5), (x1 - 8, 34.5), (x1, 39), 6)
        poly(p, [(x0, 45), (x1, 45)] + hem[::-1], VERM, 27)
        path(p, hem, 0.8, VERM2, 28)
        for y in (41, 43):
            p.line(x0 + 1, y, x1 - 1, y, 0.5, "6f281f", 28, hd=True)
        p.oval(xc, 45.2, x1 - x0 + 0.6, 2.8, "6e2a22", 29)
        p.line(xc, 44, xc, 37.5, 0.5, GOLD, 30, hd=True)
        gem(p, xc, 36.5, 1.4, 2.6, GOLD, 30)
    path(p, drop(ROOF_LOW, lambda t: 1.4), 1.6, "3a1a1c", 30)
    poly(p, ROOF_LOW + ROOF_TOP[::-1], ROOF, 31)
    poly(p, between(ROOF_LOW, ROOF_TOP, 0.45) + ROOF_TOP[::-1], ROOF_LIT, 32)
    for t in (0.3, 0.55, 0.8):
        path(p, between(ROOF_LOW, ROOF_TOP, t), 0.6, "2a3a48", 33, hd=True)
    taper(p, ROOF_TOP, [2.6, 2.6], "0c1420", 33)
    path(p, ROOF_LOW, 1.2, GOLD, 34)
    gem(p, -83.5, 57.2, 2, 3.4, GOLD, 34, 30)
    gem(p, -12.5, 57.2, 2, 3.4, GOLD, 34, -30)
    gem(p, -93, 52.4, 1.6, 4, GILT, 34, 50, hd=True)
    gem(p, -3, 52.4, 1.6, 4, GILT, 34, -50, hd=True)
    for x in (-89, -7):
        p.line(x, 50.3, x, 46, 0.5, POLE, 35)
        lantern(p, x, 41.5, 0.8, 36, 0.3)
        streak(p, x, 36, x, 14, 1.2, "7a5230", 21)


def ferryman(p):
    p.line(-121, 36, -142.6, -9.5, 1.8, "4a3b2b", 25)
    gem(p, -139.6, -5, 3.6, 12, "4a3b2b", 25, 155)
    blade(p, -116, 33, 9, 20, FIGURE, 26)
    p.oval(-115.5, 45.4, 4.4, 4.8, FIGURE, 26)
    p.line(-114.5, 38, -121, 35.5, 1.7, FIGURE, 27)
    blade(p, -115.5, 48.4, 14, 4.2, STRAW, 28)
    p.line(-122, 46.6, -109, 46.6, 0.6, GOLD, 28, hd=True)
    # Stern lantern pole with a crook.
    path(p, bezier((-132, 26), (-134, 44), (-135, 60), (-134, 72), 5), 1.1, POLE, 13)
    p.line(-134, 72, -138.5, 70.5, 1, POLE, 13)
    p.line(-138.5, 70.5, -138.5, 68.5, 0.5, POLE, 13)
    lantern(p, -138.5, 63, 0.85, 36, 0.3)


def bowlight(p):
    """The light the ferry carries out to sea, on a long curved pole."""
    path(p, bezier((114, 32), (122, 56), (128, 82), (136, 98), 6), 1.3, POLE, 13)
    p.line(136, 98, 136, 93, 0.5, POLE, 13)
    lantern(p, 136, 86, 1.25, 38, 0.42)
    streak(p, 136, 74, 134, 10, 1.4, "8a5e34", 21)


def ferry(p):
    rigging(p)
    mast(p)
    sail(p)
    crane(p)
    hull(p)
    bowlight(p)
    pavilion(p)
    ferryman(p)
