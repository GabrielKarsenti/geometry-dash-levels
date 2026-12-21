"""Gates of the crossing.

Each threshold keeps the underlying contact in the authored lane. Adjacent
changes share one set of posts and a swept tiled roof. The coloured bays are
read left to right. Only light moves across the route.
"""

from itertools import pairwise
from math import copysign

from canvas import mix
from layout import X
from render_plan import PORTALS, SPEED

from . import pilings, thresholds
from .atelier import shape_size, taper
from .paper import tri
from .sigils import glyph, wave_pin

# Stable indices in the actual playable layout, never indices in generated
# decoration. The speed and robot around 128 have a live orb between them.
FAMILIES = (
    (1060, 1013),
    (894, 1061, 940),
    (946, 2203),
    (895, 1062),
    (1018, 960),
    (959, 947),
    (949, 897, 931, 1064),
    (1050, 1067, 923),
    (2206, 924),
    (1069, 1058),
)

INK = "080e21"
GOLD = "edb260"
HONEY = "ffe7a7"
TILE = "192b41"


def enamel(i):
    return PORTALS[i] if i in PORTALS else SPEED[i][0]


def carpentry(b):
    # Main lacquer and the recessed wood behind it.
    if b < 16:
        return "b64631", "692038"
    if b < 80:
        return "b43b2e", "591931"
    if b < 96:
        return "1b8184", "153346"
    if b < 144:
        return "c0483d", "51192a"
    if b < 160:
        return "376884", "22274a"
    return "b4492b", "641f32"


# Lower tiles fit between a cue and an overhanging hazard.
LOW = {
    906,
    907,
    1016,
    909,
    911,
    894,
    1017,
    1018,
    981,
    949,
    933,
    1027,
    1030,
    1037,
    1043,
    986,
    987,
    1049,
    1069,
}
# These beams double as the edge of a ceiling landing. The roof is drawn in
# front of it, the posts pass behind it.
INSET = {941, 946, 967, 948, 1029}

# What each post stands on: the landing below it, RUN for the shore at height
# zero, or SEA where it goes down through the water or into a cave wall. A
# deck that slides sideways under a gate can never carry it, so those posts
# (909 and 967 left, 1055 right) also go to the sea bed behind the deck.
SEA = None
RUN = 0
FEET = {
    906: (494, 494),
    907: (1688, 495),
    1060: (2193, 609),
    1016: (SEA, 497),
    909: (SEA, 502),
    911: (503, 503),
    894: (2194, RUN),
    941: (RUN, RUN),
    942: (RUN, RUN),
    945: (RUN, RUN),
    946: (RUN, SEA),
    895: (RUN, RUN),
    1017: (SEA, SEA),
    1018: (SEA, 574),
    967: (SEA, SEA),
    970: (SEA, 581),
    971: (SEA, 584),
    976: (588, 588),
    981: (592, 592),
    896: (SEA, SEA),
    1063: (SEA, SEA),
    959: (RUN, RUN),
    948: (SEA, RUN),
    949: (RUN, RUN),
    933: (504, 504),
    915: (482, 482),
    916: (RUN, RUN),
    1065: (2197, 2197),
    1027: (RUN, RUN),
    1028: (RUN, RUN),
    1029: (RUN, RUN),
    1030: (RUN, RUN),
    1037: (2199, 2199),
    1038: (2200, 2200),
    1043: (645, 645),
    1066: (SEA, SEA),
    917: (489, 489),
    904: (492, 492),
    986: (SEA, 596),
    987: (598, 598),
    1049: (RUN, RUN),
    1050: (RUN, RUN),
    2205: (SEA, SEA),
    2206: (SEA, 547),
    925: (514, 515),
    927: (516, 517),
    1068: (RUN, RUN),
    1055: (659, SEA),
    1069: (RUN, RUN),
}
# Outer reach of a shoe where the lip ends close to the post.
TRIM = {
    (942, -1): (4.7, 13),
    (942, 1): (13, 4.6),
    (1027, -1): (6.2, 13),
    (1027, 1): (13, 10.6),
    (916, -1): (9.2, 14),
    (1030, 1): (14, 8.8),
    (907, -1): (13, 8.2),
}
SLIM = {942, 1027}
# The sole sits behind the bright lip and a little below it, so no light can
# show between stone and landing at any zoom.
SINK = 2.2


