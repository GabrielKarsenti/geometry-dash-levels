"""Joinery for the floating course. Local Y grows inward from a real landing.

A single flat cap always spans the contact. Beyond it the profile belongs to a
part of the setting. Uprights, cut stone, timber and boat hulls do not share a
stamped decoration. An inverted landing uses the same internal coordinates.
"""

from dataclasses import dataclass

from .atelier import poly, taper
from .woodblock import Carver, lip


@dataclass(frozen=True)
class Timber:
    ink: str
    shadow: str
    body: str
    light: str
    red: str
    copper: str
    gold: str
    lit: str


def palette(s):
    return Timber(*s.split())


PORT = palette("051326 102136 10444d 1e796d 9c3726 d86a38 f7bb67 ffefbb")
CEDAR = palette("0c1327 211c30 512433 7f3130 b34027 d97742 f7b362 ffe7a6")


@dataclass
class Join(Carver):
    w: float
    d: float
    c: Timber
    step: int

    def shape(self, pts, color, z=3, *, hd=False):
        poly(self.p, [(x, -self.s * y) for x, y in pts], color, z, hd=hd)

    def line(self, pts, widths, color, z=6, *, hd=False):
        if isinstance(widths, (float, int)):
            widths = [widths] * len(pts)
        taper(self.p, [(x, -self.s * y) for x, y in pts], widths, color, z, hd=hd)

    def rail(self, top, depth, *, width=None, tone=None):
        w = self.w if width is None else width
        c = self.c
        self.block(0, top + depth * 0.5, w, depth, c.ink, 11)
        self.block(0, top + depth * 0.5, w - 2.9, depth - 2, tone or c.body, 12)
        # Local pigment stays stable. The inlaid line, pins and end shoes
        # catch the same changing light as the room they belong to.
        light = self.p.lights
        self.block(0, top + depth - 1.45, w - 2.9, 1.05, light["leaf"], 13)
        a = w * 0.5
        if depth >= 6:
            for k in [-1, 1]:
                self.block(
                    k * (a - 4.1),
                    top + depth * 0.5,
                    5.7,
                    depth - 1,
                    light["lacquer" if k < 0 else "wax"],
                    14,
                )
                self.block(k * (a - 2.28), top + depth * 0.5, 1.1, depth - 1, light["metal"], 15)
            self.petal(-w * 0.103, top + depth - 1.4, 0.63 * w, 1.01, c.lit, 14, hd=True)

    def cap(self, b, both=False):
        lip(self, self.w, b, self.step, min(22, self.d))
        if both:
            with self.p.place(y=-self.s * self.d):
                lip(Carver(self.p, -self.s), self.w, b, self.step + 1, min(19, self.d))


def arch(q, center, a, y, depth, *, large=False):
    c = q.c
    # Stepped returns with a clear central opening and haunched shoulders.
    shoulder = min(0.37 * a, depth * 0.7)
    for sign in (-1, 1):
        x = center + sign * (a - shoulder * 0.52)
        k = -sign
        top = center + sign * a
        q.shape(
            [
                (top, y),
                (top + k * a, y),
                (top + k * a, y + depth * 0.14),
                (x + k * 0.88 * shoulder, y + 0.5 * depth),
                (x + k * 0.42 * shoulder, y + 0.89 * depth),
                (x + k * 0.42 * shoulder, y + depth),
                (top, y + depth),
            ],
            c.ink,
            1,
        )
        q.block(x, y + depth * 0.53, shoulder * 0.7, depth * 0.87, c.shadow, 2)
        q.block(x + k * shoulder * 0.17, y + depth * 0.5, shoulder * 0.26, depth * 0.95, c.red, 3)
        q.block(x + k * shoulder * 0.28, y + depth * 0.45, 1.52, depth * 0.8, c.copper, 4)
        q.block(x, y + depth * 0.87, shoulder * 1.13, max(3, 0.26 * depth), c.ink, 5)
        q.block(x, y + depth * 0.82, shoulder, 1.28, c.gold, 6)
        q.shape(
            [
                (top, y),
                (top + k * a, y),
                (top + k * shoulder * 1.4, y + depth * 0.3),
                (top + k * shoulder, y + depth * 0.71),
                (top, y + depth * 0.36),
            ],
            c.body,
            4,
        )
        q.line(
            [
                (top + k * shoulder, y + depth * 0.71),
                (top + k * shoulder * 1.4, y + depth * 0.28),
                (top + k * a, y + 0.6),
            ],
            [0.82, 1.72, 0.29],
            c.gold,
            6,
            hd=True,
        )
        if large:
            q.block(x, y + depth * 0.19, 1.8 * shoulder, depth * 0.25, c.red, 6)
            q.block(x, y + depth * 0.24, shoulder * 1.67, 1.35, c.gold, 7)
            q.block(x, y + depth * 0.36, shoulder * 1.29, depth * 0.11, c.ink, 7)


def pier(q, launch=False):
    """A pair of receding trestles. Daylight under the pier shows its depth."""
    w, d, c = q.w, q.d, q.c
    deck = min(13.25, 0.37 * d)
    arch(q, 0, w * 0.439, deck - 1, d - deck + 1, large=w > 132)
    q.rail(0.76, deck, tone=c.body)
    # Gentle bowed fascia, much lower in value than the true horizontal edge.
    x = w * 0.477
    q.line(
        [
            (-x, deck),
            (-x * 0.78, deck + 2),
            (-x * 0.26, deck + 3.4),
            (x * 0.23, deck + 3.4),
            (x * 0.74, deck + 2),
            (x, deck),
        ],
        [1, 4.6, 6, 6, 4.6, 1],
        c.red,
        8,
    )
    q.line(
        [
            (-x, deck),
            (-x * 0.74, deck + 3),
            (-x * 0.25, deck + 5.7),
            (x * 0.24, deck + 5.7),
            (x * 0.74, deck + 3),
            (x, deck),
        ],
        [0.4, 0.75, 1.2, 1.2, 0.75, 0.4],
        c.gold,
        9,
    )
    if launch:
        # Two detailed panels leave the centre, directly under the sun, open.
        from .woodblock import inlay

        for k in (-1, 1):
            with q.p.place(k * w * 0.31, 0, z=12):
                inlay(q, w * 0.23, deck - 1, 7, c.body, c.copper, c.gold, 0, rich=True)
            q.block(k * w * 0.31, deck + 1, w * 0.244, 3.63, c.red, 23)
            q.block(k * w * 0.31, deck - 0.46, w * 0.244, 1.05, c.gold, 24)
        for k in (-1, 1):
            x = k * 0.404 * w
            q.glint(x, deck + 6, 64, 31, "ff9426", 16, 0.29)
            q.bead(x, deck + 8, 4, 6, c.lit, 18)
    else:
        for k in (-1, 1):
            q.petal(k * w * 0.32, deck * 0.63, w * 0.135, 1.5, c.gold, 16, hd=True)


def fitted_stone(q, heavy=False):
    # Three staggered interlocking stones. Their bevels pick up the same
    # bounce-light as the sea, with the polished face catching the sun.
    w, d, c = q.w, q.d, q.c
    a = w / 2
    lipheight = min(d * 0.42, 10)
    shift = 1 if q.step % 2 else -1
    for i, (start, end, lo, hi) in enumerate(
        (
            (-0.94, 0.97, lipheight - 1, d * 0.62),
            (-0.81, 0.54, d * 0.54, d * (0.96 if heavy else 0.9)),
            (0.49, 0.84, d * 0.58, d * 0.79),
        )
    ):
        x1, x2 = sorted((a * shift * start, a * shift * end))
        if hi - lo < 2.8:
            continue
        s = min((x2 - x1) * 0.28, (hi - lo) * 0.35)
        q.shape(
            [(x1, lo), (x2, lo), (x2, hi - 0.62 * s), (x2 - s, hi), (x1 + 1.3 * s, hi), (x1, hi - s)],
            c.ink,
            2 + i,
        )
        q.shape(
            [
                (x1 + 1, lo + 0.51),
                (x2 - 1, lo + 0.51),
                (x2 - 1, hi - s),
                (x2 - s, hi - 1.63),
                (x1 + 1.31 * s, hi - 1.63),
                (x1 + 1, hi - s),
            ],
            c.body if i != 1 else c.shadow,
            4 + i,
        )
        q.cut((x1 + 0.58, lo + 0.4), (x1 + s, lo + 0.4), (x1 + s * 0.63, hi - 1.55 * s), c.light, 7)
        if i == 0 and w > 29:
            q.block(x1 + (x2 - x1) * 0.6, (hi + lo) * 0.5, 1.66, hi - lo, c.ink, 7)
            q.petal(x1 + (x2 - x1) * 0.25, hi - 1.5, (x2 - x1) * 0.42, 1.28, c.light, 8)
    q.rail(0, lipheight, tone=c.shadow)


