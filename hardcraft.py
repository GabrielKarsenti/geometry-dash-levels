"""Hard arrangement. Every scripted input is a proposed test, never an in-level control."""

from dataclasses import dataclass

from route import X


@dataclass
class Axle:
    x: float
    y: float
    radius: float
    kind: str
    travel: int
    g: int = 0
    parent: int = 0
    rotor: int = 0
    pivot: int = 0

    @property
    def b(self):
        return X.beat(self.x)


def revoice(r):
    for q in r.blocks:
        if abs(X.beat(q.l) - 164.05) < 0.001:
            q.r = X(165.33)
            q.kind = "ferry"
            q.depth = 29
    # The counterweight switches from cube to robot in the inverted register.
    r.mode(36.47, 745, 267, 1.05)
    r.touches = [(b, 0.226 if b == 36.875 else 0.37 if b == 38 else d) for b, d in r.touches]
    # Crown and plunge. Jump apex then cut out of the overhang early.
    for a in r.items:
        b = X.beat(a.x)
        if a.i == 1330:
            a.y = {6.75: 114, 26.72: 144, 57.75: 215, 130.21: 162, 147.5: 194, 156.63: 125}[round(b, 2)]
        if a.i == 36 and 24.5 < b < 25:
            a.i = 1751
            a.d[6] = -18
        if a.i == 745 and 25.5 < b < 26:
            a.x = X(26.105)
        if a.i == 13 and 136 < b < 137:
            a.i = 1933
            a.y = 137
            a.d[129] = 1.69
        if a.i == 660 and 140 < b < 141:
            a.y = 61
            a.d[129] = 1.64
    for a in r.items:
        if a.i == 36 and abs(X.beat(a.x) - 59.5) < 0.01:
            a.y = 102
    r.orb(18.46, 136, 1330)
    r.orb(20.52, 206, 1330)
    r.orb(25.735, 180, 3004)
    for a in r.items:
        if a.i == 3004 and (X.beat(a.x) < 30 or X.beat(a.x) > 85):
            a.d[6] = 180
    r.item(1829, 25.305, 134, {128: 1, 129: 2.5})
    r.platform(25.06, 26.02, 195, -1, "inverted")
    r.touches = [
        (24.75, 0.591)
        if b == 24.75
        else (26.375, 0.34)
        if b == 26
        else (27.065, d)
        if b == 26.72
        else (b, d)
        for b, d in r.touches
    ]
    r.marks = [
        (X(26.375), y, ang, k) if abs(X.beat(x) - 26) < 0.01 else (x, y, ang, k)
        for x, y, ang, k in r.marks
    ]
    r.spines = [
        (x + X(26.89) - X(26.56), y, u, s) if 26.27 < X.beat(x) < 27 else (x, y, u, s)
        for x, y, u, s in r.spines
    ]
    for a in r.items:
        if a.i == 1330 and 26.0 < X.beat(a.x) < 27.0:
            a.x = X(27.065)
            a.y = 134
    for a in r.items:
        if a.i == 12 and abs(X.beat(a.x) - 143.67) < 0.05:
            a.x = X(143.79)
            a.y = 55
            a.d[129] = 1.26
    for q in r.blocks:
        if abs(X.beat(q.l) - 26.25) < 0.001:
            q.l = X(26.56)
        if abs(X.beat(q.r) - 26.25) < 0.001:
            q.r = X(26.56)
    for a in r.items:
        if a.i == 1704 and X.beat(a.x) > 140:
            a.y = 221
        if a.i == 1829 and X.beat(a.x) > 140:
            a.y = 221
            a.x = X(147.294)
        if a.i == 745 and abs(X.beat(a.x) - 15.65) < 0.01:
            a.y = 71
            a.d[129] = 1.55
    r.dash = [(b, 147.294 if b > 140 else e, 221 if b > 140 else y) for b, e, y in r.dash]
    for a in r.blocks:
        if abs(X.beat(a.r) - 128.75) < 0.001:
            a.r = X(128.585)
        if abs(X.beat(a.l) - 128.75) < 0.001:
            a.l = X(128.585)
        if 152.4 < X.beat(a.l) < 152.8 and a.y == 30:
            a.y = 60
    r.spines = [
        (x, 60 if 152.5 < X.beat(x) < 153.4 and y == 30 else y, u, s)
        for x, y, u, s in r.spines
        if not 127.79 < X.beat(x) < 128.75
    ]
    r.bed(127.79, 128.585)
    r.marks = [(x, 74 if 152.6 < X.beat(x) < 153 else y, a, k) for x, y, a, k in r.marks]
    # The middle two sections breathe. A change of scale changes the first arc.
    r.item(101, 79.65, 40)
    r.orb(81.375, 55, 141)
    r.item(99, 82.43, 74)
    r.orb(88.995, 98, 1330)
    r.touches = [(b, 1.32 if b == 87.5 else d) for b, d in r.touches]
    # Launch window off the curved falling ring before the return.
    r.orb(128.48, 177, 1330)
    r.ship = [q for q in r.ship if not 136 < q[0] < 140.3]
    r.touches = [q for q in r.touches if not 136 < q[0] < 140.3]
    r.tap(136.40, 137.38, 137.945, 138.42)
    v = [(140.92, 0.55), (141.82, 0.28), (142.5, 0.42)]
    r.touches = [q for q in r.touches if not 140.3 < q[0] < 143.8] + v
    r.ship = [q for q in r.ship if not 140.3 < q[0] < 143.8] + v
    r.mode(140.60, 101, 45, 1.14)
    r.mode(143.47, 99, 42, 1.24)
    # A tour through both registers of the wave. The skims are intentional resets.
    r.touches = [q for q in r.touches if not 96 <= q[0] < 102.61]
    first = [
        (97, 1),
        (98.5, 0.375),
        (99.25, 0.625),
        (100.25, 0.3125),
        (101, 0.25),
        (101.5, 0.25),
        (102, 0.4375),
    ]
    r.touches += first
    r.wave = first + [q for q in r.wave if q[0] > 102.61]
    # Add a pink rebound on the cube side. This same tap adds a second notch
    # to the upper wave. Later silhouettes are timed to a longer single hold.
    r.wave = [(b, 0.264 if b == 112.5 else d) for b, d in r.wave]
    r.touches = [(b, 0.264 if b == 112.5 else d) for b, d in r.touches]
    r.orb(112.965, 88, 141, False)
    r.hold(112.965, 0.355)

    def extra_time(b):
        return {113.75: 113.97, 115: 115.10, 116.25: 116.36}.get(b, b)

    r.touches = [(extra_time(b), d) for b, d in r.touches]
    r.wave = [(extra_time(b), d) for b, d in r.wave]
    r.marks = [(X(extra_time(round(X.beat(x), 4))), y, a, k) for x, y, a, k in r.marks]
    r.spines = [
        (x + (X(extra_time(b)) - X(b)), y, u, s)
        for x, y, u, s in r.spines
        for b in [next((b for b in [113.75, 115, 116.25] if abs(b + 0.46 - X.beat(x)) < 0.33), 0)]
    ]
    # Deliberate landing pockets before an accented downbeat.
    r.touches = [(b, 0.404 if b == 6 else 0.445 if b == 155.875 else d) for b, d in r.touches]


