"""Two readable wave passages replacing every part of the fork puzzle.

The first channel teaches the long upstroke, then compresses after the speed change.
The second uses the same visual language at the crescendo and exits on a high stroke.
All distances below are the actual native solids. No toggled or fake routes.
"""

import itertools

from layout import X
from route import Block, Item

# The primary melody alternates a deep swoop with a higher counterstroke.
# Only the long rests between pairs touch the water, never every bounce.
REEF = (
    (64.94, 0.875),
    (66.25, 0.39),
    (67.125, 0.375),
    (68.48, 0.755),
    (69.62, 0.375),
    (70.3, 0.575),
    (71.32, 0.262),
)
SURGE = (
    (144.68, 0.195),
    (145.125, 0.715),
    (146.05, 0.37),
    (146.96, 0.2),
    # One uninterrupted rise through the split. Nothing to tap at
    # the portal. The pairs contract towards a single low exit turn.
    (148.0, 0.94),
    (149.675, 0.55),
    (150.744, 0.495),
    (151.626, 0.462),
)
QUAY = ((47.5, 0.146), (49.25, 0.146))
COUNTER = ((119.875, 0.146), (120.375, 0.146))
# A three-stroke descent in the last ship, then a water skim that
# resets the vertical speed for the second long climb.
TRILL = ((178.875, 0.11), (179.25, 0.23), (179.625, 0.264))
PHRASES = QUAY + REEF + COUNTER + SURGE + TRILL

# The change in each leaf's final travel is built into the physical
# trigger before its visible timberwork is attached. Keep the final
# automatic dash and the timing of all door openings unchanged.
STROKES = {
    1732: (-43, 43),
    1736: (-49.5, 43.5),
    1740: (-45.5, 41.5),
    2161: (-65, 52),
    2165: (-43, 43),
    2169: (-49, 49),
    2173: (-78, 62),
    2177: (-43, 41),
    2181: (-48, 25),
    2185: (-39, 39),
}

# The native yellow outlet fixes the wave's height. Its last short rise
# meets the dual sensor at the midpoint of the gold opening.
SPLIT = 148.57
WAVE_VIEW = ((144.38, -28), (152.08, 0))
# These stable layout ordinals are the two lane stacks and their three
# destinations, letters, board, controls, fail flash and recovery logic.
CIRCUIT = frozenset((*range(518, 547), *range(861, 894), *range(1744, 1824), *range(1841, 1995)))
RETIRED = frozenset((*range(569, 574), 718, 719, *range(1400, 1409), *range(2057, 2061)))
ENTRY = ((896, 64.36, 77, 1.45), (923, 144.55, 62, 1.58))
EXIT = ((959, 72.755, 40, 1.42), (924, 152.255, 152, 2.93))


# x, lower and upper outline as fractions of the local scale. Each fork
# takes the same amount of screen time but has a different waterline.
# Four silhouettes after the wide, unguarded first exchange.
SEALS = (
    (
        (-0.98, 0.12, 0.12),
        (-0.61, -0.34, 0.48),
        (-0.26, -0.54, 0.40),
        (0, -0.89, 0.92),
        (0.53, -0.44, 0.57),
        (0.86, -0.03, -0.03),
    ),
    (
        (-1.12, 0.12, 0.12),
        (-0.52, -0.29, 0.50),
        (-0.22, -0.36, 0.73),
        (0, -0.97, 0.54),
        (0.26, -0.44, 0.72),
        (0.52, -0.34, 0.48),
        (1.10, 0.08, 0.08),
    ),
    (
        (-0.73, 0, 0),
        (-0.61, -0.45, 0.33),
        (-0.31, -0.62, 0.56),
        (0, -0.74, 1.09),
        (0.26, -0.57, 0.56),
        (0.60, -0.32, 0.35),
        (0.90, 0, 0),
    ),
    (
        (-1.17, -0.10, -0.10),
        (-0.50, -0.31, 0.37),
        (0, -0.92, 0.95),
        (0.29, -0.53, 0.52),
        (0.65, -0.37, 0.46),
        (1.15, 0.02, 0.02),
    ),
)


def seal(k, x, r):
    return [(x + r * a, 150 + r * lo, 150 + r * hi) for a, lo, hi in SEALS[k]]


