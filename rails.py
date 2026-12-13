"""Polychrome enamel on metal, carved shore, and glowing clockwork. All art is non-solid."""

import math
from random import Random

from canvas import mix
from route import X, scene
from vectors import at, gear, gem, mirrored, mist, polar, ring, star, tooth

# Shadow, dark enamel, mid coat, bevel, bronze, ivory, luminous inlay, cut glass.
PALETTE = [
    "0e162c 162943 244159 3e6476 ad6751 fff0bc 72e9dd f47564",
    "21132a 3a1b33 5c293c 914448 df8149 fff6bf 74ffe1 ff6251",
    "100f2b 1e2142 313765 52578c cd7956 fff3c1 62edff ff7675",
    "0e1025 1f1532 392447 5f3758 bd664e f7e3b0 5eeada ff6855",
    "100f2c 132540 204366 376893 b96d73 fceace 74ffdc ff7298",
    "100a21 24102e 361747 562252 d86451 ffe5bc 61fafa ff5140",
    "071e2b 0c303d 155362 2b7576 c38b52 fff4c6 8cffe7 ff7555",
    "1e1128 351932 552138 933748 d5783c fff3bd 80f4da ff5345",
]
palettes = [v.split() for v in PALETTE]


def colors(p):
    p.spark = []
    p.rim = []
    for k, row in enumerate(palettes):
        p.rim.append(p.color(row[6], key=f"rim{k}"))
        p.spark.append(p.color(row[7], key=f"cut{k}"))
    for k, (a, e) in enumerate(
        [(0, 16), (16, 40), (40, 64), (64, 80), (80, 96), (96, 120), (120, 144), (144, 168)]
    ):
        for b in range(a, e):
            if k not in [0, 4] or b % 2 == 0:
                p.pulse(
                    b, p.rim[k], "fff6d4" if b % 4 == 0 else "ccfff4", 0.34 if b % 2 else 0.50, 0.015
                )
            if b % 4 == 0:
                p.pulse(b, p.spark[k], "ffa458", 0.38, 0.045)
            if (k in (1, 2, 3, 5, 7)) and b % 4 in (1, 3):
                p.pulse(b + 0.5, p.spark[k], "ff9480", 0.26)
    p.hit = p.color("ffcb62", key="launch")
    p.pulse(0.15, p.hit, "ffe086", 0.68)


def deck(p, w, k, load=True, thin=False):
    s, d, m, q, au, iv, co, _hot = palettes[k]
    edge = p.rim[k]
    p.rect(0, -6.6, w + 0.35, 13.4, s, 15)
    p.rect(0, -3.8, w + 0.2, 7.1, q, 16)
    p.rect(0, -3.4, w + 0.35, 5.6, edge, 17)
    p.rect(0, -1.1, w + 0.35, 2.6, iv, 18)
    p.rect(0, -3.8, w + 0.06, 1.25, ("fcfcca", 0.24, True), 19)
    if not thin:
        p.rect(0, -9.8, w, 2.1, au, 17)
        p.rect(0, -12.6, w, 2.8, d, 16)
        count = max(1, round(w / 47))
        for j in range(count):
            x = w * ((j + 0.5) / count - 0.5)
            p.rect(x, -9.8, w / count * 0.66, 2.15, m, 18, hd=True)
            if w > 46:
                gem(p, x, -9.6, 6.2, 3.6, au, 19, hd=True)
        if w > 57:
            for i in (-1, 1):
                p.rect((w / 2 - 6) * i, -6.8, 10, 10.4, au, 26)
                p.rect((w / 2 - 5.5) * i, -6.2, 7, 9.6, d, 27)
                p.dot((w / 2 - 5.5) * i, -6.3, 3.2, iv, 28, hd=True)
    if load:
        p.glow(0, -2, w * 1.26, 32, co, 27, 0.23, hd=True)
        mist(p, 0, -15.5, w, -28, (co, 0.17, True), 25, hd=True)