def slab(p, pts, col, z):
    """A convex cut in two or three facets, fanned from its first corner."""
    for a, b in pairwise(pts[1:]):
        tri(p, pts[0], a, b, col, z)


def footing(p, j):
    """Final height of a landing, its total rise, longest drop and own axis.

    The axis repeats only the vertical travel of the deck, at the same times
    and with the same easing. The deck itself, its timing and its sideways
    travel stay untouched.
    """
    if j == RUN:
        return 0.0, 0.0, 0.0, None
    if j not in p.footings:
        q = p.builtins[j]
        base = q[3] + shape_size(q)[1] * 0.5
        gs = set(p.companions(q))
        moves = [o for o in p.builtins if o[1] == 901 and o.get(51) in gs and o.get(29)]
        moves.sort(key=lambda o: o[2])
        total = sum(o[29] for o in moves)
        drop = at = 0.0
        axis = p.group(f"gate | footing {j}") if moves else None
        for o in moves:
            assert not o.get(11) and not o.get(62), j
            drop = max(drop, total - at)
            at += o[29]
            copy = {
                51: axis,
                28: 0,
                29: o[29],
                10: o.get(10, 0),
                30: o.get(30, 0),
                85: o.get(85, 2),
                58: 0,
            }
            p.trigger(X.beat(o[2]), 901, copy, 1)
        p.footings[j] = base + total, total, drop, axis
    return p.footings[j]


def sweep(b):
    """Each shore turns its eaves a little differently."""
    if 80 <= b < 96:
        return lambda t: 1.5 * t**2 + 9 * t**6
    if 96 <= b < 160:
        return lambda t: 1.5 * t**2 + 15 * t**7
    return lambda t: 3.0 * t**2 + 9.5 * t**4


def roof(p, w, red, shade, low, b, cut=(1, 1)):
    """Two beams and open sky between them, under one long tiled eave.

    Cut is the share of the overhang kept on either side. A short eave is the
    same curve sawn off early, so it never turns into a hook.
    """
    lift = 9.5 if low else 16.5
    curve = sweep(b)
    amp = 0.36 if low else 1
    # The lower tie beam runs through both posts and is pegged outside them.
    for s, k in zip((-1, 1), cut, strict=True):
        x = s * (w + 11 * k)
        p.rect(x, -1, 9, 9.4, INK, 10)
        p.rect(x, -1, 6.6, 7, p.lights["lacquer"], 12)
        p.rect(x + s * 2.6, -1, 1.5, 7, p.lights["metal"], 13)
    x, span = 4 * (cut[1] - cut[0]), 2 * w + 8 * sum(cut)
    p.rect(x, -1, span, 9.4, INK, 10)
    p.rect(x, -1, span, 7, shade, 11)
    p.rect(x, 0.6, span, 3.8, red, 12)
    wing = w + (12 if low else 22 if w < 60 else 29)

    def saw(t):
        n = w / wing
        return t if abs(t) <= n else copysign(n + (abs(t) - n) * cut[t > 0], t)

    ts = [saw(t) for t in (-1, -0.93, -0.82, -0.66, -0.42, 0, 0.42, 0.66, 0.82, 0.93, 1)]
    eave = [(wing * t, lift + amp * curve(abs(t))) for t in ts]
    under = [
        (wing * 0.93 * t, lift - (3.6 if low else 5.4) + amp * curve(abs(t)) * 0.9) for t in ts[1:-1]
    ]
    k = 0.76 if low else 1.06
    heights = [1.6, 6.2, 8.4, 9.4, 9.9, 10, 9.9, 9.4, 8.4, 6.2, 1.6]
    heights = [h * k for h in heights]
    taper(p, under, [2.4 * k] + [6.8 * k] * 7 + [2.4 * k], INK, 13)
    taper(p, under, [1.2 * k] + [4.1 * k] * 7 + [1.2 * k], red, 14)
    taper(p, eave, heights, INK, 15)
    taper(p, [(x, y + 0.5) for x, y in eave], [h * 0.62 for h in heights], TILE, 16)
    taper(p, [(x, y + h * 0.33) for (x, y), h in zip(eave, heights)], [1.35, 1.35], p.lights["wax"], 17)
    taper(p, [(x, y - h * 0.44) for (x, y), h in zip(eave, heights)], [1.5, 1.5], p.lights["leaf"], 17)
    for s in (-1, 1):
        # A gilded horn closes each end of the ridge.
        x, y = abs(eave[-(s > 0)][0]), eave[-(s > 0)][1]
        tri(p, (s * (x - 9), y - 3.4), (s * (x - 1), y - 1.8), (s * (x + 2.6), y + 3.6), INK, 18)
        p.line(s * (x - 8), y - 2.6, s * (x + 1.4), y + 2.2, 1.3, p.lights["metal"], 19)


