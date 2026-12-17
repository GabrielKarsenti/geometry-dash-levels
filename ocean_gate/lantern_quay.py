"""The night ferry crosses a lantern market on the same stretch of sea.

The cube jumps between two bridges. Each lights a different arch. Timber
joints, lamp cords and eaves line up with the supports in pilings.platform.
All coordinates here are on the back side of the actual contact plane.
"""

from math import pi, sin

# Fractions of the landing width. The last, two-sided surface has its own
# pair of guy lines so that its lower lip remains a readable landing too.
STILTS = {
    574: (-0.447, 0.44),
    576: (-0.443, 0.439),
    578: (-0.324, 0.21),
    579: (-0.215, 0.383),
    580: (-0.16,),
    581: (-0.282, 0.218),
    582: (-0.27, 0.315),
    584: (-0.13,),
    585: (0.05,),
    586: (0.19,),
    587: (-0.03,),
    588: (-0.375, 0.34),
    589: (-0.105,),
    590: (0.05,),
    591: (-0.23, 0.23),
    592: (-0.355, 0.122),
    593: (-0.02,),
    594: (-0.323, 0.305),
    595: (0.103,),
    2196: (-0.425, 0.0, 0.425),
}


def lamp(q, x, top, r, beat=None):
    c, p = q.c, q.p
    y = top + 1.39 * r
    q.block(x, top - 0.33 * r, 1.44, r, c.ink, 13)
    q.bead(x, y, 2.01 * r, 2.61 * r, c.ink, 14)
    q.bead(x, y, 1.74 * r, 2.38 * r, c.red, 15)
    q.bead(x, y, 1.37 * r, 2.36 * r, c.copper, 16)
    q.bead(x - 0.07 * r, y, 0.84 * r, 2.23 * r, c.gold, 17)
    q.petal(x - 0.07 * r, y, 0.5 * r, 1.41 * r, c.lit, 18)
    for side in (-1, 1):
        q.block(x, y + side * 1.14 * r, r * 1.31, 0.38 * r, c.ink, 18)
        q.block(x, y + side * 1.12 * r, r * 1.05, 0.097 * r, c.gold, 19)
        q.block(x, y + side * 0.73 * r, r * 1.45, 0.64, c.copper, 18, hd=True)
    q.block(x, y + 1.67 * r, 1.24, 0.83 * r, c.red, 16)
    q.petal(x, y + 2.21 * r, 0.40 * r, 0.89 * r, c.copper, 18)
    q.glint(x, y, 7.3 * r, 6 * r, "fe7f40", 20, 0.32)
    if beat is not None:
        # Only light the lamp and the underside of the arch on contact.
        g = p.group()
        p.alpha(beat - 5.1, g, 0)
        p.alpha(beat - 0.095, g, 0.94, 0.17)
        p.alpha(beat + 0.14, g, 0, 1.05)
        with p.place(g=g):
            q.bead(x, y, 1.45 * r, 1.96 * r, c.lit, 19)
            q.glint(x, y, 13.2 * r, 10.4 * r, "ff9426", 21, 0.55)
            for i in (-1, 1):
                q.petal(x + i * 2.46 * r, top - 0.58 * r, 4.6 * r, 1.76, c.lit, 21)