def final_ship(a):
    a.taps.update((179, 179.5))
    a.r.ship = sorted([x for x in a.r.ship if x[0] not in (179, 179.5)] + list(TRILL))
    for j, (low, high) in STROKES.items():
        for k, stroke in ((j, low), (j + 2, high)):
            jaw, move = a.q[k], a.q[k + 1]
            assert jaw[1] == 207 and move[1] == 901 and move[29] * stroke > 0
            assert abs(move[29]) > abs(stroke) or j == 2181 and k == j
            move[29] = stroke
    # Separate the pin and hanging tip from the opening leaves. They
    # catch a dropped third press and an overhold, respectively.
    for j, beat, dy in ((1676, 180.15, 6), (1677, 180.46, 27)):
        q, wheel = a.q[j], a.wheels[j]
        q[2] = wheel.x = round(X(beat), 3)
        q[3] += dy
        wheel.y += dy


def install(a):
    r = a.r
    assert len(r.musicboxes) == 2 and not r.wave
    a.remove.update(CIRCUIT | RETIRED)
    a.taps.update(t for t, d in r.touches if 64 < t < 72.9 or 144 < t < 152.51)
    a.remove.update((508, 919, 920, 921, 922, 2016, 2127))
    from .guardian import QUIET, VOLLEYS

    for j in QUIET:
        shot = a.p.volley.pop(j)
        assert 142.5 < shot.launch < 153 and a.q[shot.actor][1] == 901
        a.remove.add(j)
    assert tuple(a.p.volley) == VOLLEYS
    a.remove.update(range(1600, 1620))
    r.dash[:] = [m for m in r.dash if not 144 < m[0] < 152]
    # Actual mode triggers split and reunite at zero relative displacement.
    for template, beat, y, h in ((947, SPLIT, 150, 1.18), (949, 151.54, 150, 1.78)):
        q = {**a.q[template], 2: round(X(beat), 3), 3: y, 129: h}
        r.items.append(Item(q[1], q[2], q[3], {13: 1, 128: 1, 129: h}))
        a.added.append(q)
    # Frame the middle of the wave tunnel, then restore the camera during
    # the returning spider's first landing. Both movements are eased.
    for beat, offset in WAVE_VIEW:
        a.added.append(
            {
                1: 1916,
                2: round(X(beat), 3),
                3: 727,
                20: 80,
                36: 1,
                28: 0,
                29: offset,
                10: 0.65,
                30: 1,
                85: 2,
                64: 1,
                67: 1,
            }
        )
    # A 747 serializes its paired yellow exit as the vertical distance
    # in property 54. Do not place a second loose yellow decoration.
    mouth = {
        1: 747,
        2: round(X(SPLIT) - 22.5, 3),
        3: 140,
        20: 0,
        13: 1,
        54: 6,
        64: 1,
        67: 1,
        128: 0.75,
        129: 1.18,
    }
    a.added.append(mouth)
    r.musicboxes.clear()
    r.blocks[:] = [
        s
        for s in r.blocks
        if s.kind not in ("lockbase", "gallery")
        and not (s.kind == "spider" and s.y == 0 and 63.9 < X.beat(s.l) < 68)
    ]
    for i, beat, y, h in ENTRY + EXIT:
        a.move_item(i, x=X(beat), y=y, tall=h)
    for i, _, _, _ in ENTRY:
        a.items[i].i = a.q[i][1] = 660
        # Wave uses its own tunnel height, never the old lane teleport.
        a.q[i][13] = 1
    # The old landing at beat 152 was short. Give the returning spider
    # enough space to settle *before* the next upside-down teleport.
    a.resize(547, left=X(152.305))
    final_ship(a)
    a.p.ribs = {}
    carve(a)
    # Keep both rings after the physical banks in the source table. No
    # extra pad or buffered auto-jump can fire the second, downward stroke.
    for (beat, _), (kind, y, scale) in zip(COUNTER, ((36, 83, 1.24), (1330, 152, 1.25)), strict=True):
        x = round(X(beat), 3)
        style = {20: 0, 64: 1, 67: 1, 32: scale}
        r.items.append(Item(kind, x, y, style))
        a.added.append({1: kind, 2: x, 3: y, **style})
    r.wave = list(REEF + SURGE)


