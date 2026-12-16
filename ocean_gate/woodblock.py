"""Lacquer, shell and brass. The first coordinate of each panel is the real touch surface.

Each carving is framed by a full-width contact and a smaller mass underneath. Landscape
detail is cut away around the contact. Depth is positive into the panel, regardless of
gravity. No local model positions are used as gameplay data.
"""

from dataclasses import dataclass
from math import floor

from canvas import mix

from .lacquer import GLAZE, JET, biome
from .paper import tri

# Submerged fronts are deep blue lacquer. Gilding is burnished according to the
# sun's elevation, with pearl and pale moonlight on the return journey.
RED = "b7402a"
DUSK = "591e27"
GILT = "fabe65"
WHITE = "fff2bc"
INK = "050f1f"
RUBY = "973027"
RIND = "2a1824"


@dataclass
class Carver:
    p: object
    s: int

    def block(self, x, y, w, h, col, z, *, hd=False):
        if h > 0 and w > 0:
            self.p.rect(x, -self.s * y, w, h, col, z, hd=hd)

    def bead(self, x, y, w, h, col, z, a=0, *, hd=False):
        if h > 0 and w > 0:
            self.p.oval(x, -self.s * y, w, h, col, z, a * self.s, hd=hd)

    def brush(self, x, y, u, v, w, col, z, *, hd=False):
        self.p.line(x, -self.s * y, u, -self.s * v, w, col, z, hd=hd)

    def petal(self, x, y, w, h, col, z, *, hd=False):
        self.p.shape(3624, x, -self.s * y, w, h, col, z, hd=hd)

    def tooth(self, x, y, w, h, col, z, *, hd=False):
        self.p.shape(3628, x, -self.s * y, w, -self.s * h, col, z, hd=hd)

    def cut(self, a, b, c, color, z, *, hd=False):
        tri(self.p, *((x, -self.s * y) for x, y in (a, b, c)), color, z, bleed=0.036, hd=hd)

    def band(self, w, top, depth, bevel, color, z):
        """Bevel two corners by cutting a trapezoid with a continuous upper edge."""
        side = max(0, min(bevel, w * 0.46))
        if side < 0.15:
            self.block(0, top + depth * 0.5, w, depth, color, z)
            return
        x = w * 0.5 - side
        self.block(0, top + depth * 0.5, 2 * x + 0.09, depth, color, z)
        for u in (-1, 1):
            self.cut((u * x, top), (u * w * 0.5, top), (u * x, top + depth), color, z)

    def glint(self, x, y, w, h, c, z, alpha=0.4):
        self.p.glow(x, -self.s * y, w, h, c, z, alpha, hd=True)


def inlay(q, w, heel, r, field, brass, gold, phase, *, rich=False):
    """A bank of interlocking seigaiha waves, printed over the lower edge."""
    r = min(r, w / 6.2)
    if r < 3.3:
        return

    # Use a series of similar arcs. Every second stroke is an opaque mask.
    # Near curls occlude the back row below the horizon.
    def swell(x, y, size, stroke, a, rings):
        for k in range(rings):
            radius = size - k * max(1.45, 0.245 * size)
            fall = min(radius * 0.24, max(0.52, size * 0.071))
            q.bead(x, y, 2.45 * radius, 2.0 * radius, stroke, a + 2 * k, hd=k > 0)
            q.bead(x, y, 2.45 * (radius - fall), 2.0 * (radius - fall), field, a + 2 * k + 1, hd=k > 0)

    scale = 1 if rich else 0.85
    n = min(7 if rich else 3, max(1, floor(0.73 * w / (2.55 * r)) - 1))
    origin = (1 if phase % 2 else -1) * max(0, (w - 2.5 * r * (n + 1)) * (0.00 if rich else 0.105))
    for k in range(n):
        x = origin + (k - (n - 1) * 0.5) * 2.32 * r
        swell(x, heel - r * 0.30, r * (1 if k % 2 == 0 else 0.91), brass, 5, 3 if rich else 2)
    for i in range(n + 1):
        x = origin + (i - n * 0.5) * 2.24 * r
        swell(
            x,
            heel - r * 0.07,
            r * scale * 0.74,
            gold if rich or i == phase % (n + 1) else brass,
            11,
            3 if rich else 2,
        )


