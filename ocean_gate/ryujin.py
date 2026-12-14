"""Ryujin: a snarling sea-dragon head, carved frontal in layered lacquer.

carve(s, d, c, tip) has the same profile as the other reef carvings and is
drawn directly after shade(s, d, c), so the bare ink field is already down.

The form (local +Y points toward the player, the horns lead):
- a fluted deep-garnet ground, inset so a dark band frames it, ringed by a
  gold lacquer rim with a cream filet on the leading edges;
- flame-tufted mane plates flaring from the temples;
- a vermilion head fanned from the brow, lit on one side;
- gold antlers sweeping up from the crown, each with an outer and an inner
  tine;
- long flowing gold eyebrows in an angry V over glaring gilt slit eyes;
- a bright snout ridge, flared nostrils, an open ink snarl with two ivory
  fangs, a tongue and small lower fangs, and a flame beard below;
- curling gold cloud-wave whiskers with a breaking crest on either side.

All coordinates scale with d.width / d.top / d.foot, and _Sheet clips every
vertex into the drawn field. c.serial picks the lit side and nudges the
brows, whiskers, horns and beard. No randomness. Eyes and rim are non-hd.
"""

import math

from .garnet import _Sheet

# Small shared palette: ink, garnet shadow, lacquer reds, golds, cream.
PALETTE = (
    "1a0911",  # 0 ink line
    "3e0a18",  # 1 deep garnet
    "6c1224",  # 2 garnet
    "a81c22",  # 3 lacquer red
    "e23a1e",  # 4 vermilion
    "f04420",  # 5 vermilion (hot)
    "ff6233",  # 6 vermilion highlight
    "b8741c",  # 7 dark gold
    "f5b23a",  # 8 gold
    "ffd96a",  # 9 gilt
    "fff4d6",  # 10 cream
    "f7e6bd",  # 11 ivory (fangs)
)


def _hull(pts):
    """Convex hull, counterclockwise (monotone chain)."""
    pts = sorted({(round(x, 6), round(y, 6)) for x, y in pts})
    if len(pts) < 3:
        return pts

    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])

    low, up = [], []
    for p in pts:
        while len(low) >= 2 and cross(low[-2], low[-1], p) <= 0:
            low.pop()
        low.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return low[:-1] + up[:-1]


def _outline(d):
    """The corners of the ink field laid down by shade (same trace as garnet)."""
    a, t, u, hi, lo = d.width, d.top, d.foot, d.high, d.low
    if hi + lo < 0.001:
        m = (t - u) / 2
        return _hull([(0, t), (-a, m), (0, -u), (a, m)])
    pts = [(-a, hi), (a, hi)]
    if t - hi > 0.09:
        pts.append((0, t))
    if abs(u - lo) < 0.001:
        e = math.sqrt(2.0) * u - a
        g = (math.sqrt(2.0) - 1.0) * u
        pts += [(-a, -e), (a, -e), (-g, -u), (g, -u)]
    else:
        pts += [(-a, -lo), (a, -lo)]
        if u - lo > 0.09:
            pts.append((0, -u))
    return _hull(pts)