def hood(q):
    """Corbelled underside of a shrine roof, recessed into the solid."""
    w, d, c = q.w, q.d, q.c
    a = 0.5 * w
    q.band(w * 0.86, 0.26 * d, d * 0.72, min(0.32 * w, 0.4 * d), c.ink, 1)
    q.band(w * 0.75, 0.28 * d, d * 0.57, min(0.3 * w, 0.35 * d), c.body, 2)
    q.block(0, d * 0.78, w * 0.46, 3.5, c.ink, 3)
    q.block(0, d * 0.74, w * 0.47, 1.19, c.copper, 4)
    stem = min(w * 0.1, d * 0.35)
    for k in (-1, 1):
        x = k * 0.27 * w
        q.block(x, d * 0.45, stem, 0.46 * d, c.red, 5)
        q.block(x + k * stem * 0.22, d * 0.45, 0.26 * stem, 0.46 * d, c.copper, 6)
        q.block(x, d * 0.54, stem * 1.48, 3.9, c.shadow, 7)
        q.block(x, d * 0.49, stem * 1.64, 1.1, c.gold, 8)
    q.shape(
        [
            (-a, 2),
            (a, 2),
            (a * 0.97, d * 0.39),
            (a * 0.62, d * 0.52),
            (a * 0.12, d * 0.39),
            (0, d * 0.36),
            (-a * 0.62, d * 0.52),
            (-a * 0.97, d * 0.39),
        ],
        c.ink,
        9,
    )
    for k in [-1, 1]:
        q.line(
            [
                (0, d * 0.29),
                (k * a * 0.26, d * 0.325),
                (k * a * 0.59, d * 0.41),
                (k * a * 0.98, d * 0.29),
            ],
            [1.6, 3.1, 4.9, 2],
            c.red,
            10,
        )
        q.line(
            [
                (0, d * 0.25),
                (k * a * 0.27, d * 0.29),
                (k * a * 0.59, d * 0.352),
                (k * a * 0.98, d * 0.262),
            ],
            [0.43, 1.17, 1.41, 0.53],
            c.gold,
            11,
        )
    q.rail(0.4, min(9, d * 0.246), tone=c.body)


def tall(q, b, both):
    """A bulky floating support with two true faces and a consistent wall."""
    c, d, w = q.c, q.d, q.w
    r = min(12, d * 0.24, w * 0.21)
    q.block(0, d * 0.5, w, d, c.ink, 0)
    q.block(0, d * 0.5, w - 3.51, d - 5, c.shadow, 1)
    deck = min(12, d * 0.24)
    if w > 1.55 * d:
        arch(q, 0, w * 0.46, deck - 2, d - 1.65 * deck, large=w > 120)
        a = w * 0.27
        q.line(
            [(-a, d * 0.68), (-a * 0.51, d * 0.39), (0, d * 0.35), (0.6 * a, d * 0.41), (a, d * 0.67)],
            [2.5, 6, 6.3, 5, 2.5],
            c.body,
            5,
        )
        q.petal(0, 0.69 * d, w * 0.5, 1.25, c.light, 7)
        q.petal(-0.02 * w, d * 0.77, w * 0.22, 1, c.light, 7)
    else:
        for k in (-1, 1):
            x = k * (w * 0.5 - r * 0.65)
            q.block(x, d * 0.5, r * 0.85, d - 4, c.body, 4)
            q.block(x - k * 1.12, d * 0.43, 1.18, d * 0.64, c.copper, 5)
            q.block(x, 0.31 * d, r * 1.33, 3.6, c.ink, 5)
            q.block(x, 0.34 * d, r * 1.43, 1.4, c.gold, 6)
        hh = min(36, d * 0.5)
        q.bead(0, d * 0.49, hh * 0.53, hh, c.ink, 4)
        q.petal(0, d * 0.49, hh * 0.34, hh * 0.68, c.red, 5)
        q.petal(0, d * 0.48, hh * 0.17, hh * 0.37, c.gold, 6)
        q.glint(0, d * 0.48, hh * 1.7, hh * 1.32, "ff942f", 7, 0.42)
    q.rail(0, deck, tone=c.red)
    q.rail(d - deck * 0.86, deck * 0.86, tone=c.body)


def entry(p, w):
    q = Join(p, 1, w, 42, PORT, 1)
    pier(q, True)
    q.cap(0)
    record(q, 0, "shrine approach", False)


def record(q, b, name, two):
    p = q.p
    if not hasattr(p, "workshop"):
        p.workshop = []
    p.workshop.append((round(b, 4), q.step, name, q.w, q.d, q.s, two))
    if q.step != 1:
        from .pier import biome

        p.islets = getattr(p, "islets", [])
        for _ in range(1 + int(two and q.d > 35)):
            p.islets.append((round(b, 3), q.w, q.w, biome(b), q.step == -1))


def course(p, w, h, u, b, j, both):
    """Carve the platform from the actual approach side before either ink pass."""
    if both and 220 < w < 235 and 15 < h < 17 and (68.1 < b < 72.85 or 148.28 < b < 152.49):
        from .rafts import corridor

        corridor(p, w, h, u, b)
        p.workshop.append((round(b, 4), j, "silk panel", w, h, u, both))
        return True
    if b >= 16:
        spec = section(w, h, u, b, j, both)
        name, carve, colour, d = spec
        q = Join(p, u, w, h if both else min(h, d), colour, j)
        carve(q)
        q.cap(b, both)
        record(q, b, name, both)
        return True
    depth = min(h, min(46, w * 0.31 + 16))
    if both:
        depth = h
    if j == 494:
        depth = min(h, 48.5)
    col = PORT if u > 0 else CEDAR
    if j in (604, 605, 608):
        col = CEDAR
    q = Join(p, u, w, depth, col, j)
    if both:
        name = "wooden trestle"
    elif w < 44 or j in (495,):
        name = "pier stone"
    elif u < 0:
        name = "roof return"
    else:
        name = "shrine span"
    if both:
        tall(q, b, True)
    elif name == "pier stone":
        fitted_stone(q)
    elif name == "roof return":
        hood(q)
    else:
        pier(q)
    q.cap(b, both)
    record(q, b, name, both)
    return True


HARBOR = palette("061425 0a233a 13434b 26776f 93412c de7841 fcc272 fff4c1")
TILE = palette("0b1524 162237 2b4456 3e797f 69343a bd6237 ecae58 fff6c9")