def ribbon(q, w, heel, r, field, brass, gold, phase):
    """A vanishing band of flowing gold water. Hearts are solid, no stray outlines."""
    sign = -1 if phase % 2 else 1
    x = sign * 0.14 * w
    for side in (-1, 1):
        k = side * sign
        for j in range(2):
            n = j * 0.32 * r
            q.bead(
                x + k * w * 0.134,
                heel - 0.33 * r + n,
                w * 0.42,
                1.13 * r,
                brass if j else gold,
                6 + j * 2,
                9 * k,
                hd=j > 0,
            )
            q.bead(
                x + k * w * 0.134,
                heel - 0.23 * r + n,
                w * 0.428,
                1.1 * r,
                field,
                7 + j * 2,
                9 * k,
                hd=j > 0,
            )
    q.bead(x, heel - r * 0.52, 1.23 * r, 1.23 * r, gold, 11)
    q.bead(x - sign * 0.10 * r, heel - r * 0.45, r * 0.99, r * 0.99, field, 12)
    q.petal(x - sign * 0.21 * w, heel - 0.62 * r, 0.32 * w, 0.94, brass, 12, hd=True)


def flutes(q, w, heel, r, field, brass, gold, phase):
    """Flame or feather pattern echoing the folds in the guardian's collar."""
    offset = (phase % 3 - 1) * 0.085 * w
    for sign in (-1, 1):
        for i in range(3):
            u = (i + 1) * 0.082
            q.cut(
                (offset, heel + 0.2),
                (offset + sign * w * u, heel - r * (1.16 - 0.24 * i)),
                (offset + sign * w * (u + 0.028), heel - r * (0.81 - 0.19 * i)),
                gold if i == 0 else brass,
                6 + i,
                hd=i > 0,
            )
    q.petal(offset, heel - 0.55 * r, 0.565 * r, 1.25 * r, gold, 10)
    q.petal(offset, heel - 0.5 * r, 0.315 * r, 0.78 * r, field, 11)
    for sign in (-1, 1):
        q.petal(sign * 0.336 * w, heel - 0.48 * r, 0.22 * w, 0.97, brass, 12, hd=True)


def knot(q, x, y, r, colors, *, large=False):
    """An open eight-petal chrysanthemum fitting cast in gold."""
    field, brass, foil = colors
    q.bead(x, y, r * 2.25, r * 2.25, JET, 22)
    q.bead(x, y, r * 2.01, r * 2.01, foil, 23)
    q.bead(x, y, r * 1.78, r * 1.78, field, 24)
    if large:
        from math import cos, pi, sin

        for k in range(8):
            a = pi * k / 4
            q.bead(
                x + 0.5 * r * cos(a),
                y + 0.5 * r * sin(a),
                0.62 * r,
                0.30 * r,
                foil if k < 4 else brass,
                25,
                -45 * k,
            )
        q.bead(x, y, r * 0.36, r * 0.36, WHITE, 26)
    else:
        for k in (0, 60, 120):
            q.bead(x, y, r * 1.49, r * 0.43, brass, 25, k)
        q.bead(x, y, r * 0.59, r * 0.59, WHITE, 26)