def vent(p, x, y, w, h, k):
    s, _d, m, q, _au, _iv, _co, _hot = palettes[k]
    p.rect(x, y, w, h, s)
    for j in (-1, 1):
        p.rect(x + j * (w / 2 - 3), y, 2, h, q, 1, hd=True)
    n = max(1, round(h / 8))
    for j in range(n):
        p.rect(x, y - h * 0.5 + (j + 0.5) * h / n, w * 0.72, 2.5, m, 1, hd=True)


def medallion(p, x, y, rad, k, beat, typ):
    s, d, m, q, au, iv, co, _hot = palettes[k]
    if rad < 11:
        return
    with p.place(x, y, z=4):
        p.dot(0, 0, rad * 2.10, q, 0)
        p.dot(0, 0, rad * 1.95, s, 1)
        if typ % 3 == 0:
            g = p.group()
            pivot = at(p, 0, 0)
            angle = 255 if typ % 2 else -247
            p.rotate(max(0.1, beat - 3.5), g, pivot, angle, 6.1)
            with p.place(g=g, z=2):
                gear(p, 0, 0, rad * 0.88, au, d, 0, 9)
                for j in range(3):
                    p.rect(0, 0, rad * 1.29, 2.4, au, 2, 60 * j)
                p.dot(0, 0, rad * 0.6, s, 3)
                gem(p, 0, 0, rad * 0.28, rad * 0.55, p.rim[k], 4)
        elif typ % 3 == 1:
            ring(p, 0, 0, 0.87 * rad, au, 2)
            gem(p, 0, 0, rad, rad * 1.51, q, 3)
            gem(p, 0, 0, rad * 0.84, rad * 1.37, m, 4)
            star(p, 0, 0, rad, rad * 1.28, p.ink["lit"], 5)
            for i in (-1, 1):
                p.dot(i * 0.62 * rad, 0, rad * 0.12, au, 6)
        else:
            # A tiny inlaid shell in the masonry.
            for j in range(7):
                ang = 28 + j * 20
                u, v = polar(rad * 0.54, ang)
                p.oval(u, v - rad * 0.54, rad * 0.95, rad * 0.21, q if j % 2 else au, 2, ang)
            p.rect(0, -0.68 * rad, 0.51 * rad, 0.13 * rad, p.rim[k], 3)
            p.dot(0, -0.32 * rad, rad * 0.25, iv, 3)
        p.glow(0, 0, rad * 3.2, rad * 3.2, co, 12, 0.11, hd=True)


def pier(p, w, d, k, j, b):
    sh, base, coat, bev, au, _iv, _co, _hot = palettes[k]
    width = max(4, w - 14)
    # Four chamfered corners give the beam real thickness even in low detail.
    p.rect(0, -d / 2, w + 0.2, d, sh, 0)
    p.rect(0, -d / 2 - 3, w - 6, d - 6, base, 1)
    edge = min(19, w * 0.19)
    for i in (-1, 1):
        x = (w * 0.5 - 4) * i
        p.rect(x, -d / 2, 5, d, coat, 1)
        p.rect(x - 2 * i, -d / 2, 1.5, d, bev, 2, hd=True)
        p.shape(693, x - i * edge * 0.45, -14 - edge * 0.45, i * edge, -edge, bev, 4)
        p.line(x, -14 - edge, x - i * edge, -14, 1.8, au, 6)
    mist(p, 0, -d * 0.47, w - 8, d * 0.82, (sh, 0.57), 2)
    half = width * 0.5
    if w < 61:
        p.rect(0, -d * 0.5 - 3, w * 0.44, d - 18, coat, 2)
        p.rect(0, -d * 0.5 - 3, w * 0.26, d - 19, sh, 3)
        gem(p, 0, -35, min(15, w * 0.41), 30, au, 4)
        gem(p, 0, -35, min(7, w * 0.21), 18, p.rim[k], 5)
        return
    if j % 4 == 2:
        p.rect(0, -38, width * 0.81, 40, sh, 2)
        for side in (-1, 1):
            vent(p, side * width * 0.285, -44, width * 0.21, 32, k)
        p.line(-half, -59, 0, -72, 2.3, bev, 5)
        p.line(half, -59, 0, -72, 2.3, bev, 5)
    elif j % 4 == 0:
        for sign in [-1, 1]:
            p.line(sign * half, -16, 0, -76, 5, coat, 3)
            p.line(sign * half, -19, 0, -79, 1.4, au, 4, hd=True)
        p.rect(0, -62, 9, 91, coat, 3)
    else:
        for c in (-1, 1):
            p.rect(c * width * 0.325, -d * 0.54, width * 0.088, d * 0.84, sh, 3)
            p.rect(c * width * 0.327, -62, 2, 56, au, 4, hd=True)
            p.dot(c * width * 0.325, -52, 6, p.rim[k], 5, hd=True)
    r = min(width * 0.26, 26)
    medallion(p, 0, -19 - r, r, k, b, j)
    if w > 67:
        p.rect(0, -87, width * 0.86, 3, sh, 4, hd=True)
        p.rect(0, -89, width * 0.76, 2, bev, 4, hd=True)
        for side in (-1, 1):
            p.rect(side * width * 0.31, -116, width * 0.18, 42, sh, 4, hd=True)
            p.rect(side * width * 0.31, -116, 3, 29, au, 5, hd=True)