def section(w, h, u, b, j, both):
    """Choose fittings by their actual place in the score."""
    if b < 28:
        if u < 0:
            if j in (611, 498):
                return "gable", hood, TILE, 38
            if j == 548:
                return "mooring", fitted_stone, TILE, 40
            return "canopy", awning, TILE, 41 if j != 500 else 53
        if j == 501:
            return "lower dock", fitted_stone, HARBOR, 26
        if w < 75 or j in (497, 502):
            return "landing stage", piles, HARBOR, 65 if w > 100 else 42
        return "ferry hull", keel, HARBOR, 45
    if b < 40:
        if both:
            return "lacquer joints", mortise, SLATE, h
        if j in (550, 555, 560) or w < 83:
            return "bridge abutment", fitted_stone, SLATE, min(44, w * 0.59)
        if j in (551, 554, 559):
            return "roof bracket", hood, MAPLE, 43
        if j == 552 or w > 198 and b > 30:
            return "twin span", double_span, MAPLE, 49
        return "stone arch", bow, MAPLE, 61 if j == 556 else 47
    if b < 48:
        if w > 100:
            return "reef pier", pier, VERDIGRIS, 44
        if j in (1693, 1699, 1705):
            return "sunken stile", sounding, VERDIGRIS, 560
        if j in (1690, 1695, 1700, 1703, 1723):
            return "waylight", sounding, VERDIGRIS, 51
        if j in (1694, 1702, 1722):
            return "reef stone", sounding, VERDIGRIS, 38
        return "bell" if u < 0 else "votive", sounding, VERDIGRIS, h
    if b < 64:
        if both:
            return "double slab", mortise, VIOLET, h
        if j in (576, 585, 590, 595):
            return "pearl recess", pearl, ABALONE, 40
        if j in (577, 579, 580, 586, 587, 589, 591, 593, 594):
            return (
                "organ pipes",
                columnar,
                (VIOLET if u < 0 else ABALONE),
                {587: 69, 586: 56, 577: 44, 593: 51, 579: 47}.get(j, 56),
            )
        if j == 592:
            return "low beam", mortise, ABALONE, h
        return "shell arcade", nacre, ABALONE if u > 0 else VIOLET, 62 if j in (581, 588) else 48
    if b < 80:
        if both:
            return "lunar joint", mortise, MOON, h
        if j in (570, 573, 562, 565):
            return "moon window", moonwindow, MOON, 56
        if j in (571, 563, 564) or j < 0 and b > 76:
            return "temple eaves", hood, CLOUD, 47
        if j in (572, 569) or j < 0 and b < 68:
            return "first stair", terrace, MOON, 49
        return "mountain stair", terrace, CLOUD if b < 73 else MOON, 42
    if b < 96:
        if j == 568:
            return "senior roof", hood, LOBSTER, 34
        if j in (504, 482, 483):
            return "lacquer sill", shrine_sill, PORT, 58 if j == 483 else 36
        if j in (505, 506) or b < 81:
            return "shrine roof", awning if j == 505 else hood, LOBSTER, 43
        return "keeper's fold", silk, LOBSTER if b > 93 else PORT, 35
    if b < 112:
        if both:
            return "split obsidian", hotbridge, BASALT, h
        if j in (615, 616, 617, 621, 630, 634) or 104 < b < 105 or 109.7 < b < 110:
            return "basalt pipes", slag, BASALT, 42 if j != 617 else 63
        if j in (623, 626, 629, 632) or b < 100 and w < 70:
            return "black stone", fitted_stone, BASALT, 33
        if j in (624, 627, 633) or 105.3 < b < 105.8:
            return "fallen stair", terrace, CLINKER, 37
        return (
            "ember seam",
            basalt,
            CLINKER if u < 0 else BASALT,
            36 if w < 112 or j in (625, 628) else 52,
        )
    if b < 128:
        if j in (642, 647):
            return "lit arcade", arcade, COPPER, 64
        if j in (644, 646, 485, 487):
            return "palace canopy", roof, LOBSTER, 48 if j == 646 else 56
        if j == 486 or j == 645:
            return "palace steps", terrace, COPPER, 45
        if j in (651, 649):
            return "copper lantern", watch, COPPER, 39
        if j in (643, 650) or 120.5 < b < 121:
            return "hanging recess", hood, LOBSTER, 35
        if j == 488:
            return "final arch", double_span, COPPER, 32
        return "palace threshold", beam, COPPER, 31
    if b < 144:
        if both:
            return "blue inlay", mortise, NIGHT, h
        if w < 36:
            return (
                ("pearl" if j in (1708, 1713, 1716, 1719, 1720) else "drift glass"),
                shoal_stone,
                OPAL if u < 0 else NIGHT,
                32 if j != 1712 else 46,
            )
        if j in (489, 491, 596, 652) or 140 < b < 141:
            return "whale fluke", fluke, NIGHT, 42
        if j in (490, 654):
            return "reef shelf", columnar, OPAL, 43
        if j in (597, 653):
            return "blue stone", fitted_stone, NIGHT, 32
        return "swept wave", silk, OPAL, 34
    if b < 160:
        if both:
            return "dawn inlay", mortise, COPPER, h
        if 527 <= j <= 531:
            return "lock arch", dawnfoot, CLOUD, 39
        if j in (508, 511, 516):
            return "sunrise", sunbridge, LOBSTER, 55
        if j in (547, 509, 513, 515) or j < 0 and b < 144.5:
            return "sunlit stair", terrace, COPPER, 47
        if j in (510, 512):
            return "sunlit pavilion", roof if j == 510 else hood, COPPER, 58 if j == 510 else 45
        return "saffron beam", beam, CLOUD if b < 148 else COPPER, 34
    if b < 176:
        if j == 655 or j == 659:
            return "harbor lights", quay, CARMINE, 54 if j == 655 else 45
        if j == 656 or j == 660:
            return "cedar piles", piles, CARMINE, 61
        if j in (658, 662):
            return "dock roof", awning, CARMINE, 50 if j == 658 else 42
        if j == 661:
            return "cedar canopy", hood, CARMINE, 32
        if j == 657 or j < 0 and b < 162:
            return "harbor deck", beam, CARMINE, 32
        return "red ferry", keel, CARMINE, 32
    if j in (665, 666):
        return "paired wings", wingsill, COPPER, 54
    return ("landing pier" if j < 0 else "lockhead"), lockhead, CARMINE, 45


def keel(q):
    """Shallow stern, long sweep up to the prow. A single sunlit rubbing strake."""
    a, d, c = q.w * 0.5, q.d, q.c
    side = -1 if q.step in (501, 609, -1) else 1
    pts = [
        (-0.97, 0),
        (-0.9, 0.64),
        (-0.69, 0.86),
        (-0.32, 0.97),
        (0.35, 0.89),
        (0.68, 0.69),
        (0.91, 0.27),
        (0.98, 0),
    ]

    def hull(top, h, k=1):
        return [(x * a * side * k, top + y * h) for x, y in pts]

    q.shape(hull(5, d - 5), c.ink, 2)
    q.shape(hull(5, d - 8, 0.982), c.red, 3)
    q.shape(hull(5, d - 10, 0.972), c.body, 4)
    q.shape(hull(5, (d - 9) * 0.73, 0.965), c.shadow, 5)
    for i, x in enumerate([-0.82, -0.66, -0.47, -0.28, 0.33, 0.52, 0.66]):
        a1 = (0.44 if i in (0, 6) else 0.61 if i in (1, 5) else 0.68) * d
        q.brush(x * side * a, 6, x * 0.855 * side * a, a1, 1.47, c.body, 6, hd=True)
    q.line(
        hull(6, (d - 10) * 0.67, 0.969), [0.24, 1.21, 1.38, 0.83, 0.75, 1.12, 0.91, 0.25], c.copper, 7
    )
    q.line(hull(5, (d - 10) * 0.703, 0.969)[3:], [0.41, 0.92, 1.53, 1.32, 0.4], c.lit, 9)
    # Milled stern heel, with a lacquered tiller on the two big boats.
    if q.w > 170:
        x = -a * 0.79 * side
        q.shape(
            [
                (x - a * 0.08 * side, 7),
                (x + a * 0.04 * side, 7),
                (x + a * 0.06 * side, d * 0.92),
                (x - a * 0.066 * side, d),
            ],
            c.ink,
            8,
        )
        q.block(x, d * 0.48, 3.3, d * 0.74, c.red, 9)
        q.block(x, d * 0.48, 1.32, d * 0.59, c.copper, 10)
    for j in range(3 if q.w > 159 else 2):
        x = (0.59 - 0.115 * j) * a * side
        q.petal(x, d * (0.34 + 0.043 * j), min(10, a * 0.096), 3.1, c.gold if j == 0 else c.copper, 9)
    q.rail(0.2, min(8, d * 0.27), tone=c.body)


def piles(q):
    """A stair of unequal wood piles. Keep water visible between them."""
    a, d, c = q.w * 0.5, q.d, q.c
    s = -1 if q.step % 2 else 1
    wide = a > 46
    points = [(-0.68, 0.94), (0.55, 0.69), (0.73, 0.87)] if wide else [(-0.54, 0.72), (0.21, 0.98)]
    for j, (k, r) in enumerate(points):
        x = k * a * s
        ht = d * r
        t = min(15, 0.31 * a) if j != 2 else 8
        q.block(x, ht * 0.5, t + 2, ht, c.ink, 2)
        q.block(x, ht * 0.47, t * 0.82, ht * 0.9, c.body if j == 2 else c.red, 3)
        q.block(x - t * 0.18, ht * 0.42, t * 0.28, ht * 0.78, c.copper if j != 2 else c.light, 4)
        q.block(x, ht * 0.81, t * 1.13, ht * 0.25, c.shadow, 5)
        q.block(x, ht * 0.77, t * 1.19, 1.22, c.gold, 6)
        q.block(x, ht * 0.45, t * 1.24, 4.6, c.ink, 5)
        q.block(x, ht * 0.45, t * 1.25, 1.8, c.body, 6)
    if wide:
        for k in (-1, 1):
            q.brush(a * 0.62 * k, 0.61 * d, -a * 0.04 * k, 8, 7.6, c.ink, 1)
            q.brush(a * 0.62 * k, 0.61 * d, -a * 0.04 * k, 8, 3.8, c.body, 2)
    q.band(q.w * 0.97, 3, min(14, 0.33 * d), min(9, 0.22 * a), c.ink, 7)
    q.block(0, min(12, d * 0.28), a * 1.61, 2.64, c.red, 8)
    q.rail(0, min(9, d * 0.25), tone=c.light if not wide else c.body)


