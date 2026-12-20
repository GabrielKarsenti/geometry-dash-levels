"""Gates of the crossing.

Each threshold keeps the underlying contact in the authored lane. Adjacent
changes share one set of posts and a swept tiled roof. The coloured bays are
read left to right. Only light moves across the route.
"""

from canvas import mix
from layout import X
from render_plan import PORTALS, SPEED
from vectors import gem

from . import pilings, thresholds
from .atelier import taper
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
    # Main lacquer, recessed wood and the edge of a glazed ridge tile.
    if b < 16:
        return "b64631", "692038", "417d86"
    if b < 80:
        return "b43b2e", "591931", "277182"
    if b < 96:
        return "1b8184", "153346", "529297"
    if b < 144:
        return "c0483d", "51192a", "855259"
    if b < 160:
        return "376884", "22274a", "4b7995"
    return "b4492b", "641f32", "5f5270"


def roof(p, w, red, shade, glaze):
    # Work above the beam in local coordinates. The load-bearing surface
    # stays straight, while the eave curves up and tapers at both corners.
    p.rect(0, 1, w * 2 + 22, 12, INK, 10)
    p.rect(0, 1, w * 2 + 19, 9, shade, 11)
    p.rect(0, 2.6, w * 2 + 18, 4.8, red, 12)
    p.rect(0, -3.4, w * 2 + 18, 1.25, GOLD, 13)
    p.rect(0, 10, w * 2 + 9, 9, INK, 10)
    p.rect(0, 10, w * 2 + 6, 7, red, 11)
    p.rect(0, 12, w * 2 + 7, 3, shade, 12)
    p.rect(0, 7, w * 2 + 7, 1.25, GOLD, 12)
    wing = w + (23 if w < 60 else 31)
    knots = [
        (wing * t, 14 + t**4 * (9.8 if w < 60 else 14))
        for t in (-1, -0.9, -0.75, -0.52, -0.26, 0, 0.26, 0.52, 0.75, 0.9, 1)
    ]
    heights = [2.1, 6.8, 8.7, 9.1, 9.45, 9.55, 9.45, 9.1, 8.7, 6.8, 2.1]
    taper(p, knots, heights, INK, 13)
    taper(p, [(x, y + 0.6) for x, y in knots], [d * 0.60 for d in heights], TILE, 14)
    taper(p, [(x, y + d * 0.34) for (x, y), d in zip(knots, heights)], [1.25, 1.25], glaze, 15, hd=True)
    taper(p, [(x, y - d * 0.43) for (x, y), d in zip(knots, heights)], [1.55, 1.55], GOLD, 15)
    for s in (-1, 1):
        # The ends of the gilded ridge turn into the two wing tips.
        x, y = knots[-1]
        tri(p, (s * x, y - 1.3), (s * (x - 8), y - 3), (s * (x + 2), y + 4.1), INK, 16)
        p.line(s * (x - 9), y - 5, s * (x + 1.2), y + 2.3, 1.23, HONEY, 17)
        p.rect(s * (w + 7.6), 0.9, 2.3, 8.9, GOLD, 14)
        p.rect(s * (w + 5.2), 0.9, 1, 8.9, HONEY, 14, hd=True)
        for n in range(1, 1 + int((w - 8) / 8.7)):
            x = n * 8.7
            y = 14 + (x / wing) ** 4 * (9.8 if w < 60 else 14)
            p.line(s * x, y - 1.7, s * (x + 1.35), y + 2.3, 1.08, glaze, 15, hd=True)


def pier(p, leader, s, w, height, hue, b, up, seed):
    # The posts continue into the supports. High gates hang from the
    # ceiling on two short-collared struts, with the lintel still upright.
    red, shade, _ = carpentry(b)
    with p.place(s * w, 0):
        origin = -height + 3 if up else 9
        with p.place(0, origin):
            pilings.column(p, leader, 1 if up else -1, 9.4 if up else 5.6, b, "strut", seed=seed)
        mid = -height * 0.5
        p.rect(0, mid, 12.4, height + 6, INK, 6)
        p.rect(0, mid, 9.5, height + 5, shade, 7)
        p.rect(-s * 1.52, mid, 5.75, height + 3, red, 8)
        p.rect(s * 3.77, mid, 1.17, height + 2, GOLD, 9, hd=True)
        p.rect(-s * 3.83, mid, 2.77, height - 1, hue, 9)
        p.rect(-s * 4.23, mid, 0.81, height - 3, mix(hue, "ffffff", 0.74), 10, hd=True)
        p.glow(-s * 4, mid, 19, height * 1.42, hue, 8, 0.38)
        for y in (-height + 1, -7):
            p.rect(0, y, 15.3, 7, INK, 10)
            p.rect(0, y, 13.7, 4.5, TILE, 11)
            p.rect(0, y + 2, 14.8, 1.12, GOLD, 12)
            p.rect(0, y - 2, 14.8, 1.12, GOLD, 12)
            gem(p, 0, y, 4.9, 5.4, hue, 13)
        # A mortised bracket in the negative space under the eave.
        a = (-s * 5, -21)
        c = (-s * 18, -4)
        tri(p, (-s * 4, -4), a, c, INK, 10)
        p.line(*a, *c, 1.8, GOLD, 12)
        p.line(-s * 6, -13, -s * 12, -5, 1.28, hue, 12)
        if not up:
            p.rect(0, -height - 3, 15.8, 3.52, INK, 10)
            p.rect(0, -height - 4, 14.55, 1.5, GOLD, 11)


