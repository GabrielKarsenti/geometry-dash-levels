"""Sunmill Quay. Terracotta streets, brass pinions, a mail lift and turning sailcloth."""

from math import cos, sin
from random import Random

from farshore import fir, house
from tide import drift
from vectors import (
    at,
    bezier,
    curve,
    gear,
    gem,
    mist,
    path,
    poly,
    ring,
    rot,
    tooth,
    tri,
)


def dome(p, x, y, s, shade, brick, roof, gold):
    with p.place(x, y, s):
        p.rect(0, 36, 48, 72, brick, 1)
        p.rect(12, 36, 24, 71, shade, 2)
        for v in (13, 33, 60):
            p.rect(0, v, 52, 3.6, roof, 3)
            for u in (-16, -8, 0, 8, 16):
                p.rect(u, v - 7, 2.42, 7, gold if (v + u) % 5 < 3 else shade, 4, hd=u not in (-8, 8))
        p.dot(0, 71, 46, roof, 3)
        p.rect(0, 65, 49, 15, shade, 4)
        p.rect(0, 71, 54, 3, gold, 5)
        tooth(p, 0, 97, 14, 28, 0, roof, 5)
        p.rect(0, 106, 1.5, 36, shade, 6)
        p.dot(0, 111, 5, brick, 7)
        p.dot(0, 124, 3.5, gold, 7)
        for u in (-13, -7, 7, 13):
            curve(p, (u, 72), (u, 89), (0, 91), (0, 97), 1, brick, 6, n=4, hd=True)
        for u in [-19, 19]:
            p.rect(u, 43, 4.6, 15, roof, 3)
            p.dot(u, 50, 4.6, roof, 4)
            p.rect(u, 42, 2, 10, gold, 5, hd=True)


def terrace(p, seed, center, life, high=0, side=0):
    rng = Random(seed)
    i = p.ink
    for j in (0, 1):
        speed = [10, 24][j]
        width = 420 + life * speed * 0.5
        fill, shade, cap, win = i["ridge"], i["dusk"], i["sea"], i["lit"]
        with (
            drift(
                p, f"residences {seed}.{j}", center, 0, speed, life, z=-484 + j * 57, layer=6, fade=2
            ),
            p.place(g=(value := p.group())),
        ):
            p.alpha(0.016, value, [0.54, 0.87][j])
            xx = -width
            while xx < width:
                w = rng.uniform(16, 39)
                amt = height(xx, seed, j)
                h = high + amt + rng.uniform(0, 34)
                if xx < -width + 96:
                    h -= 12
                h = max(10, h)
                if rng.random() < 0.15:
                    p.rect(xx, h * 0.36 - 20, w * 1.42, h * 0.72 + 62, shade, 1)
                    dome(p, xx, h * 0.58, rng.uniform(0.45, 1.1), shade, fill, cap, win)
                    w *= 1.64
                else:
                    p.rect(xx, h * 0.47 - 21, w + 6, h * 0.94 + 51, fill if not j else shade, 1)
                    house(
                        p,
                        xx,
                        h - rng.uniform(24, 32),
                        w,
                        rng.uniform(24, 50),
                        cap,
                        shade if j else fill,
                        fill if j else shade,
                        win,
                        rng.randrange(4),
                        2,
                    )
                    if rng.random() < 0.49:
                        p.rect(xx + w * 0.17, h + 8, 1.35, rng.uniform(31, 73), shade, 3, hd=True)
                xx += w * 0.88
            if j == 1:
                for n in range(round(width / 22)):
                    x = rng.uniform(-width, width)
                    y = height(x, seed, j) + high
                    fir(p, x, y - 27, rng.uniform(26, 64), cap, win, 12)
            mist(p, 0, 60, width * 2, 233, ("f28469", 0.29 if not j else 0.19), 18)


def height(x, seed, depth):
    return (
        (56 if not depth else 12)
        + 30 * sin(0.016 * x + seed)
        + 35 * cos(0.009 * x + seed * 0.8)
        + 23 * sin(0.0032 * x - seed)
    )


