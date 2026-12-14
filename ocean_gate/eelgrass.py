"""Open Water foreground: quiet kelp, ribbon grass and fans for the two bottom corners.

garden(p, side, kind) draws one small stand around a local anchor at the extreme
bottom corner. Local y is up, angles CCW. side=1 is the left corner, growth leans
right; side=-1 is the right corner, growth leans left. All geometry is written in
u = x*side, so "+u" always means "into the screen".

Guarantees, enforced in code rather than by hand:
  * every point stays within u in [-100, 120] (art within x*side [-110, 130]);
  * every top fits under CEILING(u): up to y=112 for u<34, falling to y=34 at
    u>=90, so stems far from the corner stay below y=37 and nothing passes y=116;
  * roots sit at y<=-55 (completely below -30); nothing reaches below y=-80.

kind 0  dark teal kelp ribbons with muted red antler sea fans (the reference).
kind 1  pale blue bioluminescent ribbon grass with scattered gold plankton.
kind 2  sunset: ink-purple gorgonian fans, maple-leaf stalks, fire-red forked weed.

Pieces per stand: kind 0 70 (44 kept in low detail), kind 1 68 (46),
kind 2 67 (49). Static art only, z 0..18, no glows, no polygons, no 1830/1837,
no ovals other than elongated leaf and stem segments.
"""

from math import atan2, cos, degrees, hypot, radians, sin
from random import Random

from vectors import bezier, gem

TOP = 112
LOW = 34


def ceiling(u):
    if u <= 34:
        return TOP
    if u >= 90:
        return LOW
    return TOP - (u - 34) * (TOP - LOW) / 56


def polar(r, a):
    return r * cos(radians(a)), r * sin(radians(a))


class Stand:
    """Mirror u into world x. Every primitive used here is symmetric about its own
    axes, so a mirror only negates the angle."""

    def __init__(self, p, side):
        self.p = p
        self.s = 1 if side > 0 else -1

    def oval(self, u, v, w, h, c, z, a=0, hd=None):
        self.p.oval(self.s * u, v, w, h, c, z, self.s * a, hd=hd)

    def gem(self, u, v, w, h, c, z, a=0, hd=None):
        gem(self.p, self.s * u, v, w, h, c, z, self.s * a, hd=hd)


# A stroke is (u0, v0, u1, v1, width, colour, z, hd, form). form "oval" draws an
# elongated ellipse overlapping its neighbours; "tip" a pointed lozenge.


def settle(strokes, extra=0):
    """Clamp u, then squash everything above y=0 by one factor so each point clears
    the ceiling with its half width, the overlap of its cap and `extra` to spare."""

    def cl(u):
        return min(max(u, -100), 120)

    strokes = [(cl(a), b, cl(c), d, *rest) for a, b, c, d, *rest in strokes]
    f = 1.0
    for u0, v0, u1, v1, w, *_ in strokes:
        pad = w / 2 + 3 + extra
        for u, v in ((u0, v0), (u1, v1)):
            if v > 0:
                f = min(f, (ceiling(u) - pad) / v)

    def sv(v):
        return v * f if v > 0 else v

    return [(u0, sv(v0), u1, sv(v1), *rest) for u0, v0, u1, v1, *rest in strokes]


def draw(st, strokes):
    for u0, v0, u1, v1, w, col, z, hd, form in strokes:
        L = hypot(u1 - u0, v1 - v0)
        if L < 0.2:
            continue
        th = degrees(atan2(v1 - v0, u1 - u0))
        mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
        if form == "tip":
            st.gem(mu, mv, w, L * 1.15, col, z, th - 90, hd)
        else:
            st.oval(mu, mv, L * 1.15 + w * 0.6, w, col, z, th, hd)


def ribbon(ctrl, w0, w1, col, z, n=6):
    """A tapered blade on a cubic curve: n-1 overlapping ellipses and a pointed tip."""
    pts = bezier(*ctrl, n=n)
    return [
        (
            *pts[i],
            *pts[i + 1],
            w0 + (w1 - w0) * (i + 0.5) / n,
            col,
            z,
            None,
            "tip" if i == n - 1 else "oval",
        )
        for i in range(n)
    ]


