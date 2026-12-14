"""Marquetry for the memory room: one luminous engraved line per floor.

Each 227 x 16 deck of the 3 x 3 array shows only its own stretch of a single
continuous line, defined once per floor in room coordinates (x from about
-329 to 329, column centres at -227, 0 and 227). Bottom floor: water, a swell
that gathers into one breaking crest and settles. Middle floor: land, foothills
rising to one summit and falling away to a single distant shrine. Top floor:
sky, a cloud bank, open air with a few gulls, a last underlit cloud.

Every run is pointed and dissolves before the deck ends, so the pillars, the
floor and ceiling lips and every gameplay input stay in charge. Local units:
x -102..102, y -4..4 (y up), z 0..7. Static geometry only.
"""

import itertools
import math

HALF_X = 102.0  # hard field limits
HALF_Y = 4.0
GUARD = 0.05  # extra safety inside the hard limits
PITCH = 227.0  # column spacing in room coordinates
EDGE = 97.0  # no run reaches closer than this to a deck end
FADE = 34.0  # length over which a run dissolves
CEIL = 2.9  # centre-line clamp for every curve
TAU = 2.0 * math.pi
GEM = 3624  # pointed lens, used for tapered tips and glints

# Moonlight: silver lilac ink, turquoise glint, a rare cool gilt.
# Returning dawn: warm peach ink, gilt glint, a rare turquoise.
INK = {False: "c8c2f5", True: "ffd1a8"}
GLINT = {False: "7fe9dd", True: "ffc55b"}
RARE = {False: "f0c56c", True: "74e3d6"}

# Middle floor skyline in room coordinates. Shrine knoll is flat at 234..248.
RIDGE = (
    (-340, -2.7),
    (-300, -2.1),
    (-262, -1.0),
    (-246, -1.5),
    (-214, -0.2),
    (-192, -0.8),
    (-158, 0.7),
    (-124, 0.0),
    (-96, -0.6),
    (-62, 1.3),
    (-46, 0.8),
    (-18, 2.9),
    (8, 1.2),
    (22, 1.75),
    (52, -0.4),
    (80, 0.2),
    (124, -1.2),
    (150, -1.7),
    (176, -0.9),
    (202, -1.5),
    (234, -0.5),
    (248, -0.5),
    (272, -1.6),
    (302, -2.2),
    (340, -2.7),
)
# A nearer, fainter hill below the summit's right shoulder (column 1 only).
HILL = ((18, -2.7), (44, -1.05), (60, -1.5), (92, -2.75))
SUMMIT = (-18, 2.9)
SHRINE = 241.0  # room x of the shrine, on the knoll


# ---------------------------------------------------------------- helpers


def _cl(v, lim):
    return min(lim, max(-lim, v))


def _z(z):
    return min(7, max(0, z))


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def _env(x, lo, hi, fade):
    return _smooth((x - lo) / fade) * _smooth((hi - x) / fade)


def _alpha(e):
    if e < 0.42:
        return 0.34
    if e < 0.72:
        return 0.58
    return 0.84


def _fits(cx, cy, length, height, deg):
    """Axis extents of a rotated length x height box stay inside the field."""
    r = math.radians(deg)
    c, s = abs(math.cos(r)), abs(math.sin(r))
    hx = 0.5 * (length * c + height * s)
    hy = 0.5 * (length * s + height * c)
    return abs(cx) + hx <= HALF_X - GUARD and abs(cy) + hy <= HALF_Y - GUARD


def _line(p, a, b, w, col, z):
    # p.line is a rect of length + 0.12 and width w: clamp both endpoints by
    # half the width plus the end overhang, then verify the rotated box.
    m = 0.08 + 0.5 * w
    x, y = _cl(a[0], HALF_X - m), _cl(a[1], HALF_Y - m)
    u, v = _cl(b[0], HALF_X - m), _cl(b[1], HALF_Y - m)
    length = math.hypot(u - x, v - y)
    if length < 0.15:
        return
    deg = math.degrees(math.atan2(v - y, u - x))
    if _fits((x + u) * 0.5, (y + v) * 0.5, length + 0.12, w, deg):
        p.line(x, y, u, v, w, col, _z(z))