def lip(q, w, b, step, depth):
    """Full contact, pearl rim, a broken dark stroke under the reflected light."""
    sea = q.s > 0
    jade = "46dec8" if sea else "b68ed7"
    bright = "d0fff1" if sea else "f2dcff"
    cool = "41ffe5" if sea else "bf7aff"
    d = min(depth * 0.27, 3.74)
    q.block(0, d * 0.698, w, d * 1.396, JET, 27)
    q.block(0, d * 0.45, w - 0.48, d * 0.90, jade, 28)
    q.block(0, d * 0.14, w - 0.81, d * 0.355, bright, 29)
    x = (0.10 if step % 2 else -0.08) * w
    q.petal(x, d * 0.45, w * 0.66, d * 0.84, bright, 30)
    if w > 43:
        for sign in (-1, 1):
            q.block(sign * (w * 0.5 - 2.57), d * 0.49, 4.44, d * 0.92, WHITE, 30)
        q.glint(x, d * 0.19, w * 1.05, 15, cool, 31, 0.37)
    if not (w > 115 and 1.43 < b < 184 and (step % 3 == 0 or b < 15)):
        return
    p = q.p
    start = b - 1.07
    g = p.group()
    # Crossing a shaft of sunlight moves the reflection along the rail.
    p.alpha(max(0.03, start - 6.25), g, 0)
    p.alpha(start, g, 0.9, 0.36)
    p.move(start, g, w * 0.68, 0, 1.57, ease=1)
    p.alpha(start + 1.08, g, 0, 0.49)
    with p.place(-0.34 * w, -q.s * 0.51 * d, g=g, hd=True, z=32):
        p.shape(3624, 0, 0, min(36, w * 0.26), d * 0.84, "fff7d9")
        p.glow(0, 0, 55, 16, "ffdfa7", 1, 0.51)
        p.shape(3624, 0, 0, 1.09, 8.0, "fff6ef", 1)