def rocky(p, w, d, k, j, b):
    sh, base, coat, bev, au, _iv, co, _hot = palettes[k]
    rng = Random(580101 + j * 91)
    p.rect(0, -d * 0.5, w + 0.17, d, sh, 0)
    p.rect(0, -40, w - 5, 66, base, 1)
    n = max(1, round(w / 37))
    for t in range(n):
        tw = w / n
        x = tw * (t - (n - 1) * 0.5)
        h = rng.uniform(35, 89)
        p.shape(693, x, -11 - h * 0.5, (-1 if t % 2 else 1) * tw, -h, coat, 2)
        p.shape(693, x + tw * 0.08, -13 - h * 0.6, tw * 0.64, -h * 1.12, base, 3)
        p.rect(x - 3, -h * 0.34, tw * 0.5, 3, bev, 5, 68, hd=True)
        tooth(p, x, -h - 19, tw * 0.78, 34, 180, sh, 2)
        p.oval(x + 4, -22, tw * 0.43, 8, mix(coat, co, 0.25), 6, 8, hd=True)
    if w > 80 and j % 3 == 0:
        medallion(p, 0, -48, 21, k, b, 2)
    for sign in (-1, 1):
        x = sign * (w * 0.5 - 2)
        p.rect(x, -34, 3, 66, coat, 4)
        p.rect(x, -22, 1.5, 37, au, 5)
        if j % 2 and w > 35:
            vine(p, x - sign * 9, -16, k, rng.uniform(38, 72), sign)


def vine(p, x, y, k, h, sign):
    c = palettes[k]
    with p.place(x, y, z=7, hd=True):
        p.line(0, 0, sign * 6, -h, 1.3, c[3], 0)
        for j in range(6):
            q = (j + 0.64) / 6.6
            u = (-1) ** j
            p.oval(sign * 6 * q + 4 * u, -q * h, 12, 4.6, c[3] if j % 3 else c[4], 1, -u * 38)
        p.dot(sign * 6, -h, 5, p.ink["lit"], 2)


