"""Sparse playable shore. Every moving object is tied to its original contact.

The score already contains catchers which only police excursions into open
water. They keep their physics and have no render cost. A contact that's
close to either lane, crossed from two sides, or part of a volley gets a
readable edge. Actors are chosen by phrase, never at random per object.
"""

from dataclasses import replace
from functools import lru_cache
from math import cos, radians, sin

import numpy as np
from scipy.spatial import ConvexHull

from . import w13_bell, w13_sail, w13_veil
from .clearwater import shapes, sweep
from .pier import biome
from .points import Tooth
from .shoals import plan

# Localized appearances, separated by stretches of empty sea. These IDs
# are the immutable score's physical rows, before the approved deck edits.
SOLOS = {
    1365: "sail",
    1379: "bell",
    1386: "raylet",
    1403: "veil",
    1437: "bell",
    1448: "raylet",
    1457: "veil",
    1466: "bell",
    1501: "octopus",
    1681: "crane",
}
SWIMMERS = frozenset(["sail", "veil", "bell", "raylet", "octopus", "crane"])
WASHES = frozenset(["fin", "jaw", "plunge", "rise"])
# Saturation is localized to the point turned into the light. On the far
# side of a crest the colour sinks into the scene's own water.
PIGMENT = {
    "opening": ("081a32", "104e62", "4cabac", "ffdda3"),
    "harbor": ("091d34", "105567", "65c6af", "ffe0a0"),
    "koi": ("101831", "253769", "92b0dc", "ffda94"),
    "dive": ("05152e", "0e3857", "3895a8", "b7fada"),
    "memory": ("0e1227", "383357", "bb7e9b", "ffda9a"),
    "manta": ("071933", "102c54", "4a89ac", "a7f6ea"),
    "glass": ("091833", "1f3d61", "61a0cc", "c3faf5"),
    "furnace": ("210f25", "552334", "b35442", "ffcf8c"),
    "whale": ("0a1435", "22396a", "728dec", "b8f1ff"),
    "bay": ("13152a", "3c2844", "ae6661", "ffde9b"),
    "ship": ("180f23", "542035", "bf4b38", "ffe3a2"),
}


def boundary(c):
    """An outer fall is one-sided in both player's local trajectories."""
    if c.both or c.beat > 175.7 and c.y > 15:
        return False
    if c.above:
        return c.y - c.radius <= 34 or c.kind == "boil"
    return c.y + c.radius >= 202 or (c.kind == "crown" and c.y > 170)


def fall(c):
    if not boundary(c):
        return False
    # A pool occupies the unreachable side of a missed landing. Keep
    # closer tips bright, including any cut by an immediate spider warp.
    limit = 16 if c.kind == "boil" or (c.above and c.y <= 27) or (not c.above and c.y >= 227) else 21
    if c.skin_gap < limit:
        return False
    x, y, rx, ry = c.body.T
    near = abs(x) <= c.radius + rx
    return bool(np.all(((y if c.above else -y) - ry)[near] > c.radius + 7.5))


