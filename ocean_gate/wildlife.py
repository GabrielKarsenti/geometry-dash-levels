"""Freehand silhouettes over a continuous damage core.

The collision disc is painted in both detail modes. Only the extremities
are compressed, against the entire sweep of both icon paths in this
obstacle's moving coordinate frame. Each stroke reserves its own thickness.
"""

from math import cos, hypot, radians, sin

import numpy as np

FIELD = {
    "foam": "189aca",
    "dragonfire": "fe8e22",
    "octopus": "b642b9",
    "tentacle": "813ea2",
    "ribbonfish": "3eb3bd",
    "surge": "189aca",
    "turtle": "37cd94",
    "crane": "fafeef",
    "spirit": "c690ec",
    "crest": "147ed7",
    "star": "ff893d",
    "lion": "ffc16e",
    "squid": "42cae9",
}


# A clean hit boundary is backed with the animal's own shadow colour.
# The pelagic forms splay beyond it. No dark medallion is drawn around them.
WASH = {
    "foam": "0f2953",
    "dragonfire": "41202f",
    "octopus": "372359",
    "tentacle": "241040",
    "ribbonfish": "0f2953",
    "surge": "0e2c60",
    "turtle": "0f4250",
    "spirit": "2a2857",
    "crane": "1b385b",
    "crest": "183970",
    "star": "653353",
    "lion": "54372d",
    "squid": "2b255f",
    "jelly": "301945",
    "claw": "481b27",
    "moray": "0a322d",
    "conch": "1b1c3a",
    "ray": "1c2443",
    "crab": "5f1727",
    "fish": "542531",
    "dart": "41202f",
}


class Brush:
    def __init__(self, s, d, c):
        self.s = s
        self.r = r = c.radius
        boxes = c.body
        offset = np.sign(boxes[:, :2]) * np.maximum(np.abs(boxes[:, :2]) - boxes[:, 2:], 0)
        dist = np.linalg.norm(offset, axis=1)
        assert dist.min() > r + 1.2
        mask = dist < 1.51 * r + 8
        a = radians(d.angle)
        self.projection = (offset[mask] / dist[mask, None]) @ np.array(
            [[cos(a), -sin(a)], [sin(a), cos(a)]]
        )
        self.limits = dist[mask] - min(6.15, c.skin_gap * 0.7)
        self.fits = {}

    def fit(self, pt, pad):
        k = (pt[0], pt[1], pad)
        if k in self.fits:
            return self.fits[k]
        x, y = pt[0] * self.r, pt[1] * self.r
        u = min(1, (1.46 * self.r - pad) / max(0.01, hypot(x, y)))
        if len(self.limits) and hypot(x, y) + pad > self.r:
            a = self.projection @ [x, y]
            u = min(u, 1 / max(1, float(np.max(a / (self.limits - pad)))))
        self.fits[k] = v = (x * u, y * u)
        return v

    def tri(self, a, b, c, col, z, hd=False):
        assert 1 <= z <= 12
        self.s.cut(self.fit(a, 0.095), self.fit(b, 0.095), self.fit(c, 0.095), col, z, hd=hd)

    def seam(self, a, b, width, col, z, hd=False):
        assert 1 <= z <= 12
        w = width * self.r
        extra = hypot(0.07, 0.5 * w) + 0.045
        self.s.seam(self.fit(a, extra), self.fit(b, extra), w, col, z, hd=hd)


