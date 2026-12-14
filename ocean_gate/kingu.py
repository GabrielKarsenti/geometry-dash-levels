"""Kingu: a red-gold koi arcing in a C, lacquered inside the dark hull.

carve(s, d, c, tip) replaces the coating after shade(s, d, c) has laid the
bare ink field. The fish is seen from above, as in a koi pond painting:
local +y is the raised golden snout (the player direction), local -y the
serrated fan tail. The body bows to one side in a C; its convex flank takes
the light (vermilion, gold rim) and its concave flank sits in garnet shade.

Layers, bottom to top:
  z2  flowing pectoral and pelvic fins, serrated fan tail (under the body)
  z3  vermilion body ribbon, gilded head, fin and tail rims, tail rays
  z4  garnet fluting along the shaded flank, fin rays
  z5  checked scale rows (gold / vermilion), red tancho cap on the head
  z6  dorsal ridge, gill crescent, barbels
  z7  gold rim along the lit flank
  z8  cream snout rim, eyes
  z9  pupils and the dynamic `tip` light on the snout

The serial mirrors the bow, sets its depth, the fin sweep and the checker
phase, so neighbouring koi never repeat exactly.
"""

import itertools
import math

from .garnet import _Sheet

# Shared palette.
INK = "1a0b14"  # near-black pupil
GARNET = "5c1022"  # deep shadow lines
DEEP = "a01d27"  # shaded flank fluting
VERM = "e8391d"  # vermilion body
VERMB = "ff5a2c"  # bright vermilion scales and fins
OCHRE = "cf8a22"  # shaded gold
GOLD = "ffbf3f"  # gold scales and rim
GILT = "ffe07a"  # bright gilt fin edges
CREAM = "fff3d2"  # snout rim, eye, rays


def undertow(f, a, t, u, k, tip, mark):
    """Two red combs of surf sweep behind the fish in opposite directions."""
    from vectors import bezier

    def p(x, y):
        return x * a * k, y * (t if y >= 0 else u)

    base = p(-0.03, -0.32)
    for d in (-1, 1):
        f.tri(p(d, 0.39), p(d, -0.44), base, GARNET if d < 0 else DEEP, 1)
        f.tri(p(d, 0.39), p(0, 0.97), base, GARNET if d < 0 else INK, 1)
        f.tri(p(d, -0.44), p(0, -0.98), base, DEEP, 1)
        # The luminous tip of each wave bends back into its own shadow.
        off = 0 if d < 0 else -0.28
        x = 0.54 + 0.07 * (mark % 3)
        knots = bezier(
            p(-0.02 * d, -0.68), p(1.35 * d, -0.19), p(1.06 * d, 0.83 + off), p(0.58 * d, 0.52 + off), 7
        )
        forks = bezier(
            knots[-1], p(0.4 * d, 0.39 + off), p(0.59 * d, 0.13 + off), p(0.68 * d, 0.30 + off), 4
        )
        knots += forks[1:]
        pivot = p(x * d, 0.09 + off)
        for i, (r, q) in enumerate(itertools.pairwise(knots)):
            f.tri(pivot, r, q, DEEP if i < 5 else GARNET, 1)
            f.seam(
                r,
                q,
                a * (0.068 if 4 <= i <= 7 else 0.045),
                tip if i == 6 else GILT if i > 3 else VERMB,
                2,
            )
        for idx in (1, 3, 5):
            r, q = knots[idx], knots[idx + 1]
            first = (0.38 * pivot[0] + 0.62 * r[0], 0.38 * pivot[1] + 0.62 * r[1])
            last = (0.16 * pivot[0] + 0.84 * q[0], 0.16 * pivot[1] + 0.84 * q[1])
            f.seam(first, last, a * 0.034, GOLD, 2, True)
        f.seam(p(0.7 * d, -0.525), p(0.12 * d, -0.91), a * 0.045, VERMB, 2)
        f.tri(p(0.88 * d, 0.12), p(0.95 * d, -0.041), p(0.71 * d, -0.28), GOLD, 2, True)


