"""Shellfire: a lion's-paw conch carved into the ground hazards.

carve(s, d, c, tip) has the same profile as garnet.cut and replaces it for
the 'tooth', 'fin' and 'ridge' hazards. It is drawn directly after
points.shade, so the ink field is already down.

The form, in the sun frame (+x faces the light):
- a dark red-plum underbelly fills the whole hull, so the silhouette is full;
- a swept vermilion crescent sail runs from the hinge near the foot up the
  lit flank to the apex, fluted into panels by pearl-amber ribs;
- the apex comes out of the sail as a sharp gilded spine with a pale tip;
- two secondary flutes, like neighbouring spines, reach for the shade
  shoulder and the shade flank, each with a dark crease and an ivory tip.

Everything silhouette-critical is hd=False. Only fine grooves, one rib, the
apex hairline and a lustre plane are hd=True. c.serial picks the mirror
(except on fins, which keep their leading edge) and moves the flutes and
the bow of the crescent. No randomness.
"""

from .garnet import _Sheet

# Shared indexed palette: ink-plum, red lacquer, vermilion, gold, ivory.
PALETTE = {
    "plum_d": "250a1c",
    "plum": "3d0e25",
    "plum_l": "5e1630",
    "lacq_d": "7c1a24",
    "lacq": "a8261e",
    "verm": "e63f1a",
    "verm_hot": "ff4d1f",
    "orange": "f26a2a",
    "amber": "f2ad62",
    "pearl": "ffe2b0",
    "gold": "ffc75a",
    "ivory": "fff4dc",
}