def _sliver(p, a, b, h, col, z):
    """A pointed lens from a to b, h thick at its middle."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    if length < 0.3 or h < 0.1:
        return
    deg = math.degrees(math.atan2(dy, dx))
    cx, cy = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
    if _fits(cx, cy, length, h, deg):
        p.shape(GEM, cx, cy, length, h, col, _z(z), deg)


def _run(p, pts, col, z, lo, hi, fade=FADE, gain=1.0, wide=1.35, thin=0.9):
    """Draw a polyline whose width and opacity swell in the middle and
    dissolve to points at both ends."""
    fade = min(fade, max(8.0, (hi - lo) * 0.4))
    segs = []
    for a, b in itertools.pairwise(pts):
        e = _env((a[0] + b[0]) * 0.5, lo - 6.0, hi + 6.0, fade) * gain
        if e >= 0.12:
            segs.append((a, b, e))
    last = len(segs) - 1
    for i, (a, b, e) in enumerate(segs):
        w = thin + (wide - thin) * min(1.0, e)
        c = (col, _alpha(e))
        dx, dy = b[0] - a[0], b[1] - a[1]
        if last == 0:
            _sliver(p, a, b, w * 1.3, c, z)
        elif i == 0:
            _sliver(p, a, (b[0] + 0.45 * dx, b[1] + 0.45 * dy), w * 1.3, c, z)
        elif i == last:
            _sliver(p, (a[0] - 0.45 * dx, a[1] - 0.45 * dy), b, w * 1.3, c, z)
        else:
            _line(p, a, b, w, c, z)


def _grid(lo, hi, step):
    span = hi - lo
    if span <= 36:
        n = max(2, round(span / 7.0))
        return [lo + span * i / n for i in range(n + 1)]
    xs = [lo, lo + 7.0, lo + 16.0]
    k = max(1, round((span - 32.0) / step))
    xs += [lo + 16.0 + (span - 32.0) * i / k for i in range(1, k)]
    return xs + [hi - 16.0, hi - 7.0, hi]


def _merge(xs, gap=2.5):
    out = []
    for x in sorted(xs):
        if not out or x - out[-1] >= gap:
            out.append(x)
    return out


def _span(a, b, off):
    """Local [lo, hi] of a room-coordinate run inside this deck, or None."""
    lo, hi = max(-EDGE, a - off), min(EDGE, b - off)
    return (lo, hi) if hi - lo >= 10.0 else None


def _trace(f, off, xs, lim=CEIL):
    return [(x, _cl(f(x + off), lim)) for x in xs]


def _ridge(pts):
    def f(x):
        if x <= pts[0][0]:
            return pts[0][1]
        for (a, u), (b, v) in itertools.pairwise(pts):
            if x <= b:
                return u + (v - u) * (x - a) / (b - a)
        return pts[-1][1]

    return f


def _ridge_xs(pts, off, lo, hi):
    ends = [lo, lo + 7.0, lo + 16.0, hi - 16.0, hi - 7.0, hi]
    inner = [x - off for x, _ in pts if lo + 18.0 < x - off < hi - 18.0]
    return _merge(ends + inner)


# ---------------------------------------------------------------- water


def _water(p, column, late, off):
    phase = 0.9 if late else 0.0

    def amp(x):
        return 0.55 + 1.9 * math.exp(-(((x - 10.0) / 120.0) ** 2))

    def f(x):
        return -0.3 + amp(x) * math.sin(TAU * x / 96.0 + phase)

    ink, glint = INK[late], GLINT[late]
    _run(p, _trace(f, off, _grid(-EDGE, EDGE, 15.0)), ink, 3, -EDGE, EDGE)

    if column == 0:
        # A low faint ripple under the calm opening swell.
        s = _span(-245.0, -165.0, off)
        if s:
            g = lambda x: f(x) * 0.6 - 1.9
            _run(p, _trace(g, off, _grid(*s, 16.0)), ink, 2, *s, gain=0.6, wide=1.1)
    elif column == 1:
        # The swell gathers: an engraved echo below and one breaking lip.
        crest = 96.0 * (0.25 - phase / TAU)
        s = _span(crest - 40.0, crest + 34.0, off)
        if s:
            g = lambda x: f(x) * 0.8 - 1.5
            _run(p, _trace(g, off, _grid(*s, 15.0)), ink, 2, *s, gain=0.7, wide=1.15)
        xc = crest - off
        yc = _cl(f(crest), CEIL)
        lip = (ink, 0.84)
        _line(p, (xc, yc), (xc + 2.2, yc + 0.55), 1.2, lip, 4)
        _line(p, (xc + 2.2, yc + 0.55), (xc + 3.9, yc + 0.38), 1.1, lip, 4)
        _sliver(p, (xc + 3.4, yc + 0.48), (xc + 4.8, yc - 0.5), 1.1, lip, 4)
        # Light caught on the back of the crest.
        _sliver(p, (xc - 8.0, _cl(f(crest - 8.0), CEIL)), (xc + 0.6, yc + 0.05), 0.85, (glint, 0.8), 5)
    else:
        # Settled water, a quiet reflected glint below the line.
        for x, dy, length, a in ((30.0, -1.55, 12.0, 0.72), (41.0, -2.35, 6.5, 0.42)):
            y = _cl(f(x + off) + dy, CEIL)
            _sliver(p, (x - length * 0.5, y), (x + length * 0.5, y), 0.8, (glint, a), 5)


# ---------------------------------------------------------------- land


def _shrine(p, x, y, late):
    ink = (INK[late], 0.72)
    roof = (
        (x - 3.6, y + 2.1),
        (x - 2.2, y + 1.85),
        (x, y + 2.7),
        (x + 2.2, y + 1.85),
        (x + 3.6, y + 2.1),
    )
    for a, b in itertools.pairwise(roof):
        _line(p, a, b, 0.9, ink, 4)
    for u in (-1.7, 1.7):
        _line(p, (x + u, y), (x + u, y + 1.75), 0.9, ink, 4)
    # One small lit opening between the posts.
    lamp = (GLINT[late], 0.85) if late else (RARE[late], 0.6)
    _line(p, (x - 0.5, y + 0.85), (x + 0.5, y + 0.85), 0.8, lamp, 5)


def _land(p, column, late, off):
    ink, glint = INK[late], GLINT[late]
    f = _ridge(RIDGE)
    _run(p, _trace(f, off, _ridge_xs(RIDGE, off, -EDGE, EDGE)), ink, 3, -EDGE, EDGE)

    if column == 1:
        s = _span(HILL[0][0], HILL[-1][0], off)
        if s:
            h = _ridge(HILL)
            xs = _ridge_xs(HILL, off, *s)
            _run(p, _trace(h, off, xs), ink, 2, *s, fade=20.0, gain=0.6, wide=1.1)
        # First (or last) light on the summit's right flank.
        sx, sy = SUMMIT[0] - off, SUMMIT[1]
        _sliver(p, (sx, sy), (sx + 8.6, sy - 0.56), 0.95, (glint, 0.82), 5)
    elif column == 2:
        x = SHRINE - off
        _shrine(p, x, f(SHRINE), late)


# ---------------------------------------------------------------- sky


def _bird(p, x, y, s, lift, col, z):
    """A gull in flight: wings lifted at the elbow, tips lowered."""
    k = 0.75 + lift
    for side in (-1, 1):
        tip = (x + side * 2.3 * s, y + 0.3 * s)
        elbow = (x + side * 1.1 * s, y + k * s)
        _line(p, elbow, (x, y), 0.95, col, z)
        far = (elbow[0] + 0.3 * (elbow[0] - tip[0]), elbow[1] + 0.3 * (elbow[1] - tip[1]))
        _sliver(p, tip, far, 1.0, col, z)


def _sky(p, column, late, off):
    psi = -0.3 if late else 0.4

    def f(x):
        return 0.55 + 1.25 * math.sin(TAU * x / 210.0 + psi) + 0.35 * math.sin(TAU * x / 61.0 + 1.1)

    ink, glint = INK[late], GLINT[late]
    _run(p, _trace(f, off, _grid(-EDGE, EDGE, 19.0)), ink, 3, -EDGE, EDGE)

    def band(a, b, dy, gain, step=15.0):
        s = _span(a, b, off)
        if s:
            g = lambda x: f(x) + dy
            _run(p, _trace(g, off, _grid(*s, step)), ink, 2, *s, fade=24.0, gain=gain, wide=1.15)

    if column == 0:
        # A cloud bank: two shorter strokes stacked under the line.
        band(-300.0, -196.0, -1.45, 0.75)
        band(-282.0, -238.0, -2.5, 0.5)
    else:
        if column == 2:
            # One last cloud, its underside catching the light.
            band(170.0, 226.0, -1.7, 0.7)
            y = _cl(f(198.0) - 2.3, CEIL)
            _sliver(p, (198.0 - off - 11.0, y), (198.0 - off + 11.0, y), 0.8, (glint, 0.7), 5)
        flock = {
            (False, 1): ((-16.0, 1.0, 0.0, 0.84), (1.0, 0.85, 0.2, 0.84)),
            (False, 2): ((30.0, 0.72, 0.1, 0.58),),
            (True, 1): ((-22.0, 1.0, 0.15, 0.84), (-6.0, 0.88, 0.0, 0.84)),
            (True, 2): ((22.0, 0.78, 0.0, 0.58), (38.0, 0.7, 0.2, 0.58)),
        }[(late, column)]
        for x, s, lift, a in flock:
            line = f(x + off)
            y = line - 2.1 if line > 0.6 else line + 1.9
            _bird(p, x, min(1.6, max(-2.8, y)), s, lift, (ink, a), 4)


# ---------------------------------------------------------------- entry


def relief(p, row, column, late):
    """Engrave this deck's stretch of the floor's line.

    row 0 water, 1 land, 2 sky; column 0..2 left to right; late=True is the
    returning dawn, False moonlight. Stays within x -102..102, y -4..4, z 0..7.
    """
    if row not in (0, 1, 2) or column not in (0, 1, 2):
        return
    late = bool(late)
    off = (column - 1) * PITCH
    with p.place(hd=True):
        (_water, _land, _sky)[row](p, column, late, off)