def timber(p, y, h, width, red, shade):
    """The one cross-section every length of a gate post is cut from."""
    p.rect(0, y, width, h, INK, 6)
    p.rect(-0.05 * width, y + 0.6, width * 0.80, h - 1, shade, 7)
    p.rect(-0.13 * width, y + 0.6, width * 0.50, h - 1, red, 8)
    p.rect(-0.40 * width, y + 0.6, 0.9, h - 1, GOLD, 9, hd=True)


def shoe(p, width, reach, hue):
    """A turned stone foot. Local zero is the underside of the sole."""
    a = width * 0.5
    left, right = reach
    tide, metal = p.lights["tide reflection"], p.lights["metal"]

    def course(ys, grow, col, z):
        # Widest at the sole. A shoe at the end of a lip is cut flush with it.
        low, mid, top = ys
        rise = [(-1, left), (1, right)]
        (ls, lm, lt), (rs, rm, rt) = (
            (min(a + 9 - grow, r), min(a + 8.2 - grow, r), min(a + 3.6 - grow * 0.45, r))
            for _, r in rise
        )
        slab(p, [(0, low), (-ls, low), (-lm, mid), (-lt, top), (rt, top), (rm, mid), (rs, low)], col, z)

    for s, r in ((-1, left), (1, right)):
        far = min(a + 2.4, r)
        if far > a + 0.4:
            tri(p, (s * (a - 1), 26), (s * (a - 1), 9), (s * far, 9), INK, 12)
    course((0, 4.6, 10.4), 0, INK, 13)
    course((1.2, 4.4, 8.8), 2, TILE, 14)
    left, right = min(left, a + 6.2), min(right, a + 6.2)
    x, w = (right - left) * 0.5, right + left
    # Light off the water runs round the stone, the mode colour round its base.
    p.rect(x * 0.5, 8, min(w, 2 * a + 5) - 0.6, 1.5, tide, 15)
    p.rect(x, 3.6, w - 1, 1.4, hue, 15)
    p.rect(0, 12, width + 3.4, 3.6, INK, 14)
    p.rect(0, 12.1, width + 2, 1.5, metal, 15)


