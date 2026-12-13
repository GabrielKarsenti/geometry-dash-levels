"""Original musical score. Beat zero is 22.5s into Aura. No reference geometry is read."""

import math
from dataclasses import dataclass
from itertools import pairwise

from tempo import Clock

X = Clock([(0, 1), (16, 0), (40, 2), (63, 0), (80, 1), (96, 2), (120, 0), (144, 2), (160, 1)])
SCENES = [
    (0, "Stillwater"),
    (16, "Sunmill Quay"),
    (40, "The Nacre Line"),
    (64, "The Floodgates"),
    (80, "Blue Hour"),
    (96, "The Leviathan"),
    (120, "Skywell"),
    (144, "Home Light"),
]


def scene(b):
    return max(i for i, (start, name) in enumerate(SCENES) if start <= max(b, 0))


@dataclass
class Block:
    l: float
    r: float
    y: float
    up: int = 1
    kind: str = "quay"
    depth: float = 0

    @property
    def x(self):
        return (self.l + self.r) / 2

    @property
    def w(self):
        return self.r - self.l


@dataclass
class Item:
    i: int
    x: float
    y: float
    d: dict


class Route:
    def __init__(self):
        self.blocks = []
        self.spines = []
        self.items = []
        self.marks = []
        self.touches = []
        self.wave = []
        self.gates = []
        self.shaft = []
        self.tunnel = []
        self.ship = []
        self.dash = []

    def hold(self, b, n):
        self.touches.append((b, n))

    def tap(self, *times):
        for b in times:
            self.hold(b, 0.146)

    def mark(self, b, y, angle=0, kind="jump"):
        self.marks.append((X(b), y, angle, kind))

    def item(self, i, b, y, d=None, dx=0):
        self.items.append(Item(i, X(b) + dx, y, d or {}))

    def mode(self, b, i, y=54, h=1.14):
        self.item(i, b, y, {13: 1, 128: 1, 129: h})

    def orb(self, b, y, i=36, tap=True):
        self.item(i, b, y)
        if tap:
            self.tap(b)

    def pad(self, b, y, i=35):
        self.item(i, b, y, dx=21)

    def platform(self, a, b, y, up=1, kind="quay", depth=0):
        self.blocks.append(Block(X(a), X(b), y, up, kind, depth))

    def spikes(self, b, y, num=1, up=1, sz=1, spacing=None):
        w = spacing or (30 * sz)
        x = X(b)
        for j in range(num):
            self.spines.append((x + (j - (num - 1) / 2) * w, y, up, sz))

    def bed(self, a, b, y=0, up=1, sz=1):
        n = max(1, int((X(b) - X(a)) / (30 * sz)))
        deltax = (X(b) - X(a)) / n
        for j in range(n):
            self.spines.append((X(a) + deltax * (j + 0.5), y, up, deltax / 30))

    def jump(self, b, y, znum=1, offset=0.44, sz=1):
        self.tap(b)
        self.mark(b, y + 10, 42)
        if znum:
            self.spikes(b + offset, y, znum, sz=sz)

    def rail(self, a, b, base, actions, limits, kind="ball"):
        # Each tuple describes a safe gravity face. The next hazard appears on
        # the face left behind. Its new height cannot change underneath the player.
        assert len(actions) % 2 == 0 and len(limits) == len(actions) + 1
        self.tap(*actions)
        for j, (beat, h) in enumerate(zip([a, *actions], limits)):
            up = (-1) ** j
            prev = actions[j - 2] if j >= 2 else a
            left = a if j < 2 else prev + (beat - prev) * 0.78
            right = b if j + 1 >= len(actions) else actions[j] + (actions[j + 1] - actions[j]) * 0.78
            if j == len(actions) - 1:
                right = b
            self.platform(left, right, h, up, kind)
            if j == len(actions):
                break
            click = actions[j]
            gap = actions[j + 1] - click if j + 1 < len(actions) else b - click
            self.mark(click, h + 14 * up, 90 * up, kind)
            length = gap * 146
            n = max(1, min(3, int((length - (80 if kind == "ball" else 65)) / 31)))
            at = click + gap * 0.50
            self.spikes(at, h, n, up, 0.88 if gap <= 0.75 else 1)
            self.shaft.append((click, h, limits[j + 1], up))


