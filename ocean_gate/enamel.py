"""Maki-e inlays for long ledges: the guardian's story engraved in miniature.

inlay(p, motif, gold, shadow, middle, glint) draws ONE off-centre motif with long
tapering engraving strokes, using only the four colours passed in:
- "harbor": the ferry's bellied sail over a crescent hull, between two golden currents
- "twin": two tiny koi chasing in an open S, trailing ripples
- "seal": a flat two-cord knot, interlaced over and under, racing out into long strands
- "flight": a gliding manta wing with a thin tail and two rising wake strokes
Every extent, stroke widths included, stays inside x -57.5..57.5 and y -5..5,
within the allowed -58..58 by -5.4..5.4. Relative z 0..9. Static art only.
"""

from vectors import bezier, gem

from .atelier import path, poly, taper

X_LIMIT = 57.5
Y_LIMIT = 5.0


def stroke(p, ctrl, w0, wm, w1, col, z, n=14, hd=None):
    """A tapering engraving stroke along a cubic. The widths are at the start,
    middle and end; points are pulled in so the whole edge stays inside the field."""
    pts = bezier(*ctrl, n)
    m = len(pts) - 1
    out, ws = [], []
    for i, (x, y) in enumerate(pts):
        u = i / m
        w = max(0.2, w0 + (w1 - w0) * u + (wm - (w0 + w1) / 2) * 4 * u * (1 - u))
        lim = Y_LIMIT - w / 2
        out.append((min(max(x, -X_LIMIT + w / 2), X_LIMIT - w / 2), min(max(y, -lim), lim)))
        ws.append(w)
    taper(p, out, ws, col, z, hd=hd)
    return out


# --- harbor -----------------------------------------------------------------


def harbor(p, gold, shadow, middle, glint):
    stroke(p, ((-27.5, -1.2), (-34, -3.6), (-44, -0.6), (-56, -2.2)), 1, 0.8, 0.25, gold, 0)
    stroke(p, ((-2, -2.4), (14, -3.6), (30, 1.2), (50, 0)), 0.3, 0.7, 0.2, middle, 0)
    crest = stroke(p, ((-24, -3.8), (-6, -4), (18, 0.2), (55, -1.8)), 0.5, 1.1, 0.25, gold, 1, n=18)
    path(p, crest[7:11], 0.3, glint, 2, hd=True)
    # Crescent wooden hull with a gilt gunwale and a cut along the keel.
    top = bezier((-27, -0.4), (-20, -2.2), (-10, -2.2), (-2.5, -0.2), 8)
    bottom = bezier((-27, -0.4), (-21, -4.2), (-9, -4.2), (-2.5, -0.2), 8)
    poly(p, top + list(reversed(bottom))[1:-1], middle, 3)
    path(p, bezier((-23, -2.6), (-18, -3.3), (-12, -3.3), (-6, -2.4), 6), 0.4, shadow, 4)
    path(p, top, 0.5, gold, 4)
    path(p, top[2:6], 0.25, glint, 5, hd=True)
    # Mast and the bellied sail, with two seams cut into it.
    p.line(-14.5, -1.6, -14.5, 0.4, 0.5, middle, 3)
    poly(
        p,
        [
            (-22, 4.2),
            (-15, 4.5),
            (-8.5, 4.3),
            (-6.6, 2.6),
            (-7.2, 0.9),
            (-8.6, -0.1),
            (-15, 0.1),
            (-21.2, 0),
            (-21.6, 2),
        ],
        gold,
        5,
    )
    taper(p, [(-23.4, 4.3), (-15, 4.55), (-7.4, 4.3)], [0.6, 0.3], middle, 6)
    for ctrl in (
        ((-17.4, 4.1), (-16.6, 2.8), (-16.6, 1.4), (-17.2, 0.3)),
        ((-12.4, 4.2), (-11.2, 2.8), (-11.2, 1.4), (-12.2, 0.2)),
    ):
        path(p, bezier(*ctrl, 6), 0.4, shadow, 6)
    path(p, bezier((-8.8, 3.8), (-7.4, 3), (-7.2, 1.8), (-8, 0.8), 5), 0.35, glint, 7, hd=True)


