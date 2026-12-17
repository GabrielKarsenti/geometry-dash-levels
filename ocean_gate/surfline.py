"""Two concertina coastlines. Water, carved lintels and four folded lanterns.

Only the outermost lip is playable. Every colour and every animation stays
inside that lip. The underlying solids are cut by riptides.carve.
"""

import itertools
from math import ceil

from layout import X
from vectors import gem

from .atelier import streak, taper
from .paper import tri
from .pilings import Root, column

SEA = ("040e21", "091f38", "103c59", "206577", "45979a", "8cddd4", "fff5c9")
EMBER = ("100a1b", "210f25", "48182c", "7b2332", "c94b35", "ff9c49", "ffecaa")
MOON = ("050e24", "0e1b36", "1d3156", "31497d", "5d7fa1", "8bbdd0", "f4dfae")


def chip(p, pts, c, z, **kw):
    for a, b in itertools.pairwise(pts[1:]):
        tri(p, pts[0], a, b, c, z, **kw)


def prism(p, k, cx, cy, r, b, number):
    """The two trails trade places at the lanterns."""
    from .riptides import SEALS

    ink, violet, red, brown, fire, amber, white = EMBER
    u = -1 if number % 2 == 0 else 1
    with p.place(cx, cy - u * 0.39 * r, z=-25):
        column(p, k, u, 2.5, b, "cord")
    with p.place(cx, cy, s=r / 40, z=11):
        contour = SEALS[number]
        for side in (1, -1):
            pts = [(x * 40, (high if side > 0 else low) * 40) for x, low, high in contour]
            for j, (a, c) in enumerate(itertools.pairwise(pts)):
                mid = ((a[0] + c[0]) * 0.39, (a[1] + c[1]) * 0.37)
                tri(p, (0, 0), a, c, ink, 1)
                tri(
                    p,
                    (0, 0),
                    tuple(0.92 * v for v in a),
                    tuple(0.92 * v for v in c),
                    (brown, red, violet)[(j + number + (side > 0)) % 3],
                    2,
                )
                p.line(*a, *c, 1.56, amber if side > 0 else fire, 3)
                if j % 2 == number % 2:
                    p.line(*a, *mid, 1.16, white if side > 0 else amber, 4, hd=True)
                tri(p, (0, 8 * side), mid, tuple(0.85 * v for v in c), fire if side > 0 else red, 3)
        for sign in (-1, 1):
            p.line(0, sign * 16, 0, sign * (20 + number % 3), 1.15, amber, 4)
        # Origami shutters fold back into the two halves of the crossing.
        # A visible solid core remains after the flare, matching the seal.
        for side in (-1, 1):
            d = 1 if (number + int(side)) % 2 else -1
            tri(p, (0, side * 24), (-11 * d, 0), (0, 0), red, 6)
            tri(p, (0, side * 24), (11 * d, 0), (0, 0), fire, 6)
            p.line(0, 24 * side, 11 * d, 0, 1.64, amber, 7)
            p.line(0, 24 * side, -11 * d, 0, 1.37, brown, 7)
        gem(p, 0, 0, 12, 32, ink, 7)
        gem(p, 0, 0, 5.7, 19, white, 8)
        lamp = p.group()
        p.alpha(b - 2.44, lamp, 0)
        p.alpha(b - 0.44, lamp, 1, 0.26)
        p.alpha(b + 0.06, lamp, 0, 0.20)
        with p.place(g=lamp):
            p.glow(0, 0, 107, 72, "ff5c2d", 14, 0.47)