def shine(strokes, picks, col):
    """Gentle interior light: a thin lozenge riding the lit edge of chosen strokes. hd."""
    out = []
    for i in picks:
        u0, v0, u1, v1, w, _, z, _, _ = strokes[i]
        th = atan2(v1 - v0, u1 - u0)
        o = w * 0.16
        nu, nv = -sin(th) * o, cos(th) * o
        out.append((u0 + nu, v0 + nv, u1 + nu, v1 + nv, max(0.7, w * 0.26), col, z + 1, True, "tip"))
    return out


def coral(base, ang, L, w, kids, spread, col, twig, z, seed):
    """Antler sea fan. The finest level of twigs is hd."""
    rng = Random(seed)
    out = []

    def grow(u, v, a, L, w, lv):
        du, dv = polar(L, a)
        last = lv == len(kids)
        out.append((u, v, u + du, v + dv, w, twig if last else col, z, True if last else None, "oval"))
        if not last:
            k = kids[lv]
            for j in range(k):
                b = a + (j - (k - 1) / 2) * spread[lv] + rng.uniform(-7, 7)
                grow(u + du, v + dv, min(max(b, 18), 162), L * rng.uniform(0.62, 0.8), w * 0.68, lv + 1)

    grow(*base, ang, L, w, 0)
    return out


def gorgonian(base, top, rays, col, edge, z, seed):
    """A flat fan: short stalk, bent rays, one fine side fork per ray (hd)."""
    rng = Random(seed)
    out = [(*base, *top, 4.2, col, z, None, "oval")]
    for a, L in rays:
        du, dv = polar(L * 0.5, a)
        mu, mv = top[0] + du, top[1] + dv
        eu, ev = polar(L * 0.5, a + rng.uniform(-12, 12))
        fu, fv = polar(L * 0.32, a + rng.choice((-26, 26)))
        out.append((*top, mu, mv, 2.4, col, z, None, "oval"))
        out.append((mu, mv, mu + eu, mv + ev, 1.6, col, z, None, "tip"))
        out.append((mu, mv, mu + fu, mv + fv, 1.1, edge, z + 1, True, "tip"))
    return out


def weed(base, ang, L, w, col, z, seed, levels=2, fork=24):
    """Fire-red forked thallus: each flat blade splits in two."""
    rng = Random(seed)
    out = []

    def grow(u, v, a, L, w, lv):
        du, dv = polar(L, a)
        out.append((u, v, u + du, v + dv, w, col, z, None, "oval"))
        if lv < levels:
            for sgn in (-1, 1):
                b = a + sgn * fork + rng.uniform(-6, 6)
                grow(u + du, v + dv, min(max(b, 20), 160), L * rng.uniform(0.7, 0.82), w * 0.8, lv + 1)

    grow(*base, ang, L, w, 0)
    return out


LOBES = ((-70, 0.56), (-35, 0.84), (0, 1.0), (35, 0.84), (70, 0.56))


def leaf(st, u, v, d, size, col, vein, z):
    """Maple-like leaf: five pointed lobes fanning from the stalk. 5 pieces + 1 hd vein."""
    for da, r in LOBES:
        a = d + da
        ln = size * r
        cu, cv = polar(ln * 0.55, a)
        st.gem(u + cu, v + cv, size * 0.36 * (0.75 + 0.25 * r), ln * 1.05, col, z, a - 90)
    cu, cv = polar(size * 0.5, d)
    st.gem(u + cu, v + cv, max(0.8, size * 0.08), size * 0.9, vein, z + 1, d - 90, hd=True)


def maple(st, ctrl, leaves, stalk, vein, z):
    strokes = settle(ribbon(ctrl, 3.2, 1.2, stalk, z, n=5), extra=12)
    draw(st, strokes)
    pts = [s[:2] for s in strokes] + [strokes[-1][2:4]]
    for idx, d, size, col in leaves:
        u, v = pts[idx]
        while size > 4 and v + size * 1.1 > ceiling(u + size) - 2:
            size -= 1
        leaf(st, u, v, d, size, col, vein, z + 1)


def roots(st, beds, col):
    for u, v, w, h in beds:
        st.gem(u, v, w, h, col, 0)


REEF = {
    "root": "061a28",
    "back": "0e3a42",
    "kelp": "155149",
    "front": "1c6358",
    "light": "3a8574",
    "red": "6b2f44",
    "tip": "8c4450",
    "dim": "4a2438",
    "dimtip": "5e2c40",
}

