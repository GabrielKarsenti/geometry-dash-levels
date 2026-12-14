"""Inner court doors: lacquer and woodcut leaves behind the memory locks.

wall(p, side, late) paints one leaf in that leaf's own frame. side=1 is the
upper leaf (y 0..265), side=-1 the lower leaf (y -265..0). The leaves meet on
the seam y=0 and travel vertically. Both share one temple frame (lintel,
pillars, kumiko wings, seam beam). The upper leaf carries a breaking wave and a
running-wave frieze; the lower leaf a manta gliding over the seabed and a frieze
of scales, so the closed pair reads as a single carved mural.
Local y is up, angles CCW, z relative 0..34. Static artwork only. No circles,
no O or X shapes, nothing that resembles slots, orbs or pads.

Pieces per leaf: upper 231 (105 non-hd), lower 241 (106 non-hd).
"""

from itertools import pairwise

from canvas import mix
from vectors import gem

from .atelier import blade, streak

MIDNIGHT = {
    "ink": "060a1d",
    "field": "0d1636",
    "far": "090f27",
    "lac": "111d45",
    "wood": "1c1b3d",
    "pillar": "173d4b",
    "water": "1c5061",
    "water2": "123249",
    "relief": "3d7580",
    "foam": "84aba3",
    "bronze": "6a5236",
    "gold": "9f824d",
}

SUNRISE = {
    "ink": "14071a",
    "field": "2e1030",
    "far": "1f0a24",
    "lac": "3b1537",
    "wood": "4e1a2e",
    "pillar": "7a2929",
    "water": "6a2640",
    "water2": "44183a",
    "relief": "96504a",
    "foam": "cf9f74",
    "bronze": "8a5932",
    "gold": "bd8a48",
}


def wedge(p, x, y, w, h, c, z=0, a=0, **kw):
    """Right triangle filling half of a w x h box. With w, h > 0 the square corner
    sits at the bottom right; a negative w moves it left, a negative h moves it up."""
    return p.shape(693, x, y, w, h, c, z, a, **kw)


def wall(p, side, late):
    k = SUNRISE if late else MIDNIGHT
    s = 1 if side > 0 else -1
    p.rect(0, side * 132.5, 970, 265, k["ink"], 0, hd=False)
    frame(p, s, k)
    if s > 0:
        swells(p, k)
        wave(p, k)
    else:
        scales(p, k)
        manta(p, k)