@lru_cache(maxsize=1)
def roles():
    from .guardian import VOLLEYS

    old = plan().old()
    bank = {}
    for j, c in sweep().items():
        if j in VOLLEYS:
            bank[j] = "break"
        elif old[j] in SOLOS:
            bank[j] = SOLOS[old[j]]
        elif j in (1517, 1676):
            # Both the yellow lift and last ship pin are in the playable lane.
            bank[j] = "barb"
        elif fall(c):
            bank[j] = "fall"
        elif c.kind == "boil" or boundary(c):
            bank[j] = "surf"
        elif c.beat >= 176.02 - 0.01:
            bank[j] = (
                "eave"
                if j in (1671, 1673, 1675, 1681)
                else "barb"
                if j in (1672, 1678)
                else "curl"
                if j in (1674, 1679)
                else "quill"
            )
        elif c.both or c.kind in ("needle", "pin"):
            # A school of the same profile is especially distracting at
            # the first orb. Alternate narrow spear shells and folded kelp.
            bank[j] = "lance" if c.serial % 5 in (1, 3, 4) else "barb"
        elif 64 < c.beat < 80 or 144 < c.beat < 156 or 88.01 < c.beat < 88.25:
            bank[j] = "quill"
        elif 111 < c.beat < 128 or c.serial % 4 == 0 or 86.25 < c.beat < 86.50:
            bank[j] = "fan"
        else:
            bank[j] = "curl"
    # A close pair reads as one feature at speed. Give the smaller
    # neighbour a quiet fold of backwash instead of two crests or faces.
    for j, c in sweep().items():
        if bank[j] not in ("surf", "curl"):
            continue
        close = [
            k
            for k, d in sweep().items()
            if k != j
            and c.above == d.above
            and bank[k] in ("surf", "curl", "fan")
            and (c.x - d.x) ** 2 + (c.y - d.y) ** 2 < (c.radius + d.radius + 14) ** 2
        ]
        if any((sweep()[k].radius, k) > (c.radius, j) for k in close):
            bank[j] = "wake"
    # Pairs at the quay share one side of a canopy. Alternate a spear
    # end with the curled wake of the ferry and a folded fin at the bow.
    for j, k in (
        (1372, "fan"),
        (1376, "quill"),
        (1378, "lance"),
        (1380, "barb"),
        (1384, "quill"),
        (1389, "lance"),
        (1393, "fan"),
        (1394, "quill"),
    ):
        if bank.get(j) == "curl":
            bank[j] = k
    return bank


class Ink:
    """Draw in animal radii with rotation and reflection about its contact."""

    def __init__(self, tool, r, hand=1, depth=1):
        self.s = tool
        self.r = r
        self.hand = hand
        self.depth = depth

    def at(self, v):
        return self.r * v[0] * self.hand, self.r * v[1] * self.depth

    def rect(self, x, y, w, h, col, z, angle=0):
        self.s.shape(
            211, *self.at((x, y)), self.r * w, self.r * h, col, z, angle * self.depth * self.hand
        )

    def oval(self, x, y, w, h, col, z, angle=0):
        self.s.shape(
            3621, *self.at((x, y)), self.r * w, self.r * h, col, z, angle * self.depth * self.hand
        )

    def cut(self, a, b, c, col, z):
        self.s.cut(self.at(a), self.at(b), self.at(c), col, z)

    def seam(self, a, b, w, col, z):
        self.s.seam(self.at(a), self.at(b), self.r * w, col, z)

    def arc(self, pts, widths, col, z):
        from .sumi import arc

        arc(self, pts, widths, col, z)

    def limb(self, name=None, *, root=None):
        self.s.limb(name, root=None if root is None else self.at(root))


def wing(s):
    """A small broad butterfly ray seen from above. A long whip follows the fins."""
    ink = "072338"
    reef = "12596c"
    gilt = "ffcc7a"
    sheen = "55c6ba"
    for k in (-1, 1):
        s.cut((-0.71, k * 0.52), (-0.05, k * 1.78), (1.09, k * 0.37), ink, 1)
        s.cut((-0.67, k * 0.54), (-0.06, k * 1.62), (0.62, k * 0.64), reef, 2)
        s.seam((-0.54, k * 0.81), (-0.09, k * 1.6), 0.067, sheen, 4)
        s.cut((-0.7, k * 0.17), (-1.31, k * 0.49), (-1.02, k * 0.02), reef, 4)
        s.oval(-0.79, k * 0.38, 0.167, 0.125, gilt, 6)
    s.oval(-0.12, 0, 1.78, 0.97, reef, 3)
    s.cut((-0.63, 0), (0.75, -0.15), (0.29, 0.21), sheen, 4)
    s.limb("tail", root=(0.78, 0))
    s.cut((0.45, 0.31), (0.65, -0.29), (1.6, 0.03), ink, 2)
    s.seam((0.93, 0.03), (1.6, 0.02), 0.108, sheen, 3)
    s.seam((1.6, 0.02), (2.23, -0.26), 0.062, gilt, 3)
    s.limb()


