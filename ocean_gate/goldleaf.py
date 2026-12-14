"""Gold leaf: engraved rim light on the twin koi and on the tide wyrm's head.

carp(p, copper): call inside koi.pair, in the same ``with p.place(z=11)`` as
    ``fish(p, copper)``, right after fish and before the p.glow. Coordinates
    are hingedcarp local units (y up, head to the right, orbit centre at the
    origin). ``copper`` has the same meaning as for fish: it is reduced with
    bool() and picks the warm (True) or cool (False) set. The enclosing
    ``mirrored`` in koi.twin reflects these objects with the fish, so nothing
    here is mirrored by hand. Relative z 29..34 (fish uses 8..27).
face(p): call inside ascent.swim, joint k == 0, right after ``art.beard(p)``.
    Coordinates are tidewyrm local units: every place between plane() and the
    head only adds groups, so no offset, scale or flip applies here.
    Relative z 35..42 (head up to 35, antlers 37..38, barbels 39).

Painting only: no groups, triggers or randomness. The highlights follow the
source geometry of hingedcarp.py and tidewyrm.py, recomputed here.
"""

import itertools
from math import atan2, cos, degrees, hypot, pi, radians, sin

from vectors import bezier, gem

from .atelier import streak


def _pairs(seq):
    return list(itertools.pairwise(seq))


def _unit(dx, dy):
    L = hypot(dx, dy) or 1.0
    return dx / L, dy / L


# ---------------------------------------------------------------------------
# Koi: a copy of the hingedcarp geometry (SPINE, WIDTH, HEAD, frames, fans).
# ---------------------------------------------------------------------------

K_SPINE = ((88, 15), (76, 38), (52, 62), (15, 79), (-25, 74), (-64, 51))
K_WIDTH = (
    (0, 12),
    (0.07, 20),
    (0.18, 27),
    (0.32, 31),
    (0.48, 29),
    (0.64, 23),
    (0.8, 15),
    (0.92, 10),
    (1, 6),
)
K_HEAD = (80.5, 30.5)
K_HEADING = degrees(atan2(-23, 12))
K_RX, K_RY = 14.5, 13.0  # semi-axes of the 29 x 26 head oval (rim layer, z12)

KOI = {
    True: {
        "ink": "3a1a14",
        "honey": "ffcf86",
        "bright": "fff4dc",
        "shade": "e7b58e",
        "lid": "ffe2b8",
        "gill": "ffe7c7",
        "tip": "fff1dc",
    },
    False: {
        "ink": "141c46",
        "honey": "bff4ff",
        "bright": "f4fdff",
        "shade": "8fd3e8",
        "lid": "e3f7ff",
        "gill": "e6f7ff",
        "tip": "f2fbff",
    },
}


def _catmull(pts, n):
    ext = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = ext[i : i + 4]
        for k in range(n):
            t = k / n
            out.append(
                tuple(
                    0.5
                    * (
                        2 * q
                        + (-o + r) * t
                        + (2 * o - 5 * q + 4 * r - s) * t * t
                        + (-o + 3 * q - 3 * r + s) * t**3
                    )
                    for o, q, r, s in zip(a, b, c, d)
                )
            )
    out.append(pts[-1])
    return out


def _kwidth(t):
    for (t0, w0), (t1, w1) in _pairs(K_WIDTH):
        if t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return K_WIDTH[-1][1]


def _kframes():
    """Same as hingedcarp.frames(): (x, y, tx, ty, nx, ny, w), n points outward."""
    pts = _catmull(K_SPINE, 6)
    m = len(pts) - 1
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, m)]
        L = hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / L, (by - ay) / L
        out.append((x, y, tx, ty, ty, -tx, _kwidth(i / m)))
    return out


def _kclamp(pts):
    return [(min(max(x, -123), 118), min(max(y, 11), 118)) for x, y in pts]


def _khead(u, v):
    """hingedcarp.head(): u forward to the snout, v outward (away from the orbit)."""
    f = radians(K_HEADING)
    fx, fy = cos(f), sin(f)
    return K_HEAD[0] + u * fx - v * fy, K_HEAD[1] + u * fy + v * fx


def _kring(phi, inset):
    """A point on the head oval, ``inset`` units inside its silhouette."""
    a = radians(phi)
    return _khead((K_RX - inset) * cos(a), (K_RY - inset) * sin(a))