def emblem(p, j, i, hue):
    # Chamfered enamel cartouche recessed into the red beam. No detached
    # badge, outline ring or separate speed portal.
    w = 16 if i not in SPEED or SPEED[i][1] < 4 else 18.3
    for inset, col in ((0, INK), (1.4, GOLD), (2.5, INK)):
        a = w - inset
        h = 12.4 - inset
        d = 4.2
        z = 18 + int(inset * 1.7)
        p.rect(0, 0, 2 * a - 2 * d, 2 * h, col, z)
        for side in (-1, 1):
            p.rect(side * (a - d / 2), 1, d + 0.12, 2 * h - 2 * d, col, z)
            for u in (-1, 1):
                tri(
                    p, (side * (a - d), u * h), (side * (a - d), 0), (side * a, u * (h - d) + 1), col, z
                )
    p.glow(0, 0, 42, 33, hue, 23, 0.32, hd=True)
    if i in SPEED:
        n = SPEED[i][1]
        direction = -1 if i == 200 else 1
        for k in range(n):
            x = (k - (n - 1) / 2) * 6.1
            for side in (-1, 1):
                p.line(
                    x - 2.22 * direction,
                    side * 5.1,
                    x + 2.22 * direction,
                    0,
                    2.15,
                    HONEY if k == n - 1 else hue,
                    26,
                )
    elif j in (2205, 2206):
        with p.place(z=26, s=0.48):
            wave_pin(p, i == 286)
    else:
        with p.place(z=26, s=0.96):
            glyph(p, i, hue)


# Carve each lintel into its local headroom. The y value of a tall GD
# trigger is often far above the actual line of travel. Raising every crest
# by the editor height would put some of them inside a spike or a beam.
LINTELS = {
    906: 117,
    907: 170,
    1016: 183,
    909: 101,
    911: 118,
    894: 86,
    941: 284,
    942: 80,
    945: 78,
    946: 324,
    895: 82,
    1017: 262,
    1018: 270,
    967: 279,
    970: 155,
    971: 111,
    976: 134,
    981: 73,
    896: 128,
    1063: 71,
    959: 70,
    948: 272,
    949: 80,
    933: 101,
    915: 96,
    916: 94,
    1027: 77,
    1028: 83,
    1029: 288,
    1030: 88,
    1037: 156,
    1038: 151,
    1043: 124,
    1066: 208,
    917: 199,
    904: 92,
    986: 168,
    987: 229,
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
    # Keep the action framed at the *contact*, including the tall return
    # from twin wave, rather than enlarging the decoration to its sensor.
    h = max(min(85, (45 if q[1] in PORTALS else 29) * q.get(129, 1)) for q in qs)
    roof_y = LINTELS.get(basekey, high + max(52, h + 6))
    sole_y = min(roof_y - 118, low - max(47, h + 1))
    if basekey == 2205:
        # Both shoulders of the cut meet the wave banks at the split.
        # Continue the narrower feet into the floor on their own piles.
        sole_y = 93
    height = roof_y - sole_y
    if up and basekey != 2205:
        height = max(height, roof_y + 22)
        sole_y = roof_y - height
    start = len(p.ob)
    red, shade, glaze = carpentry(b)
    hues = [enamel(q[1]) for q in qs]
    with p.place(cx, roof_y, z=-146, layer=36):
        for side, hue in ((-1, hues[0]), (1, hues[-1])):
            pier(p, basekey, side, w, height, hue, b, up, basekey)
        with p.place(z=56):
            roof(p, w, red, shade, glaze)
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
            p.rect(
                (left + right) / 2, -height * 0.48, right - left, height * 0.89, (hue, 0.048, True), -1
            )
            p.glow(x, -height * 0.5, 50, height * 1.48, hue, 0, 0.19)
            p.rect((left + right) / 2, -2.94, right - left, 4.85, hue, 72)
            p.rect((left + right) / 2, -4.8, right - left, 0.83, mix(hue, "ffffff", 0.71), 73, hd=True)
            # Short split curtains are cut into fishtails at the jambs.
            for s in (-1, 1):
                edge = left if s < 0 else right
                if right - left < 31:
                    continue
                p.rect(edge - s * 4.3, -9.8, 7.8, 11.8, mix(hue, INK, 0.50), 10)
                p.line(edge - s * 7.7, -6, edge - s * 7.7, -15, 0.94, hue, 11)
                tri(
                    p,
                    (edge - s * 0.4, -15.5),
                    (edge - s * 8.2, -15.5),
                    (edge - s * 2.9, -20.9),
                    hue,
                    10,
                )
            keyline = len(p.ob)
            with p.place(seat, 2.1, z=60):
                emblem(p, j, i, hue)
                p.rect(0, -11.28, 22.5, 3.3, hue, 25)
                p.rect(0, 11.14, 21.5, 1.53, hue, 25)
            p.seals[j] = (keyline, len(p.ob), cx + seat, roof_y + 2.1)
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
    mates = {j: family for family in FAMILIES for j in family}
    assert len(mates) == sum(map(len, FAMILIES))
    for j, o in enumerate(p.builtins):
        if j in p.gate_of or o[1] not in (*PORTALS, *SPEED):
            continue
        crossing(p, mates.get(j, (j,)))
