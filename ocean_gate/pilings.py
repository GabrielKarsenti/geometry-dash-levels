"""Load-bearing coastal architecture.

The base, its bright contact rim and its support share one native transform.
All shafts extend past the camera, including the rise out of the water. Slim
filaments are used where a player can pass *behind* an anchored object.
"""

from dataclasses import dataclass
from itertools import pairwise
from math import ceil

import numpy as np

from layout_groups import tags
from layout_motion import translate
from vectors import gem

from .atelier import simulation
from .paper import tri

# Shadow, return plane, enamel face, reflected edge, brass, polished surface.
# All the piers in a room use the same wood and stone as its skyline.
QUAY = ("041121", "091d31", "12384a", "276164", "af7846", "f5d290")
PORT = ("050e21", "101527", "342037", "723344", "ba6836", "fed58c")
POND = ("061125", "0c1f36", "143342", "255468", "907142", "e2d58e")
ABYSS = ("040e20", "0b182e", "16284b", "285079", "4e8897", "aeecda")
MOON = ("070e26", "0f1e39", "1b3153", "335984", "79a5bc", "c8fff4")
FIRE = ("100d21", "221027", "42172c", "73273a", "d76c45", "ffda81")
DAWN = ("100f25", "1e1831", "382140", "723b52", "cb7649", "ffe099")
GATE = ("0d0c1d", "1f1126", "421b2b", "812639", "df7743", "ffd095")


def wood(b):
    for until, colors in (
        (16, QUAY),
        (28, PORT),
        (40, POND),
        (48, ABYSS),
        (64, POND),
        (80, MOON),
        (96, QUAY),
        (128, FIRE),
        (144, ABYSS),
        (160, DAWN),
        (176, PORT),
    ):
        if b < until:
            return colors
    return GATE


@dataclass(frozen=True)
class Root:
    slot: int
    kind: str
    side: int
    x: float
    y: float
    edge: float
    span: float
    rows: tuple
    body: tuple


# A mooring line is a real, continuous support, but it is scenery. It takes the
# same soft shadow as the sky plane, so no line can be read as an edge.
MOORING = ("020a1a", 0.26)


