"""Ocean gate close-up hazards: a vermilion staghorn coral and a volcanic spire shell.

carve(s, w, h, kind, j, tip) paints one upright hazard inside the local triangle
(0, h/2), (-w/2, -h/2), (w/2, -h/2) using only Tooth.cut and Tooth.seam.

Light falls from the upper left: left planes are lit, right planes sink into
rust, plum and crimson. Highlights are grouped on the crest, the growing tips
and the lit rim; nothing is scattered.

Containment: every design point is first placed in the closed triangle, then
pulled toward the incentre just far enough to clear each edge by an inset.
Cuts clear the edges by more than the 0.016 bleed that vectors.tri adds.
Seams clear them by half their width plus the 0.06 end overhang that
Canvas.line adds, so the whole drawn rectangle stays inside the triangle.
"""

import math

_CUT_INSET = 0.06
_SEAM_PAD = 0.08


def _mix(p, q, f):
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)


class _Frame:
    """Maps a unit design into the hazard triangle and guards every vertex."""

    def __init__(self, s, w, h):
        self.s = s
        self.w = w = max(abs(float(w)), 0.001)
        self.h = h = max(abs(float(h)), 0.001)
        self.side = math.hypot(w / 2, h)
        self.r = w * h / (w + 2 * self.side)
        self.cy = (h / 2) * (w - 2 * self.side) / (w + 2 * self.side)
        self.u = max(0.25, min(w / 25, h / 32))

    def at(self, sx, t):
        """sx in -1..1 across the width at height t; t in 0..1 from base to apex."""
        t = min(1.0, max(0.0, t))
        sx = min(1.0, max(-1.0, sx))
        return (sx * (self.w / 2) * (1 - t), -self.h / 2 + t * self.h)

    def gaps(self, p):
        x, y = p
        w, h, n = self.w, self.h, self.side
        foot = y + h / 2
        return (
            foot,
            (h * (x + w / 2) - (w / 2) * foot) / n,
            (h * (w / 2 - x) - (w / 2) * foot) / n,
        )

    def fit(self, p, d):
        r = self.r
        need = d * 1.0005 + 1e-6
        k = 1.0
        if need >= r:
            k = 0.0
        else:
            for e in self.gaps(p):
                if e < need:
                    k = min(k, (r - need) / (r - e))
        k = max(0.0, k)
        return (k * p[0], self.cy + k * (p[1] - self.cy))

    def cut(self, a, b, c, color, z, hd=False):
        d = _CUT_INSET
        self.s.cut(self.fit(a, d), self.fit(b, d), self.fit(c, d), color, z, hd=hd)

    def seam(self, a, b, width, color, z, hd=False):
        width = max(0.1, min(width * self.u, 1.6 * self.r - 2 * _SEAM_PAD))
        d = width / 2 + _SEAM_PAD
        self.s.seam(self.fit(a, d), self.fit(b, d), width, color, z, hd=hd)


