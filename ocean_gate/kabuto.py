"""Kabuto: a samurai crab (heikegani) lurking on the reef ledges.

carve(s, d, c, tip) has the same profile as garnet.cut / shellfire.carve and
replaces selected shell hazards. It is drawn directly after points.shade, so
the dark ink field is already down and every gap below reads as ink.

The form, in the sun frame (+x faces the light):
- two raised pincers fill the peak of the hull, their open jaws pointing at
  each other over a dark V of negative space;
- a vermilion helmet carapace (kabuto) sits under them with flared side
  plates, an azure keel crest and a scowling azure-midnight brow and mouth;
- two eyes on stalks rise in the gap between the claws;
- angled walking legs (femur plate + dactyl stroke) splay into the lower
  hull with ink gaps between them.

Vermilion/orange is the threat; azure-midnight is the ink and shadow family.
Hot light (gold) sits on the sun edge only. Silhouette and face are hd=False.
c.serial picks the mirror and lifts one claw slightly. No randomness.

Shape budget (triangles + seams): 39 when c.radius >= 15, 32 below.
"""

from .garnet import _Sheet

# Small indexed palette: ink-azure family, then the vermilion threat.
PALETTE = (
    "060b18",  # 0 ink (the field shows through the gaps)
    "0f2140",  # 1 midnight
    "1d3f73",  # 2 azure dark
    "2f6db3",  # 3 azure
    "6e1418",  # 4 lacquer dark
    "a3241a",  # 5 lacquer
    "d8361c",  # 6 vermilion
    "f04a1e",  # 7 vermilion hot
    "ff7a2c",  # 8 orange
    "ffc35e",  # 9 gold
    "fff1da",  # 10 ivory
)


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def carve(s, d, c, tip):
    a, t, u = d.width, d.top, d.foot
    r = float(getattr(c, "radius", 14) or 14)
    beat = float(getattr(c, "beat", 0) or 0)
    j = int(getattr(c, "serial", 0) or 0)
    hot = 112 < beat < 129 or 145.9 < beat < 159 or 168 < beat
    big = r >= 15
    lip = min(2.0, 0.108 * r)

    # Deterministic per-hazard variation from the serial number.
    h = (j * 2654435761 + 97) % 4294967296
    v1 = (h % 251) / 250.0
    v2 = ((h // 251) % 241) / 240.0
    sun = 1 if (h >> 5) & 1 else -1
    f = _Sheet(s, d, sun)

    P = PALETTE
    MID, AZD, AZ = P[1], P[2], P[3]
    LQD, LQ = P[4], P[5]
    VERM = P[7] if hot else P[6]
    ORA, GOLD, IVO = P[8], P[9], P[10]

    def L(x, y):
        # x in hull half-widths, y in top heights above / foot depths below.
        return (x * a, y * t if y >= 0 else y * u)

    # --- Legs (z4): femur plate plus a dactyl stroke, knee up then down. ---
    legs = (
        ((0.56, -0.04), (0.60, -0.14), (0.88, 0.06), (0.82, -0.26)),
        ((0.50, -0.24), (0.44, -0.34), (0.74, -0.22), (0.60, -0.60)),
        ((0.34, -0.42), (0.24, -0.48), (0.56, -0.46), (0.36, -0.80)),
    )
    if not big:
        legs = legs[:2]
    for k in (1, -1):
        for i, (r1, r2, kn, ft) in enumerate(legs):
            if k > 0:
                femur = VERM if i == 0 else LQ
            else:
                femur = LQ if i == 0 else LQD
            f.tri(L(k * r1[0], r1[1]), L(k * r2[0], r2[1]), L(k * kn[0], kn[1]), femur, 4)
            f.seam(L(k * kn[0], kn[1]), L(k * ft[0], ft[1]), lip * 0.62, LQ if k > 0 else LQD, 4)

    # --- Carapace (z5): a helmet fanned from the crown. ---
    K0 = L(0.0, 0.30)
    KR, KL = L(0.42, 0.16), L(-0.42, 0.16)
    BR, BL = L(0.62, -0.20), L(-0.62, -0.20)
    MR, ML = L(0.30, -0.46), L(-0.30, -0.46)
    f.tri(K0, KL, BL, LQD, 5)
    f.tri(K0, BL, ML, LQ, 5)
    f.tri(K0, ML, MR, VERM, 5)
    f.tri(K0, MR, BR, VERM, 5)
    f.tri(K0, BR, KR, ORA, 5)
    if big:
        # Fukigaeshi: flared side plates, azure lacing in the shade.
        f.tri(KR, BR, L(0.76, 0.04), VERM, 5)
        f.tri(KL, BL, L(-0.76, 0.04), AZD, 5)

    # Face (z6/z7): azure keel crest, scowling brows, dark mouth notch.
    f.tri(L(0.0, 0.28), L(-0.07, -0.30), L(0.07, -0.30), AZ, 6)
    for k in (1, -1):
        f.tri(L(k * 0.04, -0.04), L(k * 0.44, 0.13), L(k * 0.36, -0.01), MID, 7)
    f.tri(L(-0.24, -0.44), L(0.24, -0.44), L(0.0, -0.28), MID, 6, hd=True)

    # --- Raised pincers (z6/z7): arm, two palm facets, two fingers. ---
    # Jaws open toward each other; the dark V between them is the threat.
    for k, lift in ((1, 0.03 * v1), (-1, -0.04 * v2)):
        A0, A1, E = L(k * 0.32, 0.12), L(k * 0.48, 0.04), L(k * 0.70, 0.30)
        Pb, Pt = L(k * 0.56, 0.48), L(k * 0.36, 0.66 + lift)
        Pi, Fb = L(k * 0.24, 0.42), L(k * 0.30, 0.53)
        Pm = L(k * 0.28, 0.56 + lift)
        F1 = L(k * 0.06, 0.70 + 0.5 * lift)
        F2 = L(k * 0.10, 0.86 + lift)
        if k > 0:
            arm, outer, inner, dact, fixed = LQ, ORA, VERM, VERM, LQ
        else:
            arm, outer, inner, dact, fixed = LQD, LQ, AZD, LQ, LQD
        f.tri(A0, A1, E, arm, 6)
        f.tri(E, Pb, Pt, outer, 6)
        f.tri(E, Pt, Pi, inner, 6)
        f.tri(Pi, Fb, F1, fixed, 6)
        f.tri(Pt, Pm, F2, dact, 7)

    # --- Eyes on stalks (z8), rising in the gap between the claws. ---
    for k in (1, -1):
        f.seam(L(k * 0.10, 0.26), L(k * 0.17, 0.44), lip * 0.36, LQ, 8)
        f.tri(L(k * 0.13, 0.42), L(k * 0.24, 0.46), L(k * 0.19, 0.54), tip if k > 0 else IVO, 8)

    # --- Hot light on the sun edge only (z9). ---
    f.seam(_mix(K0, KR, 0.08), _mix(K0, KR, 0.92), lip * 0.5, GOLD, 9)
    if big:
        f.seam(L(0.69, 0.31), L(0.56, 0.47), lip * 0.45, GOLD, 9, hd=True)