def undertow(p, peak, tip, u, r, cols):
    """A recessed foam crest, swept once around a coloured inner wave."""
    _ink, shade, low, mid, tint, pearl, _gilt = cols

    def loc(pts):
        return [(peak + x * k, tip - u * y * k) for x, y in pts]

    k = min(0.94, r / 22)
    # The spiral is confined to the interior of the hill, behind its waterline.
    path = [
        (-41, 75),
        (-30, 62),
        (-24, 49),
        (-17, 36),
        (-7, 30),
        (4, 28),
        (13, 32),
        (19, 41),
        (18, 48),
        (13, 54),
        (6, 55),
        (1, 51),
        (1, 46),
        (5, 43),
        (9, 45),
    ]
    taper(p, loc(path), [0.4, 3, 7, 10, 11, 10, 10, 9, 7, 6, 5, 4, 3.5, 2.9, 0.55], shade, 6)
    taper(p, loc(path), [0.24, 1.4, 4.3, 7, 8, 7, 7, 6, 5, 4, 3, 2.5, 2, 1.4, 0.35], mid, 7)
    taper(p, loc([(x, y + 1.8) for x, y in path[2:]]), [1.67, 0.32], tint, 8, hd=True)
    taper(
        p,
        loc([(-24, 46), (-14, 34), (-5, 29), (3, 28), (11, 31), (14, 34)]),
        [0.13, 1.7, 2.19, 1.83, 0.75, 0.15],
        pearl,
        9,
    )
    taper(
        p,
        loc([(-23, 76), (-9, 66), (5, 64), (21, 59), (26, 54), (27, 49)]),
        [0.41, 2.78, 2.59, 1.98, 1, 0.18],
        low,
        7,
        hd=True,
    )