def pier(p, leader, s, w, foot, bottom, crown, hue, b, light):
    """A single timber from the eave to the ground, on a turned stone shoe."""
    red, shade = carpentry(b)
    with p.place(s * w, 0):
        rise = p.oy
        level, total, drop, axis = (bottom, 0, 0, None) if foot is SEA else footing(p, foot)
        depth = rise - level
        width = 8.8 if leader in SLIM else 9.6 if leader in LOW else 10.8
        start = len(p.ob)
        with p.place(0, 4 - depth):
            # Over open water the post is visible all the way out of frame.
            # The landing carries every other post. Only a soft mooring line
            # goes on below it, in the same tone as the sky plane.
            if foot is SEA:
                pilings.column(p, leader, 1, width, b, "strut", lacquer=(red, shade))
            else:
                pilings.column(p, leader, 1, 1.2, b, "strut", soft=True)
        p.sills[leader, s] = (p.ox, rise, rise - depth, start, len(p.ob))
        top = crown + 1
        timber(p, (top - depth - 2.6) / 2, depth + top + 2.6, width, red, shade)
        # The mode colour is a slim inlay facing the opening, never a frame.
        length = min(light, depth - 16)
        p.rect(-s * width * 0.30, -9 - length / 2, 2, length, hue, 10)
        p.rect(
            -s * width * 0.30, -9 - length / 2, 0.8, length - 4, mix(hue, "ffffff", 0.74), 11, hd=True
        )
        p.glow(-s * 4, -9 - length / 2, 19, length * 1.25, hue, 8, 0.38)
        for y in (-7.6, -11 - length):
            p.rect(0, y, width + 2.6, 3.6, INK, 12)
            p.rect(0, y, width + 1.2, 1.4, GOLD, 13)
        # One curved arm spreads the load into the beam.
        n = 11 if leader in LOW else 15
        k = width * 0.4
        for f, col, z in ((1, INK, 9), (0.70, red, 10)):
            slab(
                p,
                [
                    (-s * k, -5),
                    (-s * (k + n * f), -5),
                    (-s * (k + n * f * 0.38), -5 - n * f * 0.43),
                    (-s * k, -5 - n * f),
                ],
                col,
                z,
            )
        if foot is SEA:
            # A brass ring marks where the timber meets the water line.
            p.rect(0, -depth, width + 2.6, 4.4, INK, 12)
            p.rect(0, -depth, width + 1.2, 1.5, p.lights["metal"], 13)
            return
        # The lower jamb and its shoe belong to the landing. Where that deck
        # climbs or sinks, the jamb slides over the fixed post, so the gate
        # keeps real feet on the lip at every moment of the approach.
        with p.place(0, -depth - total - SINK, g=axis):
            if axis:
                length = drop + 11 + SINK
                timber(p, length * 0.5, length, width, red, shade)
            shoe(p, width, TRIM.get((leader, s), (width * 0.5 + 9, width * 0.5 + 9)), hue)


def emblem(p, j, i, hue, r, reach):
    """A round crest carved into the strut between the two beams."""
    for s in (-1, 1):
        # Cloud brackets carry the crest into the lower beam on both sides.
        slab(
            p,
            [
                (s * r * 0.5, -r * 0.72),
                (s * (r + reach), -r * 0.50),
                (s * (r + reach * 0.42), r * 0.04),
                (s * r * 0.80, r * 0.62),
            ],
            INK,
            17,
        )
        slab(
            p,
            [
                (s * r * 0.5, -r * 0.60),
                (s * (r + reach * 0.70), -r * 0.42),
                (s * (r + reach * 0.30), -r * 0.06),
                (s * r * 0.80, r * 0.42),
            ],
            GOLD,
            18,
        )
    for d, col, z in (
        (2 * r, INK, 19),
        (2 * r - 2.4, GOLD, 20),
        (2 * r - 4.6, hue, 21),
        (2 * r - 7.4, INK, 22),
    ):
        p.dot(0, 0, d, col, z)
    p.glow(0, 0, 42, 33, hue, 23, 0.32, hd=True)
    k = r / 14.5
    if i in SPEED:
        n = SPEED[i][1]
        direction = -1 if i == 200 else 1
        gap = 5.5 if n < 4 else 4.7
        for m in range(n):
            x = (m - (n - 1) / 2) * gap * k
            for side in (-1, 1):
                p.line(
                    x - 2.1 * direction * k,
                    side * 4.7 * k,
                    x + 2.1 * direction * k,
                    0,
                    2.1 * k,
                    HONEY if m == n - 1 else hue,
                    26,
                )
    elif j in (2205, 2206):
        with p.place(z=26, s=0.45 * k):
            wave_pin(p, i == 286)
    else:
        with p.place(z=26, s=0.90 * k):
            glyph(p, i, hue)