def _outside_head(x, y):
    f = radians(K_HEADING)
    fx, fy = cos(f), sin(f)
    dx, dy = x - K_HEAD[0], y - K_HEAD[1]
    u = dx * fx + dy * fy
    v = -dx * fy + dy * fx
    return (u / K_RX) ** 2 + (v / K_RY) ** 2 > 1


def _kedge(fr, i, s, inset):
    """Point ``inset`` units inside the body silhouette on side s (+1 outward)."""
    x, y, _tx, _ty, nx, ny, w = fr[i]
    d = max(0.0, w / 2 - inset)
    return x + s * nx * d, y + s * ny * d


def _flow(u):
    """Width envelope of a rim stroke: swells mid-way, with a slow ripple."""
    return max(0.0, sin(pi * u)) ** 0.7 * (0.75 + 0.25 * cos(5 * pi * u))


def _kfans(fr):
    """Root and clamped edge points of the four fan fins, as hingedcarp.fins/fan."""
    m = len(fr) - 1
    out = []
    for t, length, spread, reach in ((0.25, 22, 70, 0.35), (0.6, 13, 55, 0.3)):
        x, y, tx, ty, nx, ny, w = fr[round(t * m)]
        for s in (1, -1):
            root = (x + s * nx * reach * w / 2, y + s * ny * reach * w / 2)
            k = 40 if length > 15 else 50
            dx = s * nx * cos(radians(k)) + tx * sin(radians(k))
            dy = s * ny * cos(radians(k)) + ty * sin(radians(k))
            ang = degrees(atan2(dy, dx))
            n = 7
            edge = []
            for j in range(n + 1):
                a = radians(ang - spread / 2 + spread * j / n)
                r = length * (0.84 + 0.16 * sin(pi * j / n)) * (0.94 if j % 2 else 1)
                edge.append((root[0] + r * cos(a), root[1] + r * sin(a)))
            out.append((root, _kclamp(edge)))
    return out


def carp(p, copper):
    """Engraved rim, contour and character highlights on hingedcarp.fish."""
    c = KOI[bool(copper)]
    fr = _kframes()
    m = len(fr) - 1  # 30
    last = m - 2  # stop short of the tail hinge at (-64, 51)

    # 1. Ink contour on both flanks, just inside the silhouette (rim layer).
    starts = {}
    for s in (1, -1):
        start = next((i for i in range(3, last) if _outside_head(*_kedge(fr, i, s, 0))), 5)
        starts[s] = start
        pts = [_kedge(fr, i, s, 0.35) for i in range(start, last + 1)]
        for a, b in _pairs(pts):
            p.line(*a, *b, 0.5, c["ink"], 29, hd=True)

    # 2. Ink contour around the head oval, from flank to flank over the snout.
    ring = [_kring(phi, 0.35) for phi in range(-100, 101, 10)]
    for a, b in _pairs(ring):
        p.line(*a, *b, 0.5, c["ink"], 29, hd=True)

    # 3. Honey rim on the light (outward) flank, inside the ink, swelling and
    # thinning along the body like a moving stroke of gold leaf.
    idx = list(range(starts[1], last))
    n = len(idx) - 1
    widths = [0.35 + 0.75 * _flow(j / n) for j in range(n + 1)]
    rim = [_kedge(fr, i, 1, 0.65 + w / 2) for i, w in zip(idx, widths)]
    for j, (a, b) in enumerate(_pairs(rim)):
        p.line(*a, *b, (widths[j] + widths[j + 1]) / 2, c["honey"], 30)

    # 4. Honey rim around the lit half of the head, from below the snout to the nape.
    phis = list(range(-30, 101, 10))
    n = len(phis) - 1
    widths = [0.35 + 0.7 * _flow(j / n) for j in range(n + 1)]
    hr = [_kring(phi, 0.65 + w / 2) for phi, w in zip(phis, widths)]
    for j, (a, b) in enumerate(_pairs(hr)):
        p.line(*a, *b, (widths[j] + widths[j + 1]) / 2, c["honey"], 30)

    # 5. Travelling glints on the honey rim (light flank).
    for i in (8, 12, 16, 20, 24):
        _x, _y, tx, ty, *_ = fr[i]
        x, y = _kedge(fr, i, 1, 1.1)
        streak(p, x - tx * 1.8, y - ty * 1.8, x + tx * 1.8, y + ty * 1.8, 0.8, c["bright"], 31, hd=True)

    # 6. Reflected light fragments on the shade (inner) flank.
    for i in (9, 12, 15, 18, 21):
        _x, _y, tx, ty, *_ = fr[i]
        x, y = _kedge(fr, i, -1, 1.0)
        streak(p, x - tx * 1.4, y - ty * 1.4, x + tx * 1.4, y + ty * 1.4, 0.55, c["shade"], 30, hd=True)

    # 7. Eyes: an upper-lid arc over each eye (eye oval 3.2 x 2.4 at head(5, s*8.6),
    # lid gem at head(4, s*10)) and a second catch light.
    for s in (1, -1):
        lid = [
            _khead(5 + 2.0 * cos(radians(th)), s * (8.6 + 1.55 * sin(radians(th))))
            for th in (15, 52.5, 90, 127.5, 165)
        ]
        for a, b in _pairs(lid):
            p.line(*a, *b, 0.35, c["lid"], 32, hd=True)
        p.dot(*_khead(4.2, s * 9.1), 0.5, c["bright"], 33, hd=True)

    # 8. Gill plates: a fine light edge just forward of each gill curve.
    for s in (1, -1):
        mid = _khead(-5.6, s * 7.9)
        g = bezier(_khead(-1.1, s * 11.3), mid, mid, _khead(-7.1, s * 3.6), 5)
        for a, b in _pairs(g)[:4]:
            p.line(*a, *b, 0.35, c["gill"], 30, hd=True)

    # 9. Fin ray tips: a bright bead on every other ray end of the four fans.
    for g, (root, edge) in zip(p.fan_axes[copper], _kfans(fr), strict=True):
        for j in (0, 2, 4, 6):
            qx, qy = edge[j]
            ux, uy = _unit(qx - root[0], qy - root[1])
            a = degrees(atan2(uy, ux))
            gem(p, qx - ux * 1.0, qy - uy * 1.0, 2.0, 0.55, c["tip"], 30, a, hd=True, g=g)