def score():
    r = Route()
    # A quiet causeway introduces the gold course markers and the first ring.
    r.platform(-2.8, 4.64, 0)
    r.jump(4, 0)
    r.platform(4.64, 8.72, 30)
    r.jump(6.5, 30, 2, 0.403, 0.8)
    r.jump(8.5, 30, 0)
    r.orb(9, 106)
    r.platform(8.72, 9.66, 0, kind="pool")
    r.bed(8.72, 9.66)
    r.platform(9.66, 11.24, 60)
    r.jump(11, 60, 0)
    r.platform(11.24, 11.71, 0, kind="pool")
    r.bed(11.24, 11.71)
    r.platform(11.71, 14.81, 30)
    r.jump(13, 30, 1)
    r.pad(14.45, 30)
    r.platform(14.81, 15.43, 0, kind="pool")
    r.bed(14.81, 15.43)
    # Interlocking roofs. The ornament on the downbeat sets the scale of each jump.
    r.platform(15.43, 16.64, 0)
    r.jump(16, 0)
    r.platform(16.64, 17.77, 30)
    r.jump(17.5, 30, 0)
    r.orb(18, 108, 141)
    r.platform(17.77, 18.65, 0, kind="pool")
    r.bed(17.77, 18.65)
    r.platform(18.65, 19.72, 60)
    r.jump(19.5, 60, 0)
    r.orb(20, 138)
    r.platform(19.72, 20.65, 30, kind="pool")
    r.bed(19.72, 20.65, 30)
    r.platform(20.65, 21.73, 90)
    r.jump(21.5, 90, 0)
    r.platform(21.73, 23.76, 60)
    r.spikes(22, 60, 2)
    r.jump(23, 60, 2, 0.45, 0.94)
    r.platform(23.76, 24.52, 30)
    r.jump(24.25, 30, 0)
    r.orb(24.75, 110)
    r.platform(24.52, 25.53, 0, kind="pool")
    r.bed(24.52, 25.53)
    r.platform(25.53, 26.25, 60)
    r.jump(26, 60, 0)
    r.platform(26.25, 28, 0)
    r.spikes(26.56, 0, 3)
    r.mode(27.6, 47)
    r.rail(
        28,
        39.54,
        0,
        [28.5, 30, 31.5, 33, 34.5, 35.75, 37.25, 38.5],
        [0, 194, 42, 210, 64, 196, 30, 179, 0],
    )
    # Establish full altitude before the first air gate.
    r.mode(39.72, 13)
    r.ship = [
        (41, 0.76),
        (42.6, 0.6),
        (44, 0.48),
        (45.4, 0.69),
        (47, 0.96),
        (49.1, 0.5),
        (50.45, 0.76),
        (52.05, 0.5),
        (53.25, 0.55),
        (54.6, 0.5),
    ]
    r.touches += r.ship
    r.mode(55.75, 12, 133, 3.20)
    r.platform(55.7, 58.1, 0)
    r.jump(57.5, 0)
    r.platform(58.1, 59.28, 30)
    r.jump(59, 30, 0)
    r.orb(59.5, 112)
    r.platform(59.28, 60.20, 0, kind="pool")
    r.bed(59.28, 60.20)
    r.platform(60.20, 61.74, 60)
    r.jump(61.5, 60, 0)
    r.platform(61.74, 64, 0)
    r.spikes(62.05, 0, 3)
    # A counterweight switches sides at the brass marks. Two short double-taps.
    r.mode(63.87, 1331)
    r.rail(
        64,
        78.95,
        0,
        [65, 66.5, 67.5, 68, 69.5, 70.25, 71, 72, 73.5, 74.5, 75.5, 76, 77, 78],
        [0, 185, 40, 228, 40, 180, 8, 209, 63, 233, 82, 210, 48, 188, 0],
        "spider",
    )
    r.mode(79.2, 12)
    r.platform(78.95, 81.62, 0)
    # First look at the submerged chamber. A dash follows a string of pearls.
    r.jump(81, 0)
    r.platform(81.62, 83.26, 30)
    r.jump(83, 30, 0)
    r.orb(83.5, 105)
    r.platform(83.26, 84.24, 0, kind="pool")
    r.bed(83.26, 84.24)
    r.platform(84.24, 85.76, 60)
    r.jump(85.5, 60, 0)
    r.platform(85.76, 87.26, 30)
    r.spikes(86, 30, 2)
    r.jump(87, 30, 0)
    r.orb(87.5, 104, 1704, False)
    r.hold(87.5, 1.56)
    r.item(1829, 89, 104, {128: 1.2, 129: 3.0})
    r.dash.append((87.5, 89, 104))
    r.platform(87.26, 88.97, 0, kind="pool")
    r.bed(87.26, 88.97)
    r.platform(88.97, 90.62, 30)
    r.jump(90, 30)
    r.platform(90.62, 92.24, 60)
    r.jump(92, 60, 0)
    r.orb(92.5, 137, 141)
    r.platform(92.24, 93.12, 0, kind="pool")
    r.bed(92.24, 93.12)
    r.platform(93.12, 95.55, 0)
    r.jump(94, 0, 2, 0.402, 0.80)
    r.mode(95.59, 660)
    # Three wave phrases have different contours and a deliberate reset at water level.
    r.wave = [
        (97, 1),
        (98.5, 0.5),
        (99.5, 0.75),
        (101, 0.5),
        (102, 0.5),
        (104, 1.25),
        (106, 0.5),
        (107.25, 0.75),
        (108.5, 0.75),
        (110.25, 0.68),
        (112, 1),
        (113.5, 0.75),
        (115, 0.5),
        (116.25, 1),
        (117.75, 0.5),
    ]
    r.touches += r.wave
    r.mode(110.94, 286, 166, 2.2)
    r.mode(119.14, 287, 90, 2.0)
    r.mode(119.65, 12, 70, 1.59)
    # A rising sequence under falling water.
    r.platform(119.56, 121.65, 0)
    r.jump(121, 0, 1)
    r.platform(121.65, 122.74, 30)
    r.jump(122.5, 30, 0)
    r.orb(123, 111, 1022)
    r.platform(122.74, 124.26, 0, kind="pool")
    r.bed(122.74, 124.26, sz=0.68)
    r.platform(124.26, 126.35, 35, kind="pool")
    r.bed(124.26, 126.35, 35)
    r.platform(123.15, 124.96, 216, -1, kind="inverted")
    r.tap(124.5)
    r.mark(124.5, 204, -42)
    r.platform(124.96, 126.57, 242, -1, kind="inverted")
    r.spikes(125, 242, 2, -1)
    r.tap(126)
    r.mark(126, 232, -42)
    r.orb(126.5, 164, 84)
    r.platform(126.57, 127.66, 218, -1, kind="inverted")
    r.spikes(126.96, 218, 3, -1)
    r.platform(126.35, 127.79, 30)
    r.jump(127.5, 30, 0)
    r.orb(128, 109, 36)
    r.platform(127.79, 128.75, 0, kind="pool")
    r.bed(127.79, 128.75)
    r.platform(128.75, 129.78, 90)
    r.jump(129.5, 90, 0)
    r.platform(129.78, 132, 30)
    r.spikes(130, 30, 3)
    r.mode(131.67, 111, 75, 1.38)
    r.tap(132.25, 133.25, 134.25, 135.25, 136.5, 137.5, 138.5, 139.75, 140.75, 141.75, 142.75)
    r.mode(143.55, 12, 136, 3.2)
    # The old breakwater returns, now running with the melody.
    r.platform(143.56, 145.63, 0)
    r.jump(145, 0)
    r.platform(145.63, 146.73, 30)
    r.jump(146.5, 30, 0)
    r.orb(147, 112)
    r.platform(146.73, 147.74, 0, kind="pool")
    r.bed(146.73, 147.74)
    r.platform(147.74, 148.78, 60)
    r.jump(148.5, 60, 0)
    r.platform(148.78, 150.24, 30)
    r.spikes(149.02, 30, 2)
    r.jump(150, 30, 0)
    r.orb(150.5, 112, 141)
    r.platform(150.24, 151.19, 0, kind="pool")
    r.bed(150.24, 151.19)
    r.platform(151.19, 152.2, 60)
    r.jump(152, 60, 0)
    r.orb(152.5, 144)
    r.platform(152.2, 153.26, 30, kind="pool")
    r.bed(152.2, 153.26, 30)
    r.platform(153.26, 154.14, 90)
    r.pad(153.85, 90)
    r.platform(154.14, 154.89, 30, kind="pool")
    r.bed(154.14, 154.89, 30)
    r.platform(154.89, 156.26, 60)
    r.jump(156, 60, 0)
    r.platform(156.26, 158.25, 30)
    r.spikes(156.48, 30, 2)
    r.jump(158, 30, 0)
    r.orb(158.5, 110)
    r.platform(158.25, 159.2, 0, kind="pool")
    r.bed(158.25, 159.2)
    r.platform(159.2, 161.64, 0)
    r.jump(161, 0, 1)
    r.platform(161.64, 163.4, 30)
    r.pad(163, 30)
    r.platform(163.4, 164.05, 0, kind="pool")
    r.bed(163.4, 164.05)
    r.platform(164.05, 168, 60)
    from develop import redesign

    redesign(r)
    from etude import turns

    turns(r)
    r.touches.sort()
    return r