def frame(p, s, k):
    """Shared temple construction. 68 non-hd + 79 hd (plus the base rect)."""

    def Y(v):
        return s * v

    # Lacquer field, darkening away from the seam. 5 N
    for j in range(5):
        lo, hi = 53 * j, min(265, 53 * j + 53.3)
        p.rect(0, Y((lo + hi) / 2), 970, hi - lo, mix(k["field"], k["far"], j / 4), 1)
    # Recessed mural, frieze and wing panels. 4 N
    p.rect(0, Y(87), 490, 146, k["lac"], 2)
    p.rect(0, Y(193), 490, 42, k["far"], 2)
    for sx in (-1, 1):
        p.rect(sx * 374, Y(124), 214, 216, k["lac"], 2)
    # Kumiko wings. Per side: 5 slats + 4 rails + 4 cell lozenges N,
    # 5 slat lights + 10 pegs + 4 lozenge veins hd.
    for sx in (-1, 1):
        for j in range(5):
            x = sx * (290 + 42 * j)
            p.rect(x, Y(124), 5, 216, k["wood"], 3)
            p.rect(x + 1.4, Y(124), 1.2, 214, k["bronze"], 4, hd=True)
        for v in (44, 98, 152, 206):
            p.rect(sx * 374, Y(v), 214, 5, k["wood"], 4)
        for v in (98, 152):
            for j in range(5):
                gem(p, sx * (290 + 42 * j), Y(v), 7, 7, k["bronze"], 5, hd=True)
        for j in range(4):
            x = sx * (311 + 42 * j)
            gem(p, x, Y(29), 36, 10, k["water2"], 5)
            gem(p, x, Y(29), 24, 2.4, k["bronze"], 6, hd=True)
    # Pillars, plinths, capitals and braces. Per side: 5 N, 4 hd.
    for sx in (-1, 1):
        x = sx * 258
        p.rect(x, Y(130), 18, 260, k["pillar"], 20)
        p.rect(x - 4.5, Y(130), 2, 252, k["bronze"], 21, hd=True)
        p.rect(x + 7, Y(130), 3, 260, k["ink"], 21, hd=True)
        p.rect(x, Y(20), 28, 16, k["wood"], 22)
        p.rect(x, Y(28.2), 30, 1.8, k["gold"], 23, hd=True)
        p.rect(x, Y(222), 30, 14, k["wood"], 22)
        p.rect(x, Y(214.6), 32, 1.8, k["gold"], 23, hd=True)
        for d in (-1, 1):
            wedge(p, x + d * 16, Y(207), -d * 14, -s * 16, k["wood"], 22)
    # Mural frame with bronze corner fittings. 5 N, 4 hd.
    p.rect(0, Y(166), 506, 12, k["wood"], 24)
    p.rect(0, Y(161), 494, 1.8, k["gold"], 25, hd=True)
    p.rect(0, Y(171), 506, 1.4, k["ink"], 25, hd=True)
    for sx in (-1, 1):
        p.rect(sx * 247, Y(86), 6, 172, k["wood"], 24)
        p.rect(sx * 244.6, Y(86), 1.2, 146, k["gold"], 25, hd=True)
        wedge(p, sx * 235, Y(151), sx * 18, -s * 18, k["bronze"], 25)
    # Lintel and bracket blocks. 16 N, 26 hd.
    p.rect(0, Y(247.5), 970, 35, k["wood"], 27)
    p.rect(0, Y(259.5), 970, 6, k["pillar"], 28)
    p.rect(0, Y(231), 970, 2, k["gold"], 28, hd=True)
    p.rect(0, Y(228.6), 970, 2.8, k["ink"], 28)
    for j in range(13):
        x = -450 + 75 * j
        p.rect(x, Y(222), 18, 11, k["wood"], 29)
        p.rect(x, Y(217.4), 20, 1.6, k["bronze"], 30, hd=True)
    for j in range(12):
        gem(p, -412.5 + 75 * j, Y(247.5), 22, 5, k["bronze"], 29, hd=True)
    # Seam beam. Plain on purpose: no studs that could pass for slot lights. 2 N, 3 hd.
    p.rect(0, Y(6.5), 970, 13, k["wood"], 32)
    p.rect(0, Y(1), 970, 2, k["gold"], 33)
    p.rect(0, Y(12.4), 970, 1.2, k["ink"], 33, hd=True)
    for sx in (-1, 1):
        gem(p, sx * 240, Y(7), 400, 3, k["bronze"], 33, hd=True)


def band(p, x, y, length, h, k, z):
    """A flat gilt mist band with pointed ends. 3 N, 1 hd."""
    p.rect(x, y, length, h, k["bronze"], z)
    for d in (-1, 1):
        gem(p, x + d * length / 2, y, h * 2.4, h, k["bronze"], z)
    p.rect(x, y + h * 0.15, length * 0.8, h * 0.22, k["gold"], z + 1, hd=True)


def swells(p, k):
    """Upper frieze: a running wave of long swells, each with a curling crest. 8 N, 8 hd."""
    for j in range(8):
        x = -210 + 60 * j
        gem(p, x, 188, 62, 16, k["water"], 6)
        gem(p, x + 14, 197, 8, 24, k["foam"], 7, -60, hd=True)


def scales(p, k):
    """Lower frieze: a chain of long scales with gilt veins. 10 N, 10 hd."""
    for j in range(10):
        x = -207 + 46 * j
        gem(p, x, -193, 46, 15, k["water"], 6)
        gem(p, x, -193, 28, 3, k["gold"], 7, hd=True)


