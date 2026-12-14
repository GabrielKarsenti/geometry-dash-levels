"""Itomaki: a juvenile ink-blue manta stooping on the player like a falcon.

carve(s, d, c, tip) draws over the bare navy ink field. Local +y is the
direction of attack: the head leads at the apex with two forward ivory
cephalic hooks, the pointed wings sweep back into a racing V at full span,
the tail trails down the axis and curls off to one side.

The offspring of the masked guardian: the same ink-indigo wings and dusk
purple shadow, a woodblock wave line along the wing, gilt hairlines and a
streaky brass belly. Here the wing edges burn hot apricot and white.

Asymmetry: c.serial chooses which side faces the light (via f.sun), how
far the lit wing is raised in the bank, how many teeth the trailing edge
carries and which way the tail curls. No randomness.
"""

import math

from .akagani import _halfw
from .garnet import _Sheet

# Palette: 13 colours plus the animated `tip`.
INK = "0a0f24"  # indigo-black contours, sockets, mouth
CORE = "121937"  # blue-black ground and body core
DUSK = "2a2350"  # guardian purple in the shadow under the wings
NAVY = "304c98"  # dark ink-blue wing
INDIGO = "417cc9"  # lit ink-blue wing
SLATE = "75d6ee"  # lit leading plane
WAVE = "fdf1cb"  # woodblock wave line
APRICOT = "ff9248"  # hot live wing edge
WHITE = "fff5e4"  # white-hot edge and glints
IVORY = "f2dfb4"  # cephalic hooks, teeth, barbs
EMBER = "ffb52e"  # gold-ember eyes
BRASS = "b7843a"  # streaky underbelly
GILT = "e8c26a"  # gilt hairlines