def bridge(q):
    """Two slightly different openings, sharing a single center abutment."""
    a, d, c = q.w / 2, q.d, q.c
    first = q.step == 574
    lead = 0.14 if first else 0.51
    foot = d - 3.6
    edge = [
        (-a * 0.88, foot),
        (-0.748 * a, 0.653 * d),
        (-0.52 * a, 0.445 * d),
        (-0.26 * a, 0.315 * d),
        (0.08 * a, 0.287 * d),
        (0.452 * a, 0.394 * d),
        (0.698 * a, 0.613 * d),
        (0.883 * a, foot),
    ]
    q.shape([(-a, 4), (a, 4), (a, foot), *reversed(edge), (-a, foot)], c.ink, 1)
    q.shape(
        [
            (-a + 2, 6),
            (a - 2, 6),
            (a - 2, foot - 3),
            *((x, y - 3.4) for x, y in reversed(edge)),
            (-a + 2, foot - 3),
        ],
        c.red,
        2,
    )
    q.line([(x, y - 3) for x, y in edge], 1.55, c.gold, 4)
    # Spandrel joints follow the thrust of the arch rather than forming
    # an even bar fence.
    for k in (-1, 1):
        q.cut((k * a, 6), (k * a, foot - 3), (k * 0.633 * a, 8), c.shadow, 3)
        q.line([(k * a * 0.81, 6), (k * a * 0.905, foot - 6)], 1.5, c.copper, 4)
        q.block(k * a * 0.884, foot - 1, 21, 9, c.ink, 6)
        q.block(k * a * 0.884, foot - 3, 19, 1.9, c.gold, 7)
        q.block(k * a * 0.884, foot - 0.25, 15, 1.55, c.red, 7)
    x = lead * a
    q.block(x, 10.6, 6.7, 10.2, c.ink, 8)
    q.petal(x, 13, 5, 6.3, c.gold, 9)
    q.rail(0, 8, tone=c.shadow)
    lamp(q, x, 18 if first else 23, 9.4 if first else 8.6, 47.5 if first else 49.25)


def ferry(q):
    """Flared stern, clinker boards, and swept front of a river skiff."""
    c, d, a = q.c, q.d, q.w / 2
    left, right = {581: (0.82, 0.46), 584: (0.77, 0.09), 591: (0.46, 0.65), 592: (0.89, 0.62)}[q.step]
    edge = [
        (-a, 5),
        (-(left + 0.11) * a, 0.69 * d),
        (-left * a, d - 4),
        (right * a, d - 4),
        ((right + 0.17) * a, 0.75 * d),
        (0.901 * a, 0.43 * d),
        (a, 5),
    ]
    q.shape(edge, c.ink, 2)
    inner = [(x * 0.942, y * 0.90) for x, y in edge]
    q.shape(inner, c.red, 3)
    q.line(inner, [0.4, 0.98, 2.2, 2.2, 1.4, 0.84, 0.22], c.gold, 4)
    knees = [
        (-0.94 * a, 6),
        (-0.75 * a, d * 0.51),
        (-0.43 * a, d * 0.686),
        (0.215 * a, d * 0.69),
        (0.7 * a, 0.493 * d),
        (0.91 * a, 6),
    ]
    q.shape(knees, c.body, 4)
    q.line(knees, [0.43, 0.8, 1.43, 1.55, 1, 0.36], c.copper, 5)
    q.cut((-0.85 * a, 6), (0.86 * a, 6), (-0.552 * a, 0.48 * d), c.light, 5)
    if q.step in (581, 591):
        # Short cream sash down one side and two threads of its wake.
        sx = -0.39 * a if q.step == 581 else 0.32 * a
        q.shape([(sx - 12, 5), (sx + 7, 5), (sx - 5, 0.67 * d), (sx - 17, 0.63 * d)], c.shadow, 6)
        q.line([(sx + 4, 5), (sx - 7, 0.65 * d)], 1.66, c.gold, 7)
        for n in (0, 1):
            q.petal(
                a * (0.04 - 0.17 * n),
                d * (0.404 + 0.104 * n),
                a * (0.59 - 0.1 * n),
                1.48,
                c.gold,
                6,
                hd=True,
            )
    q.rail(0, 8, tone=c.shadow)