def solo(s, name):
    if name == "raylet":
        s.oval(0, 0, 2.014, 2.014, "072338", 0)
        wing(s)
    else:
        mod = {"sail": w13_sail, "veil": w13_veil, "bell": w13_bell}[name]
        s.oval(0, 0, 2.014, 2.014, mod.INK, 0)
        mod.draw(Ink(s.s, s.r * 0.928) if name == "sail" else s)


def breaking(s, kind, cast, inset=1):
    """One arc of light leaving the horn, carrying the keeper's head marking."""
    from .undertow_attack import light

    hot, flash, shade = light(cast)
    deep = "160e33" if kind == "rise" else "2b1129"
    s.depth = -1 if kind in ("plunge", "jaw") else 1
    s.oval(0, 0, 2.016, 2.016, deep, 0)
    s.r *= inset
    # The plane behind the crest is always solid up to contact. The two
    # trailing lobes curve in the same direction as the pressure front.
    s.oval(-0.026, 0.012, 1.89, 1.87, shade, 1)
    curving = kind in ("rise", "plunge")
    tip = (0.52, 1.34) if curving else (1.02, 1.01)
    tail = (1.22, -0.61) if curving else (0.96, -1.06)
    s.cut((-0.75, 0.52), tip, (0.72, 0.27), shade, 1)
    s.cut((-0.23, -0.86), tail, (0.75, -0.09), shade, 1)
    s.oval(0.22, -0.035, 1.39, 1.19, deep, 2, 12)
    s.oval(-0.16, 0.01, 1.48, 1.61, hot, 3, 23)
    s.oval(0.084, -0.073, 1.28, 1.20, shade, 4, 31)
    s.oval(0.18, 0.03, 1.08, 0.87, deep, 5, 17)
    # Thin golden lips echo the rotating fins of the larger ray.
    s.arc(
        [tip, (-0.28, 0.87), (-0.89, 0.38), (-0.92, -0.14), (-0.47, -0.61)],
        [0.028, 0.136, 0.21, 0.12, 0.02],
        hot,
        5,
    )
    s.arc(
        [(-0.54, 0.61), (-0.71, 0.08), (-0.45, -0.52), (0.27, -0.83), tail],
        [0.04, 0.17, 0.23, 0.105, 0.011],
        flash,
        6,
    )
    s.cut((-0.96, 0.19), (-0.85, -0.38), (-1.29, 0.075), flash, 5)
    s.cut((-0.5, 0.052), (0.04, 0.33), (0.86, 0.016), flash, 6)
    s.cut((-0.5, 0.052), (0.04, -0.31), (0.86, 0.016), hot, 6)
    s.oval(0.067, 0.027, 0.27, 0.245, "fff9da", 7)
    for x, y, w in ((0.21, 0.63, 0.13), (0.47, 0.54, 0.072), (0.61, -0.43, 0.10)):
        s.oval(x, y, w, w, flash, 7)


def dart_hull(s, col, top, heel, width=1.01):
    """Two broad cut-paper planes meeting at tangent shoulders."""
    from .clearwater import Cut, hull

    _, data = hull((width, top, heel), 0, s.r)
    s.s.field(Cut("crest", 0, *data, 0), 1, col, 0)
    return top