def front(p, w, d, s, b, *, both=False, simple=False, ground=False, launch=False):
    """Broad enamel plane inset under the exact collider, with turned oak shoulders."""
    q = Carver(p, s)
    kind = biome(b)
    field, lit, gold, heel = GLAZE[kind]
    step = floor(b * 9.7 + p.oy * 0.17) + (2 if s < 0 else 0)
    warm = kind in ("opening", "harbor", "manta", "furnace", "ship", "bay")
    if s < 0:
        field = mix(field, "291841", 0.31)
        lit = mix(lit, "9983c6", 0.26)
    sun = p.lights["metal"]
    brass = mix(field, gold, 0.62)
    # The upper varnish catches the same changing sky as the water.
    clear = p.lights["wax"]
    bright = mix(field, lit, 0.47)
    heel = mix(heel, RED, 0.39) if warm else mix(heel, field, 0.24)
    if step % 4 in (1, 3):
        heel = p.lights["lacquer"]
    if launch:
        field = "074040"
        heel = RUBY
        brass = "da8c40"
        gold = "ffdc86"
    if min(w, d) < 5 or d < 9:
        q.block(0, d / 2, w, d, JET, 1)
        q.block(0, d * 0.54, w - 2, d * 0.68, bright, 2)
        lip(q, w, b, step, d)
        return
    # Face depth and foot recede in two steps. A small front has a single cast jewel.
    small = w < 64 or d < 13.9 or simple
    case = step % 4
    long = w >= 124 and not small
    wide = launch or (w > 110 and d > 20 and step % 4 == 1 and (b < 33 or 80 < b < 97 or 159 < b < 176))
    inside = d * (0.8 if both else 0.64 if case in (0, 2) and not launch else 0.70)
    if small:
        inside = d * 0.72
    a = max(0, min(0.24 * w, 0.48 * d))
    bevel = min(a * 1.9, w * 0.33)
    if both:
        q.block(0, d * 0.5, w, d, INK, 1)
        q.block(0, d * 0.5, w - 3, d - 2.8, field, 2)
        inside = d - 3.0
    else:
        if case == 0 or launch:
            q.band(w, inside - 0.84, d - inside + 0.84, bevel, INK, 1)
            q.band(w - 4, inside, d - inside - 1.55, max(1, bevel - 1), heel, 2)
        elif case == 2:
            q.bead(0, inside, w - 0.73, 2 * (d - inside), INK, 1)
            q.bead(0, inside, w - 5, 2 * (d - inside) - 2.73, heel, 2)
        else:
            # Recessed sill with small end cheeks, deeper under the centre.
            q.block(0, (d + inside) / 2, w - 2 * a, d - inside, INK, 1)
            q.block(0, (d + inside - 1.2) * 0.5, w - 2 * a - 3, d - inside - 1.4, heel, 2)
            q.petal(0, inside, w - 0.38, (d - inside) * 1.72, heel, 2)
        if not small:
            q.petal(0, inside + (d - inside) * 0.37, w * 0.66, 1.57, brass, 3, hd=True)
    q.block(0, inside * 0.5, w, inside, INK, 3)
    q.block(0, inside * 0.5, w - 2.56, inside - 1.07, field, 4)
    # Thin directional highlights below the lip, kept off the carved silhouette.
    q.block(0, 4.46, w - 3.2, 2.44, clear, 5, hd=True)
    q.petal((0.105 if step % 2 else -0.11) * w, 4.39, w * 0.734, 1.33, bright, 6, hd=True)
    if small:
        q.petal(0, inside * 0.6, w * 0.746, 1.13, brass, 10)
        q.petal(0, inside * 0.66, min(9, w * 0.21), min(6, inside * 0.65), gold, 11)
        q.petal(0, inside * 0.67, min(5, w * 0.13), min(3, inside * 0.43), heel, 12)
    else:
        r = min((inside - 3.25) * 0.74, w * 0.09, (d - inside + 0.06) / 0.74)
        if both:
            flutes(q, w - 5, inside - 1.18, (inside - 3) * 0.76, field, brass, gold, step)
        elif wide or (kind in ("opening", "manta", "ship") and long) or (long and step % 5 == 0):
            inlay(q, w - 6, inside - 1.32, r, field, brass, gold, step, rich=launch or wide)
        elif kind in ("koi", "whale", "dive", "glass") or (kind == "bay" and case == 3):
            ribbon(q, w - 6, inside - 1.57, r, field, brass, gold, step)
        elif kind in ("memory", "furnace", "bay") or long:
            flutes(q, w - 5, inside - 1.14, r, field, brass, gold, step)
        else:
            q.petal(0, inside * 0.58, w * 0.6, 1.31, brass, 12)
        # Mask the bottom of the enamel print precisely against the sill.
        if not both:
            q.band(w * 0.812, inside, d - inside, min(0.25 * w, d * 0.55), INK, 17)
            q.band(w * 0.812, inside, d - inside - 1.42, min(0.25 * w, d * 0.62), heel, 18)
            q.petal(0, inside + (d - inside) * 0.25, w * 0.791, 1.12, brass, 19, hd=True)
        for k in (-1, 1):
            x = k * (w * 0.5 - 1.24)
            corner = min(10, (inside - 3.61) * 0.75)
            q.cut((x, 2.3), (x - k * corner, 2.3), (x, corner + 2.3), gold, 19)
            q.cut(
                (x, 3.23), (x - k * 0.52 * corner, 3.23), (x, 0.55 * corner + 3.23), field, 20, hd=True
            )
            if long:
                q.block(x, inside * 0.51, 1.11, inside * 0.89, brass, 18, hd=True)
                q.bead(x - k * 2.23, 4.21, 2.4, 2.4, sun, 21, hd=True)
        if launch or (not both and long and case in (1, 3)):
            size = min(inside * 0.44, (d - inside) * 0.96, w * 0.066)
            knot(q, 0, inside - 0.4, size, (RIND, brass, gold), large=launch or wide)
        if launch:
            for k in (-1, 1):
                for x, y, h, z in ((87, 6.2, 0.91, 21), (40, 9, 0.68, 19), (108, 8, 0.85, 19)):
                    q.petal(k * x, y, 36, h, brass, z, hd=True)
                knot(q, k * (w * 0.5 - 18), inside * 0.55, 4.34, (field, brass, gold))
    q.block(0, inside - 0.65, w - 2.33, 1.29, p.lights["leaf"], 21)
    q.petal(0, inside - 0.8, w * 0.91, 1.24, sun, 22)
    if both:
        with p.place(y=-s * d):
            lip(Carver(p, -s), w, b, step + 1, min(12, d * 0.42))
    lip(q, w, b, step, d)
    if long:
        q.glint(0, inside * 0.44, w * 0.91, inside * 2.3, lit, 31, 0.129)
    if ground or launch or (s > 0 and long and not both and step % 4 == 3):
        for k in (-1, 1):
            q.bead(k * 0.244 * w, d + 3.75, 0.35 * w, 0.94, ("77ded6", 0.39), 3, hd=True)
            q.petal(k * 0.214 * w, d + 6.18, 0.15 * w, 0.79, ("b1e2dc", 0.29), 3, hd=True)
        q.glint(0, d + 3, w * 0.86, 18, lit, 4, 0.28)


