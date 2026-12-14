"""Garnet teeth, split crystals and swept fins cut around the live course.

Hazards use bright sloping edges, never a central badge or a round outline.
Large groups share a dark foot, so the ridge reads as a series of points.
"""

from vectors import rot

from . import kabuto, kasago, shellfire, wardens
from .clearwater import shapes, sweep
from .garnet import cut as point

SHADOW = "290f25"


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


def pair(s, d, c, tip):
    """One long continuous lozenge of garnet, cut along the current.
    Its flanks include the circular contact but taper into shadow.
    """
    a, t, u = d.width, d.top, d.foot
    rib = min(1.44, 0.087 * c.radius)
    apex = (0, 0.973 * t)
    base = (0, -0.974 * u)
    turn = 1 if d.design == "sliver" else -1
    waist = 0.948 * a * turn
    left = (-waist, 0)
    right = (waist, 0)
    # A single shared spine with a sunward bevel, never a center glyph.
    s.cut(base, left, apex, "b23027", 3)
    s.cut(base, right, apex, "671224", 3)
    s.cut((0, -0.841 * u), (-waist * 0.793, 0), (0, 0.867 * t), "481220", 4)
    s.cut((0, -0.842 * u), (waist * 0.889, 0), (0, 0.872 * t), "180c1f", 4)
    # Mirrored warm planes on both ends tie these blades to the standing
    # crystals. Opposite backlighting distinguishes the two-way hazards.
    k = 0.31 if d.design == "current" else 0.14
    keel = (k * waist, -0.042 * u)
    s.cut(apex, (-0.864 * waist, 0), keel, "9e2928", 5)
    s.cut(base, (0.848 * waist, 0), keel, "6f1425", 5)
    s.cut(apex, (-0.823 * waist, 0), (-0.595 * waist, -0.124 * u), "d34228", 6)
    s.cut(base, (0.755 * waist, 0), (0.53 * waist, 0.071 * t), "c03724", 6)
    s.cut(apex, (-0.409 * waist, 0.412 * t), (-0.164 * waist, 0.584 * t), "f97238", 7)
    s.cut(base, (0.38 * waist, -0.482 * u), (0.127 * waist, -0.66 * u), "ed6735", 7)
    # The reflected light goes all the way to one tip.
    s.seam((-waist, 0.015 * t), (0, 0.929 * t), rib * 0.927, "ff9b4b", 6)
    s.seam((0.005 * a, 0.897 * t), (waist, 0.016 * t), rib * 0.941, "fb5e33", 6)
    s.seam((0, -0.923 * u), (waist, 0.004 * u), rib * 0.971, "fd7036", 6)
    s.seam((-waist, 0.006 * u), (0, -0.921 * u), rib * 0.83, "d34e31", 6)
    s.cut(apex, (-0.322 * waist, 0.601 * t), (0.046 * waist, 0.73 * t), tip, 7)
    s.cut(base, (0.261 * waist, -0.683 * u), (-0.019 * waist, -0.821 * u), "ffb75c", 7)
    if c.radius > 14:
        s.seam(
            (-0.068 * waist, 0.381 * t),
            (-0.003 * waist, -0.523 * u),
            rib * 0.58,
            s.p.lights["wax"],
            5,
            hd=True,
        )
        s.cut(
            (-0.875 * waist, 0.061 * t),
            (-0.168 * waist, 0.611 * t),
            (-0.59 * waist, 0.254 * t),
            "ee5c32",
            6,
            hd=True,
        )


def hazard(p, idx):
    c = sweep()[idx]
    d = shapes()[idx]
    s = Tooth(p, d.angle)
    tip = p.lights["metal"] if c.radius >= 16 else pigments(c.beat)[3]
    shade(s, d, c)
    # The one place that keeps the shards is the actual breaking seal.
    b = c.beat
    vertical = abs((d.angle + 90) % 180 - 90) < 45
    if 95.35 <= b < 101.38:
        painter = point if d.design in ("tooth", "ridge", "fin") else pair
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


def fang(p, w, h, flip, j, b):
    """One full triangle per native spike. The material tracks the phrase."""
    z = Tooth(p, 180 if flip else 0)
    edge, light, shade, tip = pigments(b)
    # Sync the fine amber rim to the upper transients. The underlying
    # red silhouette never changes color or disappears on a pulse.
    z.blade(0, 0, w, h, p.lights["embers"], 0)
    z.blade(0, -h * 0.027, 0.93 * w, 0.92 * h, edge, 1)
    z.blade(0, -h * 0.058, 0.79 * w, 0.755 * h, SHADOW, 2)
    if b < 16 or 64 < b < 80 or 112 < b < 128 or b > 160:
        z.shape(693, -0.18 * w, -0.072 * h, 0.36 * w, 0.677 * h, light, 3)
    elif 40 < b < 64 or 96 < b < 112:
        z.blade(0, -h * 0.207, w * 0.42, h * 0.423, light, 3)
    else:
        z.shape(211, 0, -h * 0.435, 0.91 * w, 0.049 * h, "ff7230", 3)
    z.seam((-0.405 * w, -0.38 * h), (-0.025 * w, 0.393 * h), min(1.39, w * 0.062), tip, 4, hd=True)
    # Pressed folds, like the crimson glass visible on the bigger blades.
    z.cut((0, h * 0.472), (-0.3 * w, -0.324 * h), (-0.088 * w, -0.063 * h), "c83721", 4)
    z.cut((0, h * 0.437), (-0.048 * w, -0.284 * h), (0.274 * w, -0.377 * h), shade, 4, hd=True)
    z.cut((0, h * 0.469), (-0.137 * w, 0.173 * h), (0.065 * w, 0.275 * h), tip, 5)
    z.cut((0, h * 0.301), (-0.059 * w, -0.172 * h), (0.013 * w, 0.041 * h), "fb6627", 5, hd=True)
    z.seam((0.019 * w, 0.396 * h), (0.421 * w, -0.435 * h), 0.85, "ff9c49", 6, hd=True)
