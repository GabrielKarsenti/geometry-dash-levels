"""Unagi: a moray eel head rising out of a coil, in Japanese woodblock relief.

carve(s, d, c, tip) paints over the bare navy ink field laid down by shade().
Local +y points to the hull apex. The drawing is authored facing +x (snout
and open mouth to the right) and mirrored with f.sun = -1 for odd serials.

Points are written in hull-relative units: y as a fraction of d.top above
the origin (or d.foot below it), x as a fraction of the ink field's own
half-width at that height (akagani._halfw). The eel therefore hugs the apex
and the foot of any kite, hexagon or shield hull.

The form, back to front:
- an abyssal teal ground over most of the hull (not its exact outline);
- a rear body coil sweeping across the right flank, pale lit top edge,
  dark bands, one group of brass flecks;
- a big gold mane (dorsal crest) of raked spikes on the left edge;
- a broad coiling neck rising from the foot, deep teal back, sea-green
  front, jade belly band, indigo eel stripes, a brass fleck group;
- the head curving up into the apex: stone cheek plate, lit jade crown,
  one fierce gold eye under a heavy indigo brow;
- a gaping indigo mouth with ivory serrations on both lips, an ivory fang
  at the lower jaw tip on the hull edge, and the ivory snout point with the
  animated warm metal `tip` at the apex.

c.serial picks the facing, the mane length, the gape, the stripe count and
the fleck placement. No randomness. No red anywhere.
"""

from .akagani import _halfw
from .garnet import _Sheet

# Palette: 12 colours plus the dynamic `tip`.
INK = "0b1630"  # dark indigo contours, gape, stripes, pupil
ABYSS = "0d2433"  # abyssal ground
DTEAL = "0b4650"  # deep teal shade
TEAL = "136b66"  # deep teal body
SEA = "1f8a6c"  # ocean green body
JADE = "46b07f"  # lit jade planes, belly band
PALE = "a8dcae"  # pale celadon light edge
STONE = "3c5f6e"  # weathered stone plates
BRASS = "a87a2c"  # warm brass, mane shade, flecks
GOLD = "f0b43a"  # gold mane, iris
GILT = "ffe08a"  # restrained foil
IVORY = "fff2d6"  # teeth and snout point

PALETTE = (INK, ABYSS, DTEAL, TEAL, SEA, JADE, PALE, STONE, BRASS, GOLD, GILT, IVORY)


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def _add(p, dx, dy):
    return (p[0] + dx, p[1] + dy)