# --- twin -------------------------------------------------------------------

KOI_WIDTH = (1.6, 2.5, 2.7, 2.4, 2, 1.5, 1.1, 0.8, 0.6)


def koi(p, ctrl, fins, gill, col, cut, glint, z):
    pts = bezier(*ctrl, 8)
    m, k = len(pts) - 1, len(KOI_WIDTH) - 1
    ws = []
    for i in range(m + 1):
        f = i * k / m
        j = min(int(f), k - 1)
        ws.append(KOI_WIDTH[j] + (KOI_WIDTH[j + 1] - KOI_WIDTH[j]) * (f - j))
    taper(p, pts, ws, col, z)
    tail = pts[-1]
    for fin in fins:
        taper(p, [tail, fin], [0.9, 0.2], col, z)
    path(p, gill, 0.35, cut, z + 1)
    hx, hy = pts[0]
    sx, sy = pts[1]
    gem(
        p,
        hx + (sx - hx) * 0.45,
        hy + (sy - hy) * 0.45 + 0.35 * (1 if hy > 0 else -1),
        0.5,
        0.5,
        glint,
        z + 2,
        hd=True,
    )


def twin(p, gold, shadow, middle, glint):
    stroke(p, ((1, 1.6), (-14, 3.4), (-30, 0), (-54, 2)), 0.9, 0.7, 0.2, gold, 0)
    stroke(p, ((-6, -2.6), (-20, -4), (-36, -1.4), (-56, -3)), 0.3, 0.6, 0.2, middle, 0)
    stroke(p, ((25.5, -1.2), (36, -3.2), (46, -0.2), (56, -1.6)), 0.8, 0.6, 0.2, gold, 0)
    stroke(p, ((24, 3), (28, 4), (33, 4), (37, 3)), 0.2, 0.45, 0.2, middle, 0, n=8, hd=True)
    stroke(p, ((-10, -3.6), (-6, -4.3), (-1, -4.3), (3, -3.6)), 0.2, 0.4, 0.2, middle, 0, n=8, hd=True)
    # Upper koi heading right, lower koi heading left: an open chase, never a ring.
    koi(
        p,
        ((16, 2.2), (12, 2.9), (8, 1.6), (5, 1.4)),
        ((1.5, 3.4), (1.2, 0)),
        [(13.2, 3.2), (12.6, 2.3), (13, 1.3)],
        gold,
        shadow,
        glint,
        3,
    )
    koi(
        p,
        ((10, -2.2), (14, -2.9), (18, -1.6), (21, -1.4)),
        ((24.5, -3.4), (24.8, 0)),
        [(12.8, -1.2), (13.4, -2.1), (13, -3.1)],
        middle,
        shadow,
        glint,
        3,
    )
    path(p, bezier((14.2, 3.3), (12, 3.9), (9, 3), (6.5, 2.2), 6), 0.3, glint, 6, hd=True)
    taper(p, [(11.6, 1.2), (10.2, 0.2)], [0.6, 0.2], gold, 6, hd=True)
    taper(p, [(14.4, -1.2), (15.8, -0.2)], [0.6, 0.2], middle, 6, hd=True)


# --- seal -------------------------------------------------------------------

CORD = [
    (-56, -1.4),
    (-44, -1.6),
    (-33, -1.1),
    (-26, 0),
    (-21, 3),
    (-15, 3.4),
    (-10, 0),
    (-5, -3.4),
    (0, -3),
    (4, 0),
    (9, 1.2),
    (20, 1.6),
    (36, 1),
    (56, 1.2),
]


def catmull(pts, n):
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


