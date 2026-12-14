"""Garnet: sun-kissed folded-paper coral cut inside the existing dark hull.

cut(painter, d, c, tip) is a drop-in replacement for points.point only.
The dark field and bevels drawn by points.shade stay underneath. Here the
whole hull is folded into planes that meet at one sharp tip: a shadow side
in deep lacquer reds, a sunlit side with a bright main plane, a pale shard
at the tip and one sun-kissed edge. The black flanks become paper in shade,
so the shape reads as one solid folded object and not a badge on a shield.

Every triangle vertex and seam end is pulled inside the intersection of the
commissioned safe polygon and the drawn field, inset by the stroke's own
bleed or half thickness. A stroke that cannot fit is not drawn.
"""

import math

_TOL = 1e-3
_TRI = 0.045  # tri() bleed is at most ~0.026 in local units


def _hull(pts):
    """Convex hull, counterclockwise (monotone chain)."""
    pts = sorted({(round(x, 6), round(y, 6)) for x, y in pts})
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    low, up = [], []
    for p in pts:
        while len(low) >= 2 and cross(low[-2], low[-1], p) <= 0:
            low.pop()
        low.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return low[:-1] + up[:-1]


def _planes(poly):
    """Inward unit normals: a point x is inside when n.x - k >= 0."""
    out = []
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        if n < 1e-9:
            continue
        nx, ny = -dy / n, dx / n
        out.append((nx, ny, nx * x0 + ny * y0))
    return out


def _safe(d):
    """The commissioned containment polygon."""
    a, t, u, hi, lo = d.width, d.top, d.foot, d.high, d.low
    pts = [(0, 0.98 * t)]
    for k in (-1, 1):
        pts += [(k * 0.93 * a, 0.87 * hi), (k * 0.79 * a, -0.39 * u)]
        if abs(lo - u) < _TOL:
            pts.append((k * 0.35 * a, -0.79 * u))
    if abs(lo - u) >= _TOL:
        pts.append((0, -0.93 * u))
    return _hull(pts)


def _field(d):
    """A conservative trace of the dark field that shade() lays down."""
    a, t, u, hi, lo = d.width, d.top, d.foot, d.high, d.low
    if hi + lo < 0.001:
        m = (t - u) / 2
        return _hull([(0, t), (-a, m), (0, -u), (a, m)])
    pts = [(-a, hi), (a, hi)]
    if t - hi > 0.09:
        pts.append((0, t))
    if abs(u - lo) < 0.001:
        e = 1.41421356237 * u - a
        f = 0.41421356237 * u
        pts += [(-a, -e), (a, -e), (-f, -u), (f, -u)]
    else:
        pts += [(-a, -lo), (a, -lo)]
        if u - lo > 0.09:
            pts.append((0, -u))
    return _hull(pts)


def _grain(*v):
    """Deterministic 0..1 variation, so neighbouring teeth are not clones."""
    x = sum((i + 1.37) * 1.6180339 * float(q) for i, q in enumerate(v))
    return (math.sin(x * 12.9898 + 78.233) * 43758.5453) % 1.0


def _mix(p, q, f):
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)


class _Sheet:
    """Draws in a 'sun frame' (+x faces the light) and clamps into the hull."""

    def __init__(self, s, d, sun, *, relief=False):
        self.s = s
        self.sun = sun
        # Reliefs can engrave right up to the ink. Both paths are clipped
        # to the true field, including the line half-width on the return.
        self.pl = ([] if relief else _planes(_safe(d))) + _planes(_field(d))
        u, t = d.foot, d.top
        best = None
        for i in range(17):
            y = -0.85 * u + (0.9 * t + 0.85 * u) * i / 16
            room = min((ny * y - k for nx, ny, k in self.pl), default=-1)
            if best is None or room > best[0]:
                best = (room, (0.0, y))
        self.o = best[1]

    def fit(self, p, m):
        cx, cy = self.o
        px, py = p[0] * self.sun, p[1]
        lam = 1.0
        for nx, ny, k in self.pl:
            room = nx * cx + ny * cy - k - m
            if room < 0:
                return None
            dv = nx * (px - cx) + ny * (py - cy)
            if dv < 0:
                lam = min(lam, room / -dv)
        return (cx + lam * (px - cx), cy + lam * (py - cy))

    def tri(self, a, b, c, col, z, hd=False):
        q = [self.fit(p, _TRI) for p in (a, b, c)]
        if None in q:
            return
        (ax, ay), (bx, by), (cx, cy) = q
        if abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) < 0.02:
            return
        self.s.cut(q[0], q[1], q[2], col, z, hd=hd)

    def fan(self, apex, chain, cols, z):
        for i in range(len(chain) - 1):
            if chain[i] != chain[i + 1]:
                self.tri(apex, chain[i], chain[i + 1], cols[min(i, len(cols) - 1)], z)

    def seam(self, a, b, w, col, z, hd=False):
        if w < 0.05:
            return
        m = math.hypot(0.06, w / 2) + 0.02
        p, q = self.fit(a, m), self.fit(b, m)
        if p is None or q is None or math.hypot(q[0] - p[0], q[1] - p[1]) < 0.12:
            return
        self.s.seam(p, q, w, col, z, hd=hd)