def surface(s, style, paint, j):
    """Every free hazard has a different outer contour from the circular contact."""
    ink, base, mid, rim = paint
    if style == "surf":
        # A woodblock breaker rising off one shoulder, with an inward
        # hook of foam. Both turns share a single uninterrupted dark sole.
        dart_hull(s, ink, 1.206, 1.14)
        s.cut((-1.21, -0.5), (-0.28, 1.045), (0.56, 0.71), base, 2)
        s.oval(0.04, -0.18, 1.81, 1.39, base, 2, -21)
        s.cut((-0.92, -0.21), (0.79, -0.59), (0.02, -1.11), base, 2)
        s.oval(0.03, 0.37, 1.87, 1.38, mid, 3, 30)
        s.oval(0.34, 0.142, 1.49, 1.025, ink, 4, 32)
        s.cut((-0.94, -0.35), (-0.65, 0.56), (-0.04, 1.05), mid, 3)
        s.cut((-1.11, -0.42), (-0.43, 0.23), (0.29, 0.16), base, 4)
        s.oval(0.039, 0.904, 0.88, 0.353, rim, 5, 18)
        s.oval(0.48, 0.857, 0.43, 0.382, rim, 6)
        s.oval(0.66, 0.655, 0.208, 0.289, rim, 6, 37)
        s.oval(0.353, 0.61, 0.366, 0.392, ink, 7)
        s.cut((-0.97, -0.08), (-0.49, 0.77), (0.135, 1.108), rim, 5)
        s.seam((-0.81, -0.44), (-0.136, -0.78), 0.065, mid, 5)
    elif style == "lance":
        # Long fluted shell, seen side-on. The two faces share a slender
        # illuminated seam with a pointed end on either side.
        dart_hull(s, ink, 1.401, 1.36, 1.025)
        s.cut((-0.98, 0.18), (0, 1.38), (-0.12, -1.06), base, 2)
        s.cut((0.98, -0.17), (0, -1.339), (0.12, 0.89), base, 2)
        s.cut((-0.92, 0.17), (0, 1.38), (-0.25, 0.39), mid, 3)
        s.cut((0.94, -0.16), (0, -1.34), (0.25, -0.39), mid, 3)
        s.cut((-0.48, 0.766), (0, 1.39), (-0.181, 0.467), rim, 4)
        s.cut((0.51, -0.732), (0, -1.327), (0.193, -0.471), rim, 4)
        s.seam((-0.058, 0.67), (0.06, -0.67), 0.057, mid, 3)
    elif style == "wake":
        dart_hull(s, ink, 1.13, 1.15)
        s.cut((-0.996, -0.45), (-0.49, 0.81), (0.95, 0.34), base, 2)
        s.cut((-0.96, -0.45), (0.95, 0.34), (0.05, -1.07), base, 2)
        s.oval(-0.058, 0.56, 1.87, 0.6, mid, 3, -21)
        s.oval(0.019, 0.397, 1.86, 0.585, base, 4, -19)
        s.cut((-0.926, 0.835), (-0.16, 1.08), (0.32, 0.717), rim, 4)
        s.cut((-0.21, -0.51), (0.913, 0.224), (0.026, -1.095), ink, 4)
    elif style == "quill":
        # Two opposing nibs catch the glint of a passing lantern.
        dart_hull(s, ink, 1.32, 1.19)
        s.cut((-0.98, 0.34), (0, 1.3), (0.72, -0.57), base, 2)
        s.cut((-0.96, 0.25), (0.01, 1.31), (-0.18, -0.77), mid, 3)
        s.cut((-0.65, 0.62), (0.01, 1.31), (-0.09, 0.51), rim, 4)
        s.cut((-0.11, -0.17), (0.86, -0.32), (0.01, -1.18), mid, 3)
        s.cut((0.42, -0.77), (0.01, -1.18), (0.04, -0.62), rim, 4)
    elif style == "eave":
        # A sweeping gold eave in the last ship. The black silhouette
        # continues directly into the matching pylon above or below it.
        t = 1.046 if j in (1757, 1758) else 1.24
        dart_hull(s, ink, t, 1.035)
        s.rect(0, -0.34, 2.018, 0.85, ink, 1)
        k = (t - 0.42) / 0.82
        for side in (-1, 1):
            outer = side * 1.13
            s.cut((outer, 0.08), (0, t - 0.026), (0, 0.14), base, 2)
            s.cut((outer, 0.08), (0, t - 0.026), (0, 0.75 * k), mid, 3)
            s.cut((outer, 0.085), (0, t - 0.016), (side * 0.46, 0.507 * k), rim, 4)
        s.rect(0, -0.17, 2.06, 0.38, base, 2)
        s.rect(0, 0.035, 2.24, 0.099, rim, 4)
        s.s.shape(3624, 0, 0.4 * s.r, 0.24 * s.r, 0.7 * s.r, rim, 5)
    elif style == "barb":
        # A kelp blade curves around a central vein, with two bright tips
        # when the player can go above and below.
        dart_hull(s, ink, 1.26, 1.21)
        s.oval(0.068, 0.04, 1.38, 2.08, base, 2, 38)
        s.cut((-0.98, 0.18), (0, 1.26), (0.47, 0.71), base, 2)
        s.cut((0.99, -0.18), (0, -1.21), (-0.53, -0.63), base, 2)
        s.oval(-0.34, 0.21, 0.69, 1.56, mid, 3, -16)
        s.cut((-0.85, 0.44), (0, 1.26), (-0.13, 0.34), mid, 3)
        s.cut((-0.54, 0.78), (0, 1.26), (-0.1, 0.59), rim, 4)
        s.oval(0.31, -0.33, 0.52, 1.36, mid, 3, -21)
        s.cut((0.74, -0.48), (0, -1.21), (0.06, -0.34), mid, 3)
        s.cut((0.52, -0.77), (0, -1.21), (0.09, -0.63), rim, 4)
        s.cut((-0.07, 0.73), (0.06, 0.20), (-0.2, -0.49), ink, 4)
    elif style == "fan":
        # A scallop's ribs spring out from a small hinge. There is no
        # rectangular badge behind the edge of the fan.
        s.oval(0, 0, 2.026, 2.055, ink, 0)
        s.oval(0, 0.139, 1.95, 1.75, base, 1)
        for k in (-1, 1):
            s.oval(k * 0.75, 0.252, 0.929, 1.28, base, 2, -36 * k)
            s.oval(k * 0.458, 0.569, 0.808, 1.21, mid, 3, -26 * k)
            s.cut((k * 1.088, 0.656), (k * 0.799, 0.807), (0, -0.986), mid, 3)
            s.cut((k * 0.776, 0.812), (k * 0.33, 0.92), (0, -0.99), mid, 3)
            s.cut((k * 0.85, 0.842), (k * 0.753, 0.702), (0, -0.963), base, 4)
        s.oval(0, 0.688, 0.732, 1.058, base, 4)
        s.cut((-0.352, 0.649), (0.353, 0.649), (0, -0.981), base, 4)
        s.oval(0, 0.935, 0.51, 0.42, rim, 5)
        s.cut((-0.196, 0.853), (0.19, 0.853), (0, -0.911), rim, 5)
        s.seam((-0.39, -0.903), (0.39, -0.903), 0.07, rim, 5)
    else:
        # A foil-edged wave curling back upon itself. Use the ink colour
        # as a counterstroke to open the curl rather than frame it.
        dart_hull(s, ink, 1.235, 1.183)
        s.cut((-0.99, -0.49), (0.09, 1.09), (1.43, 0.52), base, 2)
        s.oval(-0.12, 0.09, 2.12, 1.72, base, 2, 19)
        s.oval(0.16, 0.32, 1.89, 1.27, mid, 3, 27)
        s.oval(0.3, 0.13, 1.58, 0.97, ink, 4, 26)
        s.cut((-1.35, -0.67), (-0.74, 0.2), (0.9, 0.89), mid, 3)
        s.cut((-1.28, -0.61), (0.26, 0.2), (0.47, -0.55), ink, 4)
        s.oval(0.6, 0.77, 0.96, 0.44, rim, 5, 14)
        s.oval(0.47, 0.63, 0.57, 0.33, mid, 6, 23)
        s.cut((-0.99, 0.03), (0.44, 0.98), (0.24, 0.71), rim, 5)
        s.oval(0.97, 0.52, 0.19, 0.26, rim, 6, 29)