KELP = {
    1: {
        "beds": ((8, -62, 46, 10), (52, -66, 38, 8), (92, -64, 32, 8)),
        "back": ((-8, -72), (6, 0), (-14, 58), (24, 108)),
        "blades": (
            (((10, -72), (18, -10), (30, 52), (62, 74)), 9, "kelp", 7),
            (((30, -72), (34, -20), (52, 4), (104, 26)), 8, "front", 13),
            (((-4, -72), (2, -30), (-2, 10), (18, 46)), 7, "front", 15),
        ),
        "fans": (
            ((20, -48), 84, 44, 5.5, (3, 2, 2), (30, 26, 22), "red", "tip", 9, 11),
            ((76, -52), 84, 30, 4.4, (2, 2, 2), (34, 28, 24), "dim", "dimtip", 3, 12),
        ),
    },
    -1: {
        "beds": ((2, -60, 40, 10), (44, -68, 44, 9), (92, -62, 30, 8)),
        "back": ((4, -72), (-10, 10), (30, 50), (14, 110)),
        "blades": (
            (((16, -72), (10, 0), (44, 40), (40, 94)), 9, "kelp", 7),
            (((60, -72), (70, -20), (90, 10), (124, 22)), 8, "front", 13),
            (((-6, -72), (-2, -20), (8, 20), (-6, 60)), 7, "front", 15),
        ),
        "fans": (
            ((48, -50), 80, 40, 5.5, (3, 2, 2), (30, 26, 22), "red", "tip", 9, 21),
            ((6, -46), 76, 46, 4.4, (2, 2, 2), (34, 28, 24), "dim", "dimtip", 3, 22),
        ),
    },
}


def reef(st):
    """kind 0. 3 beds, 4 kelp ribbons (24 + 6 hd), two antler fans (17 + 20 hd)."""
    c, d = REEF, KELP[st.s]
    roots(st, d["beds"], c["root"])
    draw(st, settle(ribbon(d["back"], 10, 1.2, c["back"], 2)))
    for ctrl, w0, col, z in d["blades"]:
        strokes = settle(ribbon(ctrl, w0, 1.0, c[col], z))
        draw(st, strokes + shine(strokes, (1, 3), c["light"]))
    for base, ang, L, w, kids, spread, col, twig, z, seed in d["fans"]:
        draw(st, settle(coral(base, ang, L, w, kids, spread, c[col], c[twig], z, seed)))


GLOW = {
    "root": "06182a",
    "back": "1b4a72",
    "mid": "2a6994",
    "front": "3b86ad",
    "rib": "86cfe2",
    "gold": "e0bd62",
    "gold2": "b8934a",
}

GRASS = {
    1: {
        "beds": ((6, -62, 40, 10), (62, -64, 36, 8)),
        "seed": 51,
        "blades": (
            (((-6, -66), (-4, 10), (4, 70), (30, 112)), 4.6, "back", 2),
            (((6, -66), (4, 0), (-10, 50), (2, 96)), 4.2, "back", 3),
            (((-2, -66), (-6, -10), (-24, 30), (-40, 60)), 4.0, "back", 2),
            (((2, -66), (8, 0), (24, 60), (52, 88)), 4.4, "mid", 6),
            (((54, -66), (58, -20), (70, 10), (100, 30)), 4.0, "mid", 7),
            (((10, -66), (18, -10), (40, 30), (78, 56)), 4.2, "front", 10),
            (((60, -66), (62, -20), (64, 10), (80, 44)), 3.8, "front", 12),
            (((66, -66), (74, -30), (96, -4), (124, 10)), 3.6, "front", 14),
        ),
    },
    -1: {
        "beds": ((12, -62, 40, 10), (86, -64, 36, 8)),
        "seed": 52,
        "blades": (
            (((8, -66), (2, 20), (28, 70), (18, 110)), 4.6, "back", 2),
            (((4, -66), (0, 0), (-16, 40), (-30, 84)), 4.2, "back", 3),
            (((10, -66), (12, 10), (6, 60), (30, 96)), 4.0, "mid", 5),
            (((14, -66), (20, 0), (44, 50), (66, 72)), 4.4, "mid", 6),
            (((82, -66), (84, -20), (96, 6), (122, 20)), 4.0, "mid", 7),
            (((18, -66), (28, -20), (54, 10), (92, 34)), 4.2, "front", 10),
            (((88, -66), (90, -30), (100, 0), (110, 28)), 3.8, "front", 12),
            (((78, -66), (70, -30), (64, 0), (52, 40)), 3.6, "front", 14),
        ),
    },
}