def awning(q):
    """Raised cabin roof echoed from the lighted house on the passing boat."""
    a, d, c = q.w * 0.5, q.d, q.c
    q.band(a * 1.67, 6, 0.54 * d, 0.19 * a, c.ink, 1)
    q.band(a * 1.42, d * 0.29, 0.41 * d, 0.14 * a, c.red, 2)
    for i in range(-3, 4):
        x = i * a * 0.163
        q.block(x, d * 0.47, a * 0.123, 0.29 * d, c.copper if i % 2 == 0 else c.body, 3)
        q.block(x, d * 0.49, a * 0.093, 0.14 * d, c.gold if i == 1 else c.shadow, 4)
    ridge = [
        (-0.94, 0.51),
        (-0.75, 0.56),
        (-0.55, 0.68),
        (-0.36, 0.91),
        (0.36, 0.91),
        (0.55, 0.68),
        (0.75, 0.56),
        (0.94, 0.51),
    ]
    roof = [(x * a, y * d) for x, y in ridge]
    q.shape([*roof, (a * 0.81, d * 0.45), (-a * 0.81, d * 0.45)], c.ink, 5)
    q.shape([(x * a * 0.86, (y - 0.05) * d) for x, y in ridge], c.body, 6)
    q.line(roof, [0.61, 1.41, 1.83, 2, 2, 1.83, 1.41, 0.61], c.copper, 7)
    q.block(-0.1 * a, d * 0.915, a * 0.48, 1.53, c.lit, 8)
    for k in [-1, 1]:
        q.block(k * a * 0.61, d * 0.33, 5, 0.37 * d, c.shadow, 6)
        q.block(k * a * 0.618, d * 0.33, 1.46, 0.34 * d, c.gold, 7)
    q.rail(0, 9, tone=c.body)


MAPLE = palette("130f26 271734 482137 86364a b33d34 e26a40 fdb462 fde9bd")
SLATE = palette("140d24 241b38 27335a 495379 a33734 e38353 f6af6c fce5ce")


def bow(q):
    """Paired socket, dark voussoirs and an open silhouette with stone feet."""
    a, d, c = q.w * 0.5, q.d, q.c
    deck = min(d * 0.232, 12)
    # Shoulder, pillar, foot. These support the outside of the vertical arc.
    for t in (-1, 1):
        x = 0.81 * a * t
        w = min(0.245 * a, 24)
        q.block(x, 0.54 * d, w, d * 0.84, c.ink, 1)
        q.block(x, 0.46 * d, 0.74 * w, d * 0.69, c.body, 2)
        q.block(x - t * w * 0.24, 0.51 * d, 0.29 * w, d * 0.59, c.red, 3)
        q.block(x - t * w * 0.33, 0.55 * d, 1.48, d * 0.49, c.copper, 4)
        q.block(x, d * 0.875, 1.33 * w, d * 0.25, c.ink, 5)
        q.block(x, d * 0.814, 1.29 * w, 1.38, c.gold, 6)
        q.block(x, d * 0.875, 0.83 * w, 1.86, c.body, 7, hd=True)
        q.block(x, d * 0.225, 1.4 * w, 4.7, c.shadow, 5)
    q.band(q.w * 0.96, 2, deck * 0.99, deck * 0.54, c.body, 5)
    keys = [-1, -0.88, -0.72, -0.51, -0.29, 0, 0.29, 0.51, 0.72, 0.88, 1]
    pts = [(a * 0.81 * x, deck + (d - deck) * (0.08 + 0.59 * (1 - (1 - x * x) ** 0.71))) for x in keys]
    q.line(pts, [d * (0.146 + 0.13 * abs(x)) for x in keys], c.ink, 5)
    q.line(pts, [d * (0.121 + 0.044 * abs(x)) for x in keys], c.red, 6)
    q.line(
        [(x, y + min(2.18, d * 0.057)) for x, y in pts],
        [0.53, 1.05, 1.28, 1.44, 1.41, 1.25, 1.02, 0.87, 0.7, 0.52, 0.32],
        c.gold,
        7,
    )
    # A short keystone hanging below the deck.
    q.band(min(18, a * 0.25), 4, d * 0.316, 2.52, c.ink, 8)
    q.band(min(13, a * 0.20), 5, d * 0.218, 1.8, c.copper, 9)
    q.petal(0, d * 0.29, 4.2, 4.2, c.lit, 10, hd=True)
    q.rail(0, deck + min(1.73, d * 0.063), tone=c.body)


def mortise(q):
    """Two true faces, with windows through the centre. No extension past either lip."""
    a, d, c = q.w * 0.5, q.d, q.c
    q.block(0, d * 0.5, q.w, d, c.ink, 2)
    inside = d * 0.44
    for t in (-1, 1):
        q.block(0, 0.5 * d + t * 0.35 * d, q.w * 0.945, d * 0.126, c.red, 3)
        q.block(0, 0.5 * d + t * 0.294 * d, q.w * 0.913, 1, c.copper, 4)
    for x, w in [(-0.82, 0.27), (-0.06, 1.11), (0.75, 0.36)]:
        q.block(a * x, d * 0.5, w * a, inside, c.shadow, 4)
        q.petal(a * x, d * 0.5, w * a * 0.62, 1.48, c.light, 6, hd=True)
    for x in [-0.65, 0.53]:
        q.block(x * a, 0.5 * d, min(6, a * 0.12), d * 0.78, c.body, 5)
        q.block(x * a, 0.5 * d, 1.1, d * 0.68, c.gold, 6)
    if d > 21 and a > 43:
        q.petal(0, d * 0.5, d * 1.08, d * 0.72, c.ink, 7)
        q.petal(0, d * 0.5, d * 0.68, d * 0.47, c.copper, 8)
        q.petal(0, d * 0.5, d * 0.33, d * 0.22, c.lit, 9)


def double_span(q):
    a = q.w * 0.25
    for k in (-1, 1):
        with q.p.place(x=k * a):
            z = Join(q.p, q.s, a * 2, q.d if k == -1 else q.d * 0.81, q.c, q.step)
            bow(z)
    q.rail(0.3, 8, tone=q.c.shadow)


VERDIGRIS = palette("041525 09263a 12444c 23887a 386556 b37b4b ffcd83 d0fff2")


def hanging(q):
    from .woodblock import soundings

    b = 134 if q.step in range(1708, 1722) else 44
    soundings(q.p, q.w, q.d, q.s, b, q.step, register=False)


def watch(q):
    """An oil lamp built into an old waystone. Fluting dies away at the foot."""
    a, d, c = q.w * 0.5, q.d, q.c
    q.band(a * 1.63, 5, 0.79 * d, a * 0.19, c.ink, 1)
    q.band(a * 1.42, 5, 0.74 * d, a * 0.22, c.shadow, 2)
    q.block(0, d * 0.74, a * 1.7, 0.33 * d, c.ink, 3)
    q.band(a * 1.66, d * 0.73, 0.18 * d, a * 0.26, c.shadow, 4)
    q.block(0, d * 0.72, a * 1.77, 1.42, c.copper, 5)
    q.block(0, d * 0.60, a * 1.38, 1.6, c.light, 4)
    q.block(0, d * 0.382, a * 0.84, d * 0.36, c.ink, 4)
    q.bead(0, d * 0.36, a * 0.48, d * 0.214, c.red, 5)
    q.bead(0, d * 0.36, a * 0.311, d * 0.173, c.copper, 6)
    q.petal(0, d * 0.349, a * 0.187, d * 0.139, c.lit, 7)
    q.glint(0, d * 0.36, a * 1.58, d * 0.93, c.gold, 9, 0.61)
    for k in (-1, 1):
        x = a * 0.526 * k
        q.block(x, d * 0.38, a * 0.17, d * 0.47, c.body, 5)
        q.block(x + k * 0.26, d * 0.37, 1.14, d * 0.48, c.light, 6)
    q.rail(0, min(10, d * 0.23))


def abutment(q):
    """A tapered stone, sweeping into a narrow, continuous submerged support."""
    a, d, c = q.w * 0.5, q.d, q.c
    r = min(45, d * 0.58)
    q.block(0, d * 0.5, a * 1.39, d, c.ink, 1)
    q.block(0, d * 0.49, a * 1.17, d * 0.97, c.shadow, 2)
    q.block(-a * 0.39, d * 0.44, a * 0.18, d * 0.83, c.body, 3)
    q.block(-a * 0.39, d * 0.33, 1.36, d * 0.62, c.light, 4)
    for f in (1.02, 2.04, 3.33):
        height = r * f
        if height > d - 11:
            break
        q.block(0, height, a * 1.54, 7, c.ink, 3)
        q.block(0, height - 2.6, a * 1.51, 1.45, c.copper if f < 2 else c.body, 4)
        q.block(0, height + 1.4, a * 1.56, 2.16, c.body, 4)
    q.band(q.w * 0.93, 5, r * 0.82, a * 0.275, c.ink, 5)
    q.band(q.w * 0.82, 5, r * 0.69, a * 0.28, c.body, 6)
    q.band(q.w * 0.62, 5, r * 0.55, a * 0.19, c.shadow, 7)
    q.line([(-a * 0.4, r * 0.58), (0, r * 0.75), (a * 0.4, r * 0.58)], [1.2, 1.63, 1.12], c.copper, 8)
    q.petal(0, r * 0.4, a * 0.5, r * 0.49, c.red, 9)
    q.petal(0, r * 0.4, a * 0.24, r * 0.28, c.lit, 10)
    q.rail(0, min(r * 0.27, 10))