def fit(p, idx, start, s, c, kind):
    """Try natural banks, then pull in silhouette tips if a close pass demands it."""
    from .schoolcheck import points

    q = p.builtins[idx]
    origin = q[2], q[3]
    parts = p.ob[start:]
    pts = np.vstack([points(v, origin) for v in parts])
    pts = pts[ConvexHull(pts).vertices]
    angles = [0] if kind == "eave" else [0, -8, 9, -17, 19, -28, 31, -45, 45]
    if kind in SWIMMERS:
        # Don't shrink an animal to fit a tight gap. Use a different opening
        # or replace the animal with a small breaker where necessary.
        angles += [-57, 56]
    elif kind in WASHES:
        angles = [0, -7, 7, -13, 13]
    else:
        angles += [-75, 75, 90, 180]
    dx, dy = pts.T
    for angle in angles:
        a = radians(angle)
        v = np.stack((dx * cos(a) - dy * sin(a), dy * cos(a) + dx * sin(a)), axis=1)
        gap = c.gap(v)
        if gap < max(1.66, min(c.skin_gap * 0.52, 5.5)):
            continue
        if angle:
            for obj in parts:
                x, y = obj[2] - q[2], obj[3] - q[3]
                obj[2] = round(q[2] + x * cos(a) - y * sin(a), 3)
                obj[3] = round(q[3] + x * sin(a) + y * cos(a), 3)
                obj[6] = obj.get(6, 0) - angle
            for g, (x, y) in s.roots.items():
                s.roots[g] = (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a))
        return True
    return False