# ---------------------------------------------------------------------------
# Tide wyrm head: tidewyrm.head / antlers(True) / barbels(True) local units.
# ---------------------------------------------------------------------------

HONEY = "ffd38a"
HONEY_DIM = "e0b070"
LEAF = "c08a42"
BRIGHT = "fff1c8"
ANTLER_LIT = "fff3d2"
ENGRAVE = "7c6034"
GROOVE = "a88a58"
CHIN = "8fb6d8"
WHISKER_CORE = "fff8de"
WHISKER_GLOW = "ffb65c"

# Upper silhouette of the muzzle: tidewyrm.head ``upper`` from the brow to
# (188, 58), then the GOLD nose plate (194, 58) -> (203, 51) -> (202, 45), joined
# where the nose plate edge (188, 53)-(194, 58) crosses the upper edge.
MUZZLE = ((164, 70), (176, 63), (188, 58), (192.6, 56.85), (194, 58), (200, 56), (203, 51), (202, 45))
NAPE = ((128, 72), (142, 77))
CHIN_EDGE = ((191, 39), (187, 33), (178, 30.6))
BROW = ((173, 65), (164, 71.5), (152, 73.5), (138, 75.5))
WISP_ROOTS = ((160, 72), (150, 74))
UPPER_LID = ((150.5, 61), (155, 66.2), (163, 66.8), (169.5, 63))
LOWER_LID = ((153, 59.4), (157, 57.8), (163, 58.2), (167.5, 61))
SHAFT = ((148, 73), (140, 90), (124, 100), (104, 105))
TINES = (
    (((139, 88), (144, 96), (146, 101), (144, 106)), -1),
    (((124, 99), (122, 104), (118, 106), (114, 108)), 1),
)
BARBEL = ((198, 52), (216, 66), (206, 92), (176, 98))
NOSTRIL = ((194, 50.5), (198, 53.5), (201, 51.5), (199, 48.5))


def _densify(pts, step):
    out = [pts[0]]
    for (x0, y0), (x1, y1) in _pairs(list(pts)):
        n = max(1, round(hypot(x1 - x0, y1 - y0) / step))
        for k in range(1, n + 1):
            out.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    return out


def _normals(pts, side=1):
    """Unit normals by central difference; side=1 is the right-hand normal (dy, -dx)."""
    out = []
    m = len(pts) - 1
    for i in range(m + 1):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, m)]
        tx, ty = _unit(bx - ax, by - ay)
        out.append((side * ty, -side * tx))
    return out


def _offset(pts, nrm, offs):
    return [(x + nx * o, y + ny * o) for (x, y), (nx, ny), o in zip(pts, nrm, offs)]


