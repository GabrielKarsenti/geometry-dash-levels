import math


def _flanks():
    fl = [(6, 90), (-4, 80), (-15, 68), (-30, 54), (-49, 39), (-72, 25),
          (-100, 13), (-128, 5), (-150, 0), (-154, -5)]
    fr = [(30, 91), (40, 81), (51, 69), (66, 55), (84, 40), (106, 26),
          (130, 14), (150, 5), (158, 0), (156, -5)]
    return fl, fr


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _P(u, k):
    fl, fr = _flanks()
    i = min(int(k), len(fl) - 2)
    f = k - i
    l = _lerp(fl[i], fl[i + 1], f)
    r = _lerp(fr[i], fr[i + 1], f)
    x, y = _lerp(l, r, u)
    return (round(x, 2), round(y, 2))


def _rav(s, u0, u1, ka, kb, w, c, z, ph):
    prof = [0.5, 0.62, 1.0, 0.78, 0.4]
    pts = []
    ws = []
    for j in range(5):
        t = j / 4.0
        u = u0 + (u1 - u0) * t + 0.012 * math.sin(t * 6.0 + ph)
        k = ka + (kb - ka) * t
        pts.append(_P(u, k))
        ws.append(max(0.5, w * prof[j]))
    s.arc(pts, ws, c, z)


def _ter(s, k, ua, ub, w, top, shade, z):
    pts = []
    low = []
    for j in range(4):
        t = j / 3.0
        x, y = _P(ua + (ub - ua) * t, k)
        y -= 1.2 * math.sin(math.pi * t)
        pts.append((x, round(y, 2)))
        low.append((x, round(y - 0.9, 2)))
    s.arc(low, [0.5, w * 1.3, w * 1.1, 0.5], shade, z)
    s.arc(pts, [0.5, w, w * 0.8, 0.5], top, z + 1)


def _lava(s, uk, ws, c, z):
    pts = [_P(u, k) for (u, k) in uk]
    s.arc(pts, ws, c, z)