def _coral(g, j, tip):
    """Staghorn coral with gilded tips."""
    A = g.at
    lift = (
        (0.0, 0.0, 0.0, 0.0),
        (0.04, -0.03, -0.03, 0.03),
        (-0.03, 0.04, 0.03, -0.02),
        (0.02, 0.02, -0.04, 0.0),
    )[j % 4]
    lean = ((j * 5) % 3 - 1) * 0.04

    # Indigo pool across the whole foot, lit on its left shoulder.
    g.cut(A(-1, 0), A(1, 0), A(0.05, 0.16), "1c1b4d", 1)
    g.cut(A(-0.62, 0), A(0.92, 0), A(0.24, 0.085), "0d0b27", 2)
    g.seam(A(-0.84, 0.045), A(-0.14, 0.11), 0.55, "3b418e", 3, hd=True)

    # A foot of blood coral and two offset plates connect the fork to its rock.
    for k in (-1, 1):
        g.cut(A(k * 0.96, 0.016), A(k * 0.92, 0.276), A(0, 0.051), "a01c20", 2)
        g.cut(A(k * 0.92, 0.271), A(k * 0.39, 0.116), A(0, 0.39), "e5532d", 3)
        g.seam(A(k * 0.93, 0.199), A(k * 0.14, 0.043), 1.31, "ffb445", 4)
        g.seam(A(k * 0.87, 0.236), A(k * 0.48, 0.148), 0.83, tip, 5, True)

    # Slender spurs, each a lit upper plane and a shaded lower plane.
    def limb(up, mid, low, end, lit, shade):
        g.cut(up, mid, end, lit, 4)
        g.cut(mid, low, end, shade, 4)
        g.seam(mid, _mix(mid, end, 0.94), 1.52, "ff7843", 5)
        g.seam(_mix(mid, end, 0.75), end, 1.03, tip, 6)
        return up, mid, low, end

    l1 = limb(
        A(-0.1, 0.25),
        A(-0.12, 0.205),
        A(-0.13, 0.16),
        A(-0.9 + lean, 0.44 + lift[0]),
        "e5532d",
        "7d1f2c",
    )
    r1 = limb(
        A(0.08, 0.33), A(0.1, 0.28), A(0.12, 0.23), A(0.9 + lean, 0.52 + lift[1]), "cf472e", "561430"
    )
    l2 = limb(
        A(-0.04, 0.555), A(-0.06, 0.505), A(-0.08, 0.455), A(-0.88, 0.7 + lift[2]), "f0602f", "8e2330"
    )
    r2 = limb(
        A(0.05, 0.655), A(0.065, 0.605), A(0.08, 0.555), A(0.86, 0.78 + lift[3]), "c9432c", "5a1631"
    )

    # Forks rising from the lower spurs.
    def fork(lim, f0, f1, end, col):
        a = _mix(lim[1], lim[3], f0)
        b = _mix(lim[1], lim[3], f1)
        g.cut(a, b, end, col, 4)
        return a, b, end

    forks = [
        (fork(l1, 0.5, 0.68, A(-0.64, 0.62), "dc4c2c"), "f6ecd4"),
        (fork(r1, 0.48, 0.66, A(0.62, 0.7), "a52b2c"), "ead3b0"),
    ]
    if j % 3 == 1:
        forks.append((fork(l2, 0.45, 0.62, A(-0.62, 0.86), "ee5a2d"), "f6ecd4"))

    # Warm red trunk, split into a lit and a plum plane.
    root, tl, tr, neck = A(0.01, 0.02), A(-0.23, 0.02), A(0.25, 0.02), A(0.0, 0.6)
    g.cut(tl, root, neck, "c4402c", 5)
    g.cut(root, tr, neck, "6a1a2f", 5)

    # The crest: a tall vermilion leader, non-HD.
    l0, lm, l1p, apex = A(-0.17, 0.36), A(0.01, 0.37), A(0.19, 0.36), A(0.0, 0.975)
    g.cut(l0, lm, apex, "ff5126", 6)
    g.cut(lm, l1p, apex, "b0282a", 6)

    # Milk-ivory growing tips; the brightest ones take the highlight channel.
    for lim, col in ((l1, "f6ecd4"), (r1, "ead3b0"), (l2, tip), (r2, "ead3b0")):
        up, _mid, low, end = lim
        g.cut(end, _mix(up, end, 0.78), _mix(low, end, 0.78), col, 7)
    for (a, b, end), col in forks:
        g.cut(end, _mix(a, end, 0.74), _mix(b, end, 0.74), col, 7)
    g.cut(apex, _mix(l0, apex, 0.8), _mix(l1p, apex, 0.8), tip, 7)

    # Grouped light on the sun side, rust and plum on the far side.
    edge = _mix(l0, lm, 0.3)
    g.seam(_mix(edge, apex, 0.06), _mix(edge, apex, 0.78), 0.55, "ffa774", 8)
    for lim, col, f0, f1, wd in (
        (l1, "ff9466", 0.12, 0.7, 0.45),
        (l2, "ffa070", 0.12, 0.7, 0.45),
        (r1, "f07a50", 0.3, 0.62, 0.4),
    ):
        rail = _mix(lim[0], lim[1], 0.3)
        g.seam(_mix(rail, lim[3], f0), _mix(rail, lim[3], f1), wd, col, 8, hd=True)
    belly = _mix(r2[2], r2[1], 0.3)
    g.seam(_mix(belly, r2[3], 0.1), _mix(belly, r2[3], 0.6), 0.4, "3f0f33", 8, hd=True)
    lit = _mix(tl, root, 0.25)
    g.seam(_mix(lit, neck, 0.05), _mix(lit, neck, 0.5), 0.5, "e2683f", 8, hd=True)
    rust = _mix(tr, root, 0.3)
    g.seam(A(0, 0.11), A(0, 0.928), 1.87, "ff7748", 6)
    g.seam(A(0, 0.729), A(0, 0.992), 1.21, tip, 7)
    g.seam(_mix(rust, neck, 0.08), _mix(rust, neck, 0.55), 0.55, "9a3b22", 8, hd=True)
    g.seam(A(-0.26, 0.035), A(0.3, 0.035), 0.5, "6b2140", 6, hd=True)