def rail(p, w, d, s, b, both=False, simple=False, ground=False):
    """Keep a complete contact even where only a short engraved face will fit."""
    front(p, w, d, s, b, both=both, simple=simple, ground=ground)
    p.islets = getattr(p, "islets", [])
    p.islets.append((round(b, 3), round(w, 2), round(w, 2), biome(b), ground))


def casket(p, w, h, u, b, d):
    """A carved bridge pier with a recessed window between real landing faces."""
    q = Carver(p, u)
    field, lit, gold, _heel = GLAZE[biome(b)]
    rim = mix(field, gold, 0.54)
    shade = mix(field, INK, 0.65)
    q.block(0, 0, w, h, INK, 0)
    q.block(0, 0, w - 2.7, h - 1.34, field, 1)
    if w <= 29:
        return
    a = d - h * 0.5
    base = h * 0.5 - min(12, (h - d) * 0.84)
    aperture = base - a
    y = (a + base) * 0.5
    clear = mix(field, lit, 0.26)
    q.block(0, 0, w - 11, h - 4, shade, 2)
    if aperture > 3:
        q.petal(0, y, w - 8, aperture * 0.87, field, 3)
        q.petal(0, y, w * 0.58, aperture * 0.78, shade, 3)
    for k in (-1, 1):
        x = k * (w * 0.5 - 2)
        q.block(x, 0, 1.38, h - 2, rim, 2)
        q.block(x - 2 * k, 0, 0.91, h - 2, clear, 3)
        if aperture < 6:
            continue
        bevel = min(aperture * 0.34, w * 0.18)
        x = k * (w * 0.5 - 5.5)
        q.cut((x, a - 2), (x - k * bevel * 1.36, a - 2), (x, a + bevel * 1.18), clear, 3)
        q.cut((x, base + 2), (x - k * bevel * 1.53, base + 2), (x, base - bevel), field, 3)
        q.brush(x, a + bevel, x - k * bevel, a, 0.88, rim, 3)
        q.brush(x, base - bevel, x - k * bevel, base, 0.67, rim, 3, hd=True)
    if aperture > 8:
        # A low-value reflected wave. Its outer line stops short of each post.
        q.petal(0, y + 0.12 * aperture, w * 0.68, 0.9, clear, 3)
        r = min(0.42 * aperture, 0.142 * w, 12)
        if aperture > 17:
            for k in (-1, 1):
                q.petal(k * r * 0.34, y, 0.65 * r, r * 1.39, rim, 3)
                q.petal(k * r * 0.34, y, 0.56 * r, r * 0.99, field, 4)
        q.petal(0, y, r * 0.76, r * 2.03, rim, 4)
        q.petal(0, y, r * 0.58, r * 1.67, INK, 5)
        q.petal(0, y - 0.08 * r, r * 0.33, r * 0.83, lit, 6)
        q.glint(0, y, 4.34 * r, 3.55 * r, lit, 7, 0.42)