def carve(s, d, c, tip):
    a, t, u = d.width, d.top, d.foot
    serial = int(c.serial)
    full = a >= 20

    f = _Sheet(s, d, 1, relief=True)

    k = 1 if serial % 2 == 0 else -1  # side the body bows toward
    undertow(f, a, t, u, k, tip, serial)
    bow = 0.252 + 0.03 * ((serial // 2) % 3)
    sweep = 0.04 * ((serial // 3) % 3)
    ph = (serial // 5) % 2
    lw = min(2.0, 0.06 * a)

    def Y(v):
        return v * t if v >= 0 else v * u

    def mix(p, q, m):
        return (p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m)

    def off(p, v, m):
        return (p[0] + v[0] * m, p[1] + v[1] * m)

    def unit(x, y):
        n = math.hypot(x, y) or 1.0
        return (x / n, y / n)

    def P(sv):
        # Spine: head near the top, bowed flank, peduncle low.
        return (k * bow * (math.sin(math.pi * sv) - 0.25) * a, Y(0.6 - 1.217 * sv))

    def frame(sv):
        p0, p1 = P(sv - 0.02), P(sv + 0.02)
        tg = unit(p1[0] - p0[0], p1[1] - p0[1])  # toward the tail
        n = (-tg[1] * k, tg[0] * k)  # toward the lit, convex flank
        return P(sv), tg, n

    def hw(sv):
        cs = max(0.0, math.cos(min(1.0, sv) * math.pi / 2))
        return a * (0.094 + 0.366 * cs**0.85)

    # Body stations.
    N = 6
    Ps, Ls, Rs = [], [], []
    for j in range(N + 1):
        sv = j / N
        p, tg, n = frame(sv)
        h = hw(sv)
        Ps.append(p)
        Rs.append(off(p, n, h))
        Ls.append(off(p, n, -h))
    _, _, n0 = frame(0.0)
    P0, R0, L0 = Ps[0], Rs[0], Ls[0]

    # ---- z2: fins and tail, tucked under the body ----
    for sg in (1, -1):
        p, tg, n = frame(0.10)
        ns = (n[0] * sg, n[1] * sg)
        B1 = off(p, ns, hw(0.10) * 0.75)
        pb, _, nb = frame(0.26)
        B2 = off(pb, (nb[0] * sg, nb[1] * sg), hw(0.26) * 0.75)
        s.limb(sg, root=mix(B1, B2, 0.52))
        O1 = off(off(B1, ns, 0.40 * a), tg, 0.02 * a)
        O2 = off(off(B1, ns, 0.44 * a), tg, (0.20 + sweep) * a)
        O3 = off(off(B1, ns, 0.26 * a), tg, (0.36 + sweep) * a)
        cols = (GILT, GOLD, VERMB) if sg > 0 else (GOLD, OCHRE, VERM)
        f.tri(B1, O1, O2, cols[0], 2)
        f.tri(B1, O2, O3, cols[1], 2)
        f.tri(B1, O3, B2, cols[2], 2)
        f.seam(O1, O2, lw * 0.6, GILT if sg > 0 else GOLD, 3)
        if full:
            f.seam(
                mix(B1, O2, 0.35), mix(B1, O2, 0.92), lw * 0.35, CREAM if sg > 0 else GILT, 4, hd=True
            )

        s.limb()
        # Small pelvic fin further back.
        p, tg, n = frame(0.58)
        ns = (n[0] * sg, n[1] * sg)
        pb = off(p, ns, hw(0.58) * 0.7)
        f.tri(
            pb,
            off(off(pb, ns, 0.20 * a), tg, 0.10 * a),
            off(off(pb, ns, 0.04 * a), tg, 0.20 * a),
            VERMB if sg > 0 else OCHRE,
            2,
        )

    s.limb("tail", root=P(0.92))
    # Serrated fan tail: long and short tips alternate, notch at the fork.
    P6, tg6, _ = frame(1.0)
    A = P(0.92)
    td = unit(tg6[0], tg6[1] - 1.0)
    tn = (-td[1] * k, td[0] * k)
    E = []
    for i in range(7):
        th = -1.05 + 0.35 * i
        ln = 1.0 if i % 2 == 0 else 0.66
        E.append(off(off(P6, td, math.cos(th) * 0.38 * u * ln), tn, math.sin(th) * 0.48 * a * ln))
    for i in range(6):
        f.tri(A, E[i], E[i + 1], VERMB if (i + ph) % 2 == 0 else GOLD, 2)
    f.seam(E[0], E[1], lw * 0.6, GILT, 3)
    f.seam(E[6], E[5], lw * 0.6, GILT, 3)
    if full:
        for i in (1, 3, 5):
            f.seam(mix(P6, E[i], 0.30), mix(P6, E[i], 0.95), lw * 0.4, GARNET, 3, hd=True)

    s.limb()
    # ---- z3: vermilion body ribbon and gilded head ----
    for j in range(N):
        f.tri(Ls[j], Rs[j], Rs[j + 1], VERM, 3)
        f.tri(Ls[j], Rs[j + 1], Ls[j + 1], VERM, 3)

    T = (-k * 0.05 * a, 0.97 * t)
    hx = unit(T[0] - P0[0], T[1] - P0[1])  # head axis, toward the snout
    Hm = mix(T, P0, 0.45)
    Ho = off(Hm, n0, 0.33 * a)
    Hi = off(Hm, n0, -0.33 * a)
    f.tri(T, Ho, P0, GOLD, 3)
    f.tri(Ho, R0, P0, GOLD, 3)
    f.tri(T, P0, Hi, OCHRE, 3)
    f.tri(Hi, P0, L0, OCHRE, 3)

    # ---- z4: garnet fluting along the shaded flank ----
    for j in range(N - 1):
        I = mix(mix(Ls[j], Ls[j + 1], 0.5), mix(Ps[j], Ps[j + 1], 0.5), 0.55)
        f.tri(Ls[j], Ls[j + 1], I, DEEP, 4)

    # ---- z5: checked scale rows and the tancho cap ----
    for j in range(N - 1):
        par = (j + ph) % 2
        f.tri(
            mix(Ps[j], Rs[j], 0.10),
            mix(Ps[j], Rs[j], 0.86),
            mix(Ps[j + 1], Rs[j + 1], 0.48),
            CREAM if par == 0 else GARNET,
            5,
        )
        f.tri(
            mix(Ps[j], Ls[j], 0.10),
            mix(Ps[j], Ls[j], 0.86),
            mix(Ps[j + 1], Ls[j + 1], 0.48),
            GARNET if par == 0 else GILT,
            5,
        )
    Ct, Cb = mix(T, P0, 0.30), mix(T, P0, 0.92)
    f.tri(Ct, mix(Ho, P0, 0.40), Cb, VERMB, 5)
    f.tri(Ct, Cb, mix(Hi, P0, 0.40), VERM, 5)

    # ---- z6: dorsal ridge, gill crescent, barbels ----
    if full:
        for j in (1, 2):
            f.seam(Ps[j], Ps[j + 1], lw * 0.6, GARNET, 6, hd=True)
    G = off(P0, hx, 0.07 * a)
    f.seam(mix(P0, L0, 0.85), G, lw * 0.7, GARNET, 6)
    f.seam(G, mix(P0, R0, 0.85), lw * 0.7, GARNET, 6)
    if full:
        for sg, H in ((1, Ho), (-1, Hi)):
            b0 = mix(T, H, 0.25)
            f.seam(b0, off(off(b0, n0, sg * 0.12 * a), hx, -0.14 * a), lw * 0.35, GILT, 6, hd=True)

    # ---- z7: gold rim along the lit flank ----
    f.seam(Ho, R0, lw * 0.9, GOLD, 7)
    for j in range(N):
        f.seam(Rs[j], Rs[j + 1], lw * (1.0 - 0.08 * j), GOLD, 7)

    # A dark shadow separates the silver flank of the fish from the
    # vermilion sea beneath. The tail and the gills remain open.
    for j in range(N):
        f.seam(Ls[j], Ls[j + 1], lw * 1.37, INK, 7)
        f.seam(Rs[j], Rs[j + 1], lw * 1.55, GARNET, 6)
        f.seam(Rs[j], Rs[j + 1], lw * 0.85, CREAM, 8)
    f.seam(Hi, L0, lw * 0.95, INK, 7)
    for j in range(1, 4):
        f.seam(mix(Ps[j], Ls[j], 0.69), mix(Ps[j + 1], Ls[j + 1], 0.32), lw * 0.56, GILT, 9, True)
    # ---- z8-9: cream snout rim, eyes, tip light ----
    f.seam(mix(T, Ho, 0.06), mix(T, Ho, 0.85), lw * 0.6, CREAM, 8)
    for sg in (1, -1):
        ns = (n0[0] * sg, n0[1] * sg)
        e = off(mix(T, P0, 0.40), ns, 0.22 * a)
        f.seam(off(e, hx, 0.064 * a), off(e, hx, -0.072 * a), a * 0.278, INK, 8)
        f.seam(off(e, hx, 0.031 * a), off(e, hx, -0.061 * a), a * 0.136, CREAM, 9)
        f.tri(
            off(e, hx, 0.10 * a),
            off(off(e, hx, -0.06 * a), ns, -0.03 * a),
            off(off(e, ns, 0.08 * a), hx, -0.02 * a),
            CREAM,
            8,
        )
        f.tri(
            off(off(e, hx, 0.045 * a), ns, 0.02 * a),
            off(e, hx, -0.02 * a),
            off(e, ns, 0.055 * a),
            INK,
            10,
        )
    f.tri(T, mix(T, Ho, 0.30), mix(T, Hi, 0.30), tip, 9)
