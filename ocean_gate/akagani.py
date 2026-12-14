"""Akagani: an angry vermilion king crab in lacquer relief, full frontal.

carve(s, d, c, tip) replaces the carving after shade(s, d, c) has laid the
bare ink field. Local +y points toward the player; the hull is an upper
pointed shield with a chunky foot.

Every point is placed in hull-relative units: y in top heights above the
origin and foot depths below it, x as a fraction of the dark field's own
half-width at that height (the same trace garnet._field uses). The crab
therefore hugs the peak and the chamfered foot of any hull it is given.

The form:
- a deep garnet lacquer ground fans over the whole hull (no bare ink);
- three pairs of walking legs fan down to the foot: lacquer thigh plates,
  vermilion dactyl strokes, gilt hairlines on the forward pairs;
- two massive claws raised beside the head, each with a curved movable
  finger and an outer fixed finger opened into a garnet V, gold rim and
  cream teeth;
- a fluted carapace: an outer ring of radial facets and a raised ridged
  inner plate, gold-edged shoulders and a gilt brow line;
- a tall head spike at the very top, gold on its lit edge, `tip` at the
  point;
- stalked cream eyes with ink pupils under hard slanted ink brows.

c.serial lifts each claw and splays the legs a little. No randomness.
"""

from .garnet import _Sheet

# Shared indexed palette (11 colours) plus the dynamic `tip`.
INK = "1c0810"  # near-black ink line: pupils and brows
DEEP = "3b0c19"  # deep garnet ground
GARNET = "6a1322"  # garnet shadow
LACQ = "a8201d"  # red lacquer, shade side
VERM = "e5331b"  # bright vermilion body
HOT = "ff4b1f"  # hot vermilion, lit planes
ORANGE = "ff7a33"  # lit flute faces
AMBER = "d9902e"  # gold in shade
GOLD = "ffc24d"  # bright gold rim
GILT = "ffe08a"  # gilt hairlines
CREAM = "fff4dc"  # cream eyes and teeth

PALETTE = (INK, DEEP, GARNET, LACQ, VERM, HOT, ORANGE, AMBER, GOLD, GILT, CREAM)


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def _halfw(d, y):
    """Half-width of the ink field at local height y (mirrors garnet._field)."""
    a, t, u, hi, lo = d.width, d.top, d.foot, d.high, d.low
    if hi + lo < 0.001:
        m = (t - u) / 2
        if y >= m:
            w = a * (t - y) / max(t - m, 1e-6)
        else:
            w = a * (y + u) / max(m + u, 1e-6)
    elif y > hi:
        w = a * (t - y) / (t - hi) if t - hi > 0.09 else a
    elif abs(u - lo) < 0.001:
        e = 1.41421356237 * u - a
        g = 0.41421356237 * u
        if y >= -e:
            w = a
        else:
            w = g + (a - g) * (y + u) / max(u - e, 1e-6)
    elif y >= -lo:
        w = a
    else:
        w = a * (y + u) / (u - lo) if u - lo > 0.09 else a
    return max(0.0, min(a, w))


