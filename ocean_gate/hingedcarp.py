"""Hinged carp: one ornamental koi per call, seen from directly above.

fish(p, copper) draws a koi on the top half of an orbit around (0, 0), head to
the RIGHT and curving down: snout near (88, 15), head near (76, 38), flank near
(15, 79), body tapering to the tail base at (-64, 51). No tail.
tail(p, copper) draws only the forked tail, starting about 8 units inside the
body at (-56, 51) and sweeping left and down to (-110, 12). It shares the fish's
origin and is meant to pivot +/-8 degrees about (-64, 51) underneath the body.

All art stays within x -124..119 and y 10..119, so a copy rotated by 180 degrees
about (0, 0) never meets it. copper=True: cream, copper and ebon.
copper=False: pearl, cyan, indigo and ebon. Static art only. Relative z:
tail 1..5, fish 8..27.
"""

import itertools
from math import atan2, cos, degrees, hypot, pi, radians, sin

from vectors import bezier, gem, mix

from .atelier import path, poly, streak, taper

SPINE = ((88, 15), (76, 38), (52, 62), (15, 79), (-25, 74), (-64, 51))
WIDTH = (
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
HEAD = (80.5, 30.5)
HEADING = degrees(atan2(-23, 12))

PALETTE = {
    True: {
        "rim": "b79c86",
        "base": "f0e2c8",
        "shade": "d2bfa4",
        "light": "fbf1de",
        "a": "c4652e",
        "b": "9a4724",
        "ebon": "221b20",
        "scale": "fbf3e4",
        "scale2": "eccfa9",
        "fin": "d9ae8a",
        "fin2": "eccaa6",
        "ray": "f6dfc4",
        "rayd": "b47a55",
        "edge": "f3d9bb",
        "eye": "1b1417",
        "glint": "fff3df",
        "gill": "a0705a",
        "whisker": "e8cdb0",
        "tailfin": "c98d68",
        "tailveil": "e8c3a0",
        "tailmark": "b9572a",
    },
    False: {
        "rim": "93a8b4",
        "base": "e3ecef",
        "shade": "c4d3da",
        "light": "f5f9f9",
        "a": "4aa8bf",
        "b": "2b4282",
        "ebon": "151b2c",
        "scale": "f2f8f8",
        "scale2": "bfe2e6",
        "fin": "a3c3cf",
        "fin2": "c9e0e7",
        "ray": "e8f4f6",
        "rayd": "5f87a3",
        "edge": "d6ecf0",
        "eye": "121625",
        "glint": "f3fbff",
        "gill": "6f8fa6",
        "whisker": "d5e6ec",
        "tailfin": "7fa7bb",
        "tailveil": "b7d6df",
        "tailmark": "2f4f8e",
    },
}

# (key, t0, t1, offset at t0, offset at t1, width share, z). Offsets and widths
# are fractions of the local body width; |offset| + share stays below 0.9.
PATCHES = {
    True: (
        ("a", 0.2, 0.48, 0.25, -0.05, 0.62, 16),
        ("b", 0.5, 0.7, -0.25, -0.1, 0.55, 16),
        ("a", 0.72, 0.86, 0.2, 0.25, 0.45, 16),
        ("ebon", 0.3, 0.4, -0.5, -0.45, 0.32, 18),
        ("ebon", 0.58, 0.68, 0.45, 0.5, 0.34, 18),
        ("ebon", 0.86, 0.96, -0.1, 0.1, 0.4, 18),
    ),
    False: (
        ("a", 0.18, 0.46, -0.2, 0.05, 0.64, 16),
        ("b", 0.48, 0.7, 0.2, 0.1, 0.6, 16),
        ("a", 0.74, 0.9, -0.15, -0.2, 0.48, 16),
        ("ebon", 0.34, 0.44, 0.5, 0.48, 0.3, 18),
        ("ebon", 0.62, 0.7, -0.5, -0.45, 0.3, 18),
        ("b", 0.9, 0.98, 0, 0, 0.5, 18),
    ),
}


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


def width(t):
    for (t0, w0), (t1, w1) in itertools.pairwise(WIDTH):
        if t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return WIDTH[-1][1]


def frames():
    """(x, y, tx, ty, nx, ny, w) along the spine, mouth to tail. t points to the
    tail, n points outward, away from the orbit centre."""
    pts = catmull(SPINE, 6)
    m = len(pts) - 1
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, m)]
        L = hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / L, (by - ay) / L
        out.append((x, y, tx, ty, ty, -tx, width(i / m)))
    return out


def clamp(pts):
    return [(min(max(x, -123), 118), min(max(y, 11), 118)) for x, y in pts]