def airwork(r):
    from tunnel import HEIGHT, Form

    r.forms = [
        q
        for q in r.forms
        if not (40 < q.b < 55.69 or 96 < q.b < 102.6 or 131.8 < q.b < 136.2 or 112 < q.b < 119)
    ]

    def channel(b, lower, upper, w):
        if lower > 0:
            r.forms.append(Form(b, 0, w, lower, "wing"))
        if upper > 0:
            r.forms.append(Form(b, HEIGHT, w, upper - HEIGHT, "wing"))

    def tip(b, y, roof=False, span=None):
        h = y - HEIGHT if roof else y
        r.forms.append(Form(b, HEIGHT if roof else 0, span or abs(h), h, "fin"))

    def diamond(b, h=99, w=86, mid=201):
        r.forms.append(Form(b, mid, w, h, "diamond"))

    for a in [
        (11.04, 45, 155, 17),
        (11.55, 65, 151, 15),
        (12.00, 91, 187, 15),
        (41, 0, 74, 68),
        (41.71, 23, 158, 25),
        (42.29, 115, 209, 39),
        (42.74, 126, 220, 26),
        (43.59, 190, 273, 37),
        (44.17, 184, 267, 26),
        (44.86, 211, 288, 37),
        (45.61, 169, 252, 34),
        (46.17, 183, 278, 26),
        (47.18, 161, 237, 26),
        (47.81, 185, 256, 26),
        (48.42, 130, 221, 19),
        (49.09, 173, 250, 24),
        (49.62, 127, 218, 22),
        (132.20, 0, 105, 17),
        (132.86, 47, 128, 21),
        (133.19, 17, 116, 19),
        (133.87, 68, 150, 22),
        (134.29, 48, 136, 17),
        (134.90, 85, 168, 22),
        (135.3, 65, 149, 17),
        (135.84, 105, 183, 20),
    ]:
        channel(*a)
    for b, y, roof in [
        (51.12, 131, 1),
        (51.80, 151, 0),
        (52.19, 159, 1),
        (52.57, 145, 0),
        (53.32, 97, 1),
        (54.02, 136, 0),
        (54.48, 138, 1),
        (54.88, 125, 0),
    ]:
        tip(b, y, roof, min(abs(HEIGHT - y if roof else y), 209 if roof else y))
    # Two subphrases. First rises all the way to the back fin. The next three
    # crests form a sixteenth-note triplet of smaller teeth.
    tip(97, 60, True, 319)
    for b, y, roof in [
        (98, 150, 0),
        (98.5, 141, 1),
        (98.875, 128, 0),
        (99.25, 139, 1),
        (99.875, 176, 0),
        (100.25, 185, 1),
        (100.5625, 162, 0),
        (101, 163, 1),
        (101.25, 127, 0),
        (101.5, 163, 1),
        (101.75, 129, 0),
        (102, 162, 1),
        (102.4375, 159, 0),
    ]:
        # Cut off eaves near the split and first portal, leaving the tip authentic.
        available = X(103.53) - X(b) if roof else X(103.385) - X(b)
        tip(b, y, roof, min(abs(HEIGHT - y if roof else y), available))
    for f in r.forms:
        if f.kind == "diamond" and 103 < f.b < 111 and f.height > 80:
            f.height = 159
            f.width = 144 if f.b < 110 else 142
        if f.kind == "fin" and 104 < f.b < 111 and abs(f.height) > 95:
            f.height *= 1.09
            f.width *= 1.06
    for b, d in r.wave[-5:]:
        if b == 112.5:
            tip(b + d, HEIGHT - 19, True, 27)
            tip(113.32, HEIGHT - 41, True, 46)
        else:
            tip(b + d, HEIGHT - [58, 57, 49, 65, 52][r.wave[-5:].index((b, d))], True, 65)
    for b, h, w, mid in [
        (112.40, 112, 91, 204),
        (113.05, 63, 67, 213),
        (113.87, 100, 84, 205),
        (114.99, 118, 98, 202),
        (116.19, 109, 103, 200),
        (117.76, 122, 113, 207),
        (118.94, 109, 92, 196),
    ]:
        diamond(b, h, w, mid)
    tip(105.09, 102, False, 91)
    tip(105.09, HEIGHT - 102, True, 91)
    # The skywell portico is tall enough to bank up or down. The falling exit
    # resumes on the water surface to remove any drift before the mini wave.
    for q in [
        (136.86, 35, 175, 36),
        (137.81, 109, 223, 32),
        (138.59, 139, 255, 39),
        (139.14, 100, 252, 36),
        (139.96, 0, 149, 31),
    ]:
        channel(*q)
    tip(140.91, 83, True, 142)
    tip(141.47, 110, False, 58)
    tip(141.82, 126, True, 131)
    tip(142.1, 88, False, 44)
    tip(142.50, 92, True, 144)
    tip(142.92, 88, False, 48)
    # Actual fast-moving hardware settles into the hitbox before the response.
    for f in r.forms:
        if f.kind == "wing":
            f.dy = -48 if f.height > 0 else 48
        elif f.kind == "diamond":
            f.dy = 59 if int(f.b) % 2 == 0 else -59
        else:
            f.dy = -43 if f.height > 0 else 43
        f.g = 0