CLAWS = (
    (112, 113, 4, 14, -20),
    (115, 103, 4, 12, -2),
    (110, 94, 3.6, 11, 28),
    (119, 121, 3, 10, -58),
    (101, 89, 3, 9, 60),
)
SPRAY = (
    (12, 152, 30),
    (24, 148, -30),
    (38, 155, 10),
    (52, 149, -50),
    (64, 156, 20),
    (78, 150, -15),
    (92, 155, 35),
    (104, 146, -40),
    (116, 138, 15),
    (127, 129, -25),
)


def wave(p, k):
    """Upper mural: a great breaking wave, a far swell and a second crest. 28 N, 39 hd."""
    W, D, F, B = k["water"], k["water2"], k["foam"], k["bronze"]
    line = mix(k["lac"], F, 0.2)
    # Woodcut sky lines. 6 hd
    for y in (96, 106, 116, 126, 136, 146):
        p.rect(0, y, 476, 1.3, line, 7, hd=True)
    # Gilt mist. 6 N, 2 hd
    band(p, -120, 146, 150, 9, k, 8)
    band(p, 170, 132, 110, 8, k, 8)
    # Far swell on the left. 2 N, 1 hd
    wedge(p, -202.5, 41, 75, 54, D, 10)
    wedge(p, -142.5, 41, -45, 54, D, 10)
    streak(p, -240, 14, -165, 68, 2.5, F, 11, hd=True)
    # Main wave: long back slope rising to x=40, steep shadowed face. 5 N, 7 hd
    wedge(p, -102.5, 77, 285, 126, W, 12)
    wedge(p, 79, 77, -78, 126, D, 12)
    for j, d in enumerate((40, 80, 120, 160, 200)):
        streak(p, -245 + d, 14, 40, 14 + 126 * (285 - d) / 285, 2, D, 13, hd=j % 2 == 0)
    for t in (20, 40, 60):
        streak(p, 40, 140 - 126 * t / 78, 118 - t, 14, 1.6, W, 13, hd=True)
    streak(p, -230, 15, 34, 131, 1.6, B, 13, hd=True)
    streak(p, -245, 14, 40, 140, 5, F, 14)
    # Foam teeth blown back along the crest. 3 N, 3 hd
    for j, t in enumerate((0.36, 0.5, 0.62, 0.74, 0.84, 0.93)):
        gem(p, -245 + 285 * t, 17 + 126 * t, 3, 12, F, 15, 40, hd=j % 2 == 0)
    # The curling lip, its hollow, the inner tongue and the claws. 5 N, 3 hd
    gem(p, 75, 130, 15, 74, F, 15, 73)
    gem(p, 73, 126, 6, 54, D, 16, 73, hd=True)
    gem(p, 102, 110, 10, 26, W, 14, -38)
    for j, (x, y, w, h, a) in enumerate(CLAWS):
        gem(p, x, y, w, h, F, 16, a, hd=j > 2)
    # Spray. 10 hd
    for x, y, a in SPRAY:
        gem(p, x, y, 2.6, 5.5, F, 17, a, hd=True)
    # Second, smaller crest on the right. 4 N, 4 hd
    wedge(p, 158, 53, 80, 78, W, 12)
    wedge(p, 221.5, 53, -47, 78, D, 12)
    streak(p, 118, 14, 198, 92, 4, F, 14)
    gem(p, 212, 88, 9, 34, F, 15, 70)
    for d in (25, 50):
        streak(p, 118 + d, 14, 198, 92 - 78 * d / 80, 1.8, D, 13, hd=True)
    gem(p, 229, 80, 3, 10, F, 16, -20, hd=True)
    gem(p, 233, 71, 3, 9, F, 16, 10, hd=True)
    # Foreground swells along the seam beam. 3 N, 3 hd
    for x, w, h in ((-140, 190, 15), (40, 170, 13), (185, 110, 14)):
        gem(p, x, 22, w, h, D, 18)
        gem(p, x, 26, w * 0.6, 2, F, 19, hd=True)