PALETTE = (INK, CORE, DUSK, NAVY, INDIGO, SLATE, WAVE, APRICOT, WHITE, IVORY, EMBER, BRASS, GILT)


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def carve(s, d, c, tip):
    t, u, a = d.top, d.foot, d.width
    r = float(getattr(c, "radius", 24) or 24)
    j = int(getattr(c, "serial", 0) or 0)
    lip = min(2.0, 0.108 * r)

    h = (j * 2654435761 + 97) % 4294967296
    v1 = (h % 251) / 250.0
    v2 = ((h // 251) % 241) / 240.0
    v3 = ((h // 60491) % 239) / 238.0

    f = _Sheet(s, d, 1, relief=True)
    # Drawn with the lit, raised wing on +x; odd serials bank the other way.
    if j % 2:
        f.sun = -1

    def yy(y):
        return y * t if y >= 0 else y * u

    def P(x, y):
        """x as a fraction of the field's half-width at that height."""
        q = yy(y)
        return (x * _halfw(d, q), q)

    def A(x, y):
        """x in fractions of the full half-width, kept inside 92% of the field."""
        q = yy(y)
        m = 0.92 * _halfw(d, q)
        v = max(-m, min(m, x * a))
        return (v, q)

    # --- z2: blue-black ground, dusk purple pooled under the wings. ---
    C0 = P(0.0, -0.08)
    G0 = P(0.0, 0.93)
    GR, GL = P(0.93, 0.28), P(-0.93, 0.28)
    HR, HL = P(0.9, -0.92), P(-0.9, -0.92)
    f.tri(G0, GR, C0, CORE, 2)
    f.tri(GR, HR, C0, DUSK, 2)
    f.tri(HR, HL, C0, CORE, 2)
    f.tri(HL, GL, C0, DUSK, 2)
    f.tri(GL, G0, C0, CORE, 2)

    # --- Skeleton of the stoop. ---
    H = A(0.0, 0.70)  # snout between the hooks
    N = A(0.0, 0.16)  # back of the head
    Tr = P(0.0, -0.42)  # tail root
    S = {k: A(k * 0.22, 0.48) for k in (1, -1)}  # shoulders
    F = {k: A(k * 0.20, 0.08) for k in (1, -1)}  # flanks
    B = {k: A(k * 0.12, -0.34) for k in (1, -1)}  # wing roots, rear
    W = {
        1: P(0.97, -0.20 - 0.10 * v1),  # lit wing raised in the bank
        -1: P(-0.97, -0.40 - 0.12 * v2),
    }
    K = {
        1: P(0.56, -0.08 - 0.05 * v1),  # sickle kink of the trailing edge
        -1: P(-0.54, -0.24 - 0.05 * v2),
    }

    # --- z3-z5: the pointed wings, shadow wing behind. ---
    for k in (-1, 1):
        s.limb(k * f.sun)
        lit = k > 0
        z = 4 if lit else 3
        f.tri(S[k], W[k], K[k], INDIGO if lit else NAVY, z)
        f.tri(S[k], K[k], F[k], NAVY if lit else DUSK, z)
        f.tri(F[k], K[k], B[k], CORE if not lit else NAVY, z)
        # A lit leading plane under the burning edge.
        f.tri(S[k], W[k], _mix(S[k], K[k], 0.22), SLATE if lit else INDIGO, z + 1)

    s.limb()
    # --- z5-z6: head plate and blue-black body core. ---
    f.tri(H, S[1], N, INDIGO, 6)
    f.tri(H, N, S[-1], NAVY, 6)
    f.tri(N, F[1], Tr, NAVY, 5)
    f.tri(N, Tr, F[-1], CORE, 5)

    # --- z6: woodblock wave lines echoing the guardian's wing pattern. ---
    f.seam(_mix(S[1], K[1], 0.38), _mix(W[1], K[1], 0.30), lip * 0.34, WAVE, 6)
    f.seam(_mix(F[1], K[1], 0.30), _mix(W[1], K[1], 0.62), lip * 0.26, WAVE, 6)
    f.seam(_mix(S[-1], K[-1], 0.40), _mix(W[-1], K[-1], 0.34), lip * 0.3, INDIGO, 6)
    f.seam(_mix(S[1], W[1], 0.55), _mix(W[1], K[1], 0.12), lip * 0.18, GILT, 7, hd=True)

    s.limb("whip")
    # --- z4-z6: the tail trailing down and curling off-axis. ---
    cv = 1 if v3 >= 0.5 else -1
    T1 = P(0.06 * cv, -0.64)
    T2 = P(0.30 * cv, -0.84)
    T3 = P(0.58 * cv, -0.80)
    T4 = P(0.56 * cv, -0.62)
    f.seam(Tr, T1, lip * 1.25, INDIGO, 4)
    f.seam(T1, T2, lip * 1.05, INDIGO, 4)
    f.seam(T2, T3, lip * 0.85, NAVY, 4)
    f.seam(T3, T4, lip * 0.7, NAVY, 4)
    f.seam(_mix(Tr, T1, 0.1), _mix(T1, T2, 0.7), lip * 0.32, SLATE, 5)
    f.seam(_mix(Tr, T1, 0.15), _mix(Tr, T1, 0.9), lip * 0.2, BRASS, 6)
    # Ivory barb at the end of the curl, `tip` at its point.
    Tb = _mix(T4, T1, 0.32)
    f.tri(T3, T4, Tb, IVORY, 6)
    f.tri(Tb, _mix(Tb, T4, 0.38), _mix(Tb, T3, 0.3), tip, 7)

    s.limb()
    # --- z7: streaky brass underbelly with gill slits. ---
    f.seam(A(0.0, 0.22), P(0.0, -0.36), lip * 0.62, BRASS, 7)
    f.seam(A(0.035, 0.14), P(0.03, -0.28), lip * 0.24, GILT, 8)
    for i in range(2):
        y0 = 0.05 - 0.13 * i
        for k in (1, -1):
            f.seam(A(k * 0.05, y0), A(k * 0.15, y0 - 0.05), lip * 0.3, GILT if k > 0 else BRASS, 7)

    # --- z7-z9: hot live wing edges and indigo contours. ---
    for k in (1, -1):
        s.limb(k * f.sun)
        lit = k > 0
        f.seam(_mix(S[k], W[k], 0.02), _mix(S[k], W[k], 0.97), lip * 1.7, INK, 7)
        f.seam(_mix(S[k], W[k], 0.05), _mix(S[k], W[k], 0.93), lip * (0.95 if lit else 0.7), APRICOT, 8)
        f.seam(
            _mix(S[k], W[k], 0.12),
            _mix(S[k], W[k], 0.72 if lit else 0.4),
            lip * (0.4 if lit else 0.26),
            WHITE,
            9,
        )
        f.seam(W[k], K[k], lip * 0.9, INK, 7)
        f.seam(K[k], B[k], lip * 0.8, INK, 7)
    f.seam(_mix(W[1], K[1], 0.06), _mix(W[1], K[1], 0.5), lip * 0.34, APRICOT, 8)

    s.limb()

    # --- z8: ivory teeth raked back along the trailing edges. ---
    def tooth(p, q, fr, k, ht, col):
        ex, ey = q[0] - p[0], q[1] - p[1]
        n = math.hypot(ex, ey) or 1.0
        nx, ny = k * ey / n, -k * ex / n
        b1, b2 = _mix(p, q, fr - 0.06), _mix(p, q, fr + 0.06)
        m = _mix(p, q, fr + 0.05)
        f.tri(b1, b2, (m[0] + nx * ht, m[1] + ny * ht), col, 8)

    nt = 2 + (j // 2) % 2
    s.limb(f.sun)
    for i in range(nt):
        tooth(K[1], W[1], 0.28 + 0.22 * i, 1, 0.075 * a, IVORY)
    s.limb(-f.sun)
    for i in range(2):
        tooth(K[-1], W[-1], 0.34 + 0.24 * i, -1, 0.065 * a, IVORY)

    # --- z9-z10: stinging wing tips. ---
    for k in (1, -1):
        s.limb(k * f.sun)
        f.tri(W[k], _mix(W[k], S[k], 0.17), _mix(W[k], K[k], 0.22), IVORY, 9)
        f.tri(W[k], _mix(W[k], S[k], 0.07), _mix(W[k], K[k], 0.09), tip, 10)

    s.limb()
    # --- z8-z11: forward ivory cephalic hooks, curling inward. ---
    for k in (1, -1):
        g = 1.0 if k > 0 else 0.9
        b1 = A(k * 0.07, 0.60)
        b2 = A(k * 0.20 * g, 0.57)
        md = A(k * 0.19 * g, 0.80)
        hp = A(k * 0.05, 0.95)
        f.seam(b2, md, lip * 1.4, INK, 8)
        f.tri(b1, b2, md, IVORY, 9)
        f.tri(_mix(b1, md, 0.5), md, hp, IVORY, 10)
        f.seam(_mix(b2, md, 0.2), _mix(md, hp, 0.55), lip * 0.24, WHITE, 11, hd=True)
        f.tri(hp, _mix(hp, md, 0.32), _mix(hp, b1, 0.26), tip, 11)
    f.seam(A(-0.07, 0.65), A(0.07, 0.65), lip * 0.6, INK, 9)

    # --- z9-z11: paired gold-ember eyes under slanted sockets. ---
    for k in (1, -1):
        f.tri(A(k * 0.10, 0.43), A(k * 0.25, 0.51), A(k * 0.21, 0.38), INK, 9)
        f.tri(A(k * 0.13, 0.435), A(k * 0.225, 0.485), A(k * 0.195, 0.405), EMBER, 10)
        f.seam(A(k * 0.17, 0.46), A(k * 0.20, 0.47), lip * 0.22, WHITE, 11, hd=True)