def solids(p, r):
    for a in r.blocks:
        depth = a.depth or (a.y if a.up > 0 else 422 - a.y)
        if depth <= 0.1:
            continue
        nx = math.ceil(a.w / 118)
        ny = math.ceil(depth / 125)
        for j in range(nx):
            for k in range(ny):
                p.obj(
                    146,
                    a.l + a.w * (j + 0.5) / nx,
                    a.y - a.up * depth * (k + 0.5) / ny,
                    {
                        20: 0,
                        128: (a.w / nx + 0.04) / 30,
                        129: depth / (ny * 30),
                        **({57: a.g} if a.g else {}),
                    },
                )
    for field in r.arrays:
        if field.kind == "coral":
            for x, y, u, s in field.points:
                p.obj(
                    144,
                    x,
                    y + u * 15 * s,
                    {6: 0 if u > 0 else 180, 20: 0, 32: s, **({57: field.g} if field.g else {})},
                )
    collision = p.group("natural surfaces")
    for piece in p.ob:
        if piece[1] in {146, 144, 673, 674, 740, 741, 742}:
            piece[57] = f"{collision}.{piece[57]}" if piece.get(57) else collision
            piece[135] = 1
    p.alpha(0.003, collision, 0)
    for q in r.items:
        p.obj(q.i, q.x, q.y, {20: 0, 64: 1, 67: 1, **q.d})
    for b, v in X.changes[1:]:
        y = {16: 43, 40: 47, 63: 42, 80: 35, 96: 34, 120: 40, 144: 53, 160: 44}[b]
        p.obj(
            [201, 200, 202, 203, 1334][v],
            X(b) + 33,
            y,
            {13: 1, 20: 0, 64: 1, 67: 1, 129: 1.65 if b in [40, 144] else 1.32},
        )