def paint(s, colors):
    ink, deep, body, rim, red, gold, pearl, light = colors
    fl, fr = _flanks()

    # --- main cone silhouette (shadow tone) ---
    top = [(9, 92), (12, 91.5), (15, 93), (19, 92), (22, 93.5), (26, 92)]
    cone = list(reversed(fl)) + top + fr
    s.poly(cone, deep, 2)

    # --- sunlit left face, soft curved terminator ---
    ks = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    lit = list(fl)
    for k in reversed(ks):
        lit.append(_P(0.44 + 0.03 * math.sin(k * 0.9), k))
    s.poly(lit, body, 3)

    # --- light catch along left skyline (rim tone strip) ---
    kk = [0.6, 1.5, 2.5, 3.5, 4.5, 5.5, 6.2]
    inner_u = [0.01, 0.05, 0.08, 0.09, 0.07, 0.04, 0.01]
    strip = [_P(0.0, k) for k in kk]
    for k, u in zip(reversed(kk), reversed(inner_u)):
        strip.append(_P(u, k))
    s.poly(strip, rim, 4)

    # --- deep shade along right skyline ---
    kr = [0.8, 2.0, 3.2, 4.4, 5.6, 6.8, 8.0]
    inner_r = [0.99, 0.95, 0.92, 0.91, 0.93, 0.96, 0.99]
    sh = [_P(1.0, k) for k in kr]
    for k, u in zip(reversed(kr), reversed(inner_r)):
        sh.append(_P(u, k))
    s.poly(sh, ink, 4)

    # --- dark shore apron and rock feet ---
    band = [(-154, -5), (-147, 0.4), (-128, 2.6), (-100, 3.4), (-70, 2.2),
            (-40, 3.6), (-10, 2.4), (12, 1.8), (30, 3.2), (60, 2.2),
            (90, 3.6), (120, 2.6), (146, 2.8), (157, 0.2), (156, -5)]
    s.poly(band, ink, 5)
    s.poly([(-159, -6), (-157, -2), (-152, 0.6), (-146, -1), (-143, -6)], ink, 6)
    s.poly([(152, -6), (155, -1.5), (158.5, -0.5), (160, -3), (159.5, -6)], ink, 6)

    # --- ridges (catching light) ---
    _rav(s, 0.25, 0.17, 1.2, 6.0, 0.9, rim, 8, 0.4)
    _rav(s, 0.13, 0.07, 1.8, 6.8, 0.8, rim, 8, 1.7)
    _rav(s, 0.34, 0.28, 1.0, 4.6, 0.8, rim, 8, 2.9)
    _rav(s, 0.83, 0.90, 1.2, 6.2, 1.0, body, 8, 0.9)
    _rav(s, 0.74, 0.80, 1.0, 4.8, 0.8, body, 8, 2.2)
    _rav(s, 0.92, 0.97, 2.0, 6.5, 0.7, body, 8, 3.6)

    # --- radial ravines, tapering ---
    _rav(s, 0.30, 0.22, 0.9, 6.5, 1.6, ink, 9, 0.0)
    _rav(s, 0.18, 0.10, 1.2, 7.8, 1.4, ink, 9, 1.3)
    _rav(s, 0.38, 0.33, 1.0, 5.5, 1.3, ink, 9, 2.6)
    _rav(s, 0.08, 0.04, 2.0, 7.0, 1.0, deep, 9, 3.4)
    _rav(s, 0.45, 0.42, 0.8, 4.5, 1.0, ink, 9, 4.1)
    _rav(s, 0.78, 0.86, 0.9, 6.8, 1.8, ink, 9, 0.7)
    _rav(s, 0.88, 0.95, 1.5, 7.5, 1.5, ink, 9, 1.9)
    _rav(s, 0.70, 0.76, 1.0, 5.0, 1.2, ink, 9, 3.0)
    _rav(s, 0.95, 0.98, 2.5, 6.5, 1.0, ink, 9, 5.0)
    # lower shadow-face tapers, between the lava and the skyline
    _rav(s, 0.80, 0.84, 4.0, 8.0, 1.2, ink, 9, 2.4)
    _rav(s, 0.74, 0.78, 4.8, 7.6, 1.0, ink, 9, 4.6)

    # --- old pumice terraces ---
    _ter(s, 5.6, 0.08, 0.36, 1.2, rim, ink, 10)
    _ter(s, 6.5, 0.05, 0.30, 1.0, rim, ink, 10)
    _ter(s, 6.0, 0.72, 0.90, 1.1, body, ink, 10)
    _ter(s, 7.0, 0.70, 0.93, 0.9, body, ink, 10)
    _ter(s, 4.8, 0.80, 0.95, 0.9, body, ink, 10)

    # thin cool light on the upper left skyline
    s.arc([_P(0.015, 0.4), _P(0.015, 1.1), _P(0.015, 1.8), _P(0.015, 2.6)],
          [0.5, 0.8, 0.7, 0.5], light, 12)

    # --- glows behind the lights ---
    s.glow(18, 90, 34, 12, gold, 16, 0.45)
    s.glow(28, 42, 24, 44, red, 17, 0.25)
    s.glow(53, -1, 12, 5, gold, 17, 0.3)
    s.glow(-5, -1, 12, 5, gold, 17, 0.3)

    # --- forked lava river ---
    stem = [(0.56, 0.15), (0.60, 1.0), (0.54, 1.8), (0.60, 2.7),
            (0.55, 3.6), (0.60, 4.4)]
    br_a = [(0.60, 4.4), (0.66, 5.2), (0.62, 6.0), (0.68, 6.8),
            (0.65, 7.6), (0.69, 8.4), (0.67, 9.0)]
    br_b = [(0.60, 4.4), (0.55, 5.2), (0.50, 6.0), (0.53, 6.8),
            (0.47, 7.6), (0.50, 8.4), (0.48, 9.0)]
    _lava(s, stem, [1.6, 3.2, 3.6, 3.8, 4.0, 4.4], ink, 20)
    _lava(s, br_a, [4.4, 4.0, 3.8, 3.6, 3.4, 3.4, 3.0], ink, 20)
    _lava(s, br_b, [4.0, 3.6, 3.4, 3.2, 3.0, 3.0, 2.6], ink, 20)
    _lava(s, stem, [1.2, 2.4, 2.8, 3.0, 3.1, 3.3], red, 22)
    _lava(s, br_a, [3.3, 3.0, 2.8, 2.7, 2.5, 2.5, 2.2], red, 22)
    _lava(s, br_b, [3.0, 2.7, 2.5, 2.3, 2.2, 2.2, 1.8], red, 22)
    _lava(s, stem, [0.9, 1.6, 1.9, 2.0, 2.0, 2.1], gold, 24)
    _lava(s, br_a, [2.1, 1.9, 1.7, 1.6, 1.5, 1.4, 1.2], gold, 24)
    _lava(s, br_b, [1.8, 1.6, 1.4, 1.3, 1.2, 1.1, 0.9], gold, 24)
    _lava(s, stem[:4], [0.5, 0.8, 0.7, 0.5], pearl, 26)

    # --- crater: dark mouth, molten pool, uneven glowing lips ---
    s.poly([(8, 89.6), (12, 90.8), (16, 91.6), (20, 91.2), (24, 91.8),
            (28, 90.6), (25, 89.4), (19, 88.9), (13, 89.2)], ink, 30)
    s.poly([(11, 90.0), (16, 90.9), (21, 90.6), (26, 90.3), (22, 89.6),
            (15, 89.7)], red, 31)
    s.arc([(9, 91.4), (15, 92.3), (20, 92.0), (24, 92.6), (29, 90.9)],
          [0.5, 0.9, 0.6, 0.9, 0.5], red, 32)
    s.arc([(9, 89.7), (13, 89.3), (19, 89.0), (25, 89.5), (28, 90.4)],
          [0.5, 1.0, 1.4, 1.1, 0.5], gold, 33)
    s.arc([(14, 90.1), (18, 90.3), (23, 90.1)], [0.5, 0.7, 0.5], pearl, 34)

    # --- a few fresh embers (short spatter streaks on the flanks) ---
    s.arc([(8, 87), (7, 85.6), (6.6, 84)], [0.6, 0.9, 0.5], gold, 36)
    s.arc([(30, 87), (31.2, 85.6), (31.6, 84)], [0.6, 0.9, 0.5], gold, 36)
    s.arc([(28, 47), (29.3, 46.2), (30, 45)], [0.5, 0.8, 0.5], gold, 36)
    s.arc([(37, 30), (38.4, 29), (39, 27.6)], [0.5, 0.8, 0.5], red, 36)
    s.arc([(12, 22), (10.8, 21), (10.4, 19.6)], [0.5, 0.7, 0.5], red, 36)
    s.arc([(22, 33), (20.8, 32), (20.4, 30.6)], [0.5, 0.8, 0.5], gold, 36)
    s.arc([(51, 25), (52.4, 24), (53, 22.6)], [0.5, 0.8, 0.5], red, 36)
    s.arc([(24, 10), (25.4, 9.2), (26, 8)], [0.5, 0.7, 0.5], gold, 36)
