"""Garnet teeth, split crystals and swept fins cut around the live course.

Hazards use bright sloping edges, never a central badge or a round outline.
Large groups share a dark foot, so the ridge reads as a series of points.
"""

from vectors import rot

from .clearwater import shapes, sweep

SHADOW = "290f25"
CLEFT = "4b122b"
HOT = "ff4a35"
SUN = "ffd38c"
BONE = "f6c376"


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
        if hi + lo > 0.09:
            self.shape(211, 0, (hi - lo) / 2, 2 * a, hi + lo + 0.05, pigment, z)
        if t - hi > 0.09:
            self.blade(0, (t + hi) / 2, 2 * a, t - hi + 0.09, pigment, z)
        if u - lo > 0.09:
            self.blade(0, -(u + lo) / 2, 2 * a, -(u - lo + 0.09), pigment, z)

    def seam(self, a, b, w, col, z, *, hd=False):
        self.p.line(*rot(*a, self.a), *rot(*b, self.a), w, col, z, hd=hd)


def hazard(p, idx):
    c = sweep()[idx]
    d = shapes()[idx]
    a, t, u = d.width, d.top, d.foot
    s = Tooth(p, d.angle)
    r = c.radius
    w = min(1.7, max(1.05, r * 0.081))
    bright = "ff6746" if 40 < c.beat < 80 or 126 < c.beat < 156 else "ff4a30"
    # A continuous claret foundation covers the real circle. Do not put
    # high-contrast icons or luminous discs in the middle of the route.
    edge = "902338" if d.design in ("tooth", "ridge") else "e23e32"
    s.field(d, 1, edge, 0)
    s.field(d, 1 - w * 0.76 / r, SHADOW, 1)
    bottom = -min(d.low * 0.92, u * (0.51 if d.design == "ridge" else 0.72))
    if d.design in ("tooth", "ridge", "fin"):
        # An exposed cutting edge and a shadowed face. The basal line on
        # neighboring teeth is horizontal so they read as one jagged bank.
        height = t - bottom
        s.blade(0, (t + bottom) / 2, 1.99 * a, height, bright, 2)
        s.blade(0, (t + bottom - w * 1.75) / 2, 1.64 * a, height - 1.75 * w, SHADOW, 3)
        if d.design == "ridge":
            # The thin glint ends before the foot of the adjacent peak.
            s.seam(
                (-0.89 * a, bottom + 0.086 * height),
                (-0.038 * a, t - 0.066 * height),
                w * 0.62,
                SUN,
                4,
                hd=True,
            )
            s.shape(211, 0, -d.low * 0.78, 1.98 * a, w * 1.08, "cd3334", 3)
        elif d.design == "tooth":
            s.shape(693, -a * 0.327, bottom + height * 0.36, a * 0.654, height * 0.72, "761d36", 4)
            s.seam(
                (-0.86 * a, bottom + 0.091 * height),
                (-0.047 * a, t - 0.077 * height),
                w * 0.61,
                SUN,
                4,
                hd=True,
            )
        else:
            # The exposed fin leans into the water. Follow the leading
            # edge with a narrow fold, omitting the detached secondary barb.
            s.shape(693, 0.343 * a, bottom + height * 0.36, -0.686 * a, 0.72 * height, "921f30", 4)
            s.seam(
                (0.864 * a, bottom + 0.07 * height),
                (0.033 * a, t - 0.066 * height),
                w * 0.95,
                p.lights["embers"],
                4,
            )
            s.seam(
                (0.398 * a, bottom + 0.55 * height),
                (0.042 * a, t - 0.068 * height),
                w * 0.52,
                "fff0bc",
                5,
                hd=True,
            )
    elif d.design == "current":
        # A harpoon: long leading edge, paired short tail barbs. The rear
        # cut is dark to avoid reading as a speed chevron.
        bottom = -0.83 * d.low
        h = t - bottom
        s.blade(0, (t + bottom) / 2, 1.985 * a, h, bright, 2)
        s.blade(0, (t + bottom - w * 1.64) / 2, 1.61 * a, h - w * 1.64, SHADOW, 3)
        s.shape(693, -0.351 * a, bottom + 0.326 * h, 0.70 * a, 0.646 * h, "80132e", 4)
        s.seam((-0.86 * a, bottom + 0.068 * h), (-0.059 * a, t - 0.074 * h), 0.74 * w, SUN, 4, hd=True)
        for side in (-1, 1):
            s.shape(693, 0.62 * side * a, -0.376 * d.low, side * 0.46 * a, -1.09 * d.low, "bd2234", 4)
    elif d.design == "double":
        # A matched pair of opposing peaks. Both points grow from a single
        # shadowed base. Keep the narrow interior notch open.
        for k, tip in ((1, t), (-1, u)):
            s.blade(0, k * tip * 0.577, 1.92 * a, k * tip * 0.84, bright, 2)
            s.blade(0, k * tip * 0.422, 1.69 * a, k * tip * 0.64, SHADOW, 3)
            s.seam(
                (-0.85 * a, k * tip * 0.217), (-0.061 * a, k * tip * 0.919), w * 0.58, SUN, 4, hd=True
            )
    else:
        # Fine needle. The two close-spaced facets are carried right through
        # the waist to suggest one cut crystal rather than a quartet of boxes.
        s.shape(693, -0.462 * a, 0.457 * t, 0.914 * a, t * 0.915, bright, 3)
        s.shape(693, -0.462 * a, -0.423 * u, 0.914 * a, -u * 0.858, "9b1a34", 3)
        s.seam((-0.026 * a, 0.794 * t), (-0.026 * a, -0.676 * u), w * 0.66, SUN, 4, hd=True)
    p.temper[idx] = d


def fang(p, w, h, flip, j, b):
    """One full triangle per native spike. The material tracks the phrase."""
    z = Tooth(p, 180 if flip else 0)
    # Sync the fine amber rim to the upper transients. The underlying
    # red silhouette never changes color or disappears on a pulse.
    z.blade(0, 0, w, h, p.lights["embers"], 0)
    z.blade(0, -h * 0.027, 0.93 * w, 0.92 * h, HOT, 1)
    z.blade(0, -h * 0.058, 0.79 * w, 0.755 * h, SHADOW, 2)
    if b < 16 or 64 < b < 80 or 112 < b < 128 or b > 160:
        z.shape(693, -0.18 * w, -0.072 * h, 0.36 * w, 0.677 * h, "8b1631", 3)
    elif 40 < b < 64 or 96 < b < 112:
        z.blade(0, -h * 0.207, w * 0.42, h * 0.423, "e8352e", 3)
    else:
        z.shape(211, 0, -h * 0.435, 0.91 * w, 0.049 * h, "ff7230", 3)
    z.seam((-0.405 * w, -0.38 * h), (-0.025 * w, 0.393 * h), min(1.39, w * 0.062), SUN, 4, hd=True)