def draw(p, idx):
    c = sweep()[idx]
    d = shapes()[idx]
    name = roles()[idx]
    j = p.prior_ids[idx]
    p.inhabitants[idx] = name
    p.temper[idx] = d
    if name == "fall":
        p.falls.add(idx)
        return
    if name == "crane":
        from .points import hazard

        hazard(p, idx)
        return
    if idx in p.volley:
        name = p.volley[idx].kind
        assert name in WASHES, name
        p.inhabitants[idx] = name
    source = len(p.ob)
    actor = name in SWIMMERS
    tilt = 0 if actor or idx in p.volley else (0 if c.above else 180)
    from .inkshore import bearings

    if name in ("barb", "fan", "quill", "lance") and idx not in bearings() and c.beat < 176:
        tilt += (-13, 12, 0)[j % 3]
    from .tidefold import clusters

    if idx in clusters():
        tilt = 0 if clusters()[idx] == 1 else 180
    if actor:
        tilt = {"veil": -7, "sail": 21, "bell": -8, "raylet": 7, "octopus": -4}[name]
    s = Tooth(p, tilt)
    brush = Ink(s, c.radius, hand=-1 if name in ("surf", "curl", "barb") and j % 3 == 0 else 1)
    paint = PIGMENT["harbor" if 47.08 < c.beat < 64 else biome(c.beat)]
    if name == "octopus":
        from .cephalopod import octopus

        octopus(brush)
    elif actor:
        solo(brush, name)
    elif idx in p.volley:
        breaking(brush, name, p.volley[idx])
    elif c.beat >= 176 and name != "eave":
        from .toriiwork import plumb

        plumb(brush, idx)
    elif name == "eave":
        surface(brush, name, paint, j)
    else:
        from .sumi import paint as relief

        relief(brush, name, paint, j, biome(c.beat), idx)
    ready = fit(p, idx, source, s, c, name)
    if idx in p.volley and not ready:
        for scale in (0.94, 0.89, 0.84, 0.79, 0.74, 0.69):
            del p.ob[source:]
            s = Tooth(p, tilt)
            breaking(Ink(s, c.radius), name, p.volley[idx], scale)
            if fit(p, idx, source, s, c, name):
                ready = True
                break
        assert ready, ("unpainted attack", idx)
    if not ready:
        # The two tight final contacts and some spider transfers have
        # less than 3 units of spare room. Outline the exact score hull.
        del p.ob[source:]
        s = Tooth(p, d.angle)
        p.inhabitants[idx] = "slip" if idx not in p.volley else name
        s.field(d, 1, paint[0], 0)
        s.cut((-0.89 * d.width, 0), (0, d.top * 0.97), (0.28 * d.width, 0), paint[2], 2)
        s.cut(
            (-0.47 * d.width, 0.47 * d.top),
            (0, d.top * 0.97),
            (0.1 * d.width, 0.41 * d.top),
            paint[3],
            3,
        )
        s.cut((-0.61 * d.width, 0), (0.05, -0.95 * d.foot), (0.73 * d.width, 0), paint[1], 2)
    s.limb()
    p.anatomy[idx] = s.parts
    if s.roots:
        p.hinges[idx] = s.roots
    p.temper[idx] = replace(d, design=p.inhabitants[idx])


