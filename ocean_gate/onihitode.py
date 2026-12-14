"""onihitode -- five-armed crown-of-thorns starfish (Ocean gate scenery).

Normalized API: carve(f, seed) draws with f.tri / f.seam only.
Uneven, curved, tapering rays in sunset orange and peach with plum and
coral shadows, spiny ridges, glowing ivory edges and ferocious ivory tips.
"""

import math

# palette (11 inks)
IV = "fff4dc"  # ivory tips, spines, highlights
IG = "ffe3b0"  # ivory glow edge
OR = "f26a1b"  # sunset orange
DO = "d04a1e"  # deep orange
PE = "ffaa70"  # peach
LP = "ffd3a4"  # light peach
CO = "e85a5a"  # coral
CD = "b8364c"  # deep coral shadow
PL = "7a2d5a"  # plum shadow
DP = "421a3e"  # dark plum groove
AM = "ffc04d"  # amber madreporite

RMAX = 1.415
LIGHT = (-0.6, 0.8)


def _clamp(p, rm=RMAX):
    x, y = float(p[0]), float(p[1])
    d = math.hypot(x, y)
    if d > rm:
        k = rm / d
        return (x * k, y * k)
    return (x, y)


def _c(g, t):
    cx, cy, a, L, bend, _W = g
    rr = 0.1 + (L - 0.1) * t
    th = a + bend * t * t
    return (cx + rr * math.cos(th), cy + rr * math.sin(th))


def _phi(g, t):
    _cx, _cy, a, L, bend, _W = g
    rr = 0.1 + (L - 0.1) * t
    return a + bend * t * t + math.atan2(rr * 2.0 * bend * t, L - 0.1)


def _w(g, t):
    W = g[5]
    return W * (1.0 - 0.71 * t) ** 1.06 + 0.015


def _n(g, t):
    p = _phi(g, t)
    return (-math.sin(p), math.cos(p))


def _u(g, t):
    p = _phi(g, t)
    return (math.cos(p), math.sin(p))


def _edge(g, t, side):
    c = _c(g, t)
    n = _n(g, t)
    w = _w(g, t) * side
    return (c[0] + n[0] * w, c[1] + n[1] * w)


def _add(p, v, k):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def carve(f, seed):
    s = int(seed)

    def h(k):
        v = math.sin(s * 12.9898 + k * 78.233 + 0.5) * 43758.5453
        return v - math.floor(v)

    def T(a, b, c, col, z, hd=False):
        f.tri(_clamp(a), _clamp(b), _clamp(c), col, z, hd=hd)

    def S(a, b, w, col, z, hd=False):
        rm = RMAX - w * 0.5
        f.seam(_clamp(a, rm), _clamp(b, rm), w, col, z, hd=hd)

    cx = 0.05 * (h(1) - 0.5)
    cy = -0.04 + 0.05 * (h(2) - 0.5)
    spin = math.radians(-10.0 + 20.0 * h(3))

    base_deg = [22.0, 90.0, 150.0, 214.0, 280.0]
    lens = [1.29, 1.39, 1.16, 1.34, 1.205]
    bends = [0.42, -0.3, 0.55, -0.48, 0.25]
    widths = [0.46, 0.38, 0.42, 0.48, 0.38]
    roll = s % 5

    arms = []
    for i in range(5):
        a = math.radians(base_deg[i] + (h(30 + i) - 0.5) * 14.0) + spin
        L = lens[(i + roll) % 5] + (h(40 + i) - 0.5) * 0.06
        bend = bends[(i + roll) % 5] * (0.8 + 0.4 * h(10 + i))
        W = widths[i] + (h(50 + i) - 0.5) * 0.06
        arms.append((cx, cy, a, L, bend, W))

    # plum / deep-orange webbing under the arms (irregular, not a disk)
    for i in range(5):
        g0 = arms[i]
        g1 = arms[(i + 1) % 5]
        col = PL if i % 2 == 0 else DO
        root = (cx, cy)
        left = _c(g0, 0.7)
        right = _c(g1, 0.69)
        half = g0[2] + ((g1[2] - g0[2]) % (math.pi * 2)) * 0.55
        v = (math.cos(half), math.sin(half))
        spine = _add(root, v, 1.06 + 0.18 * h(200 + i))
        T(root, left, spine, col, 2)
        T(root, spine, right, CD if i % 2 else PL, 2)
        T(_c(g0, 0.46), _add(root, v, 0.66), spine, OR, 3)
        S(_add(root, v, 0.86), spine, 0.031, IG, 3)

    ts = [0.0, 0.34, 0.62, 0.86]
    segcol = [(OR, CD), (PE, CO), (LP, OR)]

    for i, g in enumerate(arms):
        bend = g[4]
        nm = _n(g, 0.5)
        left_lit = (nm[0] * LIGHT[0] + nm[1] * LIGHT[1]) > 0.0
        cvx = -1.0 if bend > 0.0 else 1.0

        # faceted body: 3 segments x 2 tris
        for j in range(3):
            l0 = _edge(g, ts[j], 1.0)
            r0 = _edge(g, ts[j], -1.0)
            l1 = _edge(g, ts[j + 1], 1.0)
            r1 = _edge(g, ts[j + 1], -1.0)
            lit, dark = segcol[j]
            ca, cb = (lit, dark) if left_lit else (dark, lit)
            T(l0, l1, r0, ca, 4 + j)
            T(r0, l1, r1, cb, 4 + j)

        # ferocious ivory claw tip (reaches into the 1..1.42 band)
        tip = _add(_c(g, 1.0), _u(g, 1.0), 0.05)
        T(_edge(g, 0.86, 1.0), _edge(g, 0.86, -1.0), tip, IV, 10)

        # dark plum ridge groove following the curl
        S(_c(g, 0.06), _c(g, 0.46), 0.05, DP, 7)
        S(_c(g, 0.46), _c(g, 0.84), 0.035, DP, 7)

        # raised thorns on the convex side
        for k, t in enumerate((0.3, 0.6)):
            ht = 0.11 + 0.05 * h(60 + i * 3 + k)
            a0 = _edge(g, t - 0.06, cvx)
            b0 = _edge(g, t + 0.06, cvx)
            ap = _add(_add(_edge(g, t, cvx), _n(g, t), cvx * ht), _u(g, t), 0.05)
            T(a0, b0, ap, IV, 8)
        # optional thorn on the concave side (seed-dependent)
        if h(20 + i) > 0.4:
            t = 0.45
            a0 = _edge(g, t - 0.05, -cvx)
            b0 = _edge(g, t + 0.05, -cvx)
            ap = _add(_add(_edge(g, t, -cvx), _n(g, t), -cvx * 0.1), _u(g, t), 0.04)
            T(a0, b0, ap, IG, 8)

        # glowing ivory dangerous edge along the outer curve
        S(_edge(g, 0.5, cvx), _edge(g, 0.86, cvx), 0.032, IG, 9)

    # off-centre amber madreporite plate
    mx, my = cx + 0.13, cy + 0.07
    T((mx - 0.05, my - 0.03), (mx + 0.05, my - 0.02), (mx, my + 0.05), AM, 10)

    # tiny ivory ridge highlights on two arms
    for i in (1, 3):
        g = arms[i]
        n = _n(g, 0.6)
        T_side = 1.0 if (n[0] * LIGHT[0] + n[1] * LIGHT[1]) > 0.0 else -1.0
        p = _add(_c(g, 0.5), _n(g, 0.5), 0.06 * T_side)
        q = _add(_c(g, 0.72), _n(g, 0.72), 0.04 * T_side)
        S(p, q, 0.022, IV, 11, hd=True)