def sounding(q):
    """Call and response across the vertical pair, leaving the channel unobstructed."""
    if q.step in (1693, 1699, 1705):
        abutment(q)
    elif q.step in (1690, 1695, 1700, 1703, 1723):
        watch(q)
    elif q.step in (1694, 1702, 1722):
        fitted_stone(q, True)
    else:
        hanging(q)


VIOLET = palette("090e29 171838 262959 5365a0 673965 9d6794 ebb1d9 d3fffb")
ABALONE = palette("071127 102241 183c5c 38889b 52375d 8d609c 7ae6da e1fff7")


def nacre(q):
    """Paneled shell with rippled lip. Unequal lobes extend from a single mass."""
    a, d, c = q.w * 0.5, q.d, q.c
    n = 5 if q.w > 143 else 3
    q.band(q.w, 3, d * 0.46, a * 0.17, c.ink, 1)
    q.band(q.w * 0.94, 6, d * 0.27, a * 0.14, c.shadow, 2)
    for i in range(n):
        t = (i - (n - 1) * 0.5) * 2 / n
        x = t * a * 0.89
        w = a * 2.02 / n
        h = (0.73 - 0.39 * abs(t) ** 1.56) * d
        v = 0.92 if q.step in (581, 579, 576, 593) else 1
        if i % 2:
            h *= 0.75
        if i == n // 2:
            h = d * 0.743 * v
        mid = h * 0.5 + d * 0.233
        q.bead(x, mid, w, h, c.ink, 3)
        q.bead(x, mid - 1, w * 0.87, h * 0.89, c.body if i % 2 == 0 else c.shadow, 4)
        q.bead(x, mid - 2.92, w * 0.72, h * 0.72, c.shadow if i % 2 == 0 else c.body, 5)
        edge = -1 if i < n // 2 else 1
        q.line(
            [(x + edge * w * 0.26, mid * 0.61), (x + edge * w * 0.275, mid), (x, mid + 0.31 * h)],
            [0.46, 1.64, 0.54],
            c.light,
            6,
        )
        if not i % 2:
            q.petal(x, mid + h * 0.23, w * 0.118, h * 0.277, c.gold, 6)
    q.band(q.w * 0.987, 1, d * 0.342, a * 0.112, c.shadow, 7)
    for k in (-1, 1):
        q.line(
            [
                (0, d * 0.39),
                (k * a * 0.36, d * 0.29),
                (k * a * 0.63, d * 0.32),
                (k * a * 0.96, d * 0.20),
            ],
            [3, 4.6, 2.21, 0.5],
            c.light,
            8,
        )
        q.line(
            [
                (0, d * 0.427),
                (k * a * 0.36, d * 0.331),
                (k * a * 0.63, d * 0.36),
                (k * a * 0.934, d * 0.246),
            ],
            [0.55, 1.14, 0.93, 0.36],
            c.gold,
            9,
            hd=True,
        )
    q.rail(0, min(10, d * 0.241), tone=c.body)
    if a > 68:
        q.petal(0, d * 0.355, d * 0.47, d * 0.32, c.ink, 16)
        q.bead(0, d * 0.342, d * 0.141, d * 0.141, c.lit, 17)
        q.glint(0, d * 0.36, d * 1.56, d * 1.1, c.gold, 19, 0.41)


def columnar(q):
    """Broken basalt pipes with shallow facets. Never project beyond their block."""
    a, d, c = q.w * 0.5, q.d, q.c
    n = 5 if a >= 41 else 3
    facing = -1 if q.step % 2 else 1
    q.band(q.w * 0.925, 4, d * 0.41, a * 0.126, c.ink, 1)
    for i in range(n):
        r = (i + q.step) % 5
        t = (i - (n - 1) * 0.5) * 1.77 / n
        x = facing * a * t
        w = a * 1.83 / n
        h = d * (0.93 - 0.37 * abs(t) + (0.07, -0.21, 0.06, -0.14, -0.25)[r])
        y = min(h * 0.56, 11)
        z = 2 + i % 2
        q.block(x, (h + y) * 0.5, w, h - y, c.ink, z)
        q.block(x, (h + y) * 0.476, w - 2, h * 0.92 - y, c.body if i % 2 else c.shadow, z + 2)
        q.block(
            x - 0.316 * w, (h + y) * 0.454, w * 0.206, h * 0.89 - y, c.light if i % 2 else c.body, z + 3
        )
        q.block(x, h * 0.893, w * 0.77, min(2, h * 0.049), c.copper if r in (0, 3) else c.body, z + 4)
        if not i % 2:
            q.petal(x - 0.287 * w, h * 0.47, 1.24, h * 0.47, c.gold, 9, hd=True)
    q.band(q.w, 1, min(14, d * 0.29), min(7, a * 0.21), c.ink, 9)
    q.rail(0, min(8, d * 0.29), tone=c.body)


def pearl(q):
    """An oval recess in a solid stone bracket."""
    a, d, c = q.w * 0.5, q.d, q.c
    ring = min(a * 0.82, d * 0.49)
    q.band(a * 1.9, 4, d * 0.48, 0.32 * a, c.ink, 1)
    q.band(a * 1.71, 3, d * 0.44, 0.33 * a, c.body, 2)
    q.bead(0, d * 0.52, 1.85 * ring, 1.63 * ring, c.ink, 3)
    q.bead(0, d * 0.46, 1.66 * ring, 1.53 * ring, c.light, 4)
    q.bead(-0.03 * ring, d * 0.44, 1.45 * ring, 1.38 * ring, c.shadow, 5)
    q.rail(0.3, min(8, d * 0.26), tone=c.body)
    q.bead(0, d * 0.53, ring * 0.77, ring * 0.76, c.copper, 16)
    q.bead(-ring * 0.064, d * 0.5, ring * 0.6, ring * 0.59, c.gold, 17)
    q.bead(-ring * 0.143, d * 0.47, ring * 0.27, ring * 0.26, c.lit, 18)
    q.glint(0, d * 0.51, 4 * ring, 2.7 * ring, c.gold, 19, 0.54)


MOON = palette("050d20 0f1a33 142947 376583 2b5068 5d90ad a7e9d4 eefeff")
CLOUD = palette("040f24 1b1835 312044 66516d 402949 97748d fbd59f eee9d5")


def terrace(q):
    """Three staggered stone courses like the stair on the far shore."""
    a, d, c = q.w * 0.5, q.d, q.c
    left = 1 if q.step % 2 else -1
    decks = [(0.05, 0.94, 0.43), (-0.11, 0.81, 0.68), (-0.24, 0.525, 0.879), (-0.38, 0.27, 1)]
    for i, (offset, f, r) in enumerate(decks):
        y1 = (0 if i == 0 else decks[i - 1][2] * d) - 0.41
        y2 = d * r
        w = a * f * 2
        x = (offset * a) * left
        q.block(x, (y1 + y2) * 0.5, w, y2 - y1, c.ink, 1 + i)
        q.block(x, (y1 + y2) * 0.5, w - 3.1, y2 - y1 - 1.71, c.body if i % 2 else c.shadow, 3 + i)
        q.block(x, y2 - 1.54, w - 0.9, 0.83, c.light if i < 3 else c.shadow, 4 + i)
        if i and w > 40:
            q.block(x - w * (0.18 if i == 1 else -0.163), (y1 + y2) * 0.5, 1.6, y2 - y1, c.ink, 5 + i)
        if i == 1:
            for k in range(3):
                q.petal(
                    x + w * (0.34 - k * 0.082) * left,
                    y2 - 2.65,
                    w * 0.082,
                    2.10,
                    c.gold if k == 0 else c.copper,
                    7,
                )
    q.rail(0.2, min(10, d * 0.32), tone=c.shadow)


def moonwindow(q):
    a, d, c = q.w * 0.5, q.d, q.c
    q.band(q.w * 0.967, 3, d * 0.44, 0.14 * a, c.ink, 1)
    q.band(q.w * 0.85, 4, d * 0.34, 0.09 * a, c.body, 2)
    m = 1 if q.step % 2 else -1
    cx = m * a * 0.21
    depth = d * 0.876
    q.block(cx, 0.53 * depth, a * 1.11, depth * 0.87, c.ink, 3)
    q.block(cx, 0.60 * depth, a, depth * 0.6, c.body, 4)
    q.block(cx, 0.568 * depth, a * 0.89, depth * 0.506, c.shadow, 5)
    q.block(cx, 0.826 * depth, a * 1.24, depth * 0.139, c.ink, 6)
    with q.p.place(x=cx):
        q.band(a * 1.03, depth * 0.849, depth * 0.141, 0.21 * a, c.ink, 5)
    q.petal(cx, 0.828 * depth, a * 1.23, 1.54, c.copper, 7)
    width = min(d * 0.399, a * 0.4)
    q.bead(cx, depth * 0.518, width, width, c.ink, 7)
    q.bead(cx, depth * 0.518, 0.749 * width, 0.749 * width, c.gold, 8)
    q.bead(
        cx + m * 0.085 * width, depth * 0.518 + 0.052 * width, 0.581 * width, 0.581 * width, c.body, 9
    )
    q.glint(cx, depth * 0.518, 2.9 * width, 2.8 * width, c.gold, 11, 0.29)
    for k in [-1, 1]:
        x = cx + a * 0.439 * k
        q.block(x, depth * 0.51, a * 0.104, 0.61 * depth, c.ink, 8)
        q.block(x - m, depth * 0.51, 1.72, 0.54 * depth, c.copper, 9)
    q.rail(0.3, min(10.67, d * 0.27), tone=c.body)