def carve(s, d, c, tip):
    f = _Sheet(s, d, 1, relief=True)
    a, t, u = d.width, d.top, d.foot
    beat = float(getattr(c, "beat", 0) or 0)
    j = int(getattr(c, "serial", 0) or 0)
    hot = 112 < beat < 129 or 145.9 < beat < 159 or 168 < beat

    # Deterministic per-hazard variation from the serial number.
    h = (j * 2654435761 + 97) % 4294967296
    v1 = (h % 251) / 250.0 - 0.5
    v2 = ((h // 251) % 241) / 240.0 - 0.5
    sun = 1 if (h >> 5) & 1 else -1

    P = PALETTE
    INK, GARN_D, GARN, RED = P[0], P[1], P[2], P[3]
    VERM = P[5] if hot else P[4]
    VHI = P[6]
    GOLD_D, GOLD, GILT, CREAM, IVORY = P[7], P[8], P[9], P[10], P[11]

    sw = 0.055 * min(a, 0.5 * (t + u))  # stroke unit

    def L(x, y):
        # x in half-widths, y in top heights above / foot depths below.
        return (x * a, y * t if y >= 0 else y * u)

    def T(p, q, r, col, z, hd=False):
        f.tri(L(*p), L(*q), L(*r), col, z, hd=hd)

    def S(p, q, k, col, z, hd=False):
        f.seam(L(*p), L(*q), k * sw, col, z, hd=hd)

    # --- Ground (z2) and rim (z10/z11), following the field outline. ---
    ox, oy = getattr(f, "o", (0.0, 0.0))
    ring = _outline(d)
    n = len(ring)
    ys = [p[1] for p in ring] or [0.0]
    ytop = max(ys)
    span = 0.6 * (t + u)
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]
        pi = (ox + 0.86 * (p[0] - ox), oy + 0.86 * (p[1] - oy))
        qi = (ox + 0.86 * (q[0] - ox), oy + 0.86 * (q[1] - oy))
        f.tri((ox, oy), pi, qi, GARN if p[1] + q[1] > 0 else GARN_D, 2)
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]
        f.seam(p, q, 0.95 * sw, GOLD, 10)
        hi_p, lo_p = max(p[1], q[1]), min(p[1], q[1])
        if hi_p >= ytop - 1e-6 and ytop - lo_p < span:
            f.seam(p, q, 0.36 * sw, CREAM, 11)

    # --- Mane flames (z3) flaring behind the temples and cheeks. ---
    for k in (1, -1):
        lit = k == sun
        T((k * 0.40, 0.30), (k * 0.54, 0.02), (k * 0.92, 0.24 + 0.03 * v1), RED if lit else GARN, 3)
        T((k * 0.54, 0.06), (k * 0.42, -0.34), (k * 0.86, -0.30), GARN if lit else GARN_D, 3)

    # --- Head (z4): lacquer planes fanned from the brow centre. ---
    C, H0, HC = (0.0, 0.0), (0.0, 0.46), (0.0, -0.62)
    for k in (1, -1):
        lit = k == sun
        HT, HK, HJ = (k * 0.42, 0.26), (k * 0.58, -0.04), (k * 0.40, -0.40)
        T(C, H0, HT, VHI if lit else VERM, 4)
        T(C, HT, HK, VERM if lit else RED, 4)
        T(C, HK, HJ, RED if lit else GARN, 4)
        T(C, HJ, HC, GARN if lit else GARN_D, 4)

    # --- Snout, nostrils and flame beard (z5/z6). ---
    T((0.0, 0.26), (-0.10, -0.08), (0.10, -0.08), VHI, 5)
    for k in (1, -1):
        lit = k == sun
        T((k * 0.04, -0.04), (k * 0.26, -0.04), (k * 0.16, -0.20), VERM if lit else RED, 5)
        T((k * 0.11, -0.09), (k * 0.21, -0.08), (k * 0.15, -0.15), INK, 6)
        T((k * 0.14, -0.46), (k * 0.34, -0.38), (k * 0.24, -0.78), VERM if lit else RED, 5)
    T((-0.12, -0.48), (0.12, -0.48), (0.04 * v1, -0.90), RED, 5)
    S((0.0, 0.22), (0.0, 0.0), 0.40, tip, 6, hd=True)

    # --- Snarling mouth (z6-z9): ink maw, tongue, ivory fangs, gold lip. ---
    T((-0.36, -0.20), (0.36, -0.20), (0.0, -0.54), INK, 6)
    T((-0.08, -0.40), (0.10, -0.34), (0.02, -0.50), VHI, 7)
    for k in (1, -1):
        T((k * 0.08, -0.20), (k * 0.19, -0.20), (k * 0.13, -0.48), IVORY, 7)
        T((k * 0.05, -0.45), (k * 0.11, -0.43), (k * 0.07, -0.34), CREAM, 7, hd=True)
        S((k * 0.02, -0.20), (k * 0.38, -0.16), 0.55, GOLD, 9)

    # --- Antler horns (z6/z7/z9) sweeping up toward the player. ---
    for k in (1, -1):
        lit = k == sun
        tipx = 0.36 + 0.03 * v2
        T((k * 0.08, 0.40), (k * 0.22, 0.36), (k * tipx, 0.82), GOLD if lit else GOLD_D, 6)
        T((k * 0.22, 0.50), (k * 0.27, 0.60), (k * 0.56, 0.60 + 0.03 * v2), GOLD, 7)
        T((k * 0.25, 0.66), (k * 0.30, 0.70), (k * 0.16, 0.90), GOLD_D if lit else GOLD, 7)
        S((k * 0.14, 0.42), (k * (tipx - 0.03), 0.78), 0.40, tip if lit else GILT, 9, hd=True)

    # --- Glaring eyes (z6-z8), never hd. ---
    for k in (1, -1):
        T((k * 0.08, 0.17), (k * 0.42, 0.26), (k * 0.34, 0.02), INK, 6)
        T((k * 0.13, 0.15), (k * 0.38, 0.23), (k * 0.31, 0.06), GILT, 7)
        T((k * 0.24, 0.19), (k * 0.28, 0.08), (k * 0.21, 0.10), INK, 8)

    # --- Long flowing gold eyebrows (z8/z9) in an angry V. ---
    for k in (1, -1):
        tail = (k * 0.76, 0.12 + 0.04 * v1)
        T((k * 0.04, 0.18), (k * 0.40, 0.42), (k * 0.32, 0.22), GOLD, 8)
        T((k * 0.32, 0.22), (k * 0.40, 0.42), tail, GOLD_D, 8)
        S((k * 0.08, 0.21), (k * 0.39, 0.40), 0.42, CREAM, 9)
        S((k * 0.42, 0.40), (k * 0.72, 0.15 + 0.04 * v1), 0.34, GILT, 9, hd=True)

    # --- Curling cloud-wave whiskers (z7/z8) at the sides. ---
    for k in (1, -1):
        p0, p1 = (k * 0.24, -0.10), (k * 0.50, -0.20)
        p2, p3 = (k * 0.72, -0.10 + 0.04 * v2), (k * 0.66, 0.06)
        T((k * 0.48, -0.24), (k * 0.62, -0.22), (k * 0.80, -0.36), CREAM, 7)
        S(p0, p1, 0.70, GOLD, 8)
        S(p1, p2, 0.58, GOLD, 8)
        S(p2, p3, 0.44, GILT, 8)