def _stroke(p, pts, widths, col, z, hd=True, skip=None):
    for j, (a, b) in enumerate(_pairs(pts)):
        if skip and skip(a, b):
            continue
        p.line(*a, *b, (widths[j] + widths[j + 1]) / 2, col, z, hd=hd)


def _near_wisp(a, b):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    return any(hypot(mx - x, my - y) < 2.6 for x, y in WISP_ROOTS)


def face(p):
    """Engraved rim light on the near head, eye, brow, antler and one barbel."""
    # 1. Honey rim along the muzzle top, curling round the nose plate.
    # The interior is on the right-hand side of this left-to-right, then downward walk.
    pts = _densify(MUZZLE, 3.0)
    n = len(pts) - 1
    widths = [0.45 + 0.75 * _flow(j / n) for j in range(n + 1)]
    nrm = _normals(pts)
    rim = _offset(pts, nrm, [0.3 + w / 2 for w in widths])
    _stroke(p, rim, widths, HONEY, 36, hd=False)
    # Gold-leaf glints travelling along that rim.
    for i in (3, 9, 15):
        (ax, ay), (bx, by) = rim[i - 1], rim[i + 1]
        tx, ty = _unit(bx - ax, by - ay)
        x, y = rim[i]
        streak(p, x - tx * 1.5, y - ty * 1.5, x + tx * 1.5, y + ty * 1.5, 0.8, BRIGHT, 37, hd=True)
    # A second, engraved hairline inside the muzzle edge (brow tip to the nose plate).
    hair = _densify(MUZZLE[:4], 3.0)
    _stroke(p, _offset(hair, _normals(hair), [2.0] * len(hair)), [0.3] * len(hair), LEAF, 35)

    # 2. Nape: a short rim on the back of the skull, ahead of the mane.
    nape = _densify(NAPE, 5.0)
    n = len(nape) - 1
    widths = [0.35 + 0.45 * _flow(j / n) for j in range(n + 1)]
    _stroke(p, _offset(nape, _normals(nape), [0.7 + w / 2 for w in widths]), widths, HONEY_DIM, 35)

    # 3. Chin: a cool reflected edge on the lower jaw, in front of the beard.
    chin = _densify(CHIN_EDGE, 3.5)
    _stroke(p, _offset(chin, _normals(chin), [0.55] * len(chin)), [0.5] * len(chin), CHIN, 35)

    # 4. Brow (GOLD taper 3.6 -> 1): a highlight on its upper edge, clear of the wisp roots.
    bz = bezier(*BROW, 7)
    bw = [3.6 - 2.6 * i / 7 for i in range(8)]
    brow = _offset(bz, _normals(bz), [w / 2 - 0.45 for w in bw])
    _stroke(p, brow, [0.55 - 0.3 * i / 7 for i in range(8)], HONEY, 36, skip=_near_wisp)
    streak(p, *brow[0], *brow[1], 0.9, BRIGHT, 37, hd=True)

    # 5. Upper eyelid: a honey line riding just above the ink lid (taper 0.6 -> 1.8).
    lz = bezier(*UPPER_LID, 6)
    lw = [0.6 + 1.2 * i / 6 for i in range(7)]
    lid = _offset(lz, _normals(lz, -1), [w / 2 + 0.55 for w in lw])
    _stroke(p, lid, [0.45] * 7, HONEY, 36)
    (ax, ay), (bx, by) = lid[2], lid[4]
    tx, ty = _unit(bx - ax, by - ay)
    x, y = lid[3]
    streak(p, x - tx * 1.5, y - ty * 1.5, x + tx * 1.5, y + ty * 1.5, 0.75, BRIGHT, 37, hd=True)
    # Lower lid: a pale line just under the existing gilt lower lid.
    ll = bezier(*LOWER_LID, 5)
    low = _offset(ll, _normals(ll), [0.6] * 6)
    for a, b in _pairs(low)[1:4]:
        p.line(*a, *b, 0.3, "f6d9a0", 36, hd=True)
    # Reflected light in the lower iris (oval 6.8 x 5 at (160.5, 61.4), 6 degrees).
    ca, sa = cos(radians(6)), sin(radians(6))
    arc = []
    for th in (215, 242.5, 270, 297.5, 325):
        lx, ly = 2.9 * cos(radians(th)), 2.1 * sin(radians(th))
        arc.append((160.5 + lx * ca - ly * sa, 61.4 + lx * sa + ly * ca))
    for a, b in _pairs(arc):
        p.line(*a, *b, 0.3, "ffd98c", 36, hd=True)
    # Wet corners of the eye socket.
    p.dot(151.8, 61.0, 0.6, BRIGHT, 36, hd=True)
    p.dot(167.6, 62.4, 0.5, HONEY, 36, hd=True)

    # 6. Near antler (z 37..38): rim on the upper side of the shaft, curling over its tip.
    sz = bezier(*SHAFT, 8)
    sw = [5.2 - 3.8 * i / 8 for i in range(9)]
    sn = _normals(sz)
    rw = [0.6 - 0.25 * i / 8 for i in range(9)]
    srim = _offset(sz, sn, [w / 2 - 0.3 - r / 2 for w, r in zip(sw, rw)])
    _stroke(p, srim, rw, ANTLER_LIT, 39)
    ex, ey = sz[-1]
    nx, ny = sn[-1]
    p.line(*srim[-1], ex - nx * 0.3, ey - ny * 0.3, 0.35, ANTLER_LIT, 39, hd=True)
    # Engraving: a groove down the shaft and three knuckle ticks from the rim.
    groove = _offset(sz, sn, [w / 2 * 0.1 for w in sw])
    _stroke(p, groove[:7], [0.3] * 7, GROOVE, 39)
    for i in (2, 4, 6):
        x, y = sz[i]
        nx, ny = sn[i]
        h = sw[i] / 2
        p.line(
            x + nx * h * 0.7,
            y + ny * h * 0.7,
            x + nx * h * 0.05,
            y + ny * h * 0.05,
            0.3,
            ENGRAVE,
            39,
            hd=True,
        )
    # Tines (taper 2.6 -> 0.8): rim on the side facing back and up, bright tip.
    for ctrl, side in TINES:
        tz = bezier(*ctrl, 4)
        tw = [2.6 - 1.8 * i / 4 for i in range(5)]
        trim = _offset(tz, _normals(tz, side), [w / 2 - 0.42 for w in tw])
        _stroke(p, trim, [0.35] * 5, ANTLER_LIT, 39)
        (ax, ay), (bx, by) = tz[-2], tz[-1]
        tx, ty = _unit(bx - ax, by - ay)
        gem(p, bx - tx * 0.8, by - ty * 0.8, 1.6, 0.5, BRIGHT, 40, degrees(atan2(ty, tx)), hd=True)
    # Burr at the antler root (gem 5 x 3 at (148, 73), 30 degrees): its upper facets.
    cx, cy = 148, 73
    ux, uy = cos(radians(30)), sin(radians(30))
    west = (cx - ux * 2.5 * 0.85, cy - uy * 2.5 * 0.85)
    north = (cx - uy * 1.5 * 0.85, cy + ux * 1.5 * 0.85)
    east = (cx + ux * 2.5 * 0.85, cy + uy * 2.5 * 0.85)
    p.line(*west, *north, 0.35, ANTLER_LIT, 39, hd=True)
    p.line(*north, *east, 0.35, ANTLER_LIT, 39, hd=True)
    p.dot(*north, 0.6, BRIGHT, 40, hd=True)

    # 7. Nostril: a bright lip over the nostril curl (taper 1.6 -> 0.6).
    nz = bezier(*NOSTRIL, 5)
    nw = [1.6 - 1.0 * i / 5 for i in range(6)]
    nl = _offset(nz, _normals(nz, -1), [w / 2 + 0.5 for w in nw])
    for a, b in _pairs(nl)[:3]:
        p.line(*a, *b, 0.35, BRIGHT, 36, hd=True)

    # 8. The single glowing whisker: a lit core riding the existing upper barbel
    # (IVORY taper 1.6 -> 0.5, z39), with soft light held on the strand.
    wz = bezier(*BARBEL, 12)
    ww = [1.6 - 1.1 * i / 12 for i in range(13)]
    core = wz[:11]
    _stroke(p, core, [0.6 * w for w in ww[:11]], WHISKER_CORE, 40)
    for i in (2, 5, 8):
        (ax, ay), (bx, by) = wz[i - 1], wz[i + 1]
        a = degrees(atan2(by - ay, bx - ax))
        p.glow(*wz[i], 8, 4.5, WHISKER_GLOW, 38, 0.3, a, hd=True)
    p.dot(*wz[0], 1.4, BRIGHT, 41, hd=True)
