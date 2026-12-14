"""uzushio.py - Ocean gate, eighth atelier.

A curling whirlpool wave in layered Hokusai blues: a dark swell base, a
spiralling ribbon that brightens from prussian to turquoise as it curls
inward, pale seafoam tracing the inner curl, a hairline antique-gold vein on
the inside face, and jagged ivory foam claws rising over the crest (tips out
to radius ~1.38).

API: carve(f, seed) using only f.tri and f.seam, normalized radius units.
Primitive count is fixed at 74 for every seed (57 tri + 17 seam).
"""

import math

# palette (11 distinct inks)
SHADOW = "081733"
DEEP = "0b1f4a"
PRUSSIAN = "123a7a"
MID = "1d5fa8"
LIGHT = "2a86b8"
TURQ = "3fb5c4"
PALE_TURQ = "7fdad6"
FOAM = "cfeee6"
IVORY = "fff6dc"
SPARK = "fffdf2"
GOLD = "c9a24a"

LIMIT = 1.42


def _cl(p, lim):
    d = math.hypot(p[0], p[1])
    if d > lim:
        s = lim / d
        return (p[0] * s, p[1] * s)
    return (p[0], p[1])


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def carve(f, seed):
    seed = int(seed)

    def h(i):
        x = math.sin(seed * 12.9898 + i * 78.233 + 0.5) * 43758.5453
        return x - math.floor(x)

    def j(i):
        return h(i) * 2.0 - 1.0

    def tr(a, b, c, col, z, hd=False):
        f.tri(_cl(grow(a), 1.415), _cl(grow(b), 1.415), _cl(grow(c), 1.415), col, z, hd=hd)

    def grow(a):
        return (a[0] * 1.17, a[1] * 1.11)

    def sm(a, b, w, col, z, hd=False):
        lim = LIMIT - w * 0.5 - 0.005
        f.seam(_cl(grow(a), lim), _cl(grow(b), lim), w, col, z, hd=hd)

    # seeded pose: curl centre, slight tilt, overall swell scale
    cx = 0.12 + 0.05 * j(1)
    cy = 0.02 + 0.04 * j(2)
    rot = math.radians(6.0 * j(3))
    sc = 1.0 + 0.03 * j(4)

    def polar(adeg, r):
        a = math.radians(adeg) + rot
        return (cx + r * math.cos(a), cy + r * math.sin(a))

    def body(adeg, r):
        return _cl(polar(adeg, r), 0.99)

    # ---- swell base (z 2): woodblock bands under the curl -------------
    T = [(-0.97, -0.02), (-0.45, -0.30), (0.05, -0.20), (0.45, -0.30), (0.80, -0.05)]
    T = [_cl((p[0], p[1] + 0.04 * j(70 + i)), 0.99) for i, p in enumerate(T)]
    B = [
        (-0.965, -0.170),
        (-0.630, -0.751),
        (-0.085, -0.976),
        (0.490, -0.849),
        (0.888, -0.414),
        (0.965, 0.170),
    ]
    B = [_cl(p, 0.99) for p in B]
    for k in range(4):
        col = DEEP if k % 2 == 0 else PRUSSIAN
        tr(T[k], T[k + 1], B[k + 1], col, 2)
        tr(T[k], B[k + 1], B[k], col, 2)
    tr(T[4], B[5], B[4], DEEP, 2)

    # small wavelet fangs on the swell (z 3)
    for k, (wx, wy) in enumerate(((-0.50, -0.66), (0.30, -0.74))):
        wx += 0.05 * j(80 + k)
        base = _cl((wx - 0.15, wy - 0.03), 0.99)
        mid = _cl((wx + 0.10, wy - 0.06), 0.99)
        top = _cl((wx + 0.02 + 0.04 * j(82 + k), wy + 0.13), 0.99)
        tr(base, mid, top, FOAM, 3)

    # ---- spiral ribbon stations ---------------------------------------
    ST = [
        (205, 1.02, 0.50),
        (160, 1.00, 0.48),
        (115, 0.98, 0.44),
        (70, 0.93, 0.40),
        (25, 0.82, 0.33),
        (-25, 0.63, 0.25),
        (-80, 0.43, 0.16),
        (-130, 0.26, 0.07),
    ]
    A, RO, RI = [], [], []
    for i, (a, ro, ri) in enumerate(ST):
        A.append(a + 4.0 * j(10 + i))
        RO.append(ro * sc + 0.03 * j(20 + i))
        RI.append(max(0.04, ri + 0.03 * j(30 + i)))

    def ro_at(a):
        for i in range(len(A) - 1):
            if A[i] >= a >= A[i + 1]:
                t = (A[i] - a) / (A[i] - A[i + 1])
                return RO[i] + (RO[i + 1] - RO[i]) * t
        return RO[3]

    O = [body(A[i], RO[i]) for i in range(8)]
    M = [body(A[i], RI[i] + 0.52 * (RO[i] - RI[i])) for i in range(8)]
    I = [body(A[i], RI[i]) for i in range(8)]

    # hollow of the curl, ink-dark shadow (z 3)
    tr(body(150, 0.38), body(75, 0.34), body(225, 0.10), SHADOW, 3)

    # ribbon: outer back band (z 4) and inner face band (z 5)
    OUTC = [PRUSSIAN, PRUSSIAN, MID, MID, LIGHT, LIGHT, TURQ]
    INC = [MID, LIGHT, LIGHT, TURQ, TURQ, PALE_TURQ, PALE_TURQ]
    for i in range(7):
        tr(O[i], O[i + 1], M[i + 1], OUTC[i], 4)
        tr(O[i], M[i + 1], M[i], OUTC[i], 4)
        tr(M[i], M[i + 1], I[i + 1], INC[i], 5)
        tr(M[i], I[i + 1], I[i], INC[i], 5)

    # flowing striations on the back of the wave (z 6)
    S = [body(A[i], RI[i] + 0.80 * (RO[i] - RI[i])) for i in range(4)]
    for i in range(3):
        sm(S[i], S[i + 1], 0.03, LIGHT, 6)

    # pale seafoam tracing the inward curl (z 7)
    for i in range(1, 7):
        w = 0.062 - 0.005 * (i - 1)
        sm(I[i], I[i + 1], w, FOAM, 7)

    # hairline antique-gold vein on the inside face (z 8)
    G = [body(A[i], RI[i] + 0.24 * (RO[i] - RI[i])) for i in range(2, 7)]
    for i in range(4):
        sm(G[i], G[i + 1], 0.022, GOLD, 8)

    # ---- jagged ivory foam claws over the crest (z 9/10/12) -----------
    CA = [148, 120, 95, 68, 40, 12]
    CL = [0.22, 0.32, 0.40, 0.42, 0.34, 0.24]
    for k in range(6):
        ac = CA[k] + 5.0 * j(40 + k)
        rc = ro_at(ac)
        L = CL[k] + 0.06 * j(50 + k)
        hook = 9.0 + 9.0 * h(60 + k)
        b1 = body(ac + 7.0, rc - 0.07)
        b2 = body(ac - 7.0, rc - 0.07)
        tip = _cl(polar(ac - hook, rc + L), 1.38)
        q1 = _lerp(b2, tip, 0.22)
        q2 = _lerp(b2, tip, 0.58)
        t2 = _cl(polar(ac - hook - 16.0, rc + 0.62 * L), 1.38)
        tr(q1, q2, t2, FOAM, 9)
        tr(b1, b2, tip, IVORY, 10)
        if k in (1, 2, 3):
            tr(tip, _lerp(tip, b1, 0.16), _lerp(tip, b2, 0.11), SPARK, 12, hd=True)

    # flung spray shards between the claws (z 9)
    for k, a0 in enumerate((107.0, 54.0)):
        a = a0 + 6.0 * j(90 + k)
        c = _cl(polar(a, ro_at(a) + 0.36), 1.30)
        tr((c[0], c[1] + 0.06), (c[0] - 0.04, c[1] - 0.03), (c[0] + 0.045, c[1] - 0.025), IVORY, 9)

    # glowing ivory dangerous edge along the crest (z 11)
    for i in range(1, 5):
        sm(O[i], O[i + 1], 0.05, IVORY, 11)

    # counts: tri 9+2+1+28+12+3+2 = 57, seam 3+6+4+4 = 17, total 74
