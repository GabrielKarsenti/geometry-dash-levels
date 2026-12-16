import math


def _roof(s, cx, y, hw, h, lift, col, z):
    # concave sweeping roof with upturned eave tips (10 points)
    k = max(lift * 0.75, h * 0.25) + 0.2
    s.poly([(cx - hw, y + lift), (cx - hw + 2.2, y), (cx + hw - 2.2, y), (cx + hw, y + lift),
            (cx + hw - 1.6, y + k), (cx + hw * 0.5, y + h * 0.55), (cx + hw * 0.25, y + h),
            (cx - hw * 0.25, y + h), (cx - hw * 0.5, y + h * 0.55), (cx - hw + 1.6, y + k)], col, z)


def _eave(s, cx, y, hw, lift, t, col, z):
    s.path([(cx - hw, y + lift), (cx - hw + 2.2, y), (cx + hw - 2.2, y), (cx + hw, y + lift)], t, col, z)


def _shop(s, cx, by, w, h, z, wins, door, c):
    ink, deep, body, rim, red, gold, pearl = c
    s.rect(cx, by + h / 2, w, h, body, z)
    wy = by + h * 0.52
    wh = h * 0.4
    for dx, lit in wins:
        if lit:
            s.glow(cx + dx, wy, 8, wh * 2.6, gold, z, 0.35)
            s.rect(cx + dx, wy, 2.6, wh, pearl, z + 1)
            s.path([(cx + dx, wy - wh / 2), (cx + dx, wy + wh / 2)], 0.5, deep, z + 2)
        else:
            s.rect(cx + dx, wy, 2.6, wh, ink, z + 1)
    if door is not None:
        s.rect(cx + door, by + h * 0.3, 3, h * 0.6, ink, z + 1)
        s.rect(cx + door, by + h * 0.68, 3, h * 0.3, red, z + 2)
    hw = w / 2 + 1.8
    _roof(s, cx, by + h, hw, 4.2, 1.5, ink, z + 2)
    _eave(s, cx, by + h, hw, 1.5, 0.55, rim, z + 3)