def cord(flip):
    pts = catmull([(x, -y if flip else y) for x, y in CORD], 5)
    ws = []
    for x, _ in pts:
        if x < -26:
            ws.append(0.25 + 0.85 * (x + 56) / 30)
        elif x > 9:
            ws.append(1.1 - 0.85 * (x - 9) / 47)
        else:
            ws.append(1.1)
    return pts, ws


def seal(p, gold, shadow, middle, glint):
    (a, aw), (b, bw) = cord(False), cord(True)
    taper(p, a, aw, gold, 2)
    taper(p, b, bw, middle, 3)
    # A crosses over B at both outer crossings; B lies over A in the centre.
    for cx in (-26, 4):
        idx = [i for i, (x, _) in enumerate(a) if abs(x - cx) < 2.4]
        seg = a[idx[0] : idx[-1] + 1]
        taper(p, seg, [2, 2], shadow, 4)
        taper(p, seg, [1.1, 1.1], gold, 5)
    idx = [i for i, (x, _) in enumerate(b) if abs(x + 10) < 2.4]
    taper(p, b[idx[0] : idx[-1] + 1], [2, 2], shadow, 4)
    taper(p, b[idx[0] : idx[-1] + 1], [1.1, 1.1], middle, 5)
    # Flat cords: a fine core line, then each strand splits as it races away.
    knot = [i for i, (x, _) in enumerate(a) if -24 < x < 8]
    path(p, [a[i] for i in knot if not (-12.4 < a[i][0] < -7.6)], 0.3, glint, 6, hd=True)
    for pts, col in ((a, middle), (b, gold)):
        tail = [(x, y + (0.85 if y > 0 else -0.85)) for x, y in pts if x > 12]
        taper(p, tail, [0.35, 0.15], col, 6, hd=True)
        tail = [(x, y + (0.85 if y < 0 else -0.85)) for x, y in pts if x < -32]
        taper(p, tail, [0.15, 0.35], col, 6, hd=True)


# --- flight -----------------------------------------------------------------


def flight(p, gold, shadow, middle, glint):
    # Two long wake strokes rising toward the wingtips.
    stroke(p, ((-56, -2.6), (-38, -0.4), (-24, 3), (-9, 3.6)), 0.25, 0.7, 1.1, gold, 0)
    stroke(p, ((-52, -4.2), (-34, -2), (-22, -3.6), (-7.5, -3.1)), 0.2, 0.5, 0.8, middle, 0)
    stroke(p, ((2, -0.9), (-6, -1.2), (-14, -1.4), (-26, -0.6)), 0.7, 0.45, 0.2, gold, 1, n=10)
    # Far wing, foreshortened beneath the body.
    poly(p, [(8, -1.2), (2, -1.4), (-3, -2.4), (-6.6, -3.8), (-4.4, -2), (0, -0.6)], middle, 2)
    # Near wing and body, swept back to a raised tip.
    wing = [
        (14.5, 0.4),
        (10, 1.4),
        (4, 2.4),
        (-2, 3.4),
        (-8, 4.2),
        (-6.5, 3),
        (-3, 1.2),
        (2, -0.6),
        (8, -1.4),
        (13, -1),
    ]
    poly(p, wing, gold, 3)
    taper(p, [(13.6, 0.3), (15.4, 0.9), (17, 0.9)], [0.6, 0.25], gold, 3)
    taper(p, [(13.4, -0.6), (15.2, -1), (16.6, -0.8)], [0.6, 0.25], gold, 3)
    path(p, bezier((12, -0.2), (7, 0.2), (2, 0.3), (-3.4, 1.6), 8), 0.45, shadow, 4)
    path(p, [(x, y - 0.3) for x, y in wing[:4]], 0.35, glint, 5, hd=True)
    for x in (9, 10.2, 11.4):
        p.line(x, -0.5, x + 0.4, -1.1, 0.25, shadow, 5, hd=True)


MOTIFS = {"harbor": harbor, "twin": twin, "seal": seal, "flight": flight}


def inlay(p, motif, gold, shadow, middle, glint):
    MOTIFS[motif](p, gold, shadow, middle, glint)