def roof(q):
    """Overlapping copper roofs and folded paper banners under the ridge."""
    a, d, c = q.w / 2, q.d, q.c
    i = q.step
    dx = {578: -0.17, 579: 0.14, 582: 0.04, 594: -0.09}[i] * a
    ridge = [
        (-a, 6),
        (-a * 0.79, 0.326 * d),
        (dx - 0.29 * a, 0.7 * d),
        (dx, 0.98 * d),
        (dx + 0.32 * a, d * (0.59 if i == 594 else 0.73)),
        (0.85 * a, 0.275 * d),
        (a, 6),
    ]
    q.shape(ridge, c.ink, 2)
    q.line(ridge, [0.5, 1.57, 2.5, 2, 2.2, 1.6, 0.6], c.copper, 4)
    top = [(x * 0.919, y * 0.83) for x, y in ridge]
    q.shape(top, c.body, 3)
    q.cut((dx, d * 0.806), (dx - 0.29 * a, 0.558 * d), (dx + 0.45 * a, 7), c.light, 5)
    q.line(
        [
            (-0.9 * a, 7),
            (dx - 0.28 * a, 0.41 * d),
            (dx, 0.54 * d),
            (dx + 0.28 * a, 0.4 * d),
            (0.91 * a, 7),
        ],
        1.48,
        c.gold,
        6,
    )
    if i in (578, 582):
        for n in (-1, 1):
            x = dx + n * a * 0.388
            q.shape([(x - 6, 6), (x + 6, 6), (x + 4, 19), (x, 15), (x - 5, 23)], c.red, 7)
            q.line([(x - 3, 7), (x - 3, 18)], 1.14, c.gold, 8)
    else:
        q.petal(dx, d * 0.475, 14, 16, c.ink, 7)
        q.petal(dx, d * 0.475, 8, 11, c.gold, 8)
        q.petal(dx, d * 0.475, 5, 7, c.red, 9)
    q.rail(0, 7.5, tone=c.red)


def iron(q):
    """Compact end brackets for the individual beats between the longer roofs."""
    a, d, c = q.w / 2, q.d, q.c
    sign = -1 if q.step in (580, 589, 593) else 1
    dx = sign * a * (0.18 if a > 24 else 0.07)
    y = d * (0.575 if q.step % 3 else 0.47)
    q.shape(
        [
            (-a, 5),
            (-0.77 * a, y * 0.69),
            (dx - 8, y),
            (dx - 5, d),
            (dx + 6, d),
            (dx + 8, y + 3),
            (0.91 * a, 11),
            (a, 5),
        ],
        c.ink,
        2,
    )
    q.shape([(-0.91 * a, 6), (dx - 5, y - 1), (dx, d - 3), (dx + 5, y - 4), (0.862 * a, 6)], c.body, 3)
    q.cut((-0.84 * a * sign, 6), (dx, y - 3), (dx + 4, 6), c.light, 4)
    q.line([(-a * 0.897, 6), (dx, y + 1), (0.865 * a, 6)], [0.4, 1.8, 0.6], c.copper, 5)
    if q.step in (580, 587, 594, 595):
        q.block(dx, y - 2, 2.5, d * 0.53, c.ink, 6)
        q.petal(dx, y - 3, 10.6, 13.6, c.red, 7)
        q.petal(dx, y - 3, 6.8, 9.1, c.gold, 8)
        q.petal(dx, y - 3, 3.1, 6, c.lit, 9)
    else:
        q.block(dx, y + 1, min(18, a), 4.76, c.ink, 6)
        q.block(dx, y + 0.7, min(15, a * 0.91), 1.47, c.gold, 7)
        q.petal(dx, y + 7, 3.7, 6.2, c.copper, 7)
    q.rail(0, 7, tone=c.red if q.step in (585, 589, 590) else c.shadow)