# Carve each lintel into its local headroom. The y value of a tall GD
# trigger is often far above the actual line of travel. Raising every crest
# by the editor height would put some of them inside a spike or a beam. A live
# hazard often waits 40 to 48 above the height it settles at, so a crest over
# one clears the whole sweep and the hazard hangs in the opening beneath it.
LINTELS = {
    906: 106,
    1060: 138,
    907: 172,
    1016: 184,
    909: 89,
    911: 108,
    894: 73,
    941: 257,
    942: 80,
    945: 78,
    946: 305,
    895: 82,
    1017: 248,
    1018: 252,
    967: 269,
    970: 246,
    971: 221,
    976: 134,
    981: 73,
    896: 128,
    1063: 71,
    959: 70,
    948: 274,
    949: 116,
    933: 82,
    915: 135,
    916: 94,
    1027: 77,
    1028: 83,
    1029: 288,
    1030: 129,
    1037: 156,
    1038: 151,
    1043: 111,
    1066: 208,
    917: 234,
    904: 92,
    986: 156,
    987: 270,
    1049: 68,
    1050: 114,
    2205: 207,
    2206: 241,
    925: 94,
    927: 95,
    1068: 79,
    1055: 116,
    1069: 80,
}


# Hand placement of a gate around the thing it has to clear, as an offset from
# its contact and a half span. A short landing keeps both shoes on its lip.
PLACES = {
    907: (5, 31),
    1017: (-8, 31),
    970: (10, 47),
    915: (-4, 40),
    986: (8, 31),
    987: (-3, 31),
    917: (-14, 36),
    971: (-13, 41),
    933: (-12.4, 33),
    1060: (-6.5, 123.5),
    942: (-5.6, 29.4),
    1027: (8, 29.4),
    916: (6, 31),
    1066: (9.5, 30.5),
    948: (-12.25, 34.25),
    949: (6.5, 127),
}


# Share of the eave kept (left, right) where something live moves past its end.
EAVES = {
    1060: (1, 0.2),
    971: (0.6, 0.6),
    949: (0.3, 1),
    933: (1, 0.15),
    987: (0.35, 0.5),
    1049: (0.2, 1),
}