HILLS = ((-240, -185, -130, 28), (-130, -60, 10, 34), (10, 80, 140, 26), (140, 195, 240, 30))
KELP = (
    (-232, -221, -98, 4, False),
    (-222, -237, -112, 2.6, True),
    (-212, -206, -124, 2.2, True),
    (232, 222, -102, 4, False),
    (222, 237, -116, 2.6, True),
    (212, 216, -128, 2.2, True),
)
RIBBONS = (
    ((-236, -64), (-200, -56), (-164, -66), (-128, -58)),
    ((-236, -120), (-200, -112), (-164, -122), (-128, -114)),
)
FISH = ((172, -56), (194, -49), (206, -63), (186, -68), (216, -45))
SPOTS = (
    (6.6, -49.3),
    (-11.4, -42),
    (-25.9, -36.2),
    (-40.4, -30.3),
    (-56.7, -29.1),
    (6.6, -122.7),
    (-11.4, -130),
    (-25.9, -135.8),
    (-40.4, -141.7),
    (-56.7, -142.9),
)


def manta(p, k):
    """Lower mural: a carved manta gliding right above the seabed. 27 N, 46 hd."""
    W, D, F, B, G, R = k["water"], k["water2"], k["foam"], k["bronze"], k["gold"], k["relief"]
    line = mix(k["lac"], F, 0.2)
    # Woodcut water lines and two currents. 9 hd
    for y in (-26, -36, -46):
        p.rect(0, y, 476, 1.3, line, 7, hd=True)
    for pts in RIBBONS:
        for a, b in pairwise(pts):
            streak(p, *a, *b, 1.8, B, 8, hd=True)
    # Gilt mist. 6 N, 2 hd
    band(p, -170, -30, 110, 8, k, 8)
    band(p, 170, -112, 110, 8, k, 8)
    # Seabed swells. 8 N, 4 hd
    for x0, x1, x2, h in HILLS:
        wedge(p, (x0 + x1) / 2, -158 + h / 2, x1 - x0, h, W, 10)
        wedge(p, (x1 + x2) / 2, -158 + h / 2, x1 - x2, h, D, 10)
        streak(p, x0, -158, x1, -158 + h, 2, F, 11, hd=True)
    # Gilt sea grass at the margins. 2 N, 4 hd
    for x, u, v, w, hd in KELP:
        streak(p, x, -152, u, v, w, B, 9, hd=hd)
    # A small school ahead of the manta. 10 hd
    for x, y in FISH:
        gem(p, x, y, 10, 3.4, F, 10, hd=True)
        blade(p, x - 6.6, y, 4, 3.4, F, 10, -90, hd=True)
    # The manta. Wings are mirror images about y=-86. 11 N, 17 hd
    streak(p, -28, -86, -215, -98, 4, D, 12)
    streak(p, -150, -94, -236, -101, 1.6, B, 12, hd=True)
    gem(p, -2.5, -51, 42, 156, R, 13, 68)
    gem(p, -2.5, -121, 42, 156, R, 13, 112)
    gem(p, -5, -57, 16, 120, D, 14, 68)
    gem(p, -5, -115, 16, 120, D, 14, 112)
    for sy in (1, -1):
        # Leading edges in gold inlay: root to shoulder (kept), shoulder to tip (hd).
        y0, y1, y2 = -86 + sy * 5.8, -86 + sy * 54.5, -86 + sy * 64.2
        streak(p, 69.8, y0, 5.4, y1, 2.4, G, 16)
        streak(p, 5.4, y1, -74.8, y2, 2, G, 16, hd=True)
    gem(p, 45, -86, 150, 36, R, 15)
    gem(p, 45, -86, 104, 8, D, 16, hd=True)
    blade(p, 125, -86, 30, 26, R, 15, -90)
    gem(p, 141, -75, 5, 22, R, 15, -75)
    gem(p, 141, -97, 5, 22, R, 15, -105)
    gem(p, 119, -77, 3, 5, k["ink"], 17, hd=True)
    for x, y in SPOTS:
        gem(p, x, y, 3, 5, F, 17, hd=True)
    gem(p, -82, -19, 3, 14, F, 16, 60, hd=True)
    gem(p, -82, -153, 3, 14, F, 16, 120, hd=True)