def column(p, idx, u, w, b, kind, *, seed=None, neck=0, lacquer=None, soft=False):
    """Local (0, 0) is inside the socket, with positive u facing up.

    A stem swells into the carving at depth `neck`. A lacquered strut is the
    lower half of a gate post and keeps the timber of the gate itself. A soft
    strut continues below a landing that already carries the post.
    """
    x0, y0 = p.ox, p.oy
    ink, shade, face, rim, brass, pearl = wood(b)
    start = len(p.ob)
    edge = -565 if u == 1 else 820
    reach = max(375, (y0 - edge) * u)
    n = ceil(reach / 410)
    d = reach / n
    seed = idx if seed is None else seed
    body = []

    def run(x, width, col, z, core=False):
        for k in range(n):
            if core:
                body.append(len(p.ob))
            p.rect(x, -u * (k + 0.5) * d, width, d + 0.2, col, z, hd=False)

    def band(y, width, h, col, z, x=0, hd=False):
        p.rect(x, -u * y, width, h, col, z, hd=hd)

    def line(a, c, t, col, z, hd=False):
        p.line(a[0], -u * a[1], c[0], -u * c[1], t, col, z, hd=hd)

    def wedge(a, c, e, col, z):
        tri(p, (a[0], -u * a[1]), (c[0], -u * c[1]), (e[0], -u * e[1]), col, z)

    soft = soft or kind == "thread"
    run(0, w, MOORING if soft else ink, 0, True)
    if soft:
        pass
    elif lacquer is not None:
        # The gate post carries on in its own timber, without a second joint.
        red, dark = lacquer
        run(-0.05 * w, 0.80 * w, dark, 1)
        run(-0.13 * w, 0.50 * w, red, 2)
    elif kind == "stem":
        # One quiet shaft. Its trumpet mouth is part of the carving above, and
        # a single long reflection fades before it reaches the water.
        run(-0.06 * w, 0.62 * w, shade, 1)
        flare = min(46, 15 + w * 2.6)
        for f, col, z in ((1, ink, 3), (0.62, face, 4)):
            mouth = [(0.90, -3), (0.64, 0.32), (0.5, 1)]
            pts = [(f * w * x, neck + (y if y < 0 else y * flare)) for x, y in mouth]
            for (xa, ya), (xb, yb) in pairwise(pts):
                wedge((-xa, ya), (xa, ya), (xb, yb), col, z)
                wedge((-xa, ya), (xb, yb), (-xb, yb), col, z)
        p.shape(3624, -0.20 * w, -u * (neck + flare * 1.2), 0.24 * w, flare * 2.3, rim, 5)
    elif kind in ("cord", "pendant", "wire"):
        run(-w * 0.09, w * 0.48, brass if kind == "wire" else pearl, 1)
        if kind != "wire":
            for d0 in (9, 56 + (idx % 4) * 12):
                band(d0, w * 2.25, 6, ink, 2)
                band(d0 - 1.5, w * 1.92, 1.25, brass, 3)
                band(d0 + 1, w * 1.74, 0.94, rim, 3)
            gem(p, 0, -u * 15, w * 2.8, 8, ink, 2)
            gem(p, 0, -u * 15, w * 1.48, 5, brass, 3)
        else:
            band(4, w * 3.6, 3.2, ink, 2)
            band(4, w * 3.35, 0.88, brass, 3)
    elif kind in ("post", "standard", "strut"):
        # One long plane of lacquer with a coloured return and a dark rail.
        run(-0.055 * w, 0.70 * w, face, 1)
        run(-0.30 * w, 0.118 * w, rim, 2)
        if w > 13:
            run(0.205 * w, 0.083 * w, shade, 2)
        collar = max(5.5, min(11, w * 0.58))
        for k, t in enumerate((collar * 0.61, 66 + seed % 4 * 13, 162 + seed % 4 * 13)):
            if kind == "strut" and k > 1:
                break
            band(t, w + 3.6, collar + 2.3, ink, 3)
            band(t, w + 1.8, collar, shade, 4)
            band(t - collar * 0.34, w + 1.6, 1.4, rim if k else brass, 5)
            band(t + collar * 0.26, w * 0.95, 0.73, brass if not k else face, 5, hd=True)
            if not k and w >= 11:
                gem(p, 0, -u * t, 5.8, 7, ink, 5)
                gem(p, 0, -u * t, 3.4, 4.7, brass, 6)
        if kind != "strut":
            r = min(4.6, w * 0.26)
            line((-r, 13), (0, 18), 1.25, brass, 4)
            line((r, 13), (0, 18), 1.25, brass, 4)
            band(29, 1.04, 22, rim, 3)
            gem(p, 0, -u * 41, 3.2, 7.1, rim, 4)
    else:
        # Vertical stone courses. A deep inset, narrow gilded jambs and
        # a broken bevel read as a single block all the way off screen.
        half = w * 0.5
        lip = min(5, w * 0.10)
        run(0, w - 2 * lip, shade, 1)
        run(-half + lip + 0.5, max(1.1, lip * 0.71), face, 2)
        if w > 45:
            run(half - 1.26 * lip, lip * 0.49, face, 2)
        if kind in ("rib", "gatehouse", "quay"):
            inset = min(0.75 * w, w - 12)
            band(73, inset, 137, face, 2)
            band(88, inset - 5, 139, shade, 3)
            band(142, inset, 8, ink, 4)
            for s in (-1, 1):
                t = s * inset * 0.5
                line((t, 23), (t, 99), 1.07, rim, 4)
                line((t, 24), (s * inset * 0.31, 34), 1.06, rim, 4)
                wedge((t, 34), (s * inset * 0.31, 34), (t, 24), face, 3)
                band(40, 1.65, 31, brass if kind == "rib" else rim, 5, t)
                band(48, 1.3, 6, pearl if kind == "rib" else brass, 6, t, hd=True)
            if inset > 44:
                for s in (-1, 1):
                    # Deep-set wooden slats connected to the cornice.
                    x = s * 0.256 * inset
                    band(76, 3.3, 111, ink, 3, x)
                    band(63, 1.26, 85, face, 4, x + s * 2.3, hd=True)
            band(60, 2.2, 50, face, 4)
            gem(p, 0, -u * 67, min(15, w * 0.24), 21, ink, 5)
            gem(p, 0, -u * 67, min(10, w * 0.18), 15, rim, 6)
            gem(p, 0, -u * 67, min(7, w * 0.13), 11, shade, 7)
            band(124, w, 4, ink, 6)
            band(121, w - 4, 0.9, face, 6)
        else:
            # Variable steps and blocks made from the same basalt.
            height = 42 + seed % 4 * 9
            for k in range(3 if w >= 48 else 2):
                t = 10 + k * height
                left = (0.31, 0.67, 0.47, 0.72)[(seed + k) % 4]
                side = (-1, 1)[(k + seed) % 2]
                band(t + height * 0.47, w - 3.5 * lip, height * 0.915, face if k == 0 else shade, 2)
                band(t + height * 0.47, 1.7, height * 0.97, ink, 3, w * (left - 0.5))
                band(t + height, w, 3.5, ink, 4)
                band(
                    t + height - 2.4, w * 0.67, 1.38, rim if not k else face, 4, side * 0.064 * w, True
                )
                wedge(
                    (side * (half - 1.57 * lip), t + 1),
                    (side * (half - 1.57 * lip), t + 0.61 * height),
                    (side * (half - 1.57 * lip - 0.19 * w), t + 1),
                    shade if k == 0 else ink,
                    3,
                )
        band(4, w, 8, ink, 8)
        band(7, w - 2.4, 1.65, brass, 9)
        band(13, w - 3, 5.2, face, 7)
        if w > 40:
            for s in (-1, 1):
                a = s * (half - 4)
                wedge((a, 11), (a, 27), (a - s * min(w * 0.23, 15), 11), ink, 8)
                line((a, 20), (a - s * 7, 13), 1, brass, 9)
    from .seaworks import tailpiece

    if kind not in ("thread", "stem"):
        tailpiece(p, idx, u, w, b, kind)
    p.roots.append(Root(idx, kind, u, x0, y0, y0 - u * reach, w, (start, len(p.ob)), tuple(body)))


