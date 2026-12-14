"""Live reefs, carved shellfish and guardian rays fitted to the approved path."""

from dataclasses import replace

from vectors import rot

from . import flowerbed, menagerie, reefbloom, wildlife
from .clearwater import shapes, sweep
from .shoals import plan


class Tooth:
    def __init__(self, p, tilt):
        self.p = p
        self.a = tilt
        self.coat = ""
        self.parts = []
        self.roots = {}

    def limb(self, region=None, *, root=None):
        """Mark the next shapes for the joint that owns them."""
        self.parts.append((len(self.p.ob), region))
        if root is not None:
            assert region is not None and region not in self.roots
            self.roots[region] = rot(*root, self.a)

    def ink(self, col):
        return menagerie.lacquer(self.coat, col) if self.coat else col

    def shape(self, which, x, y, w, h, col, z, angle=0, hd=False):
        self.p.shape(which, *rot(x, y, self.a), w, h, self.ink(col), z, self.a + angle, hd=hd)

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
        from math import dist

        if w < 0.17 or dist(a, b) * w < (0.8 if hd else 0.31):
            return
        self.p.line(*rot(*a, self.a), *rot(*b, self.a), w, self.ink(col), z, hd=hd)

    def cut(self, a, b, c, color, z, *, hd=False):
        """Choose an inscribed native face or split at the long altitude."""
        from .paper import tri

        tri(
            self.p,
            rot(*a, self.a),
            rot(*b, self.a),
            rot(*c, self.a),
            self.ink(color),
            z,
            bleed=0.016,
            hd=hd,
        )


def pigments(b):
    """Copper in the water, pearl reflections on the sun-facing edge."""
    if 111.5 < b < 128 or 151 < b < 160 or 166.5 < b:
        return "f38d66", "8d2529", "300f26", "d4f4d8"
    if 27 < b < 42 or 62 < b < 80 or 96 < b < 111 or 144 < b < 151:
        return "ec785a", "8c1832", "300f28", "ffc293"
    return "f47747", "8c2329", "340f21", "ffd689"


def hazard(p, idx):
    from .underpaint import pare

    first = len(p.ob)
    c = sweep()[idx]
    d = shapes()[idx]
    s = Tooth(p, d.angle)
    if not hasattr(p, "prior_ids"):
        p.prior_ids = plan().old()
    s.source = p.prior_ids[idx]
    tip = p.lights["metal"] if c.radius >= 16 else pigments(c.beat)[3]
    style = menagerie.cast()[idx]
    if style.hand:
        c = replace(c, serial=c.serial // 2 * 2 + int(style.hand > 0))
    if style.name in wildlife.FIELD:
        if style.name in {"foam", "dragonfire"}:
            d = replace(d, angle=0)
        elif style.name in {"surge", "crane", "spirit", "turtle", "octopus", "tentacle", "ribbonfish"}:
            d = replace(
                d,
                angle={
                    "octopus": -13,
                    "tentacle": 0,
                    "ribbonfish": 0,
                    "surge": 0,
                    "crane": 11,
                    "spirit": -5,
                    "turtle": 16,
                }[style.name],
            )
        elif style.name == "lion":
            # Side profiles keep their eyes looking upstream.
            d = replace(d, angle=(-18, 7, 16, -8)[s.source % 4])
        elif style.name == "squid":
            d = replace(d, angle=(42, 64, 114, 122)[s.source % 4])
        elif style.name == "crest":
            d = replace(d, angle=(0 if c.above else 180) + (s.source % 3 - 1) * 10)
        s.a = d.angle
    if style.name in wildlife.FIELD or style.name in {
        "ray",
        "jelly",
        "claw",
        "fish",
        "moray",
        "crab",
        "dragon",
        "dart",
        "conch",
    }:
        diam = c.radius * 2.012
        s.shape(3621, 0, 0, diam, diam, wildlife.WASH.get(style.name, "091728"), 0)
    else:
        s.field(d, 1, "101126", 0)
    s.coat = "" if style.name in wildlife.FIELD else style.coat
    p.inhabitants = getattr(p, "inhabitants", {})
    p.inhabitants[idx] = style.name
    if style.name in wildlife.FIELD:
        wildlife.draw(s, d, c, style.name)
    else:
        style.painter(s, d, c, tip)
        if style.name == "ray":
            wildlife.stoop(wildlife.Brush(s, d, c), p.volley[idx])
    s.limb()
    pare(p, first, s.parts)
    p.anatomy[idx] = s.parts
    if s.roots:
        p.hinges = getattr(p, "hinges", {})
        p.hinges[idx] = s.roots
    p.temper[idx] = d


def species(b, flip):
    # Choose a colony for each passage. Adjacent pieces belong together.
    if 95.15 <= b < 112.1:
        if b < 99.85:
            return "lionfish" if flip else "jet"
        if b < 105.5:
            return "jet" if flip else "arm"
        return "ryugu" if flip or b > 108.5 else "jet"
    if 40.3 < b < 45.02:
        return "arm" if flip else "jet"
    if 64.25 < b < 71.8 or 147.8 < b < 152.7:
        return "arm" if flip and b % 4 < 2.4 else "lotus"
    if 112.8 < b < 118.1 or 129.82 < b < 133 or 168.48 < b < 173.8:
        return "ryugu" if flip or b > 169 else "jet"
    if 5.1 < b < 7.7 or 18.1 < b < 19.65 or 54.13 < b < 58.1 or b > 180:
        return "jet"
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
    kind = species(b, flip)
    sculpted = kind in {"arm", "jet", "ryugu"}
    s.blade(0, 0, w, h, ("081534", 0.27 if sculpted else 0.47), 0)
    tip = p.lights["metal"] if w > 26 else pigments(b)[3]
    if sculpted:
        from . import isodako, kujira, ryugu

        {"arm": isodako, "jet": kujira, "ryugu": ryugu}[kind].carve(flowerbed._Frame(s, w, h), j, tip)
    else:
        s.coat = menagerie.barb(kind, b)
        painter = flowerbed if kind in ("coral", "nautilus") else reefbloom
        painter.carve(s, w, h, kind, j, tip)
    p.forests = getattr(p, "forests", {})
    p.forests[j] = kind