def cut(painter, d, c, tip):
    a, t, u, hi, lo = d.width, d.top, d.foot, d.high, d.low
    deep = abs(lo - u) < _TOL
    kind = d.design if d.design in ("ridge", "fin", "tooth") else "tooth"
    r = float(getattr(c, "radius", 14) or 14)
    beat = float(getattr(c, "beat", 0) or 0)
    hot = 112 < beat < 129 or 145.9 < beat < 159 or 168 < beat
    tier = 0 if r < 13.5 else 2 if r >= 17 else 1
    lip = min(2, 0.108 * r)
    g1 = _grain(beat, a, t, u, getattr(d, "angle", 0) or 0)
    g2 = _grain(beat + 3.7, u, a, t)

    # Lone teeth vary their light; a shore ridge shares one sun so the
    # cluster reads as one range; a fin is lit along its leading edge.
    sun = 1 if kind == "ridge" else -1 if kind == "fin" else (1 if g1 < 0.5 else -1)
    sh = _Sheet(painter, d, sun)

    # Key points in the sun frame (+x = lit side). Clamped later.
    T = (0.0, 0.98 * t)
    Ss, Sd = (0.93 * a, 0.87 * hi), (-0.93 * a, 0.87 * hi)
    Ws, Wd = (0.79 * a, -0.39 * u), (-0.79 * a, -0.39 * u)
    if deep:
        Bs, Bd = (0.35 * a, -0.79 * u), (-0.35 * a, -0.79 * u)
    else:
        Bs = Bd = (0.0, -0.93 * u)

    # Foot of the main crease: off-centre toward the shade.
    if kind == "fin":
        kf, kq = 0.05 + 0.18 * g2, 0.30 + 0.16 * g2
    elif kind == "ridge":
        kf, kq = 0.42 + 0.16 * g2, 0.02 + 0.08 * g2
    else:
        kf, kq = 0.24 + 0.2 * g2, 0.10 + 0.16 * g2
    if deep:
        K = _mix(Bd, Bs, kf)
        shade_chain = [Sd, Wd, Bd, K]
        sun_chain = [K, Bs, Ws, Ss]
    else:
        K = _mix(Bs, Wd, kq)
        shade_chain = [Sd, Wd, K]
        sun_chain = [K, Bs, Ws, Ss]

    if kind == "ridge":
        D1, D2, M2, M1 = (
            ("240b1f", "330e22", "63162a", "7f1d28")
            if hot
            else ("1d0a1c", "2b0d20", "561426", "761b27")
        )
        LIT = "c63c22" if hot else "b8321f"
    else:
        D1, D2, M2, M1 = (
            ("2b0d21", "441226", "93252a", "72192a")
            if hot
            else ("230c1e", "3a1024", "88222a", "681828")
        )
        LIT = "d84424" if hot else "c9381f"
    EDGE = "ff9d54"

    # z3: the whole hull folded into two lacquer planes meeting at the tip.
    sh.fan(T, shade_chain, [D1, D2], 3)
    sun_cols = [M2] * (len(sun_chain) - 2) + [M1]
    sh.fan(T, sun_chain, sun_cols, 3)

    if kind == "tooth":
        # Standing alone: the full pyramid, one big lit plane, a lit fold
        # inside the shade, and a reflected keel at the foot.
        sh.tri(T, _mix(Ss, Ws, 0.30 + 0.1 * g1), _mix(K, Ws, 0.22), LIT, 4)
        if tier >= 1:
            sh.tri(_mix(T, Wd, 0.42), _mix(Wd, Sd, 0.08), _mix(Wd, K, 0.55), "651a2c", 4)
        sh.tri(T, _mix(T, K, 0.28 + 0.06 * g2), _mix(T, Ss, 0.2), tip, 5)
        sh.seam(_mix(T, Ss, 0.04), _mix(T, Ss, 0.78), lip * 0.62, EDGE, 6)
        if tier >= 2:
            sh.seam(_mix(T, K, 0.34), _mix(T, K, 0.8), lip * 0.36, "e0512b", 5, hd=True)
            sh.seam(_mix(Wd, K, 0.2), _mix(Wd, K, 0.85), lip * 0.4, "7a2030", 5, hd=True)
            sh.tri(Ws, _mix(Ws, Ss, 0.24), _mix(Ws, K, 0.2), "d9502a", 6, hd=True)

    elif kind == "ridge":
        # Clustered on a shore: light only on the upper face, a stepped
        # ledge in the shade, the dark foot left to merge with the bank.
        sh.tri(T, _mix(Ss, Ws, 0.18), _mix(T, K, 0.58), LIT, 4)
        if tier >= 1:
            sh.tri(_mix(T, Sd, 0.5), _mix(Sd, Wd, 0.28), _mix(T, K, 0.5), "4c1325", 4)
        sh.tri(T, _mix(T, K, 0.2 + 0.05 * g1), _mix(T, Ss, 0.15), tip, 5)
        sh.seam(_mix(T, Ss, 0.04), _mix(T, Ss, 0.6), lip * 0.55, EDGE, 6)
        if tier >= 2:
            sh.seam(_mix(Wd, Sd, 0.12), _mix(Ws, Ss, 0.06), lip * 0.4, "5e1828", 5, hd=True)

    else:
        # Sweeping free: crease pushed far to the trailing side, a long lit
        # leading plane with one narrow streak running back from the tip.
        sh.tri(T, _mix(Ss, Ws, 0.06), _mix(Ws, K, 0.38), "d24a26", 4)
        mid = _mix(Ss, Ws, 0.5 + 0.1 * g1)
        if tier >= 1:
            sh.tri(T, mid, _mix(mid, K, 0.16), "f47747", 5)
            sh.seam(_mix(T, Sd, 0.3), _mix(Wd, K, 0.5), lip * 0.4, "6a1a2c", 4, hd=True)
        sh.tri(T, _mix(T, K, 0.24), _mix(T, Ss, 0.24), tip, 5)
        sh.seam(_mix(T, Ss, 0.04), _mix(T, Ss, 0.9), lip * 0.6, "ff9c49", 6)
        if tier >= 2:
            sh.seam(_mix(Ss, Ws, 0.06), _mix(Ss, Ws, 0.55), lip * 0.45, "e0582e", 6, hd=True)

    # A thin plane catches the same changing water light as the deck.
    # Its length depends on the cut, and the sun-facing point stays red.
    if tier > 0:
        sh.seam(
            _mix(Sd, Wd, 0.10),
            _mix(Sd, Wd, 0.46 + g2 * 0.36),
            lip * 0.71,
            painter.p.lights["wax"],
            6,
            hd=True,
        )
        sh.tri(_mix(T, Ss, 0.71), _mix(T, Ss, 0.95), _mix(T, K, 0.45), ("ffbb6b", 0.36), 7, hd=True)
    # One continuous reflected edge picks out the point even at phone
    # size. It becomes a broader triangular highlight on the free fins.
    k = 0.35 if kind == "ridge" else 0.56 if kind == "fin" else 0.45
    q = _mix(Ss, Ws, 0.34 if kind == "fin" else 0.24)
    sh.tri(T, _mix(T, q, 0.729), _mix(T, _mix(K, q, 0.62), k), "fe642d", 7)
    sh.tri(T, _mix(T, K, k * 0.90), _mix(T, q, 0.315), tip, 8)
    sh.seam(_mix(T, Sd, 0.052), _mix(T, Sd, 0.91), lip * 0.74, "e14b2a", 7)
    sh.seam(_mix(T, Ss, 0.027), _mix(T, Ss, 0.975), lip * 0.86, "ffc477" if hot else "ff9c50", 7)
    if tier > 0:
        sh.seam(_mix(T, K, 0.042), _mix(T, K, 0.78), lip * 0.54, "ce4b27", 7, hd=True)
        sh.seam(_mix(T, K, 0.081), _mix(T, K, 0.39), lip * 0.63, "fff2b8", 8, hd=True)
        sh.tri(_mix(T, Sd, 0.11), _mix(T, Wd, 0.51), _mix(T, Wd, 0.26), "8d2732", 6, hd=True)