def head(u, v):
    """Head frame: u forward towards the snout, v outward."""
    f = radians(HEADING)
    fx, fy = cos(f), sin(f)
    return HEAD[0] + u * fx - v * fy, HEAD[1] + u * fy + v * fx


def band(p, fr, t0, t1, off0, off1, share, col, z, ends=True, **kw):
    """A strip along the spine, offset sideways, pointed at both ends."""
    m = len(fr) - 1
    i0, i1 = round(t0 * m), round(t1 * m)
    pts, ws = [], []
    for j, i in enumerate(range(i0, i1 + 1)):
        x, y, _, _, nx, ny, w = fr[i]
        u = j / max(1, i1 - i0)
        o = (off0 + (off1 - off0) * u) * w / 2
        s = share * (max(0.0, sin(pi * u)) ** 0.55 if ends else 1)
        pts.append((x + nx * o, y + ny * o))
        ws.append(max(0.5, s * w))
    taper(p, pts, ws, col, z, **kw)


def fan(p, root, ang, length, spread, c, z, n=7):
    """Fan fin: translucent membrane, lighter inner veil, fine rays."""
    edge = []
    for k in range(n + 1):
        a = radians(ang - spread / 2 + spread * k / n)
        r = length * (0.84 + 0.16 * sin(pi * k / n)) * (0.94 if k % 2 else 1)
        edge.append((root[0] + r * cos(a), root[1] + r * sin(a)))
    edge = clamp(edge)
    poly(p, [root] + edge, c["fin"], z)
    veil = [(root[0] + (x - root[0]) * 0.72, root[1] + (y - root[1]) * 0.72) for x, y in edge]
    poly(p, [root] + veil, c["fin2"], z)
    for k, q in enumerate(edge):
        p.line(*root, *q, 0.45, c["ray"] if k % 2 else c["rayd"], z + 1, hd=True)
    path(p, edge, 0.7, c["edge"], z + 1)


def fins(p, fr, c, copper):
    from .atelier import pivot

    p.fan_axes = getattr(p, "fan_axes", {})
    p.fan_axes[copper] = []
    m = len(fr) - 1
    for t, length, spread, reach in ((0.25, 22, 70, 0.35), (0.6, 13, 55, 0.3)):
        x, y, tx, ty, nx, ny, w = fr[round(t * m)]
        for s in (1, -1):
            root = (x + s * nx * reach * w / 2, y + s * ny * reach * w / 2)
            k = 40 if length > 15 else 50
            dx = s * nx * cos(radians(k)) + tx * sin(radians(k))
            dy = s * ny * cos(radians(k)) + ty * sin(radians(k))
            g = p.group()
            axis = pivot(p, *root)
            p.fan_axes[copper].append(g)
            beat = 26.28 + 0.38 * int(not copper) + t * 0.65 + 0.13 * int(s < 0)
            # Front fins cup a little before the pelvic pair. Each broad
            # outward pull gives way to a shorter feathering return.
            previous = 0
            for j in range(9):
                amplitude = (13 if length > 15 else 9) * (1.22 if j in (2, 5) else 1)
                for dt, k in ((0.68, 1), (1.15, -0.84)):
                    v = s * amplitude * k
                    p.rotate(beat, g, axis, v - previous, dt - 0.01, ease=1)
                    previous = v
                    beat += dt
            with p.place(g=g):
                fan(p, root, degrees(atan2(dy, dx)), length, spread, c, 8 if length > 15 else 9)


def body(p, fr, c):
    m = len(fr) - 1
    x, y, *_ = fr[m]
    for share, col, z in ((1, c["rim"], 12), (0.86, c["base"], 13)):
        band(p, fr, 3 / m, 1, 0, 0, share, col, z, ends=False)
        p.oval(*HEAD, 29 * share, 26 * share, col, z, HEADING)
        p.oval(x, y, 7 * share, 6 * share, col, z)
    # Large value planes: shade on the inner flank, spot light along the back.
    band(p, fr, 0.12, 0.95, -0.5, -0.45, 0.38, c["shade"], 14)
    band(p, fr, 0.14, 0.86, 0.15, 0.1, 0.45, c["light"], 15)
    p.oval(*head(-1, 3), 18, 12, c["light"], 15, HEADING)


def patches(p, fr, copper, c):
    for key, t0, t1, o0, o1, share, z in PATCHES[copper]:
        col = c[key]
        band(p, fr, t0, t1, o0, o1, share * 1.12, mix(col, c["base"], 0.45), z)
        band(p, fr, t0 + 0.01, t1 - 0.01, o0, o1, share, col, z + 1)
    col = c["a"] if copper else c["b"]
    p.oval(*head(1.5, 2), 18, 14.5, mix(col, c["base"], 0.45), 16, HEADING)
    p.oval(*head(1.5, 2), 16, 13, col, 17, HEADING)


