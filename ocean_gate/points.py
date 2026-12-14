"""Live reefs, carved shellfish and guardian rays fitted to the approved path."""

from vectors import rot

from . import devilray, flowerbed, kabuto, kasago, reefbloom, shellfire, wardens
from .clearwater import shapes, sweep
from .guardian import VOLLEYS


class Tooth:
    def __init__(self, p, tilt):
        self.p = p
        self.a = tilt

    def shape(self, which, x, y, w, h, col, z, angle=0, hd=False):
        self.p.shape(which, *rot(x, y, self.a), w, h, col, z, self.a + angle, hd=hd)

    def blade(self, x, y, w, h, col, z, **kw):
        self.shape(3628, x, y, w, h, col, z, **kw)

    def field(self, d, size, pigment, z):
        a, t, u, hi, lo = (v * size for v in (d.width, d.top, d.foot, d.high, d.low))
        if hi + lo < 0.001:
            self.shape(3624, 0, (t - u) / 2, 2 * a, t + u, pigment, z)
            return
        if abs(u - lo) < 0.001:
            edge = 1.41421356237 * u - a
            foot = 0.41421356237 * u
            self.shape(211, 0, (hi - edge) / 2 + 0.021, 2 * a, hi + edge + 0.042, pigment, z)
            self.shape(211, 0, -(edge + u) / 2 + 0.05, 2 * foot + 0.038, u - edge + 0.1, pigment, z)
            for sign in (-1, 1):
                self.shape(
                    693,
                    sign * (a + foot) / 2,
                    -(edge + u) / 2 + 0.032,
                    -sign * (a - foot),
                    -(u - edge + 0.064),
                    pigment,
                    z,
                )
        elif hi + lo > 0.09:
            self.shape(211, 0, (hi - lo) / 2, 2 * a, hi + lo + 0.05, pigment, z)
        if t - hi > 0.09:
            self.blade(0, (t + hi) / 2, 2 * a, t - hi + 0.09, pigment, z)
        if u - lo > 0.09:
            self.blade(0, -(u + lo) / 2, 2 * a, -(u - lo + 0.09), pigment, z)

    def seam(self, a, b, w, col, z, *, hd=False):
        self.p.line(*rot(*a, self.a), *rot(*b, self.a), w, col, z, hd=hd)

    def cut(self, a, b, c, color, z, *, hd=False):
        """Split at the long altitude in world space. Always clip to the jewel."""
        from vectors import tri

        tri(self.p, rot(*a, self.a), rot(*b, self.a), rot(*c, self.a), color, z, bleed=0.016, hd=hd)


def pigments(b):
    """Copper in the water, pearl reflections on the sun-facing edge."""
    if 111.5 < b < 128 or 151 < b < 160 or 166.5 < b:
        return "f38d66", "8d2529", "300f26", "d4f4d8"
    if 27 < b < 42 or 62 < b < 80 or 96 < b < 111 or 144 < b < 151:
        return "ec785a", "8c1832", "300f28", "ffc293"
    return "f47747", "8c2329", "340f21", "ffd689"


def shade(s, d, c):
    # Exact dark silhouette includes the two flanks of the old hit circle.
    # Underlit mounting edges are subdued on joined coral banks.
    hot = 112 < c.beat < 129 or 145.9 < c.beat < 159 or 168 < c.beat
    s.field(d, 1, "180d21" if hot else "0a1220", 0)
    if d.design in ("ridge", "tooth", "fin"):
        # A cut bevel only on the side facing the open water.
        # Never outline the whole hit volume as a ring.
        lip = min(1.34, 0.076 * c.radius)
        for k in (-1, 1):
            s.seam(
                (k * 0.934 * d.width, 0.92 * d.high),
                (k * 0.049 * d.width, 0.926 * d.top),
                lip,
                "a93a2c" if hot else "963031",
                2,
            )
            s.seam(
                (k * 0.941 * d.width, 0.882 * d.high),
                (k * 0.939 * d.width, -0.332 * d.foot),
                lip * 0.743,
                "693044",
                2,
                hd=True,
            )