def draw(s, d, c, name):
    from . import kageika, minokasago, onihitode, uzushio
    from .emissaries import PENS
    from .ribbons import PENS as animals

    if name in {"foam", "dragonfire"}:
        from .breath import carve

        carve(Brush(s, d, c), s.source)
        return
    if name in animals:
        animals[name](Brush(s, d, c), s.source)
        return
    if name in PENS:
        PENS[name](Brush(s, d, c), s.source)
        return
    painter = {"crest": uzushio, "star": onihitode, "lion": minokasago, "squid": kageika}[name]
    f = Brush(s, d, c)
    if name == "lion":
        # Fan the belly fins out, clear of the gold stripes.
        for h in (-1, 1):
            for j in range(4):
                x = -0.92 + j * 0.42
                v = h * (0.98 if j in (0, 3) else 1.25)
                t = (x + 0.22, v)
                f.tri((x - 0.04, 0.18 * h), t, (x + 0.62, 0.1 * h), "693746" if j % 2 else "b16d35", 1)
                f.tri((x + 0.08, 0.3 * h), t, (x + 0.38, 0.29 * h), "fdc367" if h < 0 else "dc843c", 1)
    elif name == "crest":
        # The current continues past the breaker instead of ending at a disk.
        for j in range(3):
            side = 1 if j == 1 else -1
            end = (side * (1.34 - 0.11 * j), -0.37 - 0.26 * j)
            edge = (side * 0.4, -0.31 - 0.28 * j)
            low = (0, -0.45 - 0.3 * j)
            f.tri((0, 0.34), end, low, ("155295", "208cc0", "114671")[j], 1)
            f.seam(end, edge, 0.046, "81ebee", 2)
    painter.carve(f, s.source)


def stoop(f, cast):
    """Bank a leading flipper into each stroke. Local +y faces the rider."""
    from .undertow_attack import light

    hot, pearl, rust = light(cast)
    white = "fffaeb"
    bank = 1 if cast.height >= cast.origin[1] else -1
    for side in (-1, 1):
        f.s.limb(side)
        lit = side == bank
        root = (0.13 * side, 0.55)
        socket = (0.24 * side, -0.33)
        elbow = (0.8 * side, 0.35 if lit else 0.18)
        hook = (1.37 * side, -0.34 if lit else -0.55)
        fork = (0.64 * side, -0.25 if lit else -0.38)
        cheek = (0.31 * side, 0.17)
        ridge = (0.77 * side, 0.19 if lit else 0.02)
        f.tri(root, elbow, cheek, hot, 7)
        f.tri(cheek, elbow, fork, "5555a7" if lit else "21315b", 7)
        f.tri(cheek, fork, socket, "245db0" if lit else "353576", 7)
        f.tri(elbow, hook, fork, "486ebd" if lit else "303274", 7)
        f.tri(ridge, hook, elbow, hot, 8)
        f.tri(root, ridge, cheek, rust, 8)
        f.tri(root, elbow, ridge, hot, 9)
        f.seam(root, elbow, 0.066, pearl, 10)
        f.seam(elbow, hook, 0.052, white, 10)
        f.tri(
            (0.59 * side, 0.14 if lit else -0.005),
            (0.92 * side, 0.03 if lit else -0.19),
            (0.64 * side, 0.015 if lit else -0.17),
            "affdff",
            10,
        )
        f.tri(
            cheek,
            (0.88 * side, -0.12 if lit else -0.24),
            (0.54 * side, -0.1 if lit else -0.23),
            "86cafb",
            9,
            hd=True,
        )
        f.s.limb()
        # Paired cephalic lobes and the same brow as their guardian.
        brow = (0.365 * side, 0.786)
        tusk = (0.24 * side, 1.17)
        f.tri(root, (0.23 * side, 0.34), brow, rust, 9)
        f.tri(root, brow, (0.18 * side, 0.7), hot, 10)
        f.tri(brow, (0.24 * side, 0.76), tusk, white, 11)
        f.tri((0.08 * side, 0.53), (0.4 * side, 0.5), (0.26 * side, 0.31), "091326", 10)
        f.tri((0.11 * side, 0.484), (0.34 * side, 0.47), (0.238 * side, 0.38), white, 11)
        f.seam((0.239 * side, 0.488), (0.22 * side, 0.424), 0.037, hot, 12, hd=True)
        f.tri(socket, (0.032 * side, -0.8), (0.07 * side, -0.29), hot, 8)
    f.tri((0, 0.81), (-0.113, 0.31), (0.113, 0.31), pearl, 10)
    f.tri((0, 0.59), (-0.061, 0.27), (0.079, 0.27), hot, 11)
    f.seam((0, -0.43), (bank * 0.098, -0.94), 0.074, pearl, 9)
    f.tri((bank * 0.098, -0.87), (bank * 0.022, -0.95), (-bank * 0.18, -1.37), hot, 10)