def carve(s, d, c, tip):
    t, u = d.top, d.foot
    r = float(getattr(c, "radius", 24) or 24)
    j = int(getattr(c, "serial", 0) or 0)
    lip = min(2.0, 0.108 * r)

    # Deterministic per-hazard variation from the serial number.
    h = (j * 2654435761 + 97) % 4294967296
    v1 = (h % 251) / 250.0
    v2 = ((h // 251) % 241) / 240.0
    v3 = ((h // 60491) % 239) / 238.0
    ml = 0.84 + 0.16 * v1  # mane length
    jy = 0.60 + 0.06 * (v2 - 0.5)  # lower jaw tip height (gape)
    dy = 0.12 * (v3 - 0.5)  # fleck group drift
    stripes = 4 if (j // 2) % 2 else 3

    f = _Sheet(s, d, 1, relief=True)
    if j % 2:
        f.sun = -1  # face left on odd serials

    def P(p):
        x, y = p
        yy = y * t if y >= 0 else y * u
        return (x * _halfw(d, yy), yy)

    def T(a, b, q, col, z, hd=False):
        f.tri(P(a), P(b), P(q), col, z, hd=hd)

    def S(a, b, w, col, z, hd=False):
        f.seam(P(a), P(b), w, col, z, hd=hd)

    # --- z2: abyssal ground over most of the hull (4 calls). ---
    G0 = (0.0, 0.93)
    L1, R1 = (-0.93, 0.30), (0.93, 0.30)
    L2, R2 = (-0.90, -0.62), (0.90, -0.62)
    Gb = (0.0, -0.94)
    T(G0, L1, R1, DTEAL, 2)
    T(L1, L2, R1, ABYSS, 2)
    T(L2, R2, R1, ABYSS, 2)
    T(L2, Gb, R2, DTEAL, 2)

    s.limb("coil")
    # --- z3-z4: the rear coil across the right flank (6 calls). ---
    Ca, Cb, Cc = (-0.02, 0.08), (0.93, 0.14), (0.95, -0.40)
    Cd, Ce = (0.10, -0.48), (0.78, -0.88)
    T(Ca, Cb, Cc, TEAL, 3)
    T(Ca, Cc, Cd, DTEAL, 3)
    T(Cd, Cc, Ce, STONE, 3)
    S(_mix(Ca, Cb, 0.30), _mix(Ca, Cb, 0.95), lip * 0.9, PALE, 4)
    S((0.48, 0.11), (0.42, -0.44), lip * 1.2, INK, 4)
    S((0.78, 0.13), (0.72, -0.40), lip * 1.2, INK, 4)

    s.limb()
    # --- z4-z6: the big gold mane along the back (7 calls). ---
    nape, mend = (-0.48, 0.55), (-0.72, -0.40)
    T(nape, mend, (-0.94, 0.15), BRASS, 4)
    tips = ((-0.80, 0.86), (-0.97, 0.42), (-0.98, 0.20), (-0.98, -0.02), (-0.95, -0.30))
    for i in range(5):
        b0 = _mix(nape, mend, 0.2 * i)
        b1 = _mix(nape, mend, 0.2 * i + 0.2)
        sp = _mix(b0, tips[i], ml if i else 1.0)
        T(b0, b1, sp, BRASS if i % 2 else GOLD, 5)
    S(_mix(nape, tips[0], 0.10), _mix(nape, tips[0], 0.85), lip * 0.45, GILT, 6)

    # --- z5: the broad coiling neck rising from the foot (8 calls). ---
    B = ((-0.48, 0.55), (-0.62, 0.12), (-0.70, -0.35), (-0.45, -0.85), (0.05, -0.98))
    F = ((0.12, 0.38), (0.05, 0.02), (-0.02, -0.25), (0.18, -0.50), (0.55, -0.72))
    for i in range(4):
        back = DTEAL if i == 3 else TEAL
        front = TEAL if i == 3 else SEA
        T(B[i], F[i], B[i + 1], back, 5)
        T(F[i], F[i + 1], B[i + 1], front, 5)

    # --- z6: jade belly band along the front of the neck (3 calls). ---
    for i in range(3):
        S(_mix(F[i], B[i], 0.18), _mix(F[i + 1], B[i + 1], 0.18), lip * 1.8, JADE, 6)

    # --- z7: indigo contours and eel stripes (4 + 3..4 calls). ---
    S(B[0], B[1], lip * 1.0, INK, 7)
    S(B[1], B[2], lip * 1.0, INK, 7)
    S(F[0], F[1], lip * 0.9, INK, 7)
    S(F[1], F[2], lip * 0.9, INK, 7)
    for i in range(stripes):
        k = 0.5 if stripes == 3 else 0.35 + 0.3 * (i % 2)
        bk = _mix(B[i], B[i + 1], k)
        fr = _mix(_mix(F[i], F[i + 1], k), bk, 0.18)
        S(bk, fr, lip * 1.3, INK, 7)

    # --- z8-z9: two grouped brass fleck clusters (7 calls). ---
    Q = (-0.30, -0.08 + dy)
    T(_add(Q, -0.06, 0.03), _add(Q, 0.02, 0.07), _add(Q, 0.0, -0.02), BRASS, 8)
    T(_add(Q, 0.05, -0.04), _add(Q, 0.13, 0.0), _add(Q, 0.08, -0.11), GOLD, 8)
    T(_add(Q, -0.05, -0.09), _add(Q, 0.03, -0.07), _add(Q, -0.02, -0.16), BRASS, 8)
    T(_add(Q, 0.06, -0.05), _add(Q, 0.10, -0.03), _add(Q, 0.08, -0.08), GILT, 9, hd=True)
    Q2 = (0.60, -0.18 - dy)
    T(_add(Q2, -0.07, 0.04), _add(Q2, 0.02, 0.07), _add(Q2, -0.01, -0.03), BRASS, 5)
    T(_add(Q2, 0.04, -0.02), _add(Q2, 0.12, 0.02), _add(Q2, 0.08, -0.10), GOLD, 5)
    T(_add(Q2, -0.06, -0.10), _add(Q2, 0.02, -0.08), _add(Q2, -0.03, -0.17), BRASS, 5)

    s.limb("jaw")
    # --- z7-z8: the head curving up into the apex (7 calls). ---
    hinge = (0.12, 0.38)
    crown = (-0.28, 0.84)
    snout = (0.06, 0.99)
    U1 = (0.06, 0.90)
    jaw = (0.80, jy)
    T(nape, hinge, crown, TEAL, 7)
    T(crown, hinge, snout, SEA, 7)
    T(crown, (-0.02, 0.68), snout, JADE, 8)
    T(nape, (-0.02, 0.42), (-0.30, 0.50), STONE, 8)
    T(hinge, U1, jaw, INK, 8)
    T(hinge, (0.48, 0.16), jaw, SEA, 8)
    T((0.48, 0.16), (0.92, 0.32), jaw, DTEAL, 8)

    # --- z9: lip contours, jawline crease, restrained foil (4 calls). ---
    S(hinge, jaw, lip * 0.9, INK, 9)
    S(hinge, U1, lip * 0.9, INK, 9)
    S((-0.46, 0.50), (0.02, 0.40), lip * 0.8, INK, 9)
    S(_mix(crown, snout, 0.08), _mix(crown, snout, 0.80), lip * 0.45, GILT, 9)

    # --- z10: ivory serrations on both lips and the jaw-tip fang (8 calls). ---
    for i in range(4):
        k0 = 0.10 + 0.21 * i
        a = _mix(hinge, U1, k0)
        b = _mix(hinge, U1, k0 + 0.13)
        m = _mix(a, b, 0.5)
        T(a, b, _add(m, 0.17 - 0.02 * i, -0.05), IVORY, 10)
    for i in range(3):
        k0 = 0.18 + 0.24 * i
        a = _mix(hinge, jaw, k0)
        b = _mix(hinge, jaw, k0 + 0.13)
        m = _mix(a, b, 0.5)
        T(a, b, _add(m, -0.05, 0.14), IVORY, 10)
    T(_add(jaw, -0.10, -0.03), _add(jaw, 0.03, -0.06), _add(jaw, -0.01, 0.14), IVORY, 10)

    # --- z10-z11: the ivory snout point and the warm metal tip (2 calls). ---
    T(snout, (-0.12, 0.83), (0.07, 0.86), IVORY, 10)
    T(snout, (-0.05, 0.89), (0.05, 0.905), tip, 11)

    # --- z9-z12: one fierce eye under a heavy brow (5 calls). ---
    T((-0.36, 0.60), (-0.04, 0.72), (-0.10, 0.53), INK, 9)
    T((-0.30, 0.61), (-0.08, 0.69), (-0.12, 0.565), GOLD, 10)
    S((-0.20, 0.575), (-0.175, 0.685), lip * 0.7, INK, 11)
    S((-0.42, 0.66), (0.00, 0.775), lip * 1.3, INK, 11)
    S((-0.14, 0.655), (-0.10, 0.685), lip * 0.35, GILT, 12, hd=True)