def plankton(st, seed, n, big, cols, z):
    """Tiny gold diamonds drifting among the grass, never above the ceiling."""
    rng = Random(seed)
    k = 0
    for _ in range(600):
        if k == n:
            break
        u, v = rng.uniform(2, 96), rng.uniform(4, 100)
        if v > ceiling(u) * 0.8 - 6:
            continue
        s = 1.9 if k < big else rng.uniform(1.0, 1.5)
        st.gem(u, v, s, s * 1.35, cols[k % 2], z, rng.uniform(-30, 30), hd=k >= big)
        k += 1


def glowgrass(st):
    """kind 1. 2 beds, 8 ribbon blades (40 + 8 hd ribs), 18 plankton (4 + 14 hd)."""
    c, d = GLOW, GRASS[st.s]
    roots(st, d["beds"], c["root"])
    for ctrl, w0, col, z in d["blades"]:
        strokes = settle(ribbon(ctrl, w0, 0.8, c[col], z, n=5))
        draw(st, strokes + shine(strokes, (2,), c["rib"]))
    plankton(st, d["seed"], 18, 4, (c["gold"], c["gold2"]), 18)


EMBER = {
    "root": "12091b",
    "fan": "3a1a45",
    "edge": "6c3768",
    "stalk": "34142c",
    "maple": "7a2632",
    "maple2": "93363a",
    "vein": "c4704e",
    "red": "9e3429",
    "red2": "bb4a2c",
    "glint": "de7a45",
}

SUNSET = {
    1: {
        "beds": ((10, -62, 44, 10), (70, -64, 40, 9)),
        "fan": (
            (12, -52),
            (16, -14),
            ((40, 62), (56, 70), (72, 74), (90, 72), (108, 66), (126, 56)),
            31,
        ),
        "maple": (
            ((40, -66), (44, -20), (34, 24), (50, 62)),
            ((3, 120, 12, "maple"), (4, 55, 13, "maple2"), (5, 95, 11, "maple")),
        ),
        "weeds": (((76, -60), 80, 36, 6, "red", 13, 41), ((-2, -62), 72, 42, 5.2, "red2", 15, 42)),
    },
    -1: {
        "beds": ((6, -62, 42, 10), (84, -64, 40, 9)),
        "fan": (
            (54, -54),
            (56, -22),
            ((30, 50), (46, 58), (62, 62), (80, 62), (98, 58), (116, 50)),
            33,
        ),
        "maple": (
            ((4, -66), (0, -10), (22, 40), (14, 92)),
            ((3, 60, 13, "maple2"), (4, 125, 12, "maple"), (5, 85, 12, "maple2")),
        ),
        "weeds": (((102, -60), 84, 32, 5.6, "red", 13, 43), ((24, -62), 64, 40, 5.2, "red2", 15, 44)),
    },
}


def ember(st):
    """kind 2. 2 beds, one fan (13 + 9 hd), one maple stalk (20 + 3 hd), two weeds (14 + 6 hd)."""
    c, d = EMBER, SUNSET[st.s]
    roots(st, d["beds"], c["root"])
    base, top, rays, seed = d["fan"]
    strokes = settle(gorgonian(base, top, rays, c["fan"], c["edge"], 4, seed))
    draw(st, strokes + shine(strokes, (1, 7, 13), c["edge"]))
    ctrl, leaves = d["maple"]
    maple(st, ctrl, [(i, a, s, c[k]) for i, a, s, k in leaves], c["stalk"], c["vein"], 8)
    for base, ang, L, w, col, z, seed in d["weeds"]:
        strokes = settle(weed(base, ang, L, w, c[col], z, seed))
        draw(st, strokes + shine(strokes, (0, 1, 4), c["glint"]))


STANDS = (reef, glowgrass, ember)


def garden(p, side, kind):
    """Draw one corner stand at the local anchor. side 1 = left, -1 = right; kind 0, 1, 2."""
    STANDS[kind](Stand(p, side))