def relief(p, path, u, cols, name):
    """Cut a baffle in the dark side of each headland; its mouth always
    opens away from the actual wave. Long chords shape the spaces between
    crests rather than wallpapering the tunnel with identical symbols.
    """
    ink, shade, low, mid, tint, _pearl, _gilt = cols
    amber = "de7945" if cols == EMBER else "c09859"
    for m in range(1, len(path) - 1):
        a0, a1 = path[m - 1]
        x, y = path[m]
        b0, b1 = path[m + 1]
        if u * (y - a1) < 5 or u * (y - b1) < 5:
            continue
        # Each pocket is inset into the wave silhouette. Its reach is
        # limited by the actual slopes on either side of that point.
        radius = min((x - a0) * 0.83, (b0 - x) * 0.83, 35)
        if radius < 7:
            continue
        depth = min(135, max(64, radius * 4.1))
        for side, fall in ((-1, (y - a1) * u / (x - a0)), (1, (y - b1) * u / (b0 - x))):
            h = max(28, fall * radius + 15)
            tip = (x, y - u * 21)
            elbow = (x + side * radius, y - u * h)
            far = (x + side * radius * 0.46, y - u * (depth + 25))
            keel = (x, y - u * depth)
            tri(p, tip, elbow, far, shade, 1)
            tri(p, tip, far, keel, low if side < 0 else shade, 1)
            a = x + side * radius * 0.28
            tri(p, (x, y - u * 44), elbow, (a, y - u * 0.92 * depth), low, 2)
            b = (x + side * radius * 0.44, y - u * (h * 0.69 + 28))
            p.line(x, y - u * 35, *b, 1.5, mid, 4)
            p.line(*b, *far, 1.33, low, 3)
            if (m + int(x)) % 3:
                streak(p, *b, x, y - u * (depth - 13), 1.26, amber if side == 1 else tint, 5, hd=True)
        delta = (((int(x) // 7) % 5) - 2) * 0.07
        p.line(x, y - u * 46, x, y - u * (depth + 43), 2.0, ink, 4)
        p.line(x, y - u * 63, x, y - u * (depth + 17), 0.85, mid, 4, hd=True)
        width = min(13, radius * 0.62)
        gem(p, x, y - u * depth, width, (26 + width) * (0.62 + delta), ink, 4)
        gem(p, x, y - u * depth, width * 0.67, (19 + width) * (0.55 + delta), mid, 5)
        gem(p, x, y - u * depth, width * 0.25, (10 + width) * 0.41, amber, 6, hd=True)
    # Sloping join to the hard edge of the chamber. A short brass
    # clinch above it marks the start of each break in the rock.
    # Brass only at an actual entrance or exit, never at a construction seam.
    chain = p.waterlines[(1 if path[0][0] < X(100) else 2, u)]
    for i in (0, -1):
        if chain[i] != name:
            continue
        x, y = path[i]
        s = 1 if i == 0 else -1
        p.line(x + s * 2.3, y - u * 11, x + s * 2.3, y - u * 173, 3, shade, 3)
        p.line(x + s * 3.1, y - u * 31, x + s * 3.1, y - u * 76, 1.45, mid, 4)
        p.line(x + s * 3.2, y - u * 29, x + s * 3.2, y - u * 38, 1.38, amber, 5)


# Contact points where the wave can ride the water. The cleanest line
# starts at the notch in the lit reflection, directly over the lower bound.
TAKEOFFS = {
    "swell": ((64.94, 55, 23),),
    "skip": ((68.48, 41, 28),),
    "pilot": ((144.68, 28, 17), (145.125, 36, 47)),
    "crest": ((148.0, 84, 62),),
}


def skim(p, beat, left, right):
    """Light the actual water under a lift, then send a short wake aft."""
    _ink, shade, _low, mid, tint, pearl, gilt = SEA if beat < 100 else EMBER
    b = X(beat)
    # A broken reflection against the slope, with nothing over the lane.
    with p.place(b, 0):
        reach = min(16, 0.41 * (left + right))
        tri(p, (-left, 0), (0, -16), (0, 0), shade, 8)
        tri(p, (right, 0), (0, 0), (0, -16), shade, 8)
        tri(p, (-left, -0.3), (0, 1.0), (0, -2.9), tint, 9)
        tri(p, (0, 1.0), (right, -0.3), (0, -2.9), pearl, 9)
        for sign, w, col in ((-1, left, tint), (1, right, pearl)):
            p.line(0, -1.1, sign * w * 0.51, -0.7, 1.8, gilt, 11)
        streak(p, -0.64 * left, -5.6, -0.24 * left, -5.6, 1.06, mid, 10, hd=True)
        streak(p, 0.2 * right, -8.6, 0.72 * right, -8.6, 0.98, tint, 10, hd=True)
        g = p.group()
        p.alpha(beat - 4, g, 0)
        p.alpha(beat - 0.68, g, 0.94, 0.45)
        p.alpha(beat + 0.04, g, 0, 0.44)
        with p.place(g=g):
            p.glow(0, -2, reach * 4.2, 30, pearl, 12, 0.43)
            p.line(-reach * 0.72, 0.6, reach * 0.7, 0.6, 2.3, gilt, 13)
            for sign in (-1, 1):
                p.line(0, -9.2, sign * 7, -3.7, 1.55, gilt, 13)
        # Spray travels backwards, away from the next turn.
        wake = p.group()
        p.alpha(beat - 4, wake, 0)
        p.alpha(beat - 0.065, wake, 0.96, 0.08)
        p.alpha(beat + 0.082, wake, 0, 0.59)
        p.move(beat, wake, -left * 0.48, 6.4, 0.57, ease=1)
        with p.place(g=wake, hd=True):
            for k, (x, y, w) in enumerate(((-17, 2, 16), (-1.5, -2.3, 24), (-7, -6, 17), (3, -9, 9))):
                streak(
                    p, x - w / 2, y, x + w / 2, y, 1.7 if k == 1 else 1, gilt if k < 2 else pearl, 15
                )


def flank(p, idx, name):
    u, path, _ = p.banks[name]
    begin = len(p.ob)
    x0, x1 = path[0][0], path[-1][0]
    peak, tip = max(p.watersheds[name], key=lambda q: u * q[1]) if u else path[1]
    b = X.beat(peak)
    if not u:
        prism(p, idx, peak, 150, tip - 150, b, int(name.split()[1]))
        return
    fold = name.startswith("fold")
    warm = b > 100
    cols = EMBER if warm else SEA if u > 0 else MOON
    ink, shade, low, mid, tint, pearl, gilt = cols
    base = min(y * u for _, y in path) * u - u * 12
    edge = -554 if u > 0 else 829
    reach = abs(base - edge)
    trunk = []
    # Retain the painted cap as one continuous silhouette instead of
    # drawing a row of individual teeth or repeated rectangular supports.
    m, n = ceil((x1 - x0) / 390), ceil(reach / 403)
    dx, dy = (x1 - x0) / m, reach / n
    for i in range(m):
        for j in range(n):
            trunk.append(len(p.ob))
            p.rect(x0 + (i + 0.5) * dx, base - u * (j + 0.5) * dy, dx + 0.22, dy + 0.21, ink, 0)
    bankline = base - u * 5
    if not hasattr(p, "bank_strokes"):
        p.bank_strokes = {}
    strokes = p.bank_strokes[name] = []
    for k, ((x, y), (x2, y2)) in enumerate(itertools.pairwise(path)):
        chip(p, [(x, bankline), (x, y), (x2, y2), (x2, bankline)], ink, 0)
        # Broken dark reflections along the wall underneath its inscription.
        for h, t, c, z in ((5, 50, shade, 1), (8, 30, low, 2), (9, 17, mid, 3)):
            chip(p, [(x, y - u * h), (x2, y2 - u * h), (x2, y2 - u * t), (x, y - u * t)], c, z)
        chip(p, [(x, y - u * 18), (x2, y2 - u * 31), (x2, y2 - u * 19)], shade if k % 2 else mid, 3)
        s = 0.68 if k % 2 else 0.33
        l = x + (x2 - x) * s
        v = y + (y2 - y) * s
        # A dark keyline behind the eave and one light catch on the water.
        p.line(x, y - u * 2.7, x2, y2 - u * 2.7, 7.3, ink, 10)
        p.line(x, y - u * 5.2, x2, y2 - u * 5.2, 1.05, (tint, 0.38), 11, hd=True)
        strokes.append(len(p.ob))
        p.line(x, y - u * 0.42, x2, y2 - u * 0.42, 2.34, pearl, 11, hd=False)
        p.line(x, y - u * 0.24, x2, y2 - u * 0.24, 0.92, gilt, 12)
        # Round the outer corner where the two bevels meet. Fill remains
        # continuous at acute points and at subpixel camera offsets in LD.
        p.dot(x, y - u * 0.42, 2.24, pearl, 11, hd=False)
        p.dot(x, y - u * 0.24, 0.92, gilt, 12, hd=False)
        streak(p, x, y - u * 10, l, v - u * 10, 1.41, gilt, 12, hd=True)
        if x2 - x > 33:
            streak(p, x, y - u * 23, x2, y2 - u * 33, 2.28, tint, 5, hd=True)
        if x2 - x > 46 and not fold:
            for m in (0.36, 0.49, 0.62):
                xx = x + (x2 - x) * m
                yy = y + (y2 - y) * m - u * 16
                p.line(xx, yy, xx + 2, yy - u * 4.2, 1.07, ink, 5, hd=True)
    if not fold:
        relief(p, p.watersheds[name], u, cols, name)
    r = min((x1 - x0) / 8, 23 if u == 1 else 19)
    if not fold and name not in ("flare", "crest", "pilot") and u > 0:
        undertow(p, peak, tip, u, r, cols)
    elif not fold and u < 0:
        # Echo the crest in the underside without hanging anything into the lane.
        for side in (-1, 1):
            pts = [
                (peak + side * x, tip - u * y)
                for x, y in [(0, 12), (6, 22), (17, 35), (33, 50), (50, 61)]
            ]
            taper(p, pts, [0.5, 2.3, 3.2, 1.4, 0.18], mid, 6)
            streak(
                p, peak + side * 3, tip - u * 21, peak + side * 16, tip - u * 36, 1.26, tint, 7, hd=True
            )
    for lift in TAKEOFFS.get(name, ()):
        skim(p, *lift)
    # A short flash travels off the section edge on the musical turn.
    g = p.group()
    p.alpha(b - 4, g, 0)
    p.alpha(b - 0.46, g, 0.9, 0.33)
    p.alpha(b + 0.01, g, 0, 0.64)
    with p.place(g=g, hd=True):
        p.glow(peak, tip - u * 10, r * 5, r * 3, pearl, 13, 0.48)
    p.roots.append(
        Root(
            idx,
            "fold" if fold else "bank",
            u,
            (x0 + x1) * 0.5,
            base,
            edge,
            x1 - x0,
            (begin, len(p.ob)),
            tuple(trunk),
        )
    )