def _nautilus(g, j, tip):
    """Volcanic spire shell with a pale crest."""
    A = g.at
    jit = ((j * 7) % 5 - 2) * 0.008
    tilt = 0.03 + (j % 3) * 0.008
    foot, crown = 0.1, 0.97
    left0, mid0, right0, apex = A(-0.9, foot), A(0.02, foot), A(0.9, foot), A(0.0, crown)

    def rim(side, t):
        return _mix(left0 if side < 0 else right0, apex, (t - foot) / (crown - foot))

    # Black foot across the full width with a glowing red seam.
    g.cut(A(-1, 0), A(1, 0), A(0.0, 0.3), "120a12", 1)
    r0, r1, r2 = A(-0.9, 0.03), A(0.95, 0.025), A(-0.1, 0.085)
    g.cut(r0, r1, r2, "a01c20", 2)
    g.seam(
        _mix(_mix(r0, r1, 0.12), r2, 0.35),
        _mix(_mix(r0, r1, 0.7), r2, 0.35),
        0.45,
        "ff5a2e",
        3,
        hd=True,
    )

    # The spire: lit volcanic plane and a crimson shadow plane.
    g.cut(left0, mid0, apex, "e4512a", 3)
    g.cut(mid0, right0, apex, "6c1726", 3)

    g.seam(left0, apex, 1.44, "ff8852", 6)
    g.seam(right0, _mix(right0, apex, 0.88), 1.07, "f15a32", 6, True)
    g.cut(apex, A(-0.7, 0.71), A(0.61, 0.818), tip, 7)
    ts = [t + jit for t in (0.27, 0.43, 0.57, 0.69, 0.8)]
    lines = [(left0, right0)] + [(rim(-1, t - tilt), rim(1, t + tilt)) for t in ts]
    glow = ("e9602c", "f06c31", "f77a36", "fd8a3e", "ffa04a")
    gold = ("e8a332", "f0ae38", "f5b941", "fac44e", "ffd166")
    for i in range(5):
        lo, up = lines[i], lines[i + 1]
        # Shoulder light just under each suture, tapering to the right.
        g.cut(_mix(up[0], up[1], 0.02), _mix(up[0], up[1], 0.5), _mix(lo[0], up[0], 0.5), glow[i], 4)
        # Shadow pooled low on the far side of each whorl.
        g.cut(
            _mix(lo[0], lo[1], 0.55),
            _mix(lo[0], lo[1], 0.99),
            _mix(up[0], up[1], 0.97),
            "3e0d1f",
            4,
            hd=True,
        )
        # Golden sloping flute.
        g.seam(_mix(lo[0], lo[1], 0.3), _mix(up[0], up[1], 0.13), 0.45, gold[i], 5)
    if j % 2:
        lo, up = lines[0], lines[1]
        g.seam(_mix(lo[0], lo[1], 0.7), _mix(up[0], up[1], 0.58), 0.4, "9c6a24", 5, hd=True)
    for a, b in lines[1:]:
        g.seam(a, b, 0.55, "2a0716", 6)

    # Ivory apex with the highlight channel on its sunward face.
    top = lines[5]
    g.cut(apex, _mix(top[0], apex, 0.35), _mix(top[1], apex, 0.35), "f4e9cf", 7)
    g.cut(apex, _mix(top[0], apex, 0.55), _mix(_mix(top[0], top[1], 0.45), apex, 0.6), tip, 8)

    # Lit rim down the left flank of the spire (crest, non-HD).
    flank = _mix(left0, mid0, 0.06)
    g.seam(_mix(flank, apex, 0.04), _mix(flank, apex, 0.8), 0.5, "ffb455", 7)

    # Flared lip sweeping to the right corner, with a dark aperture.
    p0, p1, p2 = A(0.05, 0.11), A(0.97, 0.012), A(0.6, 0.27)
    c = ((p0[0] + p1[0] + p2[0]) / 3, (p0[1] + p1[1] + p2[1]) / 3)
    g.cut(p0, p1, p2, "ff9f42", 7)
    g.cut(_mix(p0, c, 0.55), _mix(p1, c, 0.35), _mix(p2, c, 0.5), "2a0614", 8)
    g.seam(
        _mix(_mix(p0, p2, 0.08), c, 0.15), _mix(_mix(p0, p2, 0.9), c, 0.15), 0.4, "ffd77a", 9, hd=True
    )


def carve(s, w, h, kind, j, tip):
    g = _Frame(s, w, h)
    j = int(j)
    if kind == "coral":
        _coral(g, j, tip)
    elif kind == "nautilus":
        _nautilus(g, j, tip)
    else:
        raise ValueError(f"unknown hazard kind: {kind!r}")
