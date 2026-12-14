"""Live reefs, carved shellfish and guardian rays fitted to the approved path."""

from vectors import rot

from . import akagani, devilray, flowerbed, kasago, kingu, reefbloom, ryujin, shellfire, wardens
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


def cast_reef(idx, d, c):
    """Animal colonies change with the light and the direction of travel."""
    b, r = c.beat, c.radius
    up = (d.angle + 90) % 360 < 180
    vertical = abs((d.angle + 90) % 180 - 90) < 45
    crab = akagani.carve
    fish = kingu.carve
    conch = shellfire.carve
    scallop = shellfire.comb
    king = ryujin.carve
    mask = wardens.fox
    frond = wardens.reef
    dart = kasago.carve
    if idx in VOLLEYS:
        return devilray.carve
    # Offset the two halves of a school. Small fish point into the flow.
    if not vertical:
        if b > 110.4 and b < 129 and r >= 21:
            return king
        if 95.3 < b < 110.4 and (r < 19 or 101 < b < 104):
            return dart
        if b < 42 or 128 < b < 141 or 164 < b < 176:
            return fish if r >= 18.8 else dart
        if 51.8 < b < 57 and (c.serial % 3 == 0 or r < 17):
            return conch
        return fish if r >= 19 and c.serial % 4 != 1 else dart
    # Open water. Sunlit carp lead from the entrance to the ferry.
    if b < 12:
        if r < 13:
            return frond
        if not up:
            if b < 2 or 5.49 < b < 5.68 or 8.2 < b < 8.65:
                return king
            if 2.9 < b < 3.85 or 7.28 < b < 7.93:
                return conch
            if b < 2.57 or 6.31 < b < 7.3:
                return fish
            return mask if r < 19 else frond
        if 2.72 < b < 3.02 or 6.9 < b < 7.83 or 8.8 < b < 9.74 or 11.31 < b < 11.53:
            return crab
        if b < 4.9 or 7.85 < b < 8.82 or 11.6 < b < 12:
            return scallop
        return fish if b < 10 else frond
    if 12 <= b < 40:
        if r < 13:
            return frond
        if up:
            if 13.2 < b < 15.5 or 20.48 < b < 22.68 or 27.5 < b < 33:
                return crab
            if 17.35 < b < 19.4 or 23.95 < b < 27.48:
                return scallop
            return fish if c.serial % 3 else conch
        if b < 21 or b > 25 and r > 20:
            return fish if r > 24 else conch
        return mask if r < 24 else frond
    if 40 <= b < 64:
        if not up and r < 20:
            return frond
        if not up:
            return conch if b < 51 or c.serial % 2 else fish
        if b < 49.28 or 52.7 < b < 57.48:
            return scallop if r > 16 else conch
        return crab if r > 16 else frond
    if 64 <= b < 80 or 143 <= b < 162:
        # Both code rooms use the same gate sentinels. Curtains of coral
        # below the card help separate its gold O's from the red floor.
        if r > 28 or d.design in ("sliver", "double") and r >= 12:
            return mask
        if up and (145.2 < b < 148 or 65.15 < b < 68):
            return crab if c.serial % 5 == 0 else frond if c.serial % 2 else scallop
        if r > 18 and up and d.design != "ridge":
            return crab
        return frond if up or r < 15 else conch
    if 80 <= b < 95.35:
        if r < 14:
            return frond
        if not up:
            return conch if b < 87.6 or c.serial % 2 else scallop
        if b < 84.3 or 89 < b < 91.84:
            return fish
        return scallop if 87.5 < b < 89 or b > 93.8 else crab
    if 95.35 <= b < 111.3:
        if r < 16:
            return frond
        if 98.2 < b < 99.4 or 100.4 < b < 100.9:
            return scallop if not up else fish
        return crab if up else mask if b < 97.9 else conch
    if 111.3 <= b < 129:
        if r < 16:
            return frond
        if up:
            if b < 114 or 116.16 < b < 116.51 or 118.6 < b < 119.4 or 123 < b < 124.6:
                return king
            return crab if b < 119 else scallop
        if 111.7 < b < 112.52 or 113 < b < 114 or 117.1 < b < 118.23 or b > 121:
            return king if r > 23 else mask
        return fish if b < 115 or b > 119 else conch
    if b > 174.8:
        if r < 14:
            return frond
        if 176.1 < b < 178.36 or 181.9 < b < 182.22 or 185 < b < 185.76:
            return crab
        if 178.63 < b < 179.21 or 180.2 < b < 181.32 or 183.25 < b < 183.5:
            return frond if r < 20 else fish
        if 178.35 < b < 178.6 or 182.35 < b < 183.2 or b > 185.81:
            return conch
        return scallop
    if r < 14:
        return frond
    if up:
        return crab if b < 134 or 170.8 < b < 173.5 else scallop if b < 169 else fish
    if b > 163 and d.design in ("double", "sliver"):
        return mask
    return fish if c.serial % 3 == 1 else conch


def hazard(p, idx):
    c = sweep()[idx]
    d = shapes()[idx]
    s = Tooth(p, d.angle)
    tip = p.lights["metal"] if c.radius >= 16 else pigments(c.beat)[3]
    shade(s, d, c)
    painter = cast_reef(idx, d, c)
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
