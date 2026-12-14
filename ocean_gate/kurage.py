"""Kurage: a stinging lion's mane jellyfish in aquatic woodblock relief.

carve(s, d, c, tip) draws over the bare navy ink field. Local +y points
toward gameplay (the hull apex). Points are placed in hull-relative units:
y as a fraction of d.top above the origin or d.foot below it, x as a
fraction of the field's half-width at that height (akagani._halfw).

The form, heaviest mass first:
- a deep indigo water ground inset over the hull;
- long indigo ribbon tentacles trailing to the foot, the main one rolling
  into a dramatic curl, each ending in an ochre or ivory sting;
- a carnation-pink silk curtain of oral frills under the rim;
- a broad, tilted orchid bell folded into pleats around an off-centre hub,
  a luminous crown and a scalloped margin of lappets;
- dark indigo contours and creases, a neon pink rim band;
- two bound, barbed stingers raised off the bell toward the apex, the main
  one ending in the animated `tip`;
- ivory teeth on both rim edges.

c.serial mirrors the animal (odd = mirrored) and varies curl, lean and
frill depth. Deterministic, no randomness.
"""

import math

from .akagani import _halfw
from .garnet import _Sheet

INK = "15123a"  # dark indigo contour
NIGHT = "211a52"  # deep water ground
IND = "3d3aa6"  # indigo ribbon
VIOL = "5b2f9e"  # violet ribbon and stinger shafts
PLUM = "7a3aa8"  # orchid in shade
ORCH = "a855d6"  # purple orchid bell
LILAC = "c98bf0"  # lit orchid
GLOW = "ead2ff"  # luminous crown
PINK = "ff4fa3"  # neon carnation silk
ROSE = "ff8cc6"  # silk in light
OCHRE = "d99a3a"  # ochre stings and barbs
IVORY = "fff1d2"  # ivory stings and teeth
FOIL = "ffd27a"  # restrained gold bindings

PALETTE = (INK, NIGHT, IND, VIOL, PLUM, ORCH, LILAC, GLOW, PINK, ROSE, OCHRE, IVORY, FOIL)


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def _side(a, b, k, off):
    """Point at fraction k along a->b, pushed `off` along its left normal."""
    mx, my = _mix(a, b, k)
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    return (mx - dy / n * off, my + dx / n * off)