def fairlead(old, new, start, end, u):
    """A full rock face between adjacent outcrops, including the resting flats."""
    x, y = start
    a, b = end
    w = a - x
    assert w > 0, (old, new, w)
    if u > 0:
        # Flat water lies exactly on the native floor. The ends turn
        # inward to meet the flanks, even under the two long slides.
        lip = min(w * 0.30, 9.0)
        return [start, (x + lip, 0), (a - lip, 0), end]
    if old == "crest":
        # One broad cove across from the first lower turn.
        return [start, (x + w * 0.36, 316), (x + w * 0.63, 315), end]
    if old.startswith("fold"):
        # Cut the descending fan sections from a single ceiling.
        rise = min(21, w * 0.29)
        return [start, (x + 0.29 * w, 300 + rise), (x + 0.62 * w, 301 + rise), end]
    rises = {"undertow": 7, "sinker": 14, "trough": 12, "bow": 16, "flare": 7}
    roof = max(y, b) + rises[old]
    return [start, (x + 0.34 * w, roof), (x + 0.6 * w, roof - 0.8), end]


def carve(a):
    """Paired crests cut directly from the conductive edges of the artwork.

    Split slopes into short, conservative horizontal slices. Every contact
    sits behind the illuminated edge, including the narrow flying keels.
    """
    from collections import defaultdict
    from math import ceil

    p = a.p
    p.banks = {}
    p.courses = defaultdict(list)

    def slice_for(name, l, r, base, tip, u):
        d = (tip - base) * u
        if d < 0.26:
            return
        x, y = (l + r) * 0.5, (tip + base) * 0.5
        stone = Block(l, r, tip, u, "riptide", d)
        stone.g = 0
        a.r.blocks.append(stone)
        q = {
            **a.q[570 if u == 1 else 569],
            2: round(x, 3),
            3: round(y, 3),
            57: str(p.labels["natural surfaces"]),
            128: round((r - l) / 30, 6),
            129: round(d / 30, 6),
        }
        j = max(a.q) + 1 + len(a.added)
        p.ribs[j] = (X.beat(x), u, tip, r - l)
        p.courses[name].append(j)
        a.added.append(q)

    # All banks in one tunnel share endpoints. The player can glide along
    # the real ground in a trough. No hidden lethal floor above that line.
    p.waterlines = {}
    p.watersheds = {}
    p.joins = []

    def slice_bank(name, u, path):
        floor = 0 if u > 0 else 422
        for (x, y), (xe, ye) in itertools.pairwise(path):
            assert xe > x
            n = ceil(max(abs(ye - y) / 7.4, (xe - x) / 65))
            for j in range(n):
                l = x + (xe - x) * j / n
                r = x + (xe - x) * (j + 1) / n
                h0 = y + (ye - y) * j / n
                h1 = y + (ye - y) * (j + 1) / n
                tip = min(h0, h1) if u == 1 else max(h0, h1)
                slice_for(name, l, r, floor, tip, u)

    def wall(name, u, *knots):
        key = (1 if knots[0][0] < 100 else 2, u)
        path = [(X(t), y) for t, y in knots]
        p.watersheds[name] = path.copy()
        channel = p.waterlines.setdefault(key, [])
        if channel:
            old = channel[-1]
            bridge = fairlead(old, name, p.banks[old][1][-1], path[0], u)
            p.banks[old][1].extend(bridge[1:])
            slice_bank(old, u, bridge)
            p.joins.append((old, name, bridge))
        channel.append(name)
        p.banks[name] = (u, path, 0 if u > 0 else 422)
        slice_bank(name, u, path)

    # Sweep past a long hooked tunnel into the paired swells. The
    # counter-bank is cut further in at each of the short downbeats.
    wall(
        "undertow",
        -1,
        (64.216, 337),
        (64.265, 288),
        (64.354, 230),
        (64.461, 199),
        (64.60, 193),
        (64.74, 121),
        (64.93, 71),
        (65.08, 87),
        (65.23, 124),
        (65.62, 184),
        (65.805, 231),
        (65.97, 198),
        (66.24, 134),
        (66.36, 139),
        (66.54, 180),
        (66.78, 226),
    )
    wall(
        "swell",
        1,
        (64.09, 79.4),
        (64.139, 54),
        (64.26, 19),
        (64.36, 5),
        (64.425, 0),
        (65.025, 0),
        (65.09, 1),
        (65.36, 42),
        (65.615, 79),
        (65.824, 121),
        (65.93, 90),
        (66.17, 44),
        (66.33, 21),
        (66.52, 84),
        (66.655, 119),
        (66.74, 106),
        (66.94, 46),
        (67.03, 1),
    )
    wall(
        "sinker",
        -1,
        (66.91, 182),
        (67.04, 143),
        (67.15, 118),
        (67.38, 161),
        (67.56, 192),
        (67.85, 116),
        (68.22, 54),
        (68.43, 62),
        (68.55, 93),
    )
    wall("backwash", 1, (67.13, 2), (67.32, 69), (67.5, 99), (67.67, 61), (67.79, 49), (67.98, 4))
    # The speed drops here. The water takes a short breath before
    # folding back on itself in successively shorter spans.
    wall(
        "trough",
        -1,
        (68.76, 110),
        (69.21, 166),
        (69.41, 128),
        (69.615, 97),
        (69.76, 117),
        (69.98, 160),
        (70.08, 154),
        (70.285, 107),
        (70.63, 178),
        (70.75, 223),
    )
    wall(
        "skip",
        1,
        (68.795, 2),
        (68.97, 46),
        (69.15, 69),
        (69.253, 84),
        (69.49, 37),
        (69.66, 10),
        (69.83, 61),
        (69.99, 85),
        (70.18, 53),
        (70.29, 4),
    )
    wall(
        "breaker",
        1,
        (70.42, 1),
        (70.595, 68),
        (70.674, 85),
        (70.805, 112),
        (70.885, 123),
        (71.10, 84),
        (71.296, 53),
        (71.415, 66),
        (71.59, 97),
        (71.72, 78),
        (71.82, 63),
        (72.06, 4),
        (72.117, 0),
        (72.89, 0),
    )
    wall(
        "ebb",
        -1,
        (70.98, 193),
        (71.22, 141),
        (71.33, 125),
        (71.53, 165),
        (71.64, 158),
        (71.94, 111),
        (72.24, 69),
        (72.42, 49),
        (72.55, 80),
        (72.638, 102),
        (72.745, 121),
        (72.89, 179),
        (73.10, 213),
        (73.236, 310),
    )
    # First climb, then a falling counterstroke to the open water.
    # No attack crosses the mouth of the new channel.
    wall("pilot", 1, (144.167, 0), (144.76, 0), (144.79, 1), (144.87, 16), (144.905, 12), (144.976, 1))
    wall(
        "bow",
        -1,
        (144.249, 350),
        (144.32, 305),
        (144.49, 267),
        (144.546, 227),
        (144.67, 177),
        (144.87, 108),
        (145.11, 61),
        (145.21, 85),
        (145.41, 136),
        (145.64, 202),
        (145.74, 238),
    )
    wall(
        "red tide",
        1,
        (145.39, 32),
        (145.63, 106),
        (145.84, 159),
        (145.99, 111),
        (146.087, 109),
        (146.23, 160),
        (146.418, 205),
        (146.54, 171),
        (146.702, 113),
        (146.88, 44),
    )
    wall(
        "flare",
        -1,
        (145.90, 238),
        (146.04, 189),
        (146.15, 220),
        (146.387, 291),
        (146.569, 252),
        (146.655, 221),
        (146.964, 144),
        (147.16, 202),
        (147.289, 160),
        (147.58, 83),
        (147.75, 61),
    )
    wall(
        "fin",
        1,
        (146.942, 36),
        (147.055, 80),
        (147.148, 112),
        (147.208, 97),
        (147.272, 72),
        (147.388, 19),
    )
    # The falling edge offers a quarter-beat of open water before
    # the mirrored rise. The gate meets two sockets on the same axis.
    wall(
        "crest",
        -1,
        (147.83, 72),
        (148.00, 57),
        (148.115, 93),
        (148.265, 140),
        (148.455, 190),
        (148.527, 207),
        (148.643, 239),
        (148.775, 281),
        (148.862, 311),
    )
    wall(
        "fold 0 1",
        1,
        (148.245, 18),
        (148.371, 52),
        (148.476, 79),
        (148.527, 93),
        (148.64, 72),
        (148.757, 26),
        (148.833, 1),
    )
    # A long hollow holds the first mirrored stroke open. After the
    # return to centre, four scallops pinch the rhythm tighter. The
    # channel is cut to the same bank profile that is actually drawn.
    rims = (
        (
            (149.047, 1),
            (149.123, 12),
            (149.249, 58),
            (149.329, 72),
            (149.382, 69),
            (149.499, 34),
            (149.554, 4),
        ),
        (
            (149.792, 3),
            (149.845, 36),
            (149.901, 45),
            (149.979, 79),
            (150.038, 66),
            (150.095, 27),
            (150.16, 2),
        ),
        (
            (150.274, 2),
            (150.315, 32),
            (150.383, 61),
            (150.442, 78),
            (150.508, 58),
            (150.571, 42),
            (150.646, 2),
        ),
        (
            (150.815, 1),
            (150.909, 41),
            (150.942, 51),
            (151.018, 84),
            (151.068, 69),
            (151.121, 23),
            (151.174, 2),
        ),
        (
            (151.27, 2),
            (151.346, 56),
            (151.415, 63),
            (151.471, 70),
            (151.532, 42),
            (151.592, 29),
            (151.638, 2),
        ),
    )
    for k, section in enumerate(rims, 1):
        for u in (1, -1):
            # Different shoulders, shared crossing time.
            knots = [
                (t, y) if u > 0 else (t, 300 - y * (1 + 0.079 * ((k + j) % 3 - 1)))
                for j, (t, y) in enumerate(section)
            ]
            wall(f"fold {k} {u}", u, *knots)
    for k, (beat, r) in enumerate(((149.675, 29), (150.225, 17), (150.744, 24), (151.239, 17))):
        name = f"eye {k}"
        x = X(beat)
        path = seal(k, x, r)
        p.banks[name] = (0, [(x - r, 150), (x, 150 + r), (x + r, 150)], 150)
        for (xa, ya, za), (xb, yb, zb) in itertools.pairwise(path):
            n = ceil(max(xb - xa, abs(yb - ya), abs(zb - za)) / 4.5)
            for s in range(n):
                l, r0 = s / n, (s + 1) / n
                lo = max(ya + (yb - ya) * v for v in (l, r0))
                hi = min(za + (zb - za) * v for v in (l, r0))
                slice_for(name, xa + (xb - xa) * l, xa + (xb - xa) * r0, lo, hi, 1)
    wall(
        "home",
        1,
        (151.669, 6),
        (151.795, 63),
        (151.867, 74),
        (151.95, 118),
        (152.075, 153),
        (152.17, 131),
        (152.255, 43),
        (152.305, 60),
    )
    # The last tall shoulder rolls up into the spider ceiling.
    end = "fold 5 -1"
    tip = p.banks[end][1]
    coda = [
        tip[-1],
        (X(151.72), 305),
        (X(151.885), 283),
        (X(152.048), 292),
        (X(152.26), 313),
        (X(152.50), 298),
        (X(152.61), 279),
        (X(152.747), 224),
    ]
    tip.extend(coda[1:])
    slice_bank(end, -1, coda)
    assert len(p.waterlines) == 4 and len(p.joins) == 22
    p.rib_heads = {parts[0]: name for name, parts in p.courses.items()}
    assert len(p.banks) == len(p.rib_heads)


def finish(p, r):
    assert not r.musicboxes and CIRCUIT <= set(p.excised)
    assert not {1812, 1049}.intersection(q[1] for q in p.ob)
    assert not any(q[1] == 3027 for q in p.ob)
    assert sum(q[1] == 1916 for q in p.ob) == 2
    (mouth,) = (q for q in p.ob if q[1] == 747)
    assert mouth[54] == 6 and abs(mouth[2] - X(SPLIT) + 22.5) < 0.002
    for (b, _), y in zip(QUAY, (58, 73), strict=True):
        r.marks.append((X(b), y, 42, "jump"))
    assert sum(q[1] == 660 for q in p.ob) == 2
    r.touches = sorted([*r.touches, *PHRASES])
    assert len(dict(r.touches)) == len(r.touches)
    for j, (b, u, y, w) in p.ribs.items():
        q = p.ob[p.row_by_slot[j]]
        assert q[1] == 207 and abs(q[2] - X(b)) < 0.002 and abs(q[3] + 15 * q[129] * u - y) < 0.002