def local_clearance(o, w, u, slot):
    """Score both backs of an elevated platform, including dual motion."""
    m, _, _ = simulation()
    x, y = o[2], o[3]
    # Painted rows have compacted group IDs. Match the original movement
    # tracks by source slot so removing a different post cannot affect this one.
    groups = tags(m.p.ob[m.p.row_by_slot[slot]])
    track = next((m.relx[g] for g in groups if g in m.relx), m.x)
    left, right = np.searchsorted(track, [x - 0.5 * w - 42, x + 0.5 * w + 42])
    sl = slice(left, right)
    wall = np.full_like(track[sl], y)
    for group in groups:
        for t, d in m.moving.get(group, ()):
            wall += translate(d, t, m.b[sl])
    clear = True
    for lane in (0, 1):
        yy = m.ys[lane, sl]
        rr = m.rad[lane, sl]
        near = np.isfinite(yy) & (abs(track[sl] - x) <= w * 0.5 + rr + 1) & (rr > 0)
        if np.any(near & ((yy - wall) * u < -1)):
            clear = False
    return clear


def corbel(p, j, u, w, h, b, seed):
    """Join the active surface to real piles with an arched or tapered back.

    Shapes live on the safe side of the contact. Long keels and arcades are
    reserved for decks with no playable return on the underside.
    """
    ink, shade, face, rim, brass, _pearl = wood(b)
    form = (abs(seed) + abs(j) * 5 + int(b // 8)) % 5
    depth = min(106, w * (0.49 + 0.042 * (seed % 6)) + 11)
    light = p.lights["crest" if b < 96 else "metal"]
    a = w * 0.491
    side = -1 if seed % 2 else 1

    def pt(x, y):
        return a * side * x, -u * y

    def facet(A, B, C, c, z):
        tri(p, pt(*A), pt(*B), pt(*C), c, z)

    def stroke(A, B, col, thick, z):
        p.line(*pt(*A), *pt(*B), thick, col, z)

    def strip(A, B, C, D, c, z):
        facet(A, B, C, c, z)
        facet(A, C, D, c, z)

    def shaft(frac, wide, name):
        with p.place(*pt(frac, 0)):
            column(p, j, u, wide, b, name, seed=seed)

    if form in (0, 1):
        # A deep, stepped gate arch or two tall legs with a flying beam.
        x = 0.74 if form == 0 else 0.67
        rod = min(w * 0.188, 24)
        for k in (-1, 1):
            shaft(k * x, rod, "post")
            sill = 0.74 if form == 0 else 0.55
            outer = (k * 0.93, 1)
            inner = (k * (x - 0.10), depth * sill)
            knee = (k * (0.43 if form == 0 else 0.24), depth * (0.32 if form == 0 else 0.23))
            lock = (0, depth * 0.135)
            strip(outer, inner, knee, (0, 1), ink, 11)
            facet((0, 1), knee, lock, ink, 11)
            facet((k * 0.83, 3), (k * (x - 0.106), depth * sill - 4), (k * 0.22, 5), shade, 12)
            stroke(inner, knee, face, 4, 13)
            stroke(knee, lock, face, 4, 13)
            stroke(inner, knee, rim, 1.26, 14)
            if w > 74:
                stroke(knee, lock, brass, 1.1, 14)
            stroke((k * 0.96, 2), (k * (x + 0.04), depth * 0.36), ink, 4, 12)
            stroke((k * 0.94, 2), (k * (x + 0.04), depth * 0.29), brass, 1.46, 13)
        if form:
            for s in (-1, 1):
                stroke((s * x, depth * 0.43), (-s * x, depth * 1.02), ink, 5.5, 8)
                stroke((s * x, depth * 0.43), (-s * x, depth * 1.02), face, 2.8, 9)
            gem(p, 0, -u * depth * 0.725, 10, 14, ink, 12)
            gem(p, 0, -u * depth * 0.725, 6, 9, brass, 13)
            gem(p, 0, -u * depth * 0.725, 3, 5, light, 14)
        else:
            gem(p, 0, -u * depth * 0.176, 12, 16, ink, 12)
            gem(p, 0, -u * depth * 0.176, 7, 11, brass, 13)
    else:
        # One cantilevered keel, a fan of wood, or interlocking basalt.
        pivot = (0, 0.31, -0.25)[form - 2]
        rod = w * (0.27, 0.23, 0.36)[form - 2]
        shaft(pivot, rod, "ashlar" if rod > 28 else "post")
        for s in (-1, 1):
            corner = (s * 0.995, 1)
            tip = (pivot + s * rod / w, depth * (0.71 if s * side > 0 else 1))
            k = (s * (0.60 if s < 0 else 0.80), depth * (0.51 if form == 2 else 0.28))
            if form == 4 and s < 0:
                k = (s * 0.81, depth * 0.61)
            keel = (pivot, depth * 0.31)
            strip((pivot, 1), corner, k, keel, ink, 10)
            facet(keel, k, tip, ink, 10)
            facet((pivot, 4), (s * 0.88, 5), k, face, 11)
            facet(k, keel, (pivot + s * rod / w, tip[1] * 0.81), shade, 12)
            stroke(corner, k, ink, 3.6, 13)
            stroke(k, tip, ink, 3.6, 13)
            stroke(k, tip, rim if s < 0 else brass, 1.2, 14)
            stroke((s * 0.86, 3), (pivot, depth * 0.27), rim, 1.4, 14)
            if w > 68:
                stroke((pivot, 4), k, brass, 0.95, 13)
        socket = pt(pivot, depth * 0.33)
        gem(p, *socket, 13.3, 17.4, ink, 14)
        gem(p, *socket, 9.2, 13.1, brass, 15)
        gem(p, *socket, 6.8, 9.8, shade, 16)
        gem(p, *socket, 3.7, 6.1, light, 17)
    # Reflection caught by the short groove just under the real edge.
    stroke((-0.66, 4), (0.13, 4), p.lights["tide reflection"], 2.10, 15)
    stroke((-0.48, 4), (-0.29, 4), p.lights["cold"], 0.98, 16)
    stroke((0.17, 4), (0.67, 4), p.lights["jade"], 1.48, 15)


def moon_bridge(p, j, b, w):
    """The opening shot. One clean bronze arch with the bay behind it."""
    from math import cos, pi, sin

    from .atelier import taper

    a = w * 0.385
    ink, shade, face, _rim, _brass, _pearl = QUAY
    for s in (-1, 1):
        with p.place(a * s):
            column(p, j, 1, 16, b, "stem", neck=8)
    # A single slender ring springs from one pier to the other.
    ring = [((a - 6) * cos(pi * i / 16), -112 + 91 * sin(pi * i / 16)) for i in range(17)]
    for i, (q, r) in enumerate(pairwise(ring)):
        for t, col, z in ((9.5, ink, 6), (5.6, face if i < 8 else shade, 7)):
            p.line(*q, *r, t, col, z)
    taper(p, [(x * 1.012, y + 2.4) for x, y in ring], [0.5] + [1.5] * 15 + [0.5], p.lights["leaf"], 8)


def platform(p, j, b, w, h, u, span=False):
    """The origin is the active surface, including the launch deck."""
    from .breakwater import mounts, recipe

    if j == p.launch_index:
        with p.place(y=-u * 4, z=-150 - p.z, layer=38):
            moon_bridge(p, j, b, w)
        return
    style, _, d = recipe(w, h, u, b, j, span)
    clear = j < 0 or local_clearance(p.builtins[j], w, u, j)
    top = min(1.4, d * 0.06)
    with p.place(y=-u * top, z=-150 - p.z, layer=38):
        for k in mounts(style, w, j):
            with p.place(x=k * w):
                if span or not clear or style == "gate beam":
                    # Free lanterns and rope are moored from far away. A ridge
                    # is carried by the posts of its own gate.
                    column(p, j, u, 0.8, b, "thread")
                elif style == "bud":
                    # These thin pillars are solid all the way out of frame.
                    column(p, j, u, min(7.6, w * 0.19), b, "stem", neck=d - top)
                elif u < 0:
                    column(p, j, u, max(3.6, min(6.2, w * 0.040)), b, "stem", neck=d - top)
                else:
                    wide = 8.6 if b < 16 else 10.4
                    column(p, j, u, max(5.4, min(wide, w * 0.078)), b, "stem", neck=d - top)


def weight(p, j, c, k):
    """Connect all visible non-projectile silhouettes at their contact centre."""
    if k == "fall" or j in p.volley:
        return
    x, y, rx, ry = c.body.T
    u = 1 if c.above else -1
    r = c.radius
    near = abs(x) < rx + r * 0.38 + 4
    safe = not np.any(near & (u * y - ry < -0.18 * r))
    knot = k in ("sail", "raylet", "bell", "veil", "octopus", "crane")
    # One post continues behind both the hanging weight and its sliding jaw.
    from .toriiwork import FERRULES

    if j in FERRULES:
        socket = p.builtins[FERRULES[j]]
        delta = socket[2] - c.x
        assert u == -1 and abs(delta) < 10, (j, delta, u)
        with p.place(x=delta, y=-u * 0.12 * r, z=-161, layer=38):
            column(p, j, u, 6.4, c.beat, "strut")
        return
    with p.place(y=-u * 0.16 * r, z=-122, layer=38):
        if c.beat >= 176:
            # The last flight keeps its solid masts and hanging lamps.
            if c.both or not safe or knot or r < 9 or c.y > 161 and u < 0 and j % 3:
                column(p, j, u, 2.7 if r < 16 else 3.2, c.beat, "pendant")
            else:
                column(p, j, u, max(4.7, min(13, r * 0.56)), c.beat, "strut")
        elif u > 0 and safe and not c.both and not knot and r >= 12 and c.beat >= 16:
            column(p, j, u, min(6.4, r * 0.30), c.beat, "stem", neck=0.84 * r)
        else:
            column(p, j, u, 0.8, c.beat, "thread")


def seated(p, j, h, u):
    """True where a spine stands directly on the face of a landing."""
    q = p.builtins[j]
    base = q[3] - u * h * 0.5
    return any(
        o[1] == 207
        and abs(o[2] - q[2]) <= o.get(128, 1) * 15 + 2
        and abs(o[3] + u * o.get(129, 1) * 15 - base) < 1.6
        for o in p.builtins
    )


def spike(p, j, b, w, h, u):
    with p.place(y=-u * 0.28 * h, z=-141, layer=38):
        if b < 16 or seated(p, j, h, u) or not local_clearance(p.builtins[j], w * 0.72, u, j):
            column(p, j, u, 0.8, b, "thread")
        else:
            column(p, j, u, min(w * 0.26, 5.6), b, "stem", neck=0.22 * h)


def tether(p, j, b, y, h, portal=False):
    # Orbs float in open water. Only a soft mooring line leaves the frame.
    u = 1 if y < 90 else -1
    with p.place(0, -u * h * 0.81, z=-174, layer=38):
        column(p, j, u, 0.8, b, "thread")