def block(p, a, index):
    center = X.beat(a.x)
    k = scene(center)
    sh, base, coat, bev, au, iv, co, hot = palettes[k]
    w = a.w
    d = a.depth or (a.y + 157 if a.up > 0 else max(176, 525 - a.y))
    if a.kind == "ferry":
        from skiff import launch

        launch(p, a)
        return
    with p.place(a.x, a.y, g=a.g, z=-10, layer=22), mirrored(p, vertical=a.up < 0):
        if a.kind == "gallery":
            # Narrow two-way bridges between the three pressure floors.
            p.rect(0, -8, w, 16, sh, 0)
            p.rect(0, -8, w, 10, coat, 2)
            p.rect(0, -2, w, 3.1, p.rim[k], 5)
            p.rect(0, -13, w, 2.1, au, 5)
            n = round(w / 31)
            for j in range(n):
                x = w * ((j + 0.5) / n - 0.5)
                p.rect(x, -8, 21, 4, base, 3)
                p.dot(x, -8, 3.1, iv if j % 2 else au, 4, hd=True)
            return
        if a.kind == "split":
            p.rect(0, -d / 2, w, d, sh, 1)
            p.rect(0, -d / 2, w, d - 12, base, 2)
            deck(p, w, k)
            with p.place(0, -d), mirrored(p, True):
                deck(p, w, k)
            for b in (29.6, 30, 31, 32.3125, 33.3125, 34.625, 35.75, 36.875, 38, 38.62):
                x = X(b) - a.x
                if abs(x) > w / 2:
                    continue
                if d > 60:
                    for side in (-1, 1):
                        p.line(x + side * 26, -d / 2 + 16, x + side * 54, -d / 2 + 27, 2.6, au, 3)
                        p.line(x + side * 26, -d / 2 - 16, x + side * 54, -d / 2 - 27, 2.6, au, 3)
                p.rect(x, -d / 2, 38, 13, coat, 4)
                gem(p, x, -d / 2, 53, 26, au, 5)
                gem(p, x, -d / 2, 42, 21, sh, 6)
                gem(p, x, -d / 2, 25, 13, p.rim[k], 7)
                p.glow(x, -d / 2, 88, 29, co, 8, 0.36, hd=True)
                for side in [-1, 1]:
                    for n in range(3):
                        p.rect(x + side * (33 + n * 8), -d / 2, 3, 15, bev, 5, side * 26, hd=True)
                op = p.group()
                p.dot(x, -d / 2, 7, iv, 10, g=op)
                p.alpha(b - 2.8, op, 0)
                p.alpha(b - 0.18, op, 1, 0.17)
                p.alpha(b + 0.02, op, 0, 0.55)
            return
        if a.kind == "pool":
            p.rect(0, -d * 0.5 - 6, w + 0.3, d + 12, sh, 0)
            p.rect(0, -8, w, 18, base, 2)
            mist(p, 0, -32, w, -59, (hot, 0.36, True), 3)
            p.rect(0, -3, w, 2.4, hot, 5)
            p.glow(0, -1, w, 40, hot, 6, 0.44, hd=True)
            for i in range(max(1, round(w / 17))):
                p.rect(i * 17 - w / 2 + 5, -17, 2.6, 24, coat, 4, 21, hd=True)
            return
        n = max(1, round(w / (132 if a.kind != "ball" else 152)))
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            b = X.beat(x + a.x)
            with p.place(x):
                func = rocky if k in (4, 6) and a.kind in ("quay", "inverted") else pier
                func(p, w / n, d, k, index + j, b)
        for x in [-w / 2, w / 2]:
            p.rect(x, -0.5 * d, 1.6, d, bev, 20)
            p.rect(x, -min(60, d) / 2, 2.3, min(60, d), au, 21)
        deck(p, w, k)
        if a.g and w > 38:
            # Pistons and a cast housing move with the platform.
            for side in (-1, 1):
                x = side * min(w * 0.31, 42)
                p.rect(x, -3, 15, 7.9, au, 22)
                p.rect(x, -2, 10, 3.6, iv, 23)


def make(p, r):
    colors(p)
    for j, a in enumerate(sorted(r.blocks, key=lambda a: a.x)):
        block(p, a, j)
    # Beneath both exposed boundary slides.
    for b, e, top in [
        (39.54, 55.70, False),
        (95.55, 111.95, False),
        (102.42, 119.12, True),
        (132, 143.56, False),
    ]:
        h = 300 / 0.775 if top else 0
        k = scene((b + e) / 2)
        sh, _base, coat, _bev, au, _iv, _co, _hot = palettes[k]
        n = math.ceil((X(e) - X(b)) / 165)
        w = (X(e) - X(b)) / n
        for j in range(n):
            with p.place(X(b) + w * (j + 0.5), h, z=-19, layer=22), mirrored(p, vertical=top):
                p.rect(0, -88, w + 0.3, 176, sh)
                p.rect(0, -4, w + 0.2, 7.8, coat, 1)
                p.rect(0, -1, w + 0.2, 2, p.rim[k], 2)
                for i in range(5):
                    p.rect((i - 2) * w / 5, -8, 11, 1.8, au, 2, hd=True)