def wire(p, a, b, sag, span, lights=0, why=0):
    ax, ay = a
    bx, by = b
    c = p.ink["dusk"]
    points = bezier(a, (ax + span * 0.32, ay - sag), (bx - span * 0.32, by - sag), b, 14)
    path(p, points, 1.39, c, 2)
    for n, (x, y) in enumerate(points[1:-1]):
        if lights and n % 2 == 0:
            p.line(x, y, x, y - 13, 0.79, c, 2, hd=True)
            p.oval(x, y - 13, 6, 9, p.ink["lit"], 3)
            p.rect(x, y - 8, 5.4, 2.1, c, 4)
            p.glow(x, y - 13, 26, 25, "ffae65", 5, 0.43, hd=True)
        else:
            if n % 3 == 0 and why == 1:
                continue
            tooth(
                p,
                x,
                y - 6,
                8 + 4 * n % 7,
                10 + (7 * n % 3),
                180,
                p.ink["gold" if n % 3 == 0 else "dusk"],
                2,
                hd=True,
            )


def sail(p, angle, dark, base, shadow, hem):
    def pt(x, y):
        return rot(x, y, angle)

    # Five battens in each lateen sail. Tilted fabric and the stays rotate as one.
    path(p, [pt(18, 0), pt(95, 0), pt(74, 21), pt(34, 14), pt(14, 2)], 1.1, dark, 1)
    poly(p, [pt(31, 2), pt(93, 2), pt(79, 19), pt(43, 15)], base, 2)
    tri(p, pt(31, 2), pt(79, 19), pt(43, 15), shadow, 3)
    tri(p, pt(90, 2), pt(79, 19), pt(68, 17), hem, 4)
    for t in range(4):
        u = 48 + t * 10
        path(p, [pt(u, 1), pt(u - 2, 15.2 + t * 1.1)], 1.07, shadow, 4, hd=True)
    p.line(*pt(42, 15), *pt(78, 19), 1.6, hem, 5)
    p.line(*pt(2, 0), *pt(99, 0), 3.9, dark, 5)
    p.line(*pt(31, 1), *pt(96, 1), 1.2, hem, 6)
    p.dot(*pt(99, 0), 4.36, dark, 6)
    p.dot(*pt(99, 0), 1.9, hem, 7, hd=True)


def mill(p, focus, y, s, mx, life, speed, kind=0):
    dark, body, gold, shade, glass = (
        ("6e324c", "c4554e", "ffe1a3", "984151", "ffb35f")
        if kind == 0
        else ("41244e", "7c4269", "f8bf79", "773957", "df7870")
    )
    with drift(p, f"windmill {focus}", focus, y, speed, life, s=s, mx=mx, z=-344, layer=7, fade=1.69):
        # Tower, balcony and rack.
        poly(p, [(-26, -215), (28, -215), (12, 1), (-12, 1)], dark, 0)
        tri(p, (-26, -215), (-15, -5), (-8, -215), body, 1)
        for h in [-42, -97, -134]:
            p.rect(0, h, 52, 5, dark, 2)
            p.rect(0, h + 2, 53, 1.22, gold, 3)
            p.rect(0, h + 8, 48, 1.04, dark, 2, hd=True)
            for side in [1, -1]:
                p.rect(side * 22, h + 4, 1.5, 9, dark, 2)
                p.line(side * 13, h - 10, side * 24, h, 1.95, dark, 2)
            for u in [-6, 5]:
                p.rect(u, h - 15, 4, 10, glass, 3)
                p.dot(u, h - 10, 4, glass, 3)
        p.oval(0, 0, 39, 35, shade, 3)
        tooth(p, 0, 13, 32, 21, 0, dark, 2)
        p.rect(0, 24, 1.6, 27, dark, 2)
        ring(p, 0, 0, 66, (gold, 0.27), 4, thin=True, hd=True)
        center = at(p, 0, 0)
        with p.place(g=(turn := p.group()), z=6):
            for j in range(5):
                sail(p, j * 72 + (5 if not kind else 43), dark, glass, body, gold)
            gear(p, 0, 0, 20, dark, shade, 8, n=12)
            ring(p, 0, 0, 13, gold, 9)
            gem(p, 0, 0, 14, 16, gold, 11)
        p.dot(0, 0, 6, body, 18)
        a = focus - life * 0.5
        sign = 1 if not kind else -1
        cut = round(focus / 4) * 4
        p.rotate(a, turn, center, sign * 114, cut - a)
        p.rotate(cut, turn, center, sign * 95, 1.93, ease=3)
        p.rotate(cut + 1.94, turn, center, sign * 123, focus + life * 0.5 - cut - 1.94)
        p.glow(-12, 4, 124, 124, "ff925a", 17, 0.23)
        p.glow(0, 0, 101, 109, p.aria, 18)
        if not kind:
            wire(p, (-22, -40), (-341, 6), 97, -319, 1)
        else:
            wire(p, (-22, -42), (-242, -7), 89, -220)
            wire(p, (22, -95), (341, 7), 88, 319, 1)