def market(q):
    """Open market awning with a slack, pinched rope between two posts."""
    a, c = q.w / 2, q.c
    line = [(a * (-0.77 + i * 0.146), 10 + sin(pi * i / 10) * 16) for i in range(11)]
    q.line(line, 2.5, c.ink, 3)
    q.line([(x, y - 0.51) for x, y in line], 0.94, c.gold, 4)
    for k in (-1, 1):
        x = k * 0.723 * a
        q.shape([(k * a, 5), (x - k * 30, 5), (x, 34)], c.ink, 5)
        q.cut((k * 0.93 * a, 7), (x - k * 23, 7), (x, 26), c.red, 6)
        q.line([(x - k * 25, 5), (x, 29), (k * 0.948 * a, 6)], 1.33, c.gold, 7)
        q.block(x, 31, 23, 7, c.ink, 6)
        q.block(x, 29, 20, 1.5, c.gold, 7)
    for k in (2, 5, 8):
        x, y = line[k]
        lamp(q, x, y + 2.8, 6.9 if k == 5 else 5.15)
    q.rail(0, 9, tone=c.body)


def spillway(q):
    """The two channels under the last landing lead into the first wave."""
    c, d = q.c, q.d
    span = q.w * STILTS[q.step][-1]
    for side in (-1, 1):
        x = side * span * 0.5
        edge = [
            (x + k * span, d + h)
            for k, h in (
                (-0.452, 63),
                (-0.417, 43),
                (-0.338, 26),
                (-0.206, 12),
                (-0.094, 7),
                (0.094, 7),
                (0.206, 12),
                (0.338, 26),
                (0.417, 43),
                (0.452, 63),
            )
        ]
        q.shape([(edge[0][0], d - 4), (edge[-1][0], d - 4), *reversed(edge)], c.ink, 0)
        q.line([(u, v - 5.8) for u, v in edge], [5, 4, 3, 2, 1.5, 1.5, 2, 3, 4, 5], c.body, 1)
        q.line(edge, [2.3, 1.8, 1.5, 1.2, 1.05, 1.05, 1.2, 1.5, 1.8, 2.3], c.copper, 2)
        q.line(edge[3:7], 1.27, c.gold, 3)
        lamp(q, x, d + 8.6, 5.8)
    for x in (-span, 0, span):
        q.block(x, d + 48, 29, 10, c.ink, 4)
        q.block(x, d + 46, 26, 1.6, c.copper, 5)
        q.petal(x, d + 50, 7.1, 5.2, c.gold, 6)
    sash(q)


def sash(q):
    c, d, a = q.c, q.d, q.w / 2
    q.block(0, d / 2, q.w, d, c.ink, 3)
    q.block(0, d / 2, q.w - 4, d - 7, c.body, 4)
    q.petal(0, d * 0.49, 1.96 * a, d * 0.82, c.shadow, 5)
    if a > 80:
        for k in (-1, 1):
            x = k * 0.75 * a
            q.cut((k * 0.95 * a, 5), (x, d - 5), (k * 0.46 * a, 5), c.red, 5)
            q.line([(k * 0.95 * a, 5), (x, d - 5), (k * 0.46 * a, 5)], 1.02, c.copper, 6)
            q.petal(k * 0.38 * a, d * 0.52, 0.58 * a, 1.3, c.gold, 6)
    q.petal(0, d * 0.51, min(49, 0.69 * a), d * 0.65, c.copper, 6)
    q.petal(0, d * 0.51, min(36, 0.51 * a), d * 0.51, c.red, 7)
    q.petal(0, d * 0.51, 6, 9, c.lit, 8)


def shape(j, w, h, u, both, port, cedar):
    if j == 2196:
        return "spillway", spillway, port, h
    if both:
        return "ferry sash", sash, port, h
    if j in (574, 576):
        return "lantern span", bridge, cedar, 48
    if j == 588:
        return "night market", market, port, 62
    if j in (578, 579, 582, 594):
        return (
            "folded roof",
            roof,
            cedar if j in (578, 594) else port,
            {578: 45, 579: 38, 582: 49, 594: 52}[j],
        )
    if j in (581, 584, 591, 592):
        return "painted skiff", ferry, port, {581: 46, 584: 34, 591: 42, 592: 25}[j]
    return "bow cleat", iron, cedar if u < 0 else port, min(h, 0.52 * w + 14)