def hardpoints(r):
    # x on the musical clock, world y, illustrated radius, travel before arrival.
    r.wheels = []

    def wheel(b, y, rad, shift=30, kind="axle"):
        r.wheels.append(Axle(X(b), y, rad, kind, shift))

    for args in [
        (4.75, 145, 38, 42, "bell"),
        (6.48, 40, 22, -39),
        (7.24, 90, 23, 56, "bell"),
        (9.39, 75, 27, -40),
        (10.11, 178, 29, 48, "bell"),
        (13.67, 159, 21, 54, "bell"),
        (15.02, 62, 22, -62),
        (16.48, 127, 38, 48, "bell"),
        (17.925, 36, 29, -26),
        (18.105, 201, 27, 49),
        (18.87, 123, 22, 70, "bell"),
        (19.88, 62, 25, -42),
        (20.32, 105, 25, -34),
        (21.00, 177, 28, 38, "bell"),
        (24.88, 37, 35, -42),
        (25.32, 70, 30, -20),
        (26.23, 156, 28, 34),
        (26.75, 32, 34, -43),
        (27.54, 112, 30, 29, "bell"),
        (29.94, 100, 21, 37),
        (30.99, 30, 20, -27),
        (32.13, 100, 22, 27),
        (33.12, 28, 22, -25),
        (34.46, 101, 21, 30),
        (35.54, 32, 22, -32),
        (36.78, 97, 23, 29),
        (37.76, 31, 19, -28),
        (35.54, 210, 17, -22),
        (37.32, 200, 18, -23),
        (41.98, 47, 35, -42),
        (43.18, 291, 43, 52, "bell"),
        (44.53, 158, 42, -28),
        (45.27, 321, 39, 29),
        (46.39, 135, 28, -59),
        (48.08, 301, 39, 48),
        (50.10, 121, 41, -55),
        (55.38, 169, 43, 50),
        (57.47, 118, 36, -37),
        (58.36, 135, 34, 61, "bell"),
        (59.48, 45, 23, -32),
        (59.99, 79, 17, -27),
        (61.65, 201, 35, 47, "bell"),
        (62.79, 127, 41, 48),
        (81.65, 147, 31, 43, "bell"),
        (82.97, 191, 39, 48, "bell"),
        (83.94, 85, 27, -28),
        (84.75, 70, 30, -37),
        (86.35, 111, 32, 33, "bell"),
        (87.29, 165, 26, 44),
        (87.94, 40, 34, -27),
        (88.08, 168, 31, 42, "bell"),
        (88.55, 47, 27, -38),
        (88.68, 162, 23, 33),
        (89.391, 84, 18, 52, "bell"),
        (90.54, 146, 27, 43),
        (92.67, 79, 30, -41),
        (93.56, 157, 27, 49),
        (94.43, 129, 28, 54, "bell"),
        (121.63, 146, 37, 41, "bell"),
        (123.44, 132, 31, 39),
        (124.21, 70, 28, -53),
        (124.85, 80, 28, -28),
        (125.22, 88, 25, -20),
        (127.01, 150, 27, 36),
        (128.25, 60, 24, -34),
        (128.938, 153, 23, 41, "bell"),
        (130.02, 75, 22, -38),
        (130.79, 113, 34, 36, "bell"),
        (131.56, 164, 38, 36),
        (145.29, 157, 24, 31),
        (145.91, 95, 32, -45),
        (146.32, 123, 35, -35),
        (146.46, 286, 27, 44, "bell"),
        (146.94, 120, 43, -37),
        (147.02, 279, 25, 58),
        (147.954, 137, 27, 40, "bell"),
        (156.44, 40, 29, -39),
        (157.17, 132, 46, 36, "bell"),
        (158.80, 61, 35, -42),
        (159.88, 128, 27, 45),
        (161.91, 138, 31, 44, "bell"),
    ]:
        wheel(*args)