LOBSTER = palette("060e20 26142b 622035 a43936 c64629 e78c46 feca69 ffe8b2")


def shrine_sill(q):
    """Red torii feet and a lotus-shaped, stepped recess in the jade sill."""
    c, d, a = q.c, q.d, q.w * 0.5
    for t in (-1, 1):
        x = a * 0.73 * t
        w = min(14, a * 0.24)
        q.block(x, d * 0.54, w + 3, d * 0.92, c.ink, 1)
        q.block(x, d * 0.45, w * 0.81, d * 0.78, c.red, 3)
        q.block(x + w * 0.13, d * 0.5, w * 0.32, d * 0.71, c.copper, 4)
        q.block(x, d * 0.84, w * 1.43, d * 0.237, c.ink, 5)
        q.block(x, d * 0.76, w * 1.32, 1.53, c.gold, 6)
        q.block(x, d * 0.38, w * 1.62, d * 0.18, c.shadow, 5)
        q.block(x, d * 0.322, w * 1.71, d * 0.041, c.copper, 6)
        q.shape(
            [
                (0, 0.21 * d),
                (0.62 * a * t, 0.26 * d),
                (0.77 * a * t, 0.31 * d),
                (0.55 * a * t, 0.43 * d),
                (0.28 * a * t, 0.42 * d),
                (0, d * 0.73),
            ],
            c.ink,
            6,
        )
        q.line(
            [
                (0, 0.624 * d),
                (0.21 * a * t, 0.43 * d),
                (0.57 * a * t, 0.337 * d),
                (0.68 * a * t, 0.357 * d),
            ],
            [2, 4, 3.76, 0.29],
            c.body,
            7,
        )
        q.line(
            [(0, 0.63 * d), (0.23 * a * t, 0.474 * d), (0.55 * a * t, 0.387 * d)],
            [0.56, 1.13, 0.47],
            c.copper,
            8,
        )
    q.petal(0, d * 0.537, d * 0.42, d * 0.55, c.ink, 9)
    q.petal(0, d * 0.537, d * 0.26, d * 0.39, c.red, 10)
    q.petal(0, d * 0.537, d * 0.12, d * 0.22, c.lit, 11)
    q.glint(0, d * 0.547, d * 1.19, d, c.copper, 12, 0.45)
    q.rail(0, min(d * 0.294, 11.75))


def silk(q):
    """The wing's embroidery becomes an ivory cut on the side of a long carving."""
    a, d, c = q.w * 0.5, q.d, q.c
    q.band(q.w * 0.97, 0.14 * d, 0.51 * d, 0.18 * a, c.ink, 1)
    q.band(q.w * 0.87, 0.24 * d, 0.32 * d, 0.13 * a, c.body, 2)
    q.shape(
        [
            (-0.66 * a, 0.35 * d),
            (0.65 * a, 0.35 * d),
            (0.43 * a, 0.79 * d),
            (0.22 * a, 0.68 * d),
            (-0.09 * a, d),
            (-0.38 * a, 0.689 * d),
            (-0.51 * a, 0.77 * d),
        ],
        c.ink,
        3,
    )
    s = -1 if q.step % 2 else 1
    path = [
        (-0.9, 0.4),
        (-0.65, 0.35),
        (-0.45, 0.4),
        (-0.24, 0.66),
        (-0.071, 0.79),
        (0.19, 0.52),
        (0.37, 0.38),
        (0.58, 0.351),
        (0.9, 0.387),
    ]
    view = [(x * a * s, y * d) for x, y in path]
    q.line(view, [0.7, 3, 5.6, d * 0.24, d * 0.206, d * 0.153, 4, 3.42, 1], c.light, 4)
    q.line(view, [0.15, 1.22, 1.93, 2.21, 1.48, 0.96, 0.81, 0.64, 0.35], c.gold, 5)
    q.petal(0.34 * a * s, d * 0.528, 0.167 * a, d * 0.29, c.red, 7)
    q.petal(0.34 * a * s, d * 0.523, 0.102 * a, d * 0.18, c.lit, 8)
    q.rail(0, min(d * 0.284, 10))


CLINKER = palette("100c20 23142a 442134 78404a a3352b e0592e ff9953 fff1b3")
BASALT = palette("0d1024 1e1730 33223c 5d3348 842137 bd452a ff9456 ffdea4")


def basalt(q):
    """A fractured breakwater. Only the lips and a single hot fissure catch light."""
    a, d, c = q.w * 0.5, q.d, q.c
    k = q.step % 4
    r = -1 if k in (0, 3) else 1
    lo = [
        (-0.984, 0.08),
        (-0.92, 0.35),
        (-0.62, 0.53),
        (-0.49, 0.49),
        (-0.32, 0.71),
        (0.05, 0.81),
        (0.24, 0.99),
        (0.47, 0.95),
        (0.57, 0.68),
        (0.77, 0.64),
        (0.97, 0.22),
        (0.98, 0.10),
    ]
    bed = [(x * a * r, y * d) for x, y in lo]
    q.shape(bed, c.ink, 2)
    q.shape([(x * 0.964, y * 0.712) for x, y in bed], c.shadow, 3)
    q.shape(
        [
            (-0.95 * a * r, 0.23 * d),
            (-0.51 * a * r, 0.18 * d),
            (-0.18 * a * r, 0.48 * d),
            (-0.52 * a * r, 0.43 * d),
        ],
        c.body,
        4,
    )
    q.cut((0.48 * a * r, 0.25 * d), (0.9 * a * r, 0.22 * d), (0.61 * a * r, 0.55 * d), c.body, 4)
    q.line(bed[1:6], [0.36, 1.8, 1.41, 0.83, 0.67], c.light, 5)
    q.line(bed[-5:], [0.6, 0.95, 1.67, 1.5, 0.61], c.body, 5)
    path = [(0.09, 0.18), (-0.17, 0.35), (0.02, 0.37), (-0.06, 0.54), (0.24, 0.66), (0.21, 0.82)]
    seam = [(a * r * x, d * y) for x, y in path]
    q.line(seam, [3, 4.32, 2.6, 2, 0.74, 0.32], c.red, 6)
    q.line(seam, [0.47, 2.36, 1.43, 1.01, 0.58, 0.26], c.gold, 7)
    q.glint(0, d * 0.438, q.w * 0.66, d * 0.78, c.copper, 8, 0.28)
    q.rail(0, min(10.4, 0.25 * d), tone=c.body)


def hotbridge(q):
    a, d, c = q.w * 0.5, q.d, q.c
    t = min(10, d * 0.35)
    q.block(0, d * 0.49, q.w, d * 0.976, c.ink, 1)
    for i, (x, v) in enumerate([(-0.72, 0.45), (-0.35, 0.21), (0.03, 0.463), (0.62, 0.66)]):
        y = d * 0.52
        width = v * a
        q.block(a * x, y, width, d * 0.59, c.shadow, 4)
        q.shape(
            [
                (a * x - 0.5 * width, d * 0.21),
                (a * x + 0.5 * width, d * 0.21),
                (a * x + 0.25 * width, d * 0.58),
                (a * x - 0.35 * width, d * 0.44),
            ],
            c.body,
            5,
        )
        if (i + q.step) % 3 == 0:
            q.petal(a * x, d * 0.57, 0.62 * width, 2.22, c.copper, 6)
    sign = 1 if q.step % 2 else -1
    x = a * 0.296 * sign
    q.line(
        [(x + 4, t * 0.47), (x - 1, d * 0.515), (x + 1.26, d * 0.58), (x - 6, d * 0.86)],
        [0.58, 1.63, 1.11, 0.42],
        c.gold,
        7,
    )
    for k in [-1, 1]:
        q.block(0, d * 0.5 + 0.27 * d * k, a * 1.91, 1.1, c.red, 8)


def slag(q):
    columnar(q)
    if q.d > 32:
        a = q.w * 0.5
        k = (-1) ** q.step
        q.petal(a * 0.37 * k, q.d * 0.327, q.w * 0.25, 1.74, q.c.gold, 12)