def soundings(p, w, h, u, b, index, *, register=True):
    """Cast bells and bronze floating offerings echo the temple's toll.
    In the deep reprise the same mounts have weathered down to shell tips.
    All chimes and threads share the platform's actual translation.
    """
    q = Carver(p, u)
    night = b > 125
    j = (index // 2) % 4
    cold = "a4e6ef" if night else "6ed5c6"
    gilt = "cab9f6" if night else "ffcd83"
    body = "223359" if night else "104544"
    lit = "57699c" if night else "387367"
    core = "071938" if night else "081e2c"
    copper = "616889" if night else "b4774e"
    a = w * 0.5
    d = min(h - 1, w * (0.65 + 0.105 * j if not night else 0.57 + 0.064 * j))
    # Even a dim plate has a complete, crisp edge.
    q.block(0, 2.48, w, 4.96, JET, 8)
    q.block(0, 1.12, w - 0.38, 2.24, gilt if u < 0 else cold, 9)
    q.block(0, 0.53, w - 0.78, 1.06, "fff3ce" if u < 0 else "d5fffc", 10)
    q.petal(0, 3.52, w * 0.91, 1.38, copper, 10)
    q.glint(0, 1.33, w * 1.69, 21, cold if u > 0 else gilt, 21, 0.39)
    if u < 0:
        # Narrow rope, pierced lug and a dark convex brass dome.
        if not night:
            rope = max(h, 595)
            q.block(0, (rope + d) * 0.5, 1.59, rope - d, (core, 0.85), 1)
            q.block(0.37, (rope + d) * 0.5, 0.52, rope - d, (gilt, 0.46), 2, hd=True)
        q.bead(0, d - 1.35, w * 0.25, w * 0.32, copper, 3)
        q.bead(0, d - 1.35, w * 0.162, w * 0.228, core, 4)
        q.bead(0, d * 0.50, w * 0.85, d * 0.94, JET, 5)
        q.bead(0, d * 0.48, w * 0.75, d * 0.92, body, 6)
        q.bead(-0.07 * w, d * 0.45, w * 0.48, d * 0.87, lit, 7)
        q.bead(0.045 * w, d * 0.46, w * 0.47, d * 0.86, body, 8)
        for k in [-1, 1]:
            q.cut((k * a * 0.75, 0.57 * d), (k * a, 4), (k * 0.46 * a, 4), core, 6)
            q.brush(k * a * 0.76, 0.5 * d, k * a * 0.92, 5, 1.18, copper, 7)
        q.block(0, d * 0.74, w * 0.69, 2.41, core, 9)
        q.block(0, d * 0.74, w * 0.64, 0.89, gilt, 10)
        q.block(0, 6.17, w * 0.93, 2.04, copper, 9)
        q.block(0, 5.7, w * 0.91, 0.62, gilt, 10)
        q.petal(0, d * 0.5, a * 0.48, d * 0.45, core, 11)
        q.petal(0, d * 0.5, a * 0.32, d * 0.31, gilt, 12)
        for k in (-1, 1):
            for dy in (0.41, 0.56):
                q.bead(k * a * 0.459, d * dy, 1.45, 1.46, copper, 10, hd=True)
    else:
        # A half-open lotus boat, kept below the approach.
        q.band(w, 3.4, d - 3.4, w * 0.38, JET, 3)
        q.band(w - 3.9, 4.1, d - 6.2, w * 0.31, body, 4)
        for k in (-1, 1):
            q.cut((0, 0.79 * d), (k * 0.86 * a, 4.6), (k * 0.57 * a, d * 0.68), core, 6)
            q.cut((0, 0.79 * d), (k * 0.85 * a, 4.6), (k * 0.46 * a, d * 0.54), lit, 7)
            q.cut((0, 0.79 * d), (k * 0.85 * a, 4.6), (k * 0.52 * a, d * 0.355), cold, 8)
            q.cut((0, 0.79 * d), (k * 0.52 * a, 4.7), (k * 0.165 * a, d * 0.535), gilt, 8)
        q.petal(0, d * 0.48, w * 0.24, d * 0.58, core, 9)
        q.petal(0, d * 0.51, w * 0.14, d * 0.37, cold, 10)
        q.petal(0, d * 0.82, w * 0.48, d * 0.132, copper, 11)
        if (j == 0 or j == 2) and not night:
            reach = min(114, h - d)
            q.tooth(0, d + reach * 0.5, w * 0.48, reach, ("0b2438", 0.72), 1)
            q.tooth(-0.028 * w, d + reach * 0.44, w * 0.24, 0.88 * reach, ("14586a", 0.65), 2)
            q.petal(w * 0.083, d + 0.202 * reach, 1.05, 0.51 * reach, copper, 3, hd=True)
            q.block(0, d, w * 0.52, 2.11, copper, 2)
    if register:
        p.islets.append((round(b, 3), round(w, 2), round(w, 2), biome(b), False))
