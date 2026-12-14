"""minokasago -- gold-and-black striped lionfish, swimming side profile.

Ocean gate, eighth atelier. Normalized API: carve(f, seed).
Facing left: jagged mouth at -x, tail streaming to +x, tall needle crest
rising into the 1..1.42 band, buttery ivory pectoral fan sweeping down/back.
Only f.tri / f.seam are used. 70 (even seed) or 72 (odd seed) primitives.
"""

import math

BLACK = "140d0b"
GOLD = "e8a92b"
AMBER = "c4661a"
CREAM = "f4e2b8"
IVORY = "fff7dc"
BUTTER = "fbe7a1"
FINSH = "d6a852"
MAROON = "5c2116"
EYE = "ff9a1f"
PUPIL = "05060c"
RUST = "8c4619"

LIM = 1.41  # hard limit is 1.42; keep a small margin


def carve(f, seed):
    s = int(seed)

    def jit(a, b):
        # deterministic value in [-1, 1]
        return ((s * a + b * 7 + 3) % 11 - 5) / 5.0

    rot = 0.09 * jit(37, 1)  # whole-body pitch
    fan = 0.5 + 0.5 * jit(13, 2)  # pectoral spread 0..1
    sw = 0.07 * jit(29, 3)  # tail swing
    n = 7 + (s % 2)  # dorsal spine count (7 or 8)
    ca, sa = math.cos(rot), math.sin(rot)

    def P(p, lim=LIM):
        x = p[0] * 1.12 * ca - p[1] * sa * 1.24
        y = p[0] * 1.12 * sa + p[1] * ca * 1.24
        d = math.hypot(x, y)
        if d > lim:
            k = lim / d
            x *= k
            y *= k
        return (round(x, 4), round(y, 4))

    def T(a, b, c, col, z, hd=False):
        f.tri(P(a), P(b), P(c), col, z, hd=hd)

    def S(a, b, w, col, z, hd=False):
        lim = LIM - 0.5 * w
        f.seam(P(a, lim), P(b, lim), w, col, z, hd=hd)

    def add(b, d, t):
        return (b[0] + d[0] * t, b[1] + d[1] * t)

    def reach(b, d, r):
        # length along unit d from b until radius r
        bd = b[0] * d[0] + b[1] * d[1]
        bb = b[0] * b[0] + b[1] * b[1]
        return -bd + math.sqrt(max(bd * bd - bb + r * r, 0.0))

    def prof(x):
        t = min(1.0, max(0.0, (x + 0.92) / 1.56))
        sv = max(0.0, math.sin(math.pi * t)) ** 0.75
        return 0.06 + 0.40 * sv, -0.06 - 0.34 * sv

    def top(x):
        return prof(x)[0]

    def bot(x):
        return prof(x)[1]

    # ---- dorsal crest: striped membranes (z3) + ivory needle spines (z4)
    bases, dirs, lens = [], [], []
    for i in range(n):
        u = i / (n - 1.0)
        xb = -0.52 + 0.80 * u
        b = (xb, top(xb) - 0.03)
        a = 2.0 - 0.95 * u + 0.05 * jit(7, 10 + i)
        d = (math.cos(a), math.sin(a))
        r = 1.39 - 0.14 * abs(u - 0.25) - (0.09 if i % 2 else 0.0)
        bases.append(b)
        dirs.append(d)
        lens.append(reach(b, d, r))
    mcols = [RUST, CREAM, MAROON, CREAM]
    for i in range(n - 1):
        p = add(bases[i], dirs[i], 0.62 * lens[i])
        q = add(bases[i + 1], dirs[i + 1], 0.40 * lens[i + 1])
        T(bases[i], p, q, mcols[i % 4], 3)
    for i in range(n):
        b, d = bases[i], dirs[i]
        pp = (-d[1], d[0])
        T(add(b, pp, -0.04), add(b, pp, 0.04), add(b, d, lens[i]), IVORY, 4)

    f.s.limb("tail", root=f.fit(P((0.6, 0)), 0.095))
    # ---- tail flowing back to the right
    T((0.60, 0.08), (1.26, 0.50 + sw), (1.04, 0.05 + 0.5 * sw), CREAM, 3)
    T((0.60, -0.08), (1.22, -0.46 + sw), (1.04, -0.01 + 0.5 * sw), CREAM, 3)
    T((0.58, 0.10), (0.58, -0.10), (1.06, 0.02 + 0.5 * sw), AMBER, 4)
    S((0.84, 0.28 + 0.7 * sw), (0.84, -0.26 + 0.7 * sw), 0.05, BLACK, 5)
    S((1.08, 0.36 + 0.8 * sw), (1.10, 0.10 + 0.6 * sw), 0.045, BLACK, 5)
    S((0.64, 0.105), (1.26, 0.50 + sw), 0.03, IVORY, 5)
    S((0.64, -0.10), (1.22, -0.46 + sw), 0.03, IVORY, 5)

    f.s.limb()
    # ---- soft dorsal and anal fins
    T((0.26, top(0.26) - 0.03), (0.56, top(0.56) - 0.02), (0.76, 0.44 + sw), RUST, 4)
    S((0.40, top(0.40) - 0.02), (0.70, 0.40 + sw), 0.025, CREAM, 5)
    T((0.14, bot(0.14) + 0.03), (0.50, bot(0.50) + 0.02), (0.74, -0.50 + sw), RUST, 4)
    S((0.22, bot(0.22) + 0.02), (0.70, -0.52 + sw), 0.03, IVORY, 5)

    # ---- body: slanted bold bands (z5) with cream hairlines (z6)
    xs = [-0.92, -0.68, -0.56, -0.36, -0.24, -0.02, 0.10, 0.32, 0.42, 0.64]
    bcols = [AMBER, BLACK, CREAM, BLACK, GOLD, BLACK, CREAM, BLACK, GOLD]
    sl = 0.07
    edges = []
    for i, x in enumerate(xs):
        k = 0.0 if i in (0, len(xs) - 1) else sl
        edges.append(((x + k, top(x + k)), (x - k, bot(x - k))))
    for i in range(len(bcols)):
        t0, b0 = edges[i]
        t1, b1 = edges[i + 1]
        T(t0, t1, b1, bcols[i], 5)
        T(t0, b1, b0, bcols[i], 5)
    for i in (1, 3, 5, 7):
        m = 0.5 * (xs[i] + xs[i + 1])
        e = sl * 0.85
        S((m + e, top(m + e) - 0.05), (m - e, bot(m - e) + 0.05), 0.022, CREAM, 6)

    # ---- head markings and supraocular tentacle
    S((-0.86, 0.12), (-0.80, -0.12), 0.045, BLACK, 6)
    S((-0.78, 0.19), (-0.89, 0.05), 0.03, CREAM, 6)
    S((-0.68, 0.24), (-0.80, 0.50), 0.03, IVORY, 6)

    # ---- jagged mouth
    T((-0.80, 0.03), (-1.08, 0.02), (-1.05, -0.12), MAROON, 6)
    T((-0.86, 0.12), (-1.07, 0.03), (-0.84, 0.01), AMBER, 7)
    T((-0.84, -0.03), (-1.06, -0.10), (-0.78, -0.17), GOLD, 7)
    T((-1.02, 0.03), (-0.98, 0.03), (-1.00, -0.025), IVORY, 8)
    T((-0.94, 0.025), (-0.90, 0.025), (-0.92, -0.03), IVORY, 8)
    T((-0.99, -0.085), (-0.95, -0.095), (-0.965, -0.035), IVORY, 8)

    # ---- pelvic fin
    T((-0.66, -0.20), (-0.52, -0.26), (-0.86, -0.72), RUST, 7)
    S((-0.62, -0.22), (-0.88, -0.76), 0.03, IVORY, 7)

    f.s.limb("fan", root=f.fit(P((-0.4, -0.16)), 0.095))
    # ---- pectoral fan: membranes (z8) + buttery rays (z9)
    root = (-0.40, -0.16)
    a0 = -1.82 - 0.12 * fan
    a1 = -0.38 + 0.14 * fan
    pd, pl = [], []
    for k in range(5):
        u = k / 4.0
        a = a0 + (a1 - a0) * u
        d = (math.cos(a), math.sin(a))
        r = 1.06 + 0.16 * math.sin(math.pi * (0.3 + 0.7 * u)) - (0.05 if k % 2 else 0.0)
        pd.append(d)
        pl.append(reach(root, d, r))
    for k in range(4):
        p = add(root, pd[k], 0.88 * pl[k])
        q = add(root, pd[k + 1], 0.88 * pl[k + 1])
        T(root, p, q, FINSH if k % 2 == 0 else CREAM, 8)
    for k in range(5):
        d = pd[k]
        pp = (-d[1], d[0])
        T(add(root, pp, -0.035), add(root, pp, 0.035), add(root, d, pl[k]), BUTTER, 9)

    f.s.limb()
    # ---- fierce angled eye
    T((-0.80, 0.10), (-0.60, 0.19), (-0.64, 0.05), EYE, 10)
    T((-0.71, 0.11), (-0.65, 0.155), (-0.655, 0.09), PUPIL, 11)
    T((-0.85, 0.13), (-0.55, 0.28), (-0.60, 0.21), BLACK, 11)
    T((-0.685, 0.14), (-0.668, 0.15), (-0.672, 0.128), IVORY, 12, hd=True)
