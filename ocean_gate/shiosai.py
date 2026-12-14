"""Shiosai: one huge crab pincer cut in woodblock relief, jaws open upward.

carve(s, d, c, tip) paints over the bare navy ink field. Local +y points
toward the player. The whole hull becomes one claw: a fluted palm of burnt
sienna and marigold amber, a dark wrist fold and a knuckle fold, then two
opposing curved fingers rising into a bold open V. The larger, outer
finger sweeps up and hooks over the apex, where the warm ivory sting sits;
the smaller fixed finger rises on the other side. Cream hooked teeth line
both jaws, small cream spines guard the flanks, dark indigo contours cut
every edge and a few fine gilt ridges trace the flutes.

The drawing is designed with the large finger on local +x. Mirroring uses
_Sheet.sun, which multiplies every x by sun inside fit():
- odd c.serial  -> sun = +1 -> large finger on positive x (right half);
- even c.serial -> sun = -1 -> large finger on negative x (left half).

c.serial also opens the jaw, bends the big finger, shifts the flutes and
picks the number of teeth. No randomness.
"""

from .akagani import _halfw
from .garnet import _Sheet

# Palette: 12 colours plus the animated `tip`.
INK = "141a33"  # dark indigo contours and folds
VOID = "0e1630"  # the open jaw, deep water navy
DEEP = "3a1e1c"  # deep sienna ground
SIENNA = "8a3b1c"  # burnt sienna, shade side
POLISH = "b8582a"  # polished sienna
AMBER = "d9861f"  # marigold amber in shade
MARI = "f2a93b"  # marigold amber, lit flutes
FLUTE = "ffc860"  # bright flute crests and knuckles
GILT = "ffe39a"  # fine gilt ridges
CREAM = "fff1d2"  # hooked teeth and spines
IVORY = "fffaf0"  # ivory sting and tiny glints
MIST = "2f3d6b"  # cool reflected water light

PALETTE = (INK, VOID, DEEP, SIENNA, POLISH, AMBER, MARI, FLUTE, GILT, CREAM, IVORY, MIST)


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def _along(ch, s):
    """Point at fraction s (0..1) along a polyline."""
    n = len(ch) - 1
    s = max(0.0, min(1.0, s))
    k = min(int(s * n), n - 1)
    return _mix(ch[k], ch[k + 1], s * n - k)


