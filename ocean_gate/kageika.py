"""kageika -- streaking bioluminescent cuttlefish (Ocean gate, eighth atelier).

carve(f, seed) draws with f.tri / f.seam only, in normalized radius units.
The mantle jets toward upper-right (toward gameplay), arms trail left and
curl into ivory hooks in the 1..1.42 band. Fixed 73 primitives per seed.
"""

import math

IVORY = "fff4dc"
PALE = "e6dcff"
LAVENDER = "b9a2ec"
VIOLET = "8f5fd6"
PURPLE = "6b3fb0"
INDIGO = "2e2378"
CYAN = "4fd8f0"
BLUE = "2f8fe0"
GILL = "7fb8ff"
ORANGE = "ff9a3c"
PUPIL = "140c2e"

LIMIT = 1.415  # safety margin under 1.42


def _edge_y(pts, x):
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x <= x1:
            t = (x - x0) / (x1 - x0)
            return y0 + (y1 - y0) * t
    return pts[-1][1]


def carve(f, seed):
    s = int(seed)
    s1 = math.sin(s * 1.7 + 0.3)
    s2 = math.sin(s * 2.3 + 1.1)
    s3 = math.sin(s * 0.9 + 2.0)
    s4 = math.cos(s * 1.3 + 0.5)
    ph = s * 0.77

    rot = 0.38 + 0.16 * s1
    cr = math.cos(rot)
    sr = math.sin(rot)

    def xf(p, lim):
        span = 1.44 + 0.08 * s2
        x = p[0] * cr * 1.14 - p[1] * sr * span
        y = p[0] * sr * 1.14 + p[1] * cr * span
        r = math.hypot(x, y)
        if r > lim:
            k = lim / r
            x *= k
            y *= k
        return (x, y)

    def T(a, b, c, col, z, hd=False):
        f.tri(xf(a, LIMIT), xf(b, LIMIT), xf(c, LIMIT), col, z, hd=hd)

    def S(a, b, w, col, z, hd=False):
        lim = LIMIT - w * 0.5
        f.seam(xf(a, lim), xf(b, lim), w, col, z, hd=hd)

    # ---- mantle outline --------------------------------------------------
    top = [(-0.35, 0.44), (0.1, 0.50), (0.55, 0.42), (0.9, 0.18), (1.12, 0.03)]
    bot = [(-0.35, -0.40), (0.1, -0.46), (0.55, -0.36), (0.9, -0.14), (1.12, 0.03)]
    spine = [(-0.35, 0.0), (0.1, 0.03), (0.55, 0.03), (0.9, 0.02)]
    tip = (1.12, 0.03)

    # Gossamer fins behind the leading frill. Darker pleats run from
    # the underside to the mantle and follow the projected bank.
    for sign in (-1, 1):
        for j in range(4):
            x = -0.81 + 0.39 * j
            u = (x + 0.23, sign * (0.78 if j in (0, 3) else 0.85))
            T((x, 0.16 * sign), u, (x + 0.57, 0.17 * sign), BLUE if j in (0, 2) else PURPLE, 1)
            T((x + 0.08, 0.28 * sign), u, (x + 0.13, 0.26 * sign), CYAN, 2)
    # ---- undulating frill lobes (behind mantle) : 10 tri + 7 seam --------
    fx = [-0.30, -0.04, 0.22, 0.48, 0.72, 0.92]
    for i in range(5):
        xa = fx[i]
        xb = fx[i + 1]
        mx = (xa + xb) * 0.5
        h = 0.30 - 0.035 * i + 0.07 * math.sin(ph + 1.4 * i)
        col = CYAN if i % 2 == 0 else BLUE
        a = (xa, _edge_y(top, xa) - 0.05)
        b = (xb, _edge_y(top, xb) - 0.05)
        apex = (mx - 0.13, _edge_y(top, mx) + h)
        T(a, b, apex, col, 3)
        S(apex, (xb, _edge_y(top, xb) - 0.01), 0.026, IVORY, 4)

        hb = 0.27 - 0.03 * i + 0.07 * math.sin(ph + 2.1 + 1.3 * i)
        colb = BLUE if i % 2 == 0 else CYAN
        c = (xa, _edge_y(bot, xa) + 0.05)
        d = (xb, _edge_y(bot, xb) + 0.05)
        apb = (mx - 0.13, _edge_y(bot, mx) - hb)
        T(c, apb, d, colb, 3)
        if i in (1, 2):
            S(apb, (xb, _edge_y(bot, xb) + 0.01), 0.024, GILL, 4)

    # ---- trailing arms and tentacles : 4 x (3 seam + 1 seam + 1 tri) -----
    arms = [
        ([(-0.62, 0.18), (-0.88, 0.40), (-1.04, 0.64), (-0.96, 0.88)], -1.6, 0.0),
        ([(-0.74, 0.08), (-0.98, 0.16), (-1.18, 0.10), (-1.26, -0.06)], 1.6, 1.3),
        ([(-0.74, -0.10), (-0.96, -0.20), (-1.12, -0.36), (-1.14, -0.56)], 1.6, 2.6),
        ([(-0.62, -0.24), (-0.90, -0.44), (-1.08, -0.60), (-1.02, -0.84)], 1.6, 3.9),
    ]
    widths = (0.12, 0.085, 0.055)
    cols = (PURPLE, VIOLET, LAVENDER)
    for pts, curl, off in arms:
        f.s.limb(1 if off < 2 else -1)
        sa = math.sin(s * 1.9 + off)
        sb = math.cos(s * 1.1 + off)
        p = [
            pts[0],
            (pts[1][0], pts[1][1] + 0.04 * sa),
            (pts[2][0] + 0.02 * sb, pts[2][1] + 0.06 * sa),
            (pts[3][0] + 0.03 * sb, pts[3][1] + 0.07 * sa),
        ]
        for j in range(3):
            S(p[j], p[j + 1], widths[j], cols[j], 4)
        dx = p[3][0] - p[2][0]
        dy = p[3][1] - p[2][1]
        dl = math.hypot(dx, dy) or 1.0
        dx /= dl
        dy /= dl
        nx, ny = -dy, dx
        # ivory barb thrusting outward
        T(
            (p[3][0] + nx * 0.04, p[3][1] + ny * 0.04),
            (p[3][0] - nx * 0.04, p[3][1] - ny * 0.04),
            (p[3][0] + dx * 0.11, p[3][1] + dy * 0.11),
            IVORY,
            5,
        )
        # curled hook back toward the body
        cc = math.cos(curl)
        cs = math.sin(curl)
        ux = dx * cc - dy * cs
        uy = dx * cs + dy * cc
        S(p[3], (p[3][0] + ux * 0.13, p[3][1] + uy * 0.13), 0.035, IVORY, 5)

    f.s.limb()
    # ---- head (convex fan) + cheek marking : 4 tri ------------------------
    hp = [(-0.35, 0.30), (-0.70, 0.24), (-0.80, 0.02), (-0.70, -0.26), (-0.35, -0.36)]
    for i in range(1, 4):
        T(hp[0], hp[i], hp[i + 1], PURPLE, 6)
    T((-0.74, -0.06), (-0.40, -0.03), (-0.52, -0.16), INDIGO, 7)

    # ---- mantle body : 12 tri + 2 tip tri ---------------------------------
    for i in range(3):
        T(spine[i], spine[i + 1], top[i + 1], LAVENDER, 7)
        T(spine[i], top[i + 1], top[i], LAVENDER, 7)
        T(spine[i], bot[i + 1], spine[i + 1], VIOLET, 7)
        T(spine[i], bot[i], bot[i + 1], VIOLET, 7)
    T(top[3], tip, spine[3], LAVENDER, 7)
    T(spine[3], tip, bot[3], VIOLET, 7)

    # ---- indigo woodblock streaks : 4 tri ---------------------------------
    T((0.00, 0.40), (0.12, 0.31), (-0.20, 0.22), INDIGO, 8)
    T((0.36, 0.39), (0.47, 0.28), (0.14, 0.20), INDIGO, 8)
    T((0.68, 0.29), (0.76, 0.18), (0.50, 0.12), INDIGO, 8)
    T((0.22, -0.31), (0.36, -0.22), (0.02, -0.16), INDIGO, 8)

    # ---- luminous gills : 3 seam ------------------------------------------
    S((-0.32, -0.05), (-0.26, -0.28), 0.035, GILL, 9)
    S((-0.24, -0.03), (-0.18, -0.27), 0.035, GILL, 9)
    S((-0.16, -0.01), (-0.10, -0.25), 0.035, GILL, 9)

    # ---- hood over the eye : 1 tri ----------------------------------------
    by = 0.12 + 0.04 * s3
    T((-0.30, 0.46), (-0.66, 0.32), (-0.26, by), LAVENDER, 9)

    # ---- ribbon highlights + ivory leading edge : 3 seam -----------------
    S((-0.30, 0.38), (0.10, 0.44), 0.04, PALE, 10)
    S((0.10, 0.44), (0.50, 0.37), 0.04, PALE, 10)
    S((0.72, 0.31), (1.09, 0.04), 0.035, IVORY, 10)

    # ---- expressive eye : 6 tri + 1 seam ----------------------------------
    T((-0.66, 0.12), (-0.50, 0.22), (-0.34, 0.12), PALE, 10)
    T((-0.66, 0.12), (-0.34, 0.12), (-0.50, 0.02), PALE, 10)
    ex = 0.025 * s4
    T((-0.58 + ex, 0.12), (-0.50 + ex, 0.19), (-0.42 + ex, 0.12), ORANGE, 11)
    T((-0.58 + ex, 0.12), (-0.42 + ex, 0.12), (-0.50 + ex, 0.05), ORANGE, 11)
    T((-0.56 + ex, 0.15), (-0.44 + ex, 0.15), (-0.50 + ex, 0.08), PUPIL, 12)
    T((-0.47 + ex, 0.17), (-0.44 + ex, 0.18), (-0.45 + ex, 0.155), IVORY, 12, hd=True)
    S((-0.68, 0.31), (-0.28, by + 0.01), 0.045, INDIGO, 12)