def hazard(p, idx):
    c = sweep()[idx]
    d = shapes()[idx]
    s = Tooth(p, d.angle)
    tip = p.lights["metal"] if c.radius >= 16 else pigments(c.beat)[3]
    shade(s, d, c)
    b = c.beat
    vertical = abs((d.angle + 90) % 180 - 90) < 45
    if idx in VOLLEYS or 95.35 <= b < 101.38:
        painter = devilray.carve
    elif not vertical:
        painter = kasago.carve
    elif b > 174.8:
        # Crabs walk along the jetty. Broad fans and draping anemones hang
        # from the underside. No motif spans the entire last approach.
        if c.radius < 14:
            painter = wardens.reef
        elif 176.1 < b < 178.36 or 181.9 < b < 182.22 or 185 < b < 185.76:
            painter = kabuto.carve
        elif 178.63 < b < 179.21 or 180.2 < b < 181.32 or 183.25 < b < 183.5:
            painter = wardens.reef
        elif 178.35 < b < 178.6 or 182.35 < b < 183.2 or b > 185.81:
            painter = shellfire.carve
        else:
            painter = shellfire.comb
    elif c.radius >= 15 and (
        1.89 < b < 2.61
        or 2.65 < b < 3.01
        or 7.15 < b < 7.38
        or 8.84 < b < 9.17
        or d.design in ("tooth", "fin", "ridge")
        and c.serial % 5 in (1, 3)
        and (d.angle + 90) % 360 < 180
    ):
        painter = kabuto.carve
    elif 3.6 < b < 4.21 or 5.98 < b < 6.5 or 8.38 < b < 8.67 or 10.18 < b < 10.59:
        painter = wardens.reef
    elif d.design in ("fin", "tooth") and c.serial % 5 == 3:
        painter = shellfire.carve
    elif (
        d.design in ("double", "sliver")
        and c.radius >= 12
        and (b < 27 or 62.7 < b < 97 or 109.3 < b < 126 or b >= 142.9)
    ):
        painter = wardens.fox
    elif (
        d.design == "ridge"
        and 64 < b < 95
        or (b > 112 and b < 129 or b > 143 and b < 160)
        and d.design != "fin"
    ):
        painter = wardens.reef
    elif d.design in ("tooth", "ridge", "fin"):
        painter = shellfire.comb if c.radius > 12 or d.design == "ridge" else shellfire.carve
    else:
        painter = wardens.reef if d.design == "sliver" else kasago.carve
    p.inhabitants = getattr(p, "inhabitants", {})
    p.inhabitants[idx] = painter.__module__.split(".")[-1] + "." + painter.__name__
    painter(s, d, c, tip)
    p.temper[idx] = d


def species(b, flip):
    # Choose a colony for each passage. Adjacent pieces belong together.
    if 95.15 <= b < 112.1:
        return "lionfish" if flip or b > 106 else "coral"
    if b < 8.45 or 40 <= b < 48 or b > 166:
        return "lotus" if flip or b < 4.87 or 41.75 < b < 44.89 else "koi"
    if 48 <= b < 65 or 131 < b < 141 or 15 < b < 22:
        return "nautilus" if flip or b < 21 or 133.7 < b < 139.93 else "coral"
    if 65 < b < 77 or 146 < b < 156:
        return "lotus" if b > 140 else "nautilus"
    if 112 <= b < 127:
        return "koi" if b < 115.42 or 117.2 < b < 118.24 else "lotus"
    return "coral" if b < 26 or 80 < b < 95 or 141 < b < 145 else "lionfish"


def fang(p, w, h, flip, j, b):
    """Keep the original triangular backplate but grow a sea creature on it."""
    s = Tooth(p, 180 if flip else 0)
    s.blade(0, 0, w, h, ("310f23", 0.39), 0)
    kind = species(b, flip)
    tip = p.lights["metal"] if w > 26 else pigments(b)[3]
    painter = flowerbed if kind in ("coral", "nautilus") else reefbloom
    painter.carve(s, w, h, kind, j, tip)
    p.forests = getattr(p, "forests", {})
    p.forests[j] = kind