def carve(s, d, c, tip):
    t, u = d.top, d.foot
    r = float(getattr(c, "radius", 24) or 24)
    j = int(getattr(c, "serial", 0) or 0)
    lip = min(2.4, 0.105 * r)

    h = (j * 2654435761 + 131) % 4294967296
    v1 = (h % 251) / 250.0
    v2 = ((h // 251) % 241) / 240.0
    v3 = ((h // 60491) % 239) / 238.0

    f = _Sheet(s, d, 1, relief=True)
    if j % 2:
        f.sun = -1

    def P(x, y):
        yy = y * t if y >= 0 else y * u
        return (x * _halfw(d, yy), yy)

    # --- z2: deep water ground, inset from the ink outline (5 tris). ---
    G0, C0 = P(0.0, 0.94), P(0.0, -0.08)
    SR, SL = P(0.92, 0.22), P(-0.92, 0.22)
    BR, BL = P(0.88, -0.88), P(-0.88, -0.88)
    f.tri(G0, SR, C0, NIGHT, 2)
    f.tri(SR, BR, C0, INK, 2)
    f.tri(BR, BL, C0, NIGHT, 2)
    f.tri(BL, SL, C0, INK, 2)
    f.tri(SL, G0, C0, NIGHT, 2)

    s.limb("ribbons")
    # --- z3-z5: ribbon tentacles trailing to the foot (19 calls). ---
    # The main ribbon sweeps out and rolls into a tight curl.
    M = [
        P(-0.20, -0.10),
        P(-0.48, -0.30),
        P(-0.70, -0.55),
        P(-0.62, -0.80),
        P(-0.30, -0.91),
        P(-0.04, -0.76),
        P(-0.12 - 0.08 * v1, -0.56),
        P(-0.34 + 0.06 * v1, -0.60 - 0.06 * v1),
    ]
    for i in range(7):
        f.seam(M[i], M[i + 1], lip * (1.9 - 0.2 * i), IND, 3)
    f.seam(_mix(M[1], M[2], 0.1), _mix(M[2], M[3], 0.7), lip * 0.45, LILAC, 4)
    f.tri(M[7], _side(M[6], M[7], 0.55, lip * 0.5), _side(M[6], M[7], 0.55, -lip * 0.5), OCHRE, 4)

    # A second ribbon falls on the far side and hooks back up.
    R = [
        P(0.30, -0.12),
        P(0.54, -0.34),
        P(0.76, -0.58),
        P(0.66 - 0.08 * v2, -0.84),
        P(0.40, -0.93),
        P(0.30 + 0.10 * v2, -0.74),
    ]
    for i in range(5):
        f.seam(R[i], R[i + 1], lip * (1.5 - 0.18 * i), VIOL, 3)
    f.tri(R[5], _side(R[4], R[5], 0.5, lip * 0.45), _side(R[4], R[5], 0.5, -lip * 0.45), OCHRE, 4)

    # A thin filament wavers between them.
    F = [P(0.06, -0.12), P(0.16, -0.40), P(0.02, -0.62), P(0.18, -0.80)]
    for i in range(3):
        f.seam(F[i], F[i + 1], lip * (0.9 - 0.15 * i), PLUM, 4)
    f.tri(F[3], _side(F[2], F[3], 0.6, lip * 0.4), _side(F[2], F[3], 0.6, -lip * 0.4), IVORY, 5)

    # --- z5: carnation-pink silk frills hanging under the rim (7 tris). ---
    dz = 0.06 * v3
    top = [
        P(-0.54, -0.08),
        P(-0.30, -0.11),
        P(-0.08, -0.12),
        P(0.14, -0.13),
        P(0.36, -0.15),
        P(0.58, -0.17),
    ]
    bot = [
        P(-0.44, -0.34 - dz),
        P(-0.20, -0.42),
        P(0.02, -0.31 - dz),
        P(0.26, -0.45),
        P(0.48, -0.33 - dz),
    ]
    for i in range(5):
        f.tri(top[i], top[i + 1], bot[i], PINK if i % 2 == 0 else ROSE, 5)
    f.tri(bot[0], top[1], bot[1], PLUM, 5)
    f.tri(bot[2], top[3], bot[3], VIOL, 5)

    s.limb("bell")
    # --- z6: the folded orchid bell, tilted, pleats round a hub (14 tris). ---
    H = P(0.06 + 0.04 * v2, 0.26)
    Dm = [
        P(-0.96, 0.00),
        P(-0.86, 0.28),
        P(-0.54, 0.52),
        P(0.02, 0.66),
        P(0.50, 0.53),
        P(0.84, 0.27),
        P(0.97, -0.08),
    ]
    dome_cols = (PLUM, ORCH, ORCH, LILAC, LILAC, ORCH)
    for i in range(6):
        f.tri(H, Dm[i], Dm[i + 1], dome_cols[i], 6)
    Ln = [
        (-0.96, 0.00),
        (-0.76, -0.11),
        (-0.52, -0.05),
        (-0.28, -0.15),
        (-0.02, -0.07),
        (0.24, -0.17),
        (0.50, -0.09),
        (0.76, -0.19),
        (0.97, -0.08),
    ]
    Lp = [P(x, y) for x, y in Ln]
    pleat_cols = (VIOL, PLUM, ORCH, PLUM, LILAC, ORCH, LILAC, ORCH)
    for i in range(8):
        f.tri(H, Lp[i], Lp[i + 1], pleat_cols[i], 6)

    # --- z7: luminous crown and scalloped lappets (5 tris). ---
    f.tri(P(-0.12, 0.57), P(0.32, 0.55), P(0.12, 0.36), GLOW, 7)
    lap_cols = (ORCH, PLUM, ORCH, LILAC)
    for n, i in enumerate((1, 3, 5, 7)):
        x, y = Ln[i]
        f.tri(P(x - 0.11, y + 0.04), P(x + 0.11, y + 0.03), P(x + 0.02, y - 0.09), lap_cols[n], 7)

    # --- z8-z9: neon rim band, indigo contours, lit ridges (7 seams). ---
    f.seam(Lp[2], Lp[4], lip * 0.55, PINK, 8)
    f.seam(Lp[4], Lp[6], lip * 0.55, PINK, 8)
    f.seam(Dm[0], Dm[1], lip * 0.8, INK, 8)
    f.seam(Dm[1], Dm[2], lip * 0.8, INK, 8)
    f.seam(_mix(H, Lp[3], 0.15), _mix(H, Lp[3], 0.95), lip * 0.4, INK, 8)
    f.seam(_mix(H, Dm[4], 0.1), _mix(H, Dm[4], 0.9), lip * 0.45, GLOW, 8)
    f.seam(_mix(H, Lp[6], 0.15), _mix(H, Lp[6], 0.85), lip * 0.3, GLOW, 9, hd=True)

    # --- z9-z12: the main bound, barbed stinger raised to the apex (8). ---
    lean = 0.08 * (v2 - 0.5)
    S0, S1, S2 = P(0.34, 0.50), P(0.20 + lean, 0.74), P(0.02, 0.95)
    f.seam(S0, S1, lip * 1.3, VIOL, 9)
    f.seam(S1, S2, lip * 0.95, VIOL, 9)
    f.seam(_side(S0, S1, 0.40, lip * 0.9), _side(S0, S1, 0.40, -lip * 0.9), lip * 0.35, FOIL, 10)
    f.seam(_side(S0, S1, 0.66, lip * 0.8), _side(S0, S1, 0.66, -lip * 0.8), lip * 0.3, FOIL, 10)
    f.tri(
        _side(S1, S2, 0.25, lip * 0.45),
        _side(S1, S2, 0.50, lip * 0.35),
        _side(S1, S2, 0.16, lip * 1.4),
        OCHRE,
        10,
    )
    f.tri(
        _side(S0, S1, 0.80, -lip * 0.55),
        _side(S0, S1, 0.98, -lip * 0.45),
        _side(S0, S1, 0.70, -lip * 1.6),
        OCHRE,
        10,
    )
    f.tri(S2, _side(S1, S2, 0.62, lip * 0.75), _side(S1, S2, 0.62, -lip * 0.75), tip, 11)
    f.seam(_mix(S1, S2, 0.35), _mix(S1, S2, 0.9), lip * 0.3, IVORY, 12, hd=True)

    # --- z9-z11: a smaller stinger curling up off the shaded shoulder (5). ---
    T0, T1 = P(-0.60, 0.42), P(-0.58, 0.66)
    T2 = P(-0.30 - 0.10 * v3, 0.86)
    f.seam(T0, T1, lip * 0.95, VIOL, 9)
    f.seam(T1, T2, lip * 0.75, VIOL, 9)
    f.seam(_side(T0, T1, 0.5, lip * 0.75), _side(T0, T1, 0.5, -lip * 0.75), lip * 0.3, FOIL, 10)
    f.tri(
        _side(T1, T2, 0.30, lip * 0.4),
        _side(T1, T2, 0.55, lip * 0.3),
        _side(T1, T2, 0.22, lip * 1.2),
        OCHRE,
        10,
    )
    f.tri(T2, _side(T1, T2, 0.62, lip * 0.6), _side(T1, T2, 0.62, -lip * 0.6), IVORY, 11)

    # --- z9: ivory teeth on both rim edges (2 tris). ---
    f.tri(P(-0.84, 0.06), P(-0.80, -0.10), P(-1.0, -0.16), IVORY, 9)
    f.tri(P(0.86, -0.02), P(0.82, -0.20), P(1.0, -0.26), IVORY, 9)

    # --- z12: one restrained foil glint on the crown (hd). ---
    f.seam(P(-0.30, 0.50), P(0.10, 0.60), lip * 0.3, FOIL, 12, hd=True)