COPPER = palette("100d21 231126 492037 873343 9b3029 d86135 ffbb64 ffefb2")


def arcade(q):
    """An open colonnade, with one inhabited window behind the beams."""
    a, d, c = q.w * 0.5, q.d, q.c
    x = -a * 0.28 if q.step % 2 else a * 0.28
    t = min(a * 0.57, 49)
    q.block(x, d * 0.43, t, d * 0.69, c.ink, 1)
    q.block(x, d * 0.424, t * 0.84, d * 0.48, c.shadow, 2)
    for i in range(-2, 3):
        col = c.copper if abs(i) == 1 else c.gold if i == 0 else c.red
        q.block(x + t * 0.146 * i, d * 0.436, t * 0.118, d * 0.354, col, 3)
    q.block(x, d * 0.346, t * 0.83, 1.72, c.body, 4)
    q.block(x, d * 0.528, t * 0.83, 1.28, c.body, 4)
    q.glint(x, d * 0.431, t * 1.86, d * 1.03, c.copper, 5, 0.5)
    q.block(x, d * 0.706, t * 1.09, 4.28, c.ink, 5)
    for i in (-1, 1):
        xx = i * a * 0.756
        w = min(0.151 * a, 15)
        q.block(xx, d * 0.527, w + 3, d * 0.94, c.ink, 4)
        q.block(xx, d * 0.42, w * 0.91, d * 0.71, c.red, 5)
        q.block(xx + w * 0.192, d * 0.38, w * 0.154, d * 0.65, c.copper, 6)
        q.block(xx, d * 0.78, w * 1.25, d * 0.27, c.body, 6)
        q.block(xx, d * 0.68, w * 1.45, 1.89, c.copper, 7)
        q.block(xx, d * 0.94, w * 1.7, d * 0.115, c.ink, 7)
        # Three cantilevered bracket sets, tightly paired at the column.
        for j in range(3):
            y = d * (0.35 - j * 0.078)
            q.block(xx, y, w * (1.47 + j * 0.69), d * 0.089, c.ink, 7)
            q.block(xx, y - 0.44, w * (1.16 + j * 0.68), d * 0.05, c.copper if j == 1 else c.body, 8)
    q.rail(0, min(11, d * 0.2))
    q.block(0, d * 0.212, a * 1.74, 2.34, c.red, 10)
    q.petal(0, d * 0.214, a * 0.96, 1.21, c.gold, 11)


def roof(q):
    """Curved eaves in two courses, silhouette narrower at the top."""
    a, d, c = q.w * 0.5, q.d, q.c
    two = a > 66

    def tier(x, y, w, h, z):
        pts = [
            (x + u * w, y + v * h)
            for u, v in [
                (-1, 0.45),
                (-0.68, 0.52),
                (-0.41, 0.75),
                (-0.26, 0.99),
                (0.26, 0.99),
                (0.41, 0.75),
                (0.68, 0.52),
                (1, 0.45),
            ]
        ]
        q.block(x, y + 0.226 * h, 1.56 * w, 0.484 * h, c.shadow, z + 1)
        q.block(x, y + 0.274 * h, 1.34 * w, 0.307 * h, c.body, z + 2)
        for k in [-1, 0, 1]:
            q.block(x + 0.49 * w * k, y + 0.222 * h, 3.19, 0.434 * h, c.red, z + 3)
            q.block(x + 0.49 * w * k + 1, y + 0.222 * h, 0.79, 0.398 * h, c.copper, z + 4, hd=True)
        q.shape([*pts, (x + 0.72 * w, y + 0.34 * h), (x - 0.72 * w, y + 0.34 * h)], c.ink, z + 5)
        q.line(pts, [0.76, 1.83, 2.47, 2, 2, 2.47, 1.83, 0.76], c.red, z + 6)
        q.line(pts[:-2], [0.29, 0.67, 1.32, 1.43, 1.14, 0.29], c.gold, z + 7)
        q.block(x - 0.064 * w, y + h * 0.956, 0.426 * w, 0.79, c.gold, z + 7)

    if two:
        tier(a * 0.117, d * 0.43, a * 0.63, d * 0.503, 1)
    tier(0, 3, a * 0.975, d * (0.568 if two else 0.84), 9)
    q.rail(0, min(8.3, d * 0.198))


def beam(q):
    a, d, c = q.w * 0.5, q.d, q.c
    q.band(q.w * 0.98, 0.14 * d, d * 0.55, min(17, a * 0.39), c.ink, 2)
    q.band(q.w * 0.88, 0.19 * d, d * 0.342, a * 0.22, c.body, 3)
    q.block(0, d * 0.43, a * 1.48, 2.65, c.red, 4)
    for k in (-1, 1):
        x = k * a * 0.59
        q.block(x, d * 0.627, 0.332 * a, 0.435 * d, c.ink, 5)
        q.block(x, d * 0.622, 0.192 * a, 0.35 * d, c.red, 6)
        q.block(x, d * 0.774, 0.309 * a, 1.33, c.gold, 7)
        q.block(x, d * 0.93, 0.254 * a, 0.128 * d, c.ink, 6)
        q.petal(k * a * 0.284, d * 0.61, 0.492 * a, 1.48, c.copper, 7)
    q.rail(0, min(d * 0.278, 9), tone=c.shadow)


NIGHT = palette("030e24 091f3b 16345a 286185 235374 5188a3 98e8e3 d8fffc")
OPAL = palette("061025 141a37 252c5b 445392 2d4f83 677dc3 c8acde c2fbff")


def fluke(q):
    """Scalloped whale-fluke outline, with baleen on the shaded face."""
    a, d, c = q.w * 0.5, q.d, q.c
    for k in (-1, 1):
        sw = [
            (x * k * a, y * d)
            for x, y in [
                (0, 0.07),
                (0.98, 0.04),
                (0.84, 0.37),
                (0.72, 0.67),
                (0.5, 0.84),
                (0.22, 0.903),
                (0.08, 0.714),
                (0, 0.546),
            ]
        ]
        q.shape(sw, c.ink, 1)
        q.shape([(x * 0.964, y * 0.83) for x, y in sw], c.body, 2)
        q.line(sw[2:], [0.58, 2.07, 1.47, 2.4, 1.56, 0.7], c.light, 3)
        q.line(
            [(x * 0.89, y * 0.773) for x, y in sw[2:]], [0.45, 1.19, 1.64, 1.92, 0.84, 0.26], c.gold, 3
        )
        for j in range(4):
            x = k * a * (0.223 + j * 0.123)
            q.line(
                [(x, 0.19 * d), (0.933 * x, 0.44 * d), (0.76 * x, d * (0.669 - 0.049 * j))],
                [1.4, 0.93, 0.39],
                c.copper,
                4,
                hd=True,
            )
        q.cut((0, 0.48 * d), (a * 0.32 * k, 0.24 * d), (0, 0.09 * d), c.shadow, 4)
    q.rail(0, min(9, d * 0.24), tone=c.shadow)


def pip(q):
    """A seam of pearl across one small section of fan-shaped stone."""
    a, d, c = q.w * 0.5, q.d, q.c
    s = (-1) ** q.step
    q.band(q.w * 0.91, 3, d * 0.49, a * 0.17, c.ink, 1)
    q.block(-s * 0.18 * a, d * 0.58, a * 1.03, d * 0.57, c.ink, 2)
    q.band(q.w * 0.76, 5, d * 0.48, a * 0.22, c.body, 3)
    q.block(-s * 0.18 * a, d * 0.58, a * 0.78, d * 0.48, c.shadow, 4)
    q.block(-s * 0.36 * a, d * 0.56, a * 0.21, d * 0.54, c.light, 5)
    q.block(-s * 0.18 * a, d * 0.816, a * 1.19, d * 0.09, c.copper, 6)
    q.rail(0, min(6, d * 0.245), tone=c.body)


def shoal_stone(q):
    """Very compact glass and stone so the pair of whales remains the focal point."""
    if q.step in (1708, 1713, 1716, 1719, 1720):
        pearl(q)
    elif q.step in (1710, 1715, 1718, 1721):
        pip(q)
    elif q.step in (1707, 1711, 1714, 1717):
        fitted_stone(q)
    else:
        columnar(q)


