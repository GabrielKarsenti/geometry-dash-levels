"""Garnet teeth, split crystals and swept fins cut around the live course.

Hazards use bright sloping edges, never a central badge or a round outline.
Large groups share a dark foot, so the ridge reads as a series of points.
"""

from vectors import rot

from .clearwater import shapes, sweep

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


def hazard(p, idx):
    c = sweep()[idx]
    d = shapes()[idx]
    s = Tooth(p, d.angle)
    r = c.radius
    rib = min(1.43, max(0.84, 0.059 * r))
    edge, light, _shade, tip = pigments(c.beat)
    # The outermost layer follows the tangents at full opacity. A darker
    # reverse bevel keeps the tips legible even on the bright sunrise.
    s.field(d, 1, "371122" if c.beat >= 111 else "45172c", 0)
    s.field(d, 1 - rib * 0.33 / r, "883035", 1)
    s.field(d, 1 - rib * 1.18 / r, "230f20", 2)
    a, t, u = d.width, d.top, d.foot
    l = d.low
    crown = (0, t * 0.988)
    foot = (0, -u * 0.953)
    if d.design in ("ridge", "tooth", "fin"):
        # A single bright, peaked form. The dark sides cover the old round
        # contact; the gold edge reaches the true ridge on planted stones.
        base = -0.527 * u if abs(l - u) < 0.001 else -0.91 * l
        key = -1 if d.design == "fin" else 1
        left = (-key * a * 0.843, base)
        right = (key * a * 0.838, base)
        stem = (0, base - 0.115 * u)
        s.cut(crown, left, stem, "be2724", 3)
        s.cut(crown, right, stem, light, 3)
        s.cut(crown, left, (-0.271 * key * a, base + 0.18 * u), "ea3825", 4)
        s.cut(
            (key * a * 0.036, 0.84 * t),
            (0, base + 0.045 * u),
            (key * a * 0.666, base + 0.117 * u),
            "490f23",
            4,
        )
        s.cut(crown, (-key * a * 0.453, base + 0.137 * u), (-key * a * 0.113, 0.278 * t), edge, 5)
        s.seam((-key * a * 0.787, base * 0.91), (0, 0.92 * t), rib * 1.36, tip, 5)
        s.seam((key * a * 0.771, base * 0.91), (key * 0.019 * a, 0.893 * t), rib * 0.86, edge, 5)
        s.cut(crown, (-key * 0.168 * a, 0.638 * t), (key * 0.129 * a, 0.69 * t), tip, 6)
        if d.design == "fin":
            s.cut((-key * a * 0.731, base), (key * a * 0.718, 0.071 * u), (0, base * 0.84), "a92824", 5)
            s.cut(
                (-key * a * 0.737, base),
                (key * a * 0.423, -0.023 * u),
                (0, base * 0.926),
                edge,
                6,
                hd=True,
            )
            s.seam((key * a * 0.578, 0.02 * u), (0, base * 0.61), rib * 0.7, tip, 7, hd=True)
        else:
            s.cut(left, right, foot, "491423", 4)
            s.seam(
                (-0.61 * a, base - 0.018 * u),
                (0.58 * a, base - 0.018 * u),
                0.8 * rib,
                "b62c2a",
                5,
                hd=True,
            )
            if d.design == "ridge":
                # Pressed together, these are one plated, scalloped foot.
                s.seam(
                    (-0.624 * a, base - 0.138 * u),
                    (0.635 * a, base - 0.138 * u),
                    0.98 * rib,
                    "9c2525",
                    5,
                )
            else:
                s.cut((-0.32 * a, base), (0.32 * a, base), foot, "77232e", 5, hd=True)
    else:
        # Free teeth are paired opposite peaks that track the current.
        w = a * 0.797 if d.design == "sliver" else a * 0.914
        for k in (1, -1):
            nose = crown if k > 0 else foot
            v = nose[1]
            trailing = (k * w, 0.03 * v)
            lead = (-k * w, 0.015 * v)
            mid = (0, 0)
            s.cut(nose, lead, mid, "d13928", 3)
            s.cut(nose, mid, trailing, light, 3)
            s.cut((0, 0.83 * v), (k * 0.05 * w, 0.232 * v), (k * 0.753 * w, 0.11 * v), "49112a", 4)
            s.cut(nose, lead, (-k * 0.247 * w, 0.311 * v), edge, 4)
            s.seam((-k * w * 0.888, 0.055 * v), (0, 0.924 * v), rib * 1.11, tip, 5)
            s.seam((0, 0.935 * v), (k * w * 0.906, 0.052 * v), rib * 0.7, edge, 5, hd=True)
            if d.design != "current" or k == 1:
                s.cut(nose, (-k * 0.267 * w, 0.634 * v), (k * 0.121 * w, 0.755 * v), tip, 6)
        if d.design == "current":
            s.seam((0, -0.71 * u), (0, 0.76 * t), rib * 1.15, p.lights["embers"], 6)
        if d.design == "double":
            s.cut((-w * 0.44, 0.119 * t), (0, -u * 0.431), (0, 0.21 * t), "ea5731", 5)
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