def carve(s, d, c, tip):
    t, u = d.top, d.foot
    r = float(getattr(c, "radius", 14) or 14)
    beat = float(getattr(c, "beat", 0) or 0)
    j = int(getattr(c, "serial", 0) or 0)
    hot = 112 < beat < 129 or 145.9 < beat < 159 or 168 < beat
    lip = min(2.0, 0.108 * r)

    # Deterministic per-hazard variation from the serial number.
    h = (j * 2654435761 + 97) % 4294967296
    v1 = (h % 251) / 250.0
    v2 = ((h // 251) % 241) / 240.0
    v3 = ((h // 60491) % 239) / 238.0
    sp = 0.04 * (v3 - 0.5)  # leg splay

    f = _Sheet(s, d, 1, relief=True)

    BODY = HOT if hot else VERM

    def P(x, y):
        yy = y * t if y >= 0 else y * u
        return (x * _halfw(d, yy), yy)

    # --- z2: deep garnet lacquer ground over the whole hull. ---
    C0 = P(0.0, -0.05)
    T0 = P(0.0, 0.98)
    SR, SL = P(0.97, 0.30), P(-0.97, 0.30)
    BR, BL = P(0.92, -0.97), P(-0.92, -0.97)
    f.tri(T0, SR, C0, GARNET, 2)
    f.tri(SR, BR, C0, DEEP, 2)
    f.tri(BR, BL, C0, GARNET, 2)
    f.tri(BL, SL, C0, DEEP, 2)
    f.tri(SL, T0, C0, DEEP, 2)

    # --- z3-z5: walking legs fanning down to the chunky foot. ---
    roots = ((0.62, -0.06), (0.58, -0.26), (0.46, -0.42))
    hips = ((0.66, -0.20), (0.52, -0.38), (0.34, -0.52))
    knees = ((0.95, 0.04), (0.92, -0.30), (0.76, -0.60))
    feet = ((0.90, -0.54), (0.70, -0.82), (0.40, -0.96))
    for k in (1, -1):
        for i in range(3):
            r1 = P(k * roots[i][0], roots[i][1])
            r2 = P(k * hips[i][0], hips[i][1])
            kn = P(k * knees[i][0], knees[i][1] + sp * k)
            ft = P(k * (feet[i][0] + sp), feet[i][1])
            lit = (i + (1 if k > 0 else 0)) % 2 == 1
            f.tri(r1, r2, kn, BODY if lit else LACQ, 3)
            f.seam(kn, ft, lip * 1.11, ORANGE if lit else VERM, 4)
            if i < 2:
                f.seam(_mix(r1, kn, 0.35), _mix(r1, kn, 0.92), lip * 0.44, GILT, 5, hd=True)

    # --- z4-z8: two massive claws raised beside the head, jaws open. ---
    for k, lift in ((1, 0.03 * v1), (-1, 0.03 * v2)):
        s.limb(k)
        right = k > 0
        A0, A1, E = P(k * 0.42, 0.22), P(k * 0.60, 0.04), P(k * 0.94, 0.30)
        Pbi, Pbo = P(k * 0.60, 0.36), P(k * 0.96, 0.34)
        Pti, Pto = P(k * 0.62, 0.56 + lift), P(k * 0.94, 0.60 + lift)
        # A dark elbow distinguishes the open jaw of the claw.
        f.seam(P(k * 0.66, -0.09), P(k * 0.88, 0.235), lip * 2.5, INK, 5)
        f.seam(P(k * 0.77, 0.05), P(k * 0.93, 0.285), lip * 1.31, HOT, 6)
        f.tri(P(k * 0.45, 0.35), P(k * 0.93, 0.295), P(k * 0.84, 0.639), VERM, 6)
        f.tri(P(k * 0.49, 0.312), P(k * 0.67, 0.59), P(k * 0.68, 0.28), ORANGE, 6)
        f.seam(P(k * 0.53, 0.347), P(k * 0.82, 0.223), lip * 0.65, GOLD, 9)
        # Movable finger: curved, sweeping in over the eyes.
        Dbi, Dbo = P(k * 0.47, 0.515 + lift), P(k * 0.77, 0.55 + lift)
        Dmo = P(k * 0.57, 0.752 + lift)
        Dt = P(k * 0.28, 0.78 + lift)
        # Fixed finger: the outer blade, a garnet V of open jaw between.
        Fbi, Fbo = P(k * 0.80, 0.60 + lift), P(k * 0.96, 0.58 + lift)
        Fm = P(k * 0.90, 0.76 + lift)
        Ft = P(k * 0.78, 0.89 + lift)

        f.tri(A0, A1, E, BODY if right else LACQ, 4)
        f.tri(Pbi, Pbo, Pto, HOT if right else VERM, 6)
        f.tri(Pbi, Pto, Pti, ORANGE if right else LACQ, 6)
        f.tri(Dbi, Dbo, Dmo, ORANGE if right else VERM, 7)
        f.tri(Dbi, Dmo, Dt, BODY if right else LACQ, 7)
        f.tri(Fbi, Fbo, Fm, BODY if right else LACQ, 7)
        f.tri(Fbi, Fm, Ft, LACQ if right else GARNET, 7)
        # Gold rim down the outer palm and blade; cream teeth in the jaw.
        f.seam(_mix(Pbo, E, 0.3), Fm, lip * 0.46, GOLD if right else AMBER, 8)
        f.seam(_mix(Dbi, Dt, 0.12), _mix(Dbi, Dt, 0.88), lip * 0.22, CREAM, 8, hd=True)
        # Lacquer glint on the swollen palm.
        f.tri(_mix(Pbi, Pto, 0.30), _mix(Pbo, Pto, 0.35), _mix(Pbi, Pto, 0.62), tip, 9)

    s.limb()
    # --- z5-z7: the fluted carapace. ---
    Cc = P(0.0, -0.02)
    R0, R5 = P(0.0, 0.46), P(0.0, -0.60)
    ring = {}
    for k in (1, -1):
        ring[k] = (
            P(k * 0.39, 0.33),
            P(k * 0.609, 0.11),
            P(k * 0.598, -0.22),
        )
    rim_cols = {1: (BODY, VERM, ORANGE, LACQ), -1: (VERM, LACQ, VERM, GARNET)}
    for k in (1, -1):
        R1, R2, R3 = ring[k]
        cols = rim_cols[k]
        f.tri(Cc, R0, R1, cols[0], 5)
        f.tri(Cc, R1, R2, cols[1], 5)
        f.tri(Cc, R2, R3, cols[2], 5)
        f.tri(Cc, R3, R5, cols[3], 5)

    # Raised inner plate: a central ridge with a lit and a shaded flank.
    I0, I3 = P(0.0, 0.30), P(0.0, -0.38)
    for k in (1, -1):
        I1, I2 = P(k * 0.36, 0.18), P(k * 0.36, -0.20)
        f.tri(I0, I1, I3, ORANGE if k > 0 else BODY, 6)
        f.tri(I1, I2, I3, BODY if k > 0 else LACQ, 6)
        R2 = ring[k][1]
        f.seam(_mix(I1, R2, 0.12), _mix(I1, R2, 0.9), lip * 0.22, GILT, 7, hd=True)

    # Gold-edged shoulders and flanks; gilt brow line across the front.
    for k in (1, -1):
        R1, R2, R3 = ring[k]
        f.seam(_mix(R1, R2, 0.04), _mix(R1, R2, 0.96), lip * 0.5, GOLD, 7)
        f.seam(_mix(R2, R3, 0.04), _mix(R2, R3, 0.9), lip * 0.42, GOLD if k > 0 else AMBER, 7)
    f.seam(ring[-1][0], ring[1][0], lip * 0.4, GILT, 7)

    # --- z8-z11: the head spike at the very top. ---
    Sb, Sr, Sl = P(0.0, 0.40), P(0.11, 0.44), P(-0.11, 0.44)
    Tp = P(0.0, 0.97)
    f.tri(Sb, Sr, Tp, HOT, 8)
    f.tri(Sb, Tp, Sl, LACQ, 8)
    f.seam(_mix(Sr, Tp, 0.04), _mix(Sr, Tp, 0.9), lip * 0.34, GOLD, 9)
    f.tri(Tp, _mix(Tp, Sr, 0.3), _mix(Tp, Sb, 0.34), tip, 11)

    # A sunken shadow line, a bright serrated claw on either side and
    # white almond eyes. Keep every expression readable around 40 px.
    for k in (1, -1):
        f.tri(P(k * 0.07, 0.204), P(k * 0.20, 0.57), P(k * 0.607, 0.417), INK, 8)
        f.seam(P(k * 0.105, 0.218), P(k * 0.445, 0.29), lip * 2.14, INK, 8)
        f.seam(P(k * 0.152, 0.262), P(k * 0.367, 0.32), lip * 1.36, CREAM, 9)
        f.seam(P(k * 0.207, 0.249), P(k * 0.24, 0.308), lip * 0.80, INK, 10)
        f.seam(P(k * 0.069, 0.345), P(k * 0.43, 0.505), lip * 0.76, GOLD, 10)
        f.seam(P(k * 0.5, 0.497), P(k * 0.39, 0.67), lip * 0.64, CREAM, 11, True)
        f.seam(P(k * 0.075, 0.002), P(k * 0.373, -0.10), lip * 0.58, GARNET, 9)
        f.seam(P(k * 0.092, -0.09), P(k * 0.324, -0.18), lip * 0.42, GILT, 10, True)
        f.tri(P(k * 0.348, -0.12), P(k * 0.187, -0.269), P(k * 0.264, -0.417), INK, 9)
        f.tri(P(k * 0.328, -0.128), P(k * 0.225, -0.237), P(k * 0.279, -0.33), CREAM, 10)
        f.seam(P(k * 0.024, -0.534), P(k * 0.509, -0.382), lip * 0.4, GILT, 9)
        if r > 18:
            f.seam(P(k * 0.44, -0.318), P(k * 0.47, -0.216), lip * 0.63, ORANGE, 10, True)
            f.seam(P(k * 0.465, 0.024), P(k * 0.481, -0.121), lip * 0.42, GILT, 10, True)