def paint(s, colors):
    ink, deep, body, rim, red, gold, pearl, light = colors

    # --- island mass: stepped terraces rising to the tower plateau ---
    s.poly([(-127, -5), (-122, 0.5), (-112, 2), (-97, 2.6), (-92, 5), (-84, 5.6), (-80, 10),
            (-60, 10.4), (-55, 15.5), (-30, 16.2), (-26, 22.5), (4, 23.2), (9, 30.5), (36, 31.2),
            (41, 39), (60, 40), (64, 49.5), (104, 50.2), (108, 46), (116, 43.5), (121, 37),
            (130, 33), (136, 25), (144, 18), (149, 10), (155, 3.5), (159, -5),
            (140, -2), (110, -0.5), (70, -2), (30, -0.8), (-10, -1.8), (-50, -0.5),
            (-90, -1.5), (-115, -1)], deep, 2)
    # sunlit eastern flank
    s.poly([(104, 50.2), (108, 46), (116, 43.5), (121, 37), (130, 33), (136, 25), (144, 18),
            (149, 10), (155, 3.5), (146, 4), (138, 12), (128, 20), (118, 30), (108, 38),
            (100, 46)], body, 3)
    # dark weathered skirt at the waterline
    s.poly([(-126, -5), (-118, 1.5), (-100, 1), (-90, 2.5), (-70, 2), (-50, 3.2), (-20, 2.2),
            (10, 3.6), (40, 2.4), (80, 3.8), (120, 2.5), (145, 4), (156, 1.5), (159, -5),
            (130, -2.5), (90, -1.6), (50, -2.6), (10, -1.2), (-30, -2.2), (-70, -1),
            (-105, -2)], ink, 4)
    # ancient strata
    w3 = [0.5, 1.4, 0.5]
    s.arc([(-70, 6), (-58, 5.2), (-46, 6.4)], w3, ink, 5)
    s.arc([(-40, 12), (-28, 11.2), (-14, 12.8)], w3, ink, 5)
    s.arc([(-10, 18.5), (4, 17.6), (18, 19)], w3, ink, 5)
    s.arc([(20, 26), (34, 25), (48, 27)], w3, ink, 5)
    s.arc([(48, 34), (60, 33.4), (72, 36)], w3, ink, 5)
    s.arc([(76, 44), (92, 43), (104, 44.6)], w3, ink, 5)
    s.arc([(118, 26), (128, 22), (134, 15)], w3, deep, 5)
    s.arc([(106, 47.5), (114, 42), (122, 34.5)], [0.4, 1.0, 0.4], rim, 5)
    s.arc([(132, 22), (140, 14), (146, 7)], [0.4, 0.9, 0.4], rim, 5)
    # ledge lips catching light
    s.path([(-80, 10), (-60, 10.4)], 0.8, rim, 6)
    s.path([(-55, 15.5), (-30, 16.2)], 0.8, rim, 6)
    s.path([(-26, 22.5), (4, 23.2)], 0.8, rim, 6)
    s.path([(9, 30.5), (36, 31.2)], 0.8, rim, 6)
    s.path([(41, 39), (60, 40)], 0.8, rim, 6)
    s.path([(64, 49.5), (104, 50.2)], 0.8, rim, 6)

    # --- quiet stone landing near x=-104 ---
    s.poly([(-114, -0.5), (-112, 2.4), (-97, 2.9), (-95, 0.2)], body, 8)
    s.path([(-112, 2.4), (-97, 2.9)], 0.6, rim, 9)
    s.rect(-109, 4, 1.2, 4, ink, 9)

    # --- timber quay running down to the landing ---
    for px in (-96, -91, -86, -82):
        top = 2.6 + (px + 99) * 7.0 / 19.0
        s.rect(px, (top - 5) / 2, 1.1, top + 5, ink, 7)
    s.poly([(-99, 2.6), (-80, 9.6), (-80, 10.9), (-99, 3.9)], body, 8)
    s.path([(-99, 3.9), (-80, 10.9)], 0.6, rim, 9)
    s.path([(-98, 6.4), (-81, 12.7)], 0.5, rim, 9)
    for px in (-98, -89.5, -81):
        b = 3.9 + (px + 99) * 7.0 / 19.0
        s.path([(px, b), (px, b + 2.5)], 0.6, rim, 9)
    s.rect(-86, 9.7, 2.2, 2, deep, 9, 20)
    s.rect(-92.5, 7.3, 1.8, 1.6, deep, 9, 20)

    # --- six low shops on the terraces ---
    c = (ink, deep, body, rim, red, gold, pearl)
    _shop(s, -69, 10.4, 14, 6.2, 26, [(-3.5, False), (1, True)], 4.8, c)
    _shop(s, -46, 16.2, 12, 5.6, 18, [(-3, False), (1.5, False)], None, c)
    _shop(s, -35, 16.2, 10, 6.6, 22, [(-2, False)], 2.2, c)
    _shop(s, -14, 23.2, 13, 6.2, 16, [(-3.5, True), (0.5, False), (4, False)], None, c)
    _shop(s, -2, 23.2, 10, 5.2, 10, [(-2, False), (2, False)], None, c)
    _shop(s, 23, 31.2, 14, 6.6, 12, [(-4, False), (0, False), (4, True)], None, c)

    # --- tiered watchtower on the summit (focal point, top near x=85) ---
    s.poly([(68, 49.6), (71, 53), (73, 56), (74, 58.6), (96, 58.6), (97, 56), (99, 53),
            (102, 49.6)], body, 30)
    s.path([(71, 53), (99, 53)], 0.5, rim, 31)
    s.path([(73, 56), (97, 56)], 0.5, rim, 31)
    s.path([(74, 58.6), (96, 58.6)], 0.6, rim, 31)
    s.path([(78, 50), (78, 53)], 0.5, ink, 31)
    s.path([(90, 53), (90, 56)], 0.5, ink, 31)
    s.path([(84, 56), (84, 58.6)], 0.5, ink, 31)
    # tier 1
    s.rect(85, 62.6, 16, 8, rim, 32)
    s.rect(85, 66.1, 16, 1, deep, 33)
    s.rect(80, 63.2, 2.2, 3, ink, 33)
    s.rect(85, 63.2, 2.2, 3, ink, 33)
    s.rect(90, 63.2, 2.2, 3, ink, 33)
    _roof(s, 85, 66.6, 12.5, 5.6, 2.2, ink, 34)
    _eave(s, 85, 66.6, 12.5, 2.2, 0.7, gold, 35)
    # tier 2 with red balcony
    s.rect(85, 74.4, 12, 6.4, rim, 36)
    s.rect(82, 74.6, 2.2, 2.6, ink, 37)
    s.rect(88, 74.6, 2.2, 2.6, ink, 37)
    s.path([(77.5, 72.4), (92.5, 72.4)], 0.8, red, 37)
    s.path([(78, 71.2), (78, 72.4)], 0.6, red, 37)
    s.path([(92, 71.2), (92, 72.4)], 0.6, red, 37)
    _roof(s, 85, 77.6, 10, 5, 2, ink, 38)
    _eave(s, 85, 77.6, 10, 2, 0.7, gold, 39)
    # tier 3, the single lit lookout
    s.rect(85, 84.6, 8.6, 5, rim, 40)
    s.glow(85, 84.4, 9, 7, gold, 41, 0.45)
    s.rect(85, 84.4, 3.4, 2.6, pearl, 42)
    s.path([(85, 83.1), (85, 85.7)], 0.5, deep, 43)
    s.path([(83.3, 84.4), (86.7, 84.4)], 0.5, deep, 43)
    _roof(s, 85, 87.1, 8.2, 7, 2.4, ink, 44)
    _eave(s, 85, 87.1, 8.2, 2.4, 0.7, gold, 45)
    s.path([(82.9, 94.1), (87.1, 94.1)], 0.7, gold, 45)
    s.cut((84.4, 94), (85.6, 94), (85, 97.6), gold, 45)
    s.cut((82.6, 93.9), (83.8, 94), (82.1, 95.8), gold, 45)
    s.cut((86.2, 94), (87.4, 93.9), (87.9, 95.8), gold, 45)
