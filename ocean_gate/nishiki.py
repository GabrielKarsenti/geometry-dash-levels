"""Nishiki: a slim, asymmetrical malachite hull hung beneath the landing.

A gilt-edged lacquer deck fills the whole sill; below it an upturned boat
hull sweeps from a square stern down to a deep keel and back up into a
raised bow. The upper hull is malachite lacquer carrying a small cluster of
gold-foil seigaiha scales, the lower hull is vermilion wood with plank seams,
ribs and bronze pegs. Ivory ribbons catch the light along the upper rim.

All geometry is expressed as depth t >= 0 below the sill and mapped through
y = -s * t, so the same drawing serves floors (s=1) and ceilings (s=-1).
"""

import itertools
import math

from vectors import gem, tri

INK = "0b1f24"
TEAL = "0e5a4f"
TEAL_MID = "17806b"
SHEEN = "3fb89a"
GOLD = "e8b04a"
PALE = "ffd77a"
BRONZE = "b8862f"
VERM = "c2381f"
VERM_HI = "e2583a"
SEAM = "7a1f16"
IVORY = "fff3dc"
IVORY2 = "f6e6c0"


def panel(p, w, d, s, b, seed):
    metal = p.lights["metal"]
    base_seed = int(seed)
    beat = round(b * 977)

    def jit(k):
        return ((base_seed * 7919 + k * 104729 + beat) % 997) / 997.0

    def Y(t):
        return -s * t

    half = w * 0.5
    E = 0.6  # inset of every hull vertex from the panel box
    hx = half - E
    dirn = 1 if jit(1) < 0.5 else -1  # which end carries the raised bow

    def X(u):
        return dirn * u * hx

    T0 = 1.9 + 0.035 * d  # deck thickness (landing fill)
    Tt = T0 - 0.3  # hull top, tucked under the deck
    D = d - 0.6  # deepest keel point
    span = D - Tt

    # Convex keel profile: square stern (u=-1) to raised bow (u=+1).
    U = [-1.0, -0.70, -0.25 + 0.12 * (jit(2) - 0.5), 0.25 + 0.08 * (jit(3) - 0.5), 0.66, 1.0]
    F = [0.48 + 0.08 * jit(4), 0.90, 1.0, 0.86, 0.50, 0.0]

    def fu(u):
        if u <= U[0]:
            return F[0]
        for i in range(5):
            if u <= U[i + 1]:
                k = (u - U[i]) / (U[i + 1] - U[i])
                return F[i] + (F[i + 1] - F[i]) * k
        return F[5]

    def twx(x):
        return Tt + 0.6 * fu(x / (dirn * hx)) * span

    # ---------------------------------------------------------------- hull
    TL = (X(-1.0), Y(Tt))
    B = [(X(U[i]), Y(Tt + F[i] * span)) for i in range(6)]
    W = [(X(U[i]), Y(Tt + 0.6 * F[i] * span)) for i in range(6)]

    # Vermilion wood: the full silhouette (convex fan from the stern top).
    for i in range(5):
        tri(p, TL, B[i], B[i + 1], VERM, 0, bleed=0.12)
    # Warm gloss just under the waterline.
    hi = [(X(U[i]), Y(Tt + 0.6 * F[i] * span + 0.55)) for i in range(5)]
    for i in range(4):
        p.line(hi[i][0], hi[i][1], hi[i + 1][0], hi[i + 1][1], 0.4, VERM_HI, 1)
    # Plank seam converging into the bow.
    V = [(X(U[i]), Y(Tt + 0.8 * F[i] * span)) for i in range(6)]
    for i in range(5):
        p.line(V[i][0], V[i][1], V[i + 1][0], V[i + 1][1], 0.35, SEAM, 2)
    # Ribs and bronze pegs where they cross the seam.
    n_r = max(2, int(w / 26))
    for i in range(n_r):
        u = -0.82 + (i + 0.5) * 1.4 / n_r + 0.06 * (jit(10 + i) - 0.5)
        f = fu(u)
        top = Tt + 0.6 * f * span + 0.35
        bot = Tt + f * span - 0.55
        if bot - top < 1.0:
            continue
        x = X(u)
        p.line(x, Y(top), x, Y(bot), 0.38, SEAM, 1)
        p.rect(x, Y(Tt + 0.8 * f * span), 0.75, 0.75, BRONZE, 3)

    # Malachite lacquer upper hull.
    for i in range(5):
        tri(p, TL, W[i], W[i + 1], TEAL, 4, bleed=0.12)
    uc = 0.6 * U[2] + 0.4 * U[3]
    xc = X(uc)
    gem(p, xc, Y(T0 + 1.0), 0.42 * w, 1.1, TEAL_MID, 5)

    # Dark lacquer keel line (stern edge + bottom) and gold waterline.
    keel = [TL] + B
    for i in range(6):
        p.line(keel[i][0], keel[i][1], keel[i + 1][0], keel[i + 1][1], 0.7, INK, 6)
    for i in range(5):
        p.line(W[i][0], W[i][1], W[i + 1][0], W[i + 1][1], 0.55, metal, 7)

    # ------------------------------------------------------------ seigaiha
    big = w >= 100
    if big:
        fracs, segs, widths, cols = (1.0, 0.66, 0.36), (5, 4, 3), (0.55, 0.45, 0.4), (GOLD, metal, PALE)
    else:
        fracs, segs, widths, cols = (1.0, 0.52), (5, 3), (0.55, 0.42), (GOLD, PALE)
    n_f = 3 if big else 2
    avail = Tt + 0.6 * span - 0.5 - (T0 + 0.45)
    r0 = min(avail / 1.6, 0.068 * w, 7.2)

    def arc(cx, tb0, rad, n, lw, col, z, occ):
        pts = [
            (cx + rad * math.cos(math.pi * k / n), tb0 - rad * math.sin(math.pi * k / n))
            for k in range(n + 1)
        ]
        for (x1, t1), (x2, t2) in itertools.pairwise(pts):
            mx, mt = (x1 + x2) * 0.5, (t1 + t2) * 0.5
            if any(math.hypot(mx - fx, mt - ft) < fr + 0.35 and mt < ft + 0.2 for fx, ft, fr in occ):
                continue
            p.line(x1, Y(t1), x2, Y(t2), lw, col, z)

    fronts = []
    if r0 >= 1.4:
        for j in range(n_f):
            cx = xc + (j - (n_f - 1) * 0.5) * 2 * r0
            tbase = min(twx(cx - r0), twx(cx), twx(cx + r0)) - 0.5
            rr = min(r0, tbase - T0 - 0.5)
            if rr < 1.4 or abs(cx) + rr > hx - 1.0:
                continue
            fronts.append((cx, tbase, rr))
    for cx, tbase, rr in fronts:
        for k in range(len(fracs)):
            arc(cx, tbase, rr * fracs[k], segs[k], widths[k], cols[k], 10 + k, ())
    # Second row, raised and half hidden behind the first.
    back_arcs = 2 if big else 1
    for (ax, at, ar), (bx, bt, br) in itertools.pairwise(fronts):
        cx = (ax + bx) * 0.5
        tbase = min(at, bt) - 0.5 * r0
        rr = min(r0, tbase - T0 - 0.5)
        if rr < 1.2:
            continue
        for k in range(back_arcs):
            arc(cx, tbase, rr * fracs[k], segs[k], widths[k], cols[k], 8 + k, fronts)

    # ---------------------------------------------------------------- deck
    p.rect(0, Y(T0 * 0.5 + 0.01), w - 0.04, T0 - 0.02, INK, 13)
    p.rect(0, Y(0.3 + (T0 - 0.8) * 0.5), w - 1.0, T0 - 0.8, TEAL_MID, 14)
    gem(p, dirn * 0.06 * w, Y(0.3 + (T0 - 0.8) * 0.5), 0.82 * w, (T0 - 0.8) * 0.7, SHEEN, 15)
    n_t = max(2, int(w / 26))
    for i in range(n_t):
        u = -1 + (i + 0.5 + 0.25 * (jit(30 + i) - 0.5)) * 2 / n_t
        x = u * (half - 2.2)
        p.line(x, Y(0.62), x, Y(T0 - 0.62), 0.32, INK, 16)
        p.rect(x + (0.85 if i % 2 else -0.85), Y(T0 * 0.5 - 0.1), 0.62, 0.62, metal, 17)
    p.rect(0, Y(T0 - 0.25), w - 1.0, 0.4, metal, 17)

    # ------------------------------------------------------------- accents
    tb0 = Tt + F[0] * span
    p.rect(-dirn * (half - 1.15), Y((T0 + tb0 - 0.6) * 0.5), 0.7, tb0 - 0.6 - T0, metal, 18)
    p.rect(X(U[2]), Y(D - 0.9), 3.0, 0.9, BRONZE, 18)
    p.line(X(0.30), Y(T0 - 0.7), X(0.86), Y(T0 - 0.7), 0.28, IVORY2, 19)
    gem(p, -dirn * 0.12 * w, Y(0.75), 0.5 * w, 0.7, IVORY, 20)
    gem(p, dirn * 0.27 * w, Y(0.6), 0.3 * w, 0.42, IVORY2, 21)