def mail_car(p, x, y, large):
    ink, trim, win = p.ink["dusk"], p.ink["gold"], p.ink["lit"]
    with p.place(x, y, 1 if large else 0.72):
        p.line(-7, 0, 0, -16, 2.4, ink, 1)
        p.line(7, 0, 0, -16, 2.4, ink, 1)
        for a in (-1, 1):
            p.dot(a * 7, 0, 7, ink, 3)
            p.dot(a * 7, 0, 2.9, trim, 4, hd=True)
        p.rect(0, -27, 43, 25, ink, 3)
        p.rect(0, -39, 38, 5, trim, 4)
        p.rect(0, -14, 49, 4.6, ink, 4)
        for u in [-14, -5, 5, 14]:
            p.rect(u, -23, 7.8, 11, win, 4)
            p.rect(u, -26, 7.8, 4, trim, 5, hd=True)
        p.glow(0, -23, 82, 37, "ffe19e", 6, 0.25)
        p.glow(0, -26, 77, 41, p.aria, 7, hd=True)
        p.rect(0, -32, 40, 1.7, trim, 5)


def lift(p):
    # Each car traces the same inclined wire at a different speed.
    with drift(p, "mail lift", 32, 158, 35, 17, mx=94, z=-305, layer=8, fade=1.19):
        p.line(-720, -108, 720, 108, 2.36, p.ink["dusk"], 1)
        p.line(-720, -113, 720, 103, 0.8, p.ink["dusk"], 1, hd=True)
        for q in [-521, -200, 230, 576]:
            h = q * 0.15
            p.rect(q, h - 153, 6, 304, p.ink["dusk"], 0)
            p.rect(q, h - 9, 29, 5, p.ink["dusk"], 1)
            p.line(q - 15, h - 10, q, h - 37, 1.8, p.ink["dusk"], 1)
            p.line(q + 15, h - 10, q, h - 37, 1.8, p.ink["dusk"], 1)
        for j, x in enumerate([352, 438, -325, -251]):
            with p.place(g=(g := p.group())):
                mail_car(p, x, 0.15 * x, j < 2)
            a = -732 if j < 2 else 919
            p.move(23.5, g, a, a * 0.15, 17)


def quayside(p):
    terrace(p, 191, 27.4, 26.78, 13)
    terrace(p, 315, 151.98, 17.4, 15)
    terrace(p, 808, 58.3, 16.7, -18)
    mill(p, 20.38, 171, 1.19, 131, 17.4, 44)
    mill(p, 26.72, 183, 0.72, 100, 14, 42)
    mill(p, 34.8, 188, 1.32, 169, 15.9, 49, 1)
    mill(p, 58.8, 128, 0.75, -16, 11, 56, 1)
    mill(p, 151.68, 205, 0.98, 82, 13.5, 59)
    lift(p)
    for j, (focus, life, shift) in enumerate([(21, 16, 265), (60, 12, 248), (154, 11, 235)]):
        with drift(p, f"festival lanterns {j}", focus, shift, 52, life, z=-294, layer=8, fade=1.84):
            for k in range(4):
                x = 318 * (k - 2)
                y = 32 if k % 2 else 0
                wire(p, (x, y), (x + 318, 32 - y), 85 + k * 16, 318, k % 2, k % 2)
                p.rect(x, y - 167, 3.8, 376, p.ink["dusk"], 1)
                p.rect(x, y + 8, 19, 4, p.ink["dusk"], 1)
                p.rect(x, y + 12, 7, 23, p.ink["dusk"], 2)
                gem(p, x, y + 26, 7, 11, p.ink["lit"], 3)