def sunbridge(q):
    """A sunrise caught between the two feet of the temple stair."""
    a, d, c = q.w * 0.5, q.d, q.c
    # A single inset carving with the same horizon as the landscape.
    edge = min(0.62 * a, 1.15 * d)
    q.band(2 * a * 0.95, 1, d * 0.44, min(13, a * 0.224), c.ink, 1)
    q.band(2 * a * 0.875, 1, d * 0.334, min(11, a * 0.201), c.body, 2)
    q.block(0, d * 0.51, edge * 1.94, d * 0.6, c.ink, 3)
    q.block(0, d * 0.5, edge * 1.62, d * 0.49, c.shadow, 4)
    r = min(0.237 * d, 0.35 * edge)
    key = -0.193 * edge if q.step % 2 else 0.193 * edge
    q.bead(key, 0.585 * d, 2 * r, 2 * r, c.copper, 5)
    q.bead(key, 0.604 * d, 1.89 * r, 1.84 * r, c.gold, 6)
    q.block(0, 0.694 * d, edge * 1.58, 0.249 * d, c.ink, 7)
    q.petal(key, 0.565 * d, 1.04 * edge, 1.72, c.lit, 8)
    for i in range(3):
        q.petal(
            key + (1.8 if i == 1 else -1),
            (0.62 + 0.051 * i) * d,
            (1.58 - 0.42 * i) * r,
            1.04,
            c.copper,
            8,
        )
    for k in [-1, 1]:
        x = k * edge * 0.89
        q.block(x, 0.602 * d, 0.262 * edge, 0.654 * d, c.ink, 6)
        q.block(x, 0.561 * d, 0.19 * edge, 0.49 * d, c.red, 7)
        q.block(x - k * edge * 0.074, 0.492 * d, 1.25, d * 0.361, c.copper, 8)
        q.block(x, d * 0.85, edge * 0.395, d * 0.222, c.ink, 7)
        q.block(x, d * 0.84, edge * 0.301, 1.41, c.gold, 8)
        q.block(x, d * 0.951, edge * 0.474, d * 0.098, c.ink, 7)
        q.petal(0.5 * k * (edge + a), d * 0.376, 0.573 * (a - edge), 1.26, c.copper, 7)
    q.glint(key, 0.502 * d, 4.71 * r, 3.05 * r, c.copper, 10, 0.21)
    q.rail(0.1, min(10.6, 0.232 * d), tone=c.body)


def dawnfoot(q):
    """Mortared foundation shared by the lower panels of the second memory room."""
    a, c, d = q.w * 0.5, q.c, q.d
    q.block(0, d * 0.317, q.w, d * 0.608, c.ink, 2)
    q.block(0, d * 0.337, q.w - 2.2, d * 0.37, c.body, 3)
    q.block(0, d * 0.433, q.w - 2.2, d * 0.17, c.shadow, 4)
    q.petal(-a * 0.37, d * 0.343, a * 0.82, 1.6, c.copper, 6)
    arch(q, 0, a * 0.99, d * 0.47, d * 0.47)
    q.rail(0.1, min(11, 0.286 * d), tone=c.shadow)


CARMINE = palette("0f1122 241936 532739 773649 9a3e33 d2683d feb670 fff1b2")


def quay(q):
    """Seawall cut back to two unequal cedar piles, warm house lights between them."""
    a, d, c = q.w * 0.5, q.d, q.c
    right = q.step % 2
    cut = min(12, a * 0.206)
    q.rail(0, min(9, d * 0.246), tone=c.shadow)
    q.band(q.w * 0.932, 5, 0.397 * d, cut, c.ink, 1)
    q.band(q.w * 0.862, 5, 0.316 * d, cut, c.body, 2)
    # A few dark shutters and one light, aligned with the village in the distance.
    count = 5 if a > 60 else 3
    gap = a * 1.14 / count
    for i in range(count):
        x = (i - (count - 1) * 0.5) * gap
        q.block(x, d * 0.269, gap * 0.72, d * 0.235, c.ink, 4)
        if i == (1 if right else count - 1):
            q.block(x, d * 0.26, gap * 0.43, d * 0.146, c.copper, 6)
            q.block(x + gap * 0.071, d * 0.255, gap * 0.19, d * 0.128, c.lit, 7)
            q.glint(x, d * 0.259, gap * 2, 0.863 * d, c.copper, 8, 0.26)
        else:
            q.block(x, d * 0.247, gap * 0.421, d * 0.168, c.shadow, 5)
    q.block(0, d * 0.428, a * 1.774, 1.46, c.copper, 6)
    q.petal(-0.251 * a, d * 0.413, 0.738 * a, 1.45, c.lit, 7)
    for k in (-1, 1):
        x = k * a * 0.656
        foot = d * (0.782 if (k > 0) == right else 0.955)
        w = min(0.252 * a, 15.47)
        q.brush(x, 0.809 * foot, 0.203 * x, d * 0.402, min(5.44, w * 0.5), c.ink, 1)
        q.brush(x, 0.821 * foot, 0.203 * x, d * 0.431, 1.27, c.body, 2)
        q.block(x, (foot + 0.176 * d) * 0.5, w, foot - 0.176 * d, c.ink, 5)
        q.block(x, 0.542 * foot, 0.59 * w, 0.584 * foot, c.body, 6)
        q.block(x + 0.226 * w, 0.454 * foot, 1.43, 0.451 * foot, c.copper, 7)
        q.block(x, 0.479 * d, w * 1.353, 0.106 * d, c.ink, 7)
        q.block(x, 0.434 * d, w * 1.208, 1.46, c.gold, 8)
        q.block(x, foot - 0.071 * d, w * 1.374, 0.215 * d, c.ink, 7)
        q.block(x, foot - 0.11 * d, w * 1.174, 1.03, c.light, 8)


def lockhead(q):
    """Stepped head of a timber pier. The permanent piles behind it leave frame."""
    a, d, c = q.w * 0.5, q.d, q.c
    shallow = q.step < 0
    cap = min(14, 0.29 * d)
    rise = min(d, 43)
    q.block(0, rise * 0.488, a * 1.734, rise * 0.94, c.ink, 1)
    q.block(0, rise * 0.523, a * 1.59, rise * 0.838, c.body, 2)
    q.block(0, rise * 0.585, a * 1.26, rise * 0.6, c.shadow, 3)
    for k in [-1, 1]:
        x = k * a
        q.shape(
            [(0.572 * x, cap), (0.969 * x, cap), (0.846 * x, cap + 5.75), (0.502 * x, rise * 0.813)],
            c.ink,
            6,
        )
        q.shape([(0.602 * x, cap), (0.818 * x, cap), (0.594 * x, rise * 0.619)], c.red, 7)
        q.brush(0.552 * x, cap, 0.552 * x, rise * 0.795, 1.02, c.gold, 8)
    q.block(0, rise * 0.805, a * 1.67, rise * 0.13, c.ink, 7)
    q.block(0, rise * 0.768, a * 1.61, 1.13, c.copper, 8)
    if shallow:
        q.petal(0, rise * 0.55, a * 0.86, 2.96, c.copper, 5)
    else:
        for k in [-1, 1]:
            q.petal(k * a * 0.211, rise * 0.523, a * 0.141, 9, c.copper, 6)
        q.glint(0, rise * 0.49, a * 2, rise, c.gold, 8, 0.29)
        q.petal(0, rise * 0.52, 0.267 * a, 11, c.lit, 7)
    q.rail(0, cap, tone=c.body)


def wingsill(q):
    """One continuous flight across the two pieces of the last ledge."""
    a, d, c = q.w * 0.5, q.d, q.c
    sign = 1 if q.step == 666 else -1
    q.block(0, d * 0.389, q.w, d * 0.753, c.ink, 1)
    q.block(0, d * 0.452, q.w - 3.1, d * 0.554, c.body, 2)
    q.block(0, d * 0.45, q.w - 13, 0.422 * d, c.shadow, 3)
    for k in (-1, 1):
        x = k * a * 0.83
        q.block(x, d * 0.518, 0.162 * a, 0.635 * d, c.ink, 4)
        q.block(x, d * 0.491, 0.064 * a, 0.626 * d, c.red, 5)
        q.petal(x, d * 0.541, 2.77, 0.486 * d, c.copper, 6)
    points = [
        (-0.98, 0.66),
        (-0.84, 0.629),
        (-0.56, 0.454),
        (-0.211, 0.326),
        (0.117, 0.358),
        (0.32, 0.432),
        (0.53, 0.507),
        (0.78, 0.447),
    ]
    q.line(
        [(x * sign * a, y * d) for x, y in points],
        [2.08, 3.51, 4.34, 4.85, 5.13, 3.57, 2.5, 0.33],
        c.red,
        6,
    )
    q.line(
        [(x * sign * a, y * d - 1.12) for x, y in points],
        [0.26, 1.1, 1.15, 1.53, 1.33, 1.08, 0.82, 0.19],
        c.gold,
        7,
    )
    for x, y, r in ((0.52, 0.34, 2.75), (0.407, 0.321, 1.59), (0.243, 0.296, 1.16)):
        q.bead(sign * a * x, d * y, r, r, c.lit, 7, hd=True)
    q.block(0, d * 0.738, q.w, 3.74, c.ink, 7)
    q.petal(-a * 0.132, d * 0.72, a * 1.687, 1.44, c.copper, 8)
    q.rail(0.1, 9, tone=c.body)