def setup(p):
    p.prior_ids = plan().old()
    p.inhabitants = {}
    p.falls = set()
    p.hinges = {}
    from .riptide import guardrails

    p.guards = guardrails()
    p.forests = {}


def spike(p, w, h, flip, j, beat):
    """One sharp tip and a wash of reflected light across the genuine triangle."""
    if j in p.guards:
        p.forests[j] = "fall"
        return
    stroke = Tooth(p, 180 if flip else 0)
    kind = biome(beat)
    ink, base, mid, rim = PIGMENT[kind]
    stroke.blade(0, 0, w, h, ink, 0)

    def at(x, t):
        return x * (1 - t) * w * 0.48, (t - 0.5) * h

    def face(a, b, c, col, z):
        stroke.cut(at(*a), at(*b), at(*c), col, z)

    style = (
        "prow"
        if kind in ("bay", "ship", "opening", "harbor")
        else "kelp"
        if kind in ("whale", "dive", "glass")
        else "ember"
    )
    silvery = kind in ("whale", "dive", "glass", "koi")
    high = "ebfffd" if silvery else "fff5db"
    flare = "8ce0e8" if silvery else "ffb95d"
    # Point of lacquer, one shoulder in reflected light, another in shade.
    # Use a different accent stroke according to the material of the landing.
    face((-0.88, 0.01), (-0.06, 0.94), (0.93, 0.035), base, 1)
    face((-0.92, 0.05), (-0.06, 0.92), (-0.37, 0.19), mid, 2)
    face((-0.14, 0.10), (0.82, 0.12), (0.44, 0.59), ink, 2)
    cap = 0.56 if style == "prow" else 0.43 if style == "kelp" else 0.49
    face((-0.922, cap), (-0.05, 0.992), (0.89, cap + 0.088), flare, 4)
    face((-0.05, 0.992), (-0.86, cap + 0.04), (0.31, cap + 0.112), high, 5)
    if style == "kelp":
        face((-0.74, 0.14), (-0.16, 0.72), (0.11, 0.5), mid, 3)
        face((-0.38, 0.27), (0.38, 0.56), (0.21, 0.72), rim, 5)
    elif style == "ember":
        face((-0.42, 0.08), (0.29, 0.31), (-0.17, 0.63), mid, 3)
        face((-0.04, 0.24), (0.21, 0.44), (-0.04, 0.56), rim, 5)
    else:
        face((-0.44, 0.18), (0.18, 0.58), (-0.07, 0.51), rim, 5)
        face((-0.57, 0.135), (0.32, 0.25), (0.56, 0.14), mid, 4)
    p.forests[j] = style