def carve(s, d, c, tip):
    t, u, W = d.top, d.foot, d.width
    r = float(getattr(c, "radius", 24) or 24)
    j = int(getattr(c, "serial", 0) or 0)
    lip = min(2.0, 0.108 * r)

    # Deterministic per-hazard variation.
    h = (j * 2654435761 + 131) % 4294967296
    v1 = (h % 251) / 250.0
    v2 = ((h // 251) % 241) / 240.0
    v3 = ((h // 60491) % 239) / 238.0
    open_ = 0.08 * (v1 - 0.5)  # how far the small finger leans out
    bend = 0.05 * (v2 - 0.5)  # curl of the big finger
    so = 0.04 * (v3 - 0.5)  # lift of the small finger
    ph = 0.08 * (v3 - 0.5)  # flute phase on the palm
    nt = 3 + (h >> 7) % 2  # teeth on the big finger
    ns = 2 + (h >> 9) % 2  # teeth on the small finger

    f = _Sheet(s, d, 1, relief=True)
    # Designed with the big finger on +x; even serials mirror to -x.
    f.sun = 1 if j % 2 == 1 else -1

    def P(x, y):
        yy = y * t if y >= 0 else y * u
        return (x * _halfw(d, yy), yy)

    # --- z2: ground over the whole hull, dark sienna below, navy above. ---
    C0, T0 = P(0.0, -0.05), P(0.0, 0.98)
    SR, SL = P(0.97, 0.30), P(-0.97, 0.30)
    BR, BL = P(0.92, -0.97), P(-0.92, -0.97)
    f.tri(T0, SR, C0, VOID, 2)
    f.tri(SL, T0, C0, VOID, 2)
    f.tri(SR, BR, C0, DEEP, 2)
    f.tri(BR, BL, C0, DEEP, 2)
    f.tri(BL, SL, C0, DEEP, 2)

    # --- z3: the open V of the jaw. ---
    G0 = P(0.03, 0.20)
    GL1, GL2 = P(-0.24, 0.48), P(-0.46, 0.76)
    GR1, GR2 = P(0.42, 0.48), P(0.14, 0.88)
    GT = P(-0.12, 0.96)
    f.tri(G0, GL1, GR1, VOID, 3)
    f.tri(GL1, GR2, GR1, VOID, 3)
    f.tri(GL1, GL2, GR2, VOID, 3)
    f.tri(GL2, GT, GR2, VOID, 3)

    # --- z4: the swollen palm, three flutes from shade to sun. ---
    top = [P(-0.96, 0.22), P(-0.30 + ph, 0.24), P(0.32 + ph, 0.25), P(0.97, 0.22)]
    mid = [P(-0.95, -0.36), P(-0.26 + ph, -0.38), P(0.36 + ph, -0.36), P(0.95, -0.38)]
    bot = [P(-0.55, -0.93), P(-0.16 + ph, -0.95), P(0.22 + ph, -0.95), P(0.58, -0.93)]
    up_cols = ((SIENNA, POLISH), (POLISH, AMBER), (AMBER, MARI))
    lo_cols = ((SIENNA, POLISH), (SIENNA, AMBER), (POLISH, AMBER))
    for i in range(3):
        dark, light = up_cols[i]
        f.tri(top[i], mid[i], mid[i + 1], dark, 4)
        f.tri(top[i], mid[i + 1], top[i + 1], light, 4)
        dark, light = lo_cols[i]
        f.tri(mid[i], bot[i], bot[i + 1], dark, 4)
        f.tri(mid[i], bot[i + 1], mid[i + 1], light, 4)

    # --- z5: carpus below the wrist, cool water light, shadow in the crotch. ---
    f.tri(P(-0.52, -0.93), P(0.56, -0.93), P(0.80, -0.60), POLISH, 5)
    f.tri(P(-0.52, -0.93), P(0.80, -0.60), P(-0.78, -0.62), SIENNA, 5)
    f.tri(P(-0.93, -0.30), P(-0.60, -0.50), P(-0.88, 0.05), MIST, 5)
    f.tri(P(-0.16, 0.19), P(0.26, 0.21), P(0.04, 0.36), INK, 5)

    s.limb("finger")
    # --- z6: the big outer finger (dactyl) curling over the apex. ---
    O = [
        P(0.97, 0.18),
        P(0.95, 0.48),
        P(0.76, 0.74 + bend),
        P(0.38, 0.91),
        P(0.04, 0.985),
    ]
    I = [P(0.22, 0.24), P(0.42, 0.48), P(0.32, 0.70 + bend), P(0.13, 0.86)]
    out_cols = (MARI, FLUTE, MARI)
    in_cols = (AMBER, AMBER, POLISH)
    for k in range(3):
        f.tri(O[k], O[k + 1], I[k + 1], out_cols[k], 6)
        f.tri(O[k], I[k + 1], I[k], in_cols[k], 6)
    f.tri(O[3], O[4], I[3], MARI, 6)
    TB = O[4]

    s.limb()
    # --- z6: the smaller fixed finger rising on the other side. ---
    TS = P(-0.46 - open_, 0.78 + so)
    L = [P(-0.97, 0.16), P(-0.95, 0.44), P(-0.72, 0.66 + so), TS]
    J = [P(-0.10, 0.24), P(-0.22, 0.46), P(-0.33, 0.62 + so)]
    f.tri(L[0], L[1], J[1], SIENNA, 6)
    f.tri(L[0], J[1], J[0], POLISH, 6)
    f.tri(L[1], L[2], J[2], POLISH, 6)
    f.tri(L[1], J[2], J[1], AMBER, 6)
    f.tri(L[2], L[3], J[2], POLISH, 6)

    # --- z7: indigo folds and contours, raised knuckles. ---
    f.seam(P(-0.80, -0.58), P(0.0, -0.66), lip * 1.2, INK, 7)
    f.seam(P(0.0, -0.66), P(0.82, -0.56), lip * 1.2, INK, 7)
    f.seam(P(-0.92, 0.17), P(-0.10, 0.22), lip * 1.1, INK, 7)
    f.seam(P(0.20, 0.24), P(0.95, 0.17), lip * 1.1, INK, 7)
    f.tri(P(0.40, 0.21), P(0.72, 0.19), P(0.56, 0.33), FLUTE, 7)
    f.tri(P(-0.70, 0.17), P(-0.38, 0.21), P(-0.56, 0.31), AMBER, 7)
    for k in range(3):
        f.seam(I[k], I[k + 1], lip * 0.9, INK, 7)
    f.seam(O[1], O[2], lip * 0.8, INK, 7)
    f.seam(O[2], O[3], lip * 0.8, INK, 7)
    f.seam(J[0], J[1], lip * 0.9, INK, 7)
    f.seam(J[1], J[2], lip * 0.9, INK, 7)
    f.seam(J[2], TS, lip * 0.8, INK, 7)

    # --- z8: fine gilt ridges on the flutes and fingers. ---
    for i in (1, 2):
        f.seam(_mix(mid[i], top[i], 0.1), _mix(mid[i], top[i], 0.9), lip * 0.3, GILT, 8)
    f.seam(P(0.05, -0.60), P(0.70, -0.50), lip * 0.32, GILT, 8)
    M = [_mix(O[k], I[k], 0.5) for k in range(3)]
    f.seam(M[0], M[1], lip * 0.3, GILT, 8)
    f.seam(M[1], M[2], lip * 0.28, GILT, 8)
    f.seam(_mix(L[0], J[0], 0.5), _mix(L[1], J[1], 0.5), lip * 0.28, GILT, 8)

    # --- z8: cream hooked teeth inside both jaws, spines on the flanks. ---
    for i in range(nt):
        sp = 0.14 + i * 0.66 / (nt - 1)
        a, b = _along(I, sp - 0.07), _along(I, sp + 0.07)
        m = _mix(a, b, 0.5)
        ln = 1.0 - 0.5 * sp
        apex = (m[0] - 0.17 * W * ln, m[1] + (0.05 + 0.04 * v3) * W)
        f.tri(a, b, apex, CREAM, 8)
    for i in range(ns):
        sp = 0.2 + i * 0.6 / (ns - 1)
        a, b = _along(J, sp - 0.09), _along(J, sp + 0.09)
        m = _mix(a, b, 0.5)
        apex = (m[0] + 0.14 * W * (1.0 - 0.4 * sp), m[1] + 0.06 * W)
        f.tri(a, b, apex, CREAM, 8)
    f.tri(P(0.80, -0.20), P(0.84, -0.02), P(0.99, -0.14), CREAM, 8)
    f.tri(P(0.86, 0.36), P(0.82, 0.52), P(0.99, 0.46), FLUTE, 8)
    f.tri(P(-0.80, -0.10), P(-0.84, 0.06), P(-0.99, -0.06), CREAM, 8)

    s.limb("finger")
    # --- z9-z10: stinging tip on the big finger, cream point on the small. ---
    f.tri(TB, _mix(TB, O[3], 0.6), _mix(TB, I[3], 0.66), tip, 9)
    f.tri(TS, _mix(TS, L[2], 0.45), _mix(TS, J[2], 0.5), CREAM, 9)
    f.tri(TB, _mix(TB, O[3], 0.32), _mix(TB, I[3], 0.36), IVORY, 10)

    s.limb()
    # --- z11: the tiniest polished glints (dropped in low detail). ---
    f.seam(_mix(O[1], I[1], 0.22), _mix(O[2], I[2], 0.22), lip * 0.28, IVORY, 11, hd=True)
    f.seam(P(0.45, -0.30), P(0.55, 0.02), lip * 0.3, IVORY, 11, hd=True)