def scales(p, fr, c):
    """A selective lattice of opaline scales where the light falls."""
    m = len(fr) - 1
    for row in range(9):
        t = 0.3 + 0.035 * row
        x, y, tx, ty, nx, ny, w = fr[round(t * m)]
        a = degrees(atan2(ty, tx)) - 90
        for col in range(6):
            o = -0.56 + 0.22 * col + (0.11 if row % 2 else 0)
            lit = -0.1 < o < 0.45 and 0.36 < t < 0.52
            gem(
                p,
                x + nx * o * w / 2,
                y + ny * o * w / 2,
                2.2,
                3,
                c["scale"] if lit else c["scale2"],
                19,
                a,
                hd=True,
            )


def dorsal(p, fr, c):
    band(p, fr, 0.3, 0.62, 0, 0.02, 0.1, c["rayd"], 21)
    m = len(fr) - 1
    for i in range(round(0.33 * m), round(0.6 * m), 2):
        x, y, tx, ty, nx, ny, _w = fr[i]
        p.line(
            x - nx * 1.6,
            y - ny * 1.6,
            x + nx * 1.6 + tx * 1.2,
            y + ny * 1.6 + ty * 1.2,
            0.4,
            c["ray"],
            22,
            hd=True,
        )


def face(p, c):
    for s in (1, -1):
        gill = [head(-2, s * 11.5), head(-6.5, s * 8), head(-8, s * 3.5)]
        path(p, bezier(gill[0], gill[1], gill[1], gill[2], 5), 0.7, c["gill"], 23)
        gem(p, *head(-5, s * 8.6), 1.2, 3.4, c["glint"], 24, HEADING - 90 + s * 25)
        gem(p, *head(9.5, s * 3.2), 0.9, 1.4, c["gill"], 23, HEADING - 90, hd=True)
        # Tiny eyes with a lid catch light.
        ex, ey = head(5, s * 8.6)
        p.oval(ex, ey, 3.2, 2.4, c["eye"], 26, HEADING)
        p.oval(*head(5.5, s * 8.2), 0.9, 0.9, c["glint"], 27, hd=True)
        gem(p, *head(4, s * 10), 0.8, 3, c["light"], 27, HEADING, hd=True)
    gem(p, *head(14, 0), 1.2, 5, c["gill"], 24, HEADING)
    for whisker, w, hd in (
        (((12, 4), (15, 8), (15, 13), (11, 15)), 0.8, None),
        (((12, -4), (13, -8), (11, -11), (8, -12)), 0.8, None),
        (((11, 6), (13, 9), (12, 11), (10, 12)), 0.55, True),
        (((11, -6), (12, -8), (10, -9), (8, -9.5)), 0.55, True),
    ):
        pts = clamp(bezier(*[head(u, v) for u, v in whisker], 6))
        path(p, pts, w, c["whisker"], 25, hd=hd)


def fish(p, copper):
    c = PALETTE[bool(copper)]
    fr = frames()
    fins(p, fr, c, copper)
    body(p, fr, c)
    patches(p, fr, bool(copper), c)
    scales(p, fr, c)
    dorsal(p, fr, c)
    face(p, c)


UPPER_VEIL = ((-62, 52), (-84, 52.5), (-104, 44), (-116, 36), (-104, 34), (-86, 38))
LOWER_VEIL = ((-66, 45), (-86, 32), (-104, 17), (-99, 24), (-92, 31))


def tail(p, copper):
    c = PALETTE[bool(copper)]
    up = bezier((-58, 57), (-80, 58), (-104, 50), (-121, 34), 8)
    notch = bezier((-121, 34), (-112, 32), (-102, 31), (-95, 30), 4)
    low = bezier((-95, 30), (-100, 24), (-106, 16), (-110, 12), 4)
    back = bezier((-110, 12), (-96, 16), (-76, 34), (-62, 45), 8)
    edge = up + notch[1:] + low[1:] + back[1:]
    poly(p, edge + [(-55, 51)], c["tailfin"], 1)
    poly(p, list(UPPER_VEIL), c["tailveil"], 2)
    poly(p, list(LOWER_VEIL), c["tailveil"], 2)
    root = (-58, 51)
    targets = up[2:] + notch[1:-1] + low[1:] + back[1:3]
    for j, q in enumerate(targets):
        streak(
            p, *root, *q, 1.5 if j % 2 else 1.1, c["ray"] if j % 2 == 0 else c["rayd"], 3, hd=j % 3 != 0
        )
    path(p, edge, 0.8, c["edge"], 4)
    taper(p, bezier((-56, 51), (-64, 50), (-72, 48), (-82, 44), 5), [7, 1.2], c["tailmark"], 5)