def crossing(p, keys):
    qs = [p.builtins[j] for j in keys]
    xs = [q[2] for q in qs]
    assert xs == sorted(xs)
    cx = (xs[0] + xs[-1]) / 2
    b = X.beat(cx)
    high = max(q[3] for q in qs)
    low = min(q[3] for q in qs)
    assert high - low <= 26
    basekey = keys[0]
    up = (high + low) / 2 < 177
    span = (xs[-1] - xs[0]) / 2
    w = span + (34.5 if len(keys) > 1 else 32.5)
    if basekey == 2205:
        # The split is on the leading edge of the sensor. Register the
        # posts there so both outgoing trails clear the right-hand eave.
        cx -= 12.5
        w = 27
    if basekey == 1018:
        # The player enters high and drops onto a gravity orb inside the
        # last bay. Extend the right jamb beyond the orb and its halo.
        cx += 21
        w += 21
    if basekey == 967:
        cx += 9
        w -= 1
    if basekey in PLACES:
        offset, w = PLACES[basekey]
        cx += offset
    # Keep the action framed at the *contact*, including the tall return
    # from twin wave, rather than enlarging the decoration to its sensor.
    h = max(min(85, (45 if q[1] in PORTALS else 29) * q.get(129, 1)) for q in qs)
    roof_y = LINTELS.get(basekey, high + max(52, h + 6))
    sole_y = min(roof_y - 118, low - max(47, h + 1))
    if basekey == 2205:
        # Both shoulders of the cut meet the wave banks at the split.
        sole_y = 93
    height = roof_y - sole_y
    if up and basekey != 2205:
        height = max(height, roof_y + 22)
        sole_y = roof_y - height
    start = len(p.ob)
    red, shade = carpentry(b)
    hues = [enamel(q[1]) for q in qs]
    feet = FEET[basekey]
    squat = basekey in LOW
    stand = [footing(p, f)[0] for f in feet if f is not SEA]
    # Light falls to the floor of the bay, or fades below an elevated one.
    reach = min(118, roof_y - (min(stand) if stand else sole_y))
    bottom = min(sole_y, -22)
    face = 69 if basekey in INSET else 58
    with p.place(cx, roof_y, z=-146, layer=36):
        for side, hue in ((-1, hues[0]), (1, hues[-1])):
            foot = feet[side > 0]
            pier(p, basekey, side, w, foot, bottom, 6 if squat else 13, hue, b, reach - 34)
        with p.place(z=face):
            roof(p, w, red, shade, squat, b, EAVES.get(basekey, (1, 1)))
        for n, (j, q, hue) in enumerate(zip(keys, qs, hues, strict=True)):
            i = q[1]
            # When two contacts lie closer than a single carving, ease the
            # crests apart but leave the light shaft on the physical sensor.
            x = 0 if j == 2205 else xs[n] - cx
            seat = x
            if len(keys) == 2 and span < 19.6:
                seat = 19.6 * (-1 if n == 0 else 1)
            left = -w + 6 if n == 0 else (xs[n - 1] + xs[n]) / 2 - cx
            right = w - 6 if n == len(keys) - 1 else (xs[n] + xs[n + 1]) / 2 - cx
            p.glow(x, -reach * 0.5, 50, reach * 1.31, hue, 0, 0.19)
            # Each bay has one thread of its colour under the beam.
            p.rect((left + right) / 2, -4.6, right - left - 1, 2.3, hue, 72)
            keyline = len(p.ob)
            lift = 2.4 if squat else 4.6
            with p.place(seat, lift, z=70 if basekey in INSET else 61):
                r = 13.4 if squat else 14.8
                arm = min(7 if len(keys) > 1 else 13, w + 4 - abs(seat) - r)
                emblem(p, j, i, hue, r, arm)
                p.rect(0, -11.28, 5.6, 1.3, hue, 25)
                p.rect(0, 11.14, 5.6, 1.3, hue, 25)
            p.seals[j] = (keyline, len(p.ob), cx + seat, roof_y + lift)
    for j, q, hue in zip(keys, qs, hues, strict=True):
        i, x, y = q[1], q[2], q[3]
        first = len(p.ob)
        with p.place(x, y, z=-110, layer=36):
            if i in SPEED:
                thresholds.slipstream(p, j, i, X.beat(x), hue, SPEED[i][1], q.get(129, 1) * 16 + 3)
            else:
                at = p.entries[i, round(x, 3)]
                thresholds.wash(p, j, i, hue, at, 15 if j == 2205 else 19, min(h, 45 * q.get(129, 1)))
        p.gate_effect[j] = (first, len(p.ob))
    end = len(p.ob)
    p.doorways[basekey] = (keys, cx, w, sole_y, roof_y, start, end)
    for j, q in zip(keys, qs, strict=True):
        p.gate_of[j] = basekey
        p.orb_bindings[j] = (start, end)
        if q[1] in PORTALS:
            p.thresholds[j] = (start, end, p.entries[q[1], round(q[2], 3)], q[1])


def procession(p):
    p.doorways = {}
    p.gate_of = {}
    p.gate_effect = {}
    p.seals = {}
    p.sills = {}
    p.footings = {}
    for feet in FEET.values():
        for landing in feet:
            if landing:
                footing(p, landing)
    mates = {j: family for family in FAMILIES for j in family}
    assert len(mates) == sum(map(len, FAMILIES))
    for j, o in enumerate(p.builtins):
        if j in p.gate_of or o[1] not in (*PORTALS, *SPEED):
            continue
        crossing(p, mates.get(j, (j,)))