def camera(p):
    p.trigger(0.002, 2899, {161: 1, 532: 1})
    for b, z, n in [
        (0.002, 0.875, 0),
        (5, 0.80, 7),
        (14, 0.85, 2),
        (25, 0.777, 2.6),
        (37, 0.815, 2),
        (39.5, 0.775, 1.75),
        (54, 0.853, 2.5),
        (62, 0.812, 2),
        (78, 0.878, 2),
        (84, 0.818, 3),
        (94, 0.775, 2),
        (119.16, 0.85, 1.44),
        (130, 0.8, 2),
        (142, 0.82, 2),
        (158.5, 0.787, 2.5),
        (163, 0.875, 3.8),
    ]:
        p.zoom(b, z, n)


def rehearsal(p, r, guide=False):
    for x in range(-180, round(X(168)) + 550, 340):
        p.rect(x, 125, 342, 730, "122736", -455)
        if guide:
            for y in range(0, 420, 30):
                p.rect(x, y, 340, 0.75, "24485e" if y % 90 else "34596e", -448)
    for a in r.blocks:
        with p.place(g=a.g):
            d = a.depth or (a.y + 122 if a.up > 0 else 480 - a.y)
            p.rect(a.x, a.y - a.up * d * 0.5, a.w + 0.15, d, "0b111a", -20)
            p.rect(a.x, a.y - 1.8 * a.up, a.w, 3.6, "89ffee", 3)
            p.rect(a.x, a.y - 7 * a.up, a.w, 2, "6181ba", 4)
            if a.kind == "split":
                p.rect(a.x, a.y - d + 2, a.w, 4, "81d8fa", 3)
            for x in [a.l, a.r]:
                p.rect(x, a.y - 23 * a.up, 1.5, 46, "30a99b", 5)
    for field in r.arrays:
        if field.kind == "coral":
            for x, y, u, s in field.points:
                for j in [-1, 1]:
                    p.line(x + 14 * s * j, y, x, y + u * 29 * s, 3.5, "ff775f", 10, g=field.g)
    for x, y, a, _ in r.marks:
        p.shape(3624, x, y, 8, 8, "ffdb78", 20)
    for b, d in [*r.ship, *r.wave]:
        p.line(X(b), 34, X(b + d), 34, 2, "b3b25a", -201)
    for b1, b2, y in r.dash:
        p.line(X(b1), y, X(b2), y, 2, "38bf78", -80)
    if guide:
        guidelines(p)


def guidelines(p):
    import base64

    for i in range(169):
        x = X(i)
        p.rect(x, 135, 1.0, 540, "426374", -398)
        p.rect(x, -9, 5, 15, "ffa449", 45)
        p.obj(
            914,
            x,
            238,
            {
                31: base64.urlsafe_b64encode(str(i).encode()).decode(),
                32: 0.55,
                21: p.color("ffe7ac"),
                20: 79,
                64: 1,
                67: 1,
                24: 3,
                25: 65,
            },
        )
        p.rect(x, 224, 5, 13, "ffa449", 46)
    for j in range(1, 169):
        if j % 4 == 0:
            p.rect(X(j), 120, 2.1, 242, "406977", -397)


def layout_report(r):
    for a, b in pairwise(r.touches):
        assert b[0] > a[0] + a[1], (a, b)
    for up in [1, -1]:
        solids = sorted([o for o in r.blocks if o.up == up and not o.depth], key=lambda o: o.l)
        for a, b in pairwise(solids):
            assert b.l >= a.r - 0.05, (a, b)
    print(
        len(r.blocks),
        "platforms",
        len(r.spines),
        "spikes",
        len(r.touches),
        "intended presses",
        round(X(168), 1),
        "units",
    )