def _mix(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def carve(s, d, c, tip):
    a, t, u, hi, lo = d.width, d.top, d.foot, d.high, d.low
    deep = abs(lo - u) < 1e-3
    kind = getattr(d, "design", "tooth")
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
    v3 = ((h // 60491) % 239) / 238.0

    # A bank shares one sun so it reads as one range (the serial still moves
    # its flutes and bow); fins keep their leading edge; lone teeth take it
    # from the serial.
    if kind == "ridge":
        sun = 1
    elif kind == "fin":
        sun = -1
    else:
        sun = 1 if (h >> 5) & 1 else -1
    f = _Sheet(s, d, sun, relief=True)

    P = PALETTE
    VERM = P["verm_hot"] if hot else P["verm"]

    # Hull landmarks (same as garnet.cut), clamped by f.fit.
    T = (0.0, 0.98 * t)
    Ss, Sd = (0.93 * a, 0.87 * hi), (-0.93 * a, 0.87 * hi)
    Ws, Wd = (0.79 * a, -0.39 * u), (-0.79 * a, -0.39 * u)
    if deep:
        Bs, Bd = (0.35 * a, -0.79 * u), (-0.35 * a, -0.79 * u)
    else:
        Bs = Bd = (0.0, -0.93 * u)

    # Scallop hinge, slightly toward the shade.
    H = (-0.08 * a, -0.74 * u)

    # z3: the red-plum underbelly over the whole hull (full silhouette).
    f.tri(T, Sd, Wd, P["plum_d"], 3)
    f.tri(T, Wd, Bd, P["plum"], 3)
    if deep:
        f.tri(T, Bd, Bs, P["plum"], 3)
    f.tri(T, Bs, Ws, P["lacq_d"], 3)
    f.tri(T, Ws, Ss, P["lacq"], 3)

    # The swept crescent sail: outer chain on the lit hull edge, inner
    # chain bowing toward the light, both meeting at the apex and hinge.
    O5 = Bs if deep else _mix(Ws, Bs, 0.55)
    O = [T, _mix(T, Ss, 0.55), Ss, _mix(Ss, Ws, 0.5), Ws, O5]
    I = [
        T,
        ((0.05 + 0.07 * v1) * a, 0.56 * t),
        ((0.10 + 0.10 * v1) * a, 0.16 * t),
        (0.08 * a, -0.26 * u),
        (-0.02 * a, -0.52 * u),
        H,
    ]
    idx = [0, 1, 2, 3, 4, 5] if big else [0, 1, 2, 4, 5]
    o = [O[i] for i in idx]
    q = [I[i] for i in idx]
    n = len(idx) - 1
    outer = [VERM, VERM, P["orange"], P["orange"], P["lacq"]]
    inner = [VERM, P["orange"], P["lacq"], P["lacq"], P["lacq_d"]]
    if not big:
        outer = [VERM, VERM, P["orange"], P["lacq"]]
        inner = [VERM, P["orange"], P["lacq"], P["lacq_d"]]

    # Panel 0 is the single plane under the apex; the rest are fluted pairs.
    f.tri(T, o[1], q[1], outer[0], 4)
    for k in range(1, n):
        f.tri(q[k], o[k], o[k + 1], outer[k], 4)
        f.tri(q[k], o[k + 1], q[k + 1], inner[k], 4)

    # Secondary flute 1: reaches for the upper shade edge / shoulder.
    F1t = _mix(T, Sd, 0.6 + 0.3 * v2)
    F1a = _mix(I[1], I[2], 0.55)
    F1b = (-0.20 * a, 0.10 * t)
    F1m = _mix(F1a, F1b, 0.45)
    f.tri(F1t, F1a, F1m, VERM, 5)
    f.tri(F1t, F1m, F1b, P["lacq"], 5)
    f.tri(F1t, _mix(F1t, F1a, 0.3), _mix(F1t, F1m, 0.36), P["ivory"], 7)

    # Secondary flute 2: lower and shorter, reaching for the shade flank.
    F2t = _mix(Sd, Wd, 0.32 + 0.36 * v3)
    F2a = _mix(I[3], I[4], 0.3)
    F2b = (-0.12 * a, -0.58 * u)
    F2m = _mix(F2a, F2b, 0.45)
    f.tri(F2t, F2a, F2m, P["orange"], 5)
    f.tri(F2t, F2m, F2b, P["lacq_d"], 5)
    if big:
        f.tri(F2t, _mix(F2t, F2a, 0.26), _mix(F2t, F2m, 0.32), P["ivory"], 7)

    # The apex: a gilded spine with a pale dynamic tip.
    f.tri(T, _mix(T, o[1], 0.7), _mix(T, q[1], 0.85), P["gold"], 7)
    f.tri(T, _mix(T, o[1], 0.32), _mix(T, q[1], 0.4), tip, 8)

    if big:
        # A lit auricle at the hinge, and lustre on the upper sail.
        f.tri(H, _mix(H, Wd, 0.7), _mix(I[4], Wd, 0.4), P["plum_l"], 4)
        f.tri(_mix(T, Ss, 0.12), _mix(T, Ss, 0.8), _mix(I[1], Ss, 0.35), P["orange"], 6, hd=True)

    # A curling lip turns the shell's broad side into a little breaker.
    # These ridges bend across the old flat panels from hinge to crown.
    def mark(x, y):
        return x * a, y * (t if y > 0 else u)

    foot = mark(0.57, -0.38)
    arch = [
        mark(x, y)
        for x, y in (
            (0.56, -0.57),
            (0.7, -0.32),
            (0.69, 0.06),
            (0.37, 0.385),
            (0.052, 0.443),
            (-0.255, 0.304),
            (-0.424, 0.061),
            (-0.357, -0.208),
            (-0.129, -0.269),
            (0.037, -0.122),
            (-0.038, 0.004),
        )
    ]
    bowl = mark(0.14, -0.018)
    for i in range(len(arch) - 1):
        p0, p1 = arch[i : i + 2]
        f.tri(
            bowl,
            p0,
            p1,
            (
                P["lacq_d"],
                P["lacq"],
                VERM,
                P["orange"],
                VERM,
                P["lacq"],
                P["plum_l"],
                P["plum"],
                P["lacq_d"],
                P["lacq"],
            )[i],
            7,
        )
        f.seam(p0, p1, lip * (0.68 if i < 4 else 0.82), P["gold"] if i < 5 else P["pearl"], 9)
        if i in (0, 1, 2, 4, 5):
            f.seam(_mix(p0, bowl, 0.16), _mix(p0, bowl, 0.7), lip * 0.36, P["pearl"], 8, True)
    for j, pt in enumerate((mark(-0.9, 0.164), mark(-0.79, -0.381), mark(-0.325, -0.756))):
        root = _mix(mark(-0.093, -0.634), bowl, 0.21 * j)
        f.tri(root, pt, _mix(foot, root, 0.37), P["lacq"], 7)
        f.seam(root, pt, lip * 0.73, P["orange"], 8)
        f.seam(_mix(root, pt, 0.764), pt, lip * 0.88, tip, 9)
    f.seam(T, mark(0.27, 0.55), lip * 1.14, P["gold"], 10)
    f.seam(T, mark(-0.28, 0.481), lip * 0.75, P["ivory"], 10)
    # Seams: the gold sun edge, the lit flank, the crescent's pearl edge,
    # pearl-amber ribs on the panel joins, dark creases in the flutes.
    f.seam(_mix(T, Ss, 0.03), _mix(T, Ss, 0.95), lip * 0.72, P["gold"], 9)
    f.seam(_mix(Ss, Ws, 0.06), _mix(Ss, Ws, 0.9), lip * 0.42, P["amber"], 7)
    f.seam(_mix(T, I[1], 0.3), I[2], lip * 0.4, P["pearl"], 6)
    if big:
        f.seam(I[2], I[4], lip * 0.36, P["pearl"], 6)
    ribs = (2, 3, 4) if big else (2, 3)
    for m, k in enumerate(ribs):
        f.seam(_mix(q[k], o[k], 0.1), _mix(q[k], o[k], 0.92), lip * 0.3, P["amber"], 6, hd=m >= 2)
    f.seam(_mix(F1t, F1m, 0.12), _mix(F1t, F1m, 0.95), lip * 0.26, P["plum_d"], 6, hd=True)
    if big:
        f.seam(_mix(F2t, F2m, 0.14), _mix(F2t, F2m, 0.95), lip * 0.24, P["plum_d"], 6, hd=True)
        ax = _mix(o[1], q[1], 0.5)
        f.seam(_mix(T, ax, 0.05), _mix(T, ax, 0.6), lip * 0.26, P["ivory"], 9, hd=True)


def comb(s, d, c, tip):
    """A ridged fan shell. Five scallops unfold from one overturned hinge."""
    f = _Sheet(s, d, 1 if c.serial % 2 else -1, relief=True)
    a, t, u = d.width, d.top, d.foot
    hot = 112 < c.beat < 132 or c.beat >= 158
    shadow = "8f1432" if hot else "96122c"
    bright = "ff7644" if hot else "fc5430"
    edge = "ffd487" if hot else "ffab55"
    base = (0.019 * a, -0.66 * u)
    hip = (0.0, -0.86 * u)
    r = c.radius
    for j in (2, -2, 1, -1, 0):
        s.limb(1 if j > 0 else -1 if j < 0 else None)
        n = abs(j)
        sign = 1 if j > 0 else -1 if j < 0 else 0
        x = j * 0.388 * a
        y = (0.97, 0.67, 0.303)[n] * t
        crown = (x, y)
        foot = ((j * 0.43 + 0.203 * sign) * a, -0.39 * u)
        dx = (0.31 - 0.014 * n) * a
        end = (x + dx, y - (0.209 + 0.042 * n) * t)
        start = (x - dx, y - (0.209 + 0.042 * n) * t)
        east = (x + dx * 0.485, y - 0.079 * t)
        west = (x - dx * 0.428, y - 0.058 * t)
        z = 3 + (2 - n) * 2
        if n == 2:
            f.tri(base, start if sign < 0 else end, foot, shadow, z)
            f.tri(hip, base, foot, "701027", z)
            f.seam(hip, foot, 0.8, "ef4524", z + 1)
        f.tri(base, start, west, shadow, z)
        f.tri(base, west, crown, "e83722", z)
        f.tri(base, crown, east, bright, z)
        f.tri(base, east, end, "bc2228", z)
        # Scalloped outer rim with a bright crest. It is continuous in LDM.
        f.seam(start, west, min(1.12, r * 0.068), bright, z + 1)
        f.seam(west, crown, min(1.55, r * 0.096), tip if j == 0 else edge, z + 1)
        f.seam(crown, east, min(1.3, r * 0.078), edge, z + 1)
        if r >= 14:
            f.seam(
                _mix(base, crown, 0.19),
                _mix(base, crown, 0.86),
                min(1.15, r * 0.058),
                edge,
                z + 1,
                hd=True,
            )
        # Two rows of nacre across the folds, narrowing as they reach the hinge.
        for b in (0.48, 0.72):
            v = _mix(base, crown, b)
            l = _mix(base, start, b + 0.026)
            o = _mix(base, end, b + 0.026)
            f.seam(l, v, min(1.1, a * 0.046), "771128", 9, hd=b < 0.7)
            f.seam(v, o, min(0.97, a * 0.044), edge, 9, hd=b < 0.7)
        f.tri(
            _mix(base, crown, 0.87),
            _mix(base, west, 0.74),
            _mix(base, east, 0.77),
            tip if j % 2 else edge,
            10,
            hd=n > 1,
        )
    s.limb()
    f.tri((-0.39 * a, -0.63 * u), (0.26 * a, -0.637 * u), hip, "f85d2e", 10)
    f.seam((-0.32 * a, -0.683 * u), (0.2 * a, -0.686 * u), min(1.17, 0.061 * r), edge, 11)
