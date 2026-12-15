import math

# w13_saltpine: a windswept Japanese black pine bending out of a layered
# rocky headland and leaning over the sea, with a vermilion votive ribbon.
# Primitive tally (poly n pts = n+1, arc = 2/interval, path = 1/interval,
# cut/rect = 1):
#   headland   59   (polys 13+10+7, ridge arcs 6+6+4, cracks 2+2, cuts 7, foam 2)
#   trunk      41   (flare 7, roots 4+4, trunk 18, rim 8)
#   branches   22   (6+6+6, twig 4)
#   pads       44   (12+10+12+10)
#   shadows    15   (5+5+5)
#   needles    10
#   ribbon     15   (band 5, tails 4+4, knot 1, glint 1)
#   total     206 primitives in 47 drawing calls


def paint(s, colors):
    ink, deep, body, rim, red, gold, pearl, light = colors

    def turn(cx, cy, tilt, pts):
        a = math.radians(tilt)
        ca = math.cos(a)
        sa = math.sin(a)
        out = []
        for x, y in pts:
            out.append((round(cx + x * ca - y * sa, 2), round(cy + x * sa + y * ca, 2)))
        return out

    def crown(t):
        return max(0.0, math.sin(math.pi * t)) ** 0.7

    def pad(cx, cy, w, h, n, tilt, z):
        # cloud-like needle pad: domed top with gentle tooth-like scallops,
        # flattened underside
        pts = []
        for i in range(2 * n + 1):
            t = i / (2.0 * n)
            prof = h * crown(t)
            if i % 2:
                prof -= 0.2 * h
            pts.append((-w / 2.0 + w * t, prof))
        pts.append((0.25 * w, -0.25 * h))
        pts.append((-0.25 * w, -0.22 * h))
        s.poly(turn(cx, cy, tilt, pts), body, z)

    def shade(cx, cy, w, h, tilt, z):
        pts = [(-0.42 * w, 0.03 * h), (0.42 * w, 0.0), (0.22 * w, -0.19 * h), (-0.24 * w, -0.17 * h)]
        s.poly(turn(cx, cy, tilt, pts), ink, z)

    def needle(cx, cy, w, h, t, tilt, z):
        px = -w / 2.0 + w * t
        top = h * crown(t)
        p = turn(cx, cy, tilt, [(px - 1.5, 0.12 * h), (px + 0.9, 0.62 * top), (px + 0.4, 0.1 * h)])
        s.cut(p[0], p[1], p[2], rim, z)

    # ---------------- layered headland ----------------
    s.poly(
        [
            (-70, -8),
            (60, -8),
            (57, -2),
            (46, 3),
            (30, 7),
            (14, 11),
            (-2, 16),
            (-18, 23),
            (-32, 29),
            (-44, 30.5),
            (-56, 25),
            (-66, 12),
        ],
        body,
        4,
    )
    s.poly(
        [
            (-64, -8),
            (52, -8),
            (48, -3),
            (34, 1.5),
            (16, 5.5),
            (-2, 10),
            (-22, 15.5),
            (-42, 18),
            (-58, 12),
        ],
        deep,
        6,
    )
    s.poly([(-60, -8), (44, -8), (38, -4), (14, 0.5), (-20, 3.5), (-52, 2)], ink, 8)

    # strata cracks and chiselled facets
    s.path([(-50, 22), (-38, 24.5), (-26, 22)], 0.7, deep, 9)
    s.path([(-6, 13), (6, 11.5), (18, 8)], 0.7, deep, 9)
    s.cut((-30, 26), (-22, 23), (-28, 21), deep, 9)
    s.cut((20, 8.6), (28, 6.8), (22, 6), deep, 9)
    s.cut((-62, 14), (-56, 19), (-58, 13), deep, 9)
    s.cut((-34, 13), (-20, 11), (-30, 9.5), ink, 9)
    s.cut((10, 3.5), (24, 1.8), (14, 1.6), ink, 9)
    s.cut((36, 0.5), (45, -2.4), (40, -1), ink, 9)
    s.cut((-40, 1), (-26, 2.2), (-34, -1.5), body, 9)

    # ledge ridges
    s.arc([(-63, 14), (-56, 23.8), (-44, 29.4), (-33, 28)], [0.6, 1.3, 1.2, 0.6], rim, 10)
    s.arc([(-54, 13), (-40, 17), (-20, 14.2), (-2, 9.2)], [0.6, 1.2, 1.1, 0.6], rim, 10)
    s.arc([(12, 10.4), (30, 6.3), (46, 2.4)], [0.6, 1.0, 0.55], rim, 10)

    # one small lap of foam at the foot of the rock
    s.arc([(44, -1.6), (52, -0.8)], [0.55, 0.9], light, 12)

    # ---------------- roots and trunk ----------------
    s.arc([(-51, 28), (-57, 24.2), (-62, 17.5)], [2.0, 1.3, 0.6], ink, 13)
    s.arc([(-37, 28), (-29, 27.6), (-22, 24.6)], [1.8, 1.1, 0.55], ink, 13)
    s.poly([(-53, 25.5), (-35, 26), (-39, 29.5), (-42, 33), (-48, 33), (-50, 29.5)], ink, 14)

    s.arc(
        [
            (-44, 27),
            (-47, 35),
            (-45.5, 42),
            (-39, 47),
            (-28, 49.5),
            (-15, 48),
            (0, 44.5),
            (14, 44),
            (28, 46.5),
            (44, 50.3),
        ],
        [7.5, 6.6, 5.8, 5.0, 4.4, 3.9, 3.3, 2.7, 2.0, 1.2],
        ink,
        15,
    )

    # spreading angled branches
    s.arc([(-39, 47), (-35, 53), (-28, 58), (-20, 62.8)], [2.8, 2.2, 1.6, 1.1], ink, 16)
    s.arc([(-15, 48), (-7, 50.5), (1, 53), (7, 55.5)], [2.4, 1.9, 1.4, 1.0], ink, 16)
    s.arc([(-46, 41), (-51, 43), (-55, 43.5), (-59, 43)], [2.4, 1.8, 1.3, 0.9], ink, 16)
    s.arc([(14, 44), (17, 49), (19.5, 55)], [1.4, 1.0, 0.6], ink, 16)

    # lit ridge along the top of the bending trunk
    s.arc(
        [(-30, 50.9), (-15, 49.4), (0, 45.6), (14, 44.9), (28, 47.1)],
        [0.55, 1.0, 0.85, 0.7, 0.55],
        rim,
        17,
    )

    # ---------------- needle pads ----------------
    # low left pad
    pad(-59, 43, 20, 6, 3, 6, 19)
    needle(-59, 43, 20, 6, 1 / 3.0, 6, 21)
    needle(-59, 43, 20, 6, 2 / 3.0, 6, 21)

    # middle pad
    pad(8, 55.5, 30, 7.5, 3, -3, 22)
    shade(8, 55.5, 30, 7.5, -3, 23)
    needle(8, 55.5, 30, 7.5, 1 / 3.0, -3, 24)
    needle(8, 55.5, 30, 7.5, 2 / 3.0, -3, 24)

    # pad drooping out over the sea
    pad(47, 51, 34, 8, 4, -7, 25)
    shade(47, 51, 34, 8, -7, 26)
    needle(47, 51, 34, 8, 0.25, -7, 27)
    needle(47, 51, 34, 8, 0.5, -7, 27)
    needle(47, 51, 34, 8, 0.75, -7, 27)

    # crowning pad
    pad(-20, 64, 34, 8.5, 4, 4, 28)
    shade(-20, 64, 34, 8.5, 4, 29)
    needle(-20, 64, 34, 8.5, 0.25, 4, 30)
    needle(-20, 64, 34, 8.5, 0.5, 4, 30)
    needle(-20, 64, 34, 8.5, 0.75, 4, 30)

    # ---------------- vermilion votive ribbon ----------------
    s.arc([(-42.6, 38.9), (-37.5, 37.2), (-33, 33.5)], [1.3, 0.9, 0.55], red, 31)
    s.arc([(-42.6, 38.4), (-39.5, 34.8), (-38, 31.2)], [1.1, 0.8, 0.55], red, 31)
    s.poly([(-50.6, 36), (-42.6, 37.6), (-42.8, 40.2), (-50.8, 38.6)], red, 32)
    s.cut((-43.4, 40), (-41.4, 38.8), (-43.4, 37.6), gold, 33)
    s.rect(-42.4, 38.8, 1.0, 0.7, pearl, 34, 20)
