"""Deep water cast in three currents. Tiny fish, glass medusae, fan coral and ribbons of light."""

from math import cos, sin
from random import Random

from tide import drift
from vectors import (
    arc,
    at,
    bezier,
    curve,
    mirrored,
    mist,
    path,
    polar,
    ring,
    star,
    tooth,
)

MIDNIGHT = "12152f"
INK = "182344"
GREEN = "72fae0"
ROSE = "ff83a1"
PEARL = "fff6da"
SURF = "84dcf0"


def fish(p, x, y, w, c, d, heading):
    with p.place(x, y, w), mirrored(p, horizontal=heading < 0):
        p.oval(0, 0, 14, 4.9, c, 1)
        tooth(p, -7, 0, 5.6, 6, -90, c, 1)
        p.line(-2, 1.8, 4, 1.53, 0.8, d, 2, hd=True)
        p.dot(4, 0.51, 0.81, d, 2, hd=True)


def school(p, focus, y, speed, mx, heading, seed, num=21, small=False):
    rng = Random(seed)
    with drift(
        p,
        f"silver fish {seed}",
        focus,
        y,
        speed,
        14.1,
        mx=mx,
        z=-234 if not small else -454,
        layer=11,
        bob=11,
        fade=1.07,
        s=0.59 if small else 1,
    ):
        group = [p.group() for _ in range(3)]
        for j in range(num):
            dx = (j + 1) / num
            x = dx * 288 - 144
            yy = -cos(dx * 6) * 23 + rng.uniform(-32, 32) * sin(dx * 3.14159)
            base = INK if not small else ("8cdcd8", 0.38)
            with p.place(g=group[j % 3], hd=j % 3 == 2):
                fish(p, x, yy, rng.uniform(0.49, 1.55), base, SURF, heading)
        for j, g in enumerate(group):
            sign = 1 if j % 2 else -1
            p.move(focus - 4.67, g, sign * (19 + j), 16, 2.47, ease=1)
            p.move(focus - 2.17, g, 0, -26 - j * 5, 3.16, ease=1)
            p.move(focus + 1.03, g, -sign * 31, 37, 3.51, ease=1)


def fan(p, x, y, h, color, seed):
    rng = Random(seed)
    with p.place(x, y, s=h / 80):
        u, v = 0, 0
        for n in range(6):
            dx, dy = rng.uniform(-6, 6), 12
            p.line(u, v, u + dx, v + dy, 4.9 - 0.48 * n, color, 1)
            if n > 0:
                a = 1 if n % 2 else -1
                cnt = rng.randrange(1, 4)
                for k in range(cnt):
                    sz = rng.uniform(15, 42)
                    angle = a * rng.uniform(17, 65)
                    ex, ey = polar(sz, 90 - angle)
                    p.oval(u + ex * 0.48, v + ey * 0.48, sz * 0.24, sz, color, 2, -angle, hd=k > 1)
            u, v = u + dx, v + dy


def trench(p):
    rng = Random(3031)
    for j, (focus, life, z) in enumerate([(86.5, 22.1, -523), (107, 29.2, -571), (123, 14.6, -587)]):
        with drift(p, f"shafts of blue {j}", focus, 0, 8, life, z=z, layer=10, fade=2):
            for n in range(17):
                x = rng.uniform(-564, 618)
                width = rng.uniform(13, 109)
                angle = rng.uniform(-29, -19)
                c = ("8cffeb", 0.13 if n % 3 else 0.22, True) if j != 1 else ("fed687", 0.15, True)
                mist(p, x, 240, width, -627, c, 1, a=angle, hd=n % 4 == 0)
                p.line(x - 140, 455, x + 126, -129, 1.24, ("87e8ff", 0.16), 2, hd=True)
            p.glow(-20, 348, 974, 393, "7fead3", 3, 0.31)
            p.glow(180, 72, 790, 389, "4594ff", 3, 0.25)
            mist(p, 0, -50, 1275, 347, ("0d1131", 0.51), 4)
    for j, (focus, life) in enumerate([(86, 22), (107, 29), (123, 13.8)]):
        with drift(p, f"trench {j}", focus, 0, 32, life, z=-394, layer=11, fade=2.9):
            for n in range(19):
                x = -820 + n * 96
                h = rng.uniform(24, 130)
                p.oval(x, -66, 227, h + 142, "182041", 0)
                fan(p, x, -24, h, "182041", n + j * 28)
                if not n % 3:
                    p.oval(x, -56, 172, h + 94, MIDNIGHT, 4)
                    for m in range(8):
                        p.dot(
                            x + 64 * cos(0.77 * m),
                            h * 0.5 - 26 + 11 * sin(0.75 * m),
                            2.61,
                            p.ink["lit"],
                            5,
                            hd=True,
                        )
    for j, b in enumerate([83, 94, 104, 115, 122]):
        with drift(p, f"rising pearls {j}", b, -77, 71, 17.4, z=-191, layer=12, fade=1.9, bob=10):
            for n in range(3):
                with p.place(g=(driftup := p.group())):
                    for k in range(34):
                        x = rng.uniform(-921, 910)
                        y = rng.uniform(-235, 336)
                        u = rng.uniform(1, 5.8)
                        if k % 3:
                            p.dot(x, y, u * 0.62, ("c5fff7", 0.5), 3, hd=k % 2 != 1)
                        else:
                            ring(p, x, y, u, ("d3fffe", 0.23), 1, hd=k % 2 == 0)
                            p.dot(
                                x - u * 0.56, y + u * 0.55, u * 0.36, ("fffce9", 0.55), 2, hd=k % 2 == 0
                            )
                    p.move(b - 8.55, driftup, -17 + n * 18, 235 + 68 * n, 17.14)


def medusa(p, focus, speed, y, s, mx, alt=False):
    dark, body, shade, pearl, highlight = (
        ("393366", "a64f93", "713989", "ff98bd", "ffecd2")
        if alt
        else ("123d69", "248eaa", "1a577f", "52e3df", "bdffe8")
    )
    with drift(
        p, f"jelly {focus}", focus, y, speed, 14.6, mx=mx, z=-315, layer=12, fade=1.6, bob=16, s=s
    ):
        p.glow(0, 0, 271, 277, pearl, 0, 0.35)
        p.glow(0, 0, 143, 166, pearl, 0, 0.33)
        p.oval(0, -8, 101, 28, shade, 2)
        for j in range(7):
            x = (j - 3) * 12
            h = 105 + 29 * sin(j * 11.7)
            with p.place(x, -10):
                c = at(p, 0, 0)
                with p.place(g=(g := p.group())):
                    p0 = (0, 0)
                    for k in range(3):
                        x1 = 8 * cos(3.4 * j + 1.9 * k) + 3 * k
                        y1 = -h * (k + 1) / 3
                        pts = bezier(
                            p0, (p0[0] + 24, p0[1] - 0.21 * h), (x1 - 16, y1 + 0.13 * h), (x1, y1), 5
                        )
                        path(
                            p,
                            pts,
                            (3.2 - 0.58 * k) * (1 if j % 2 else 0.67),
                            shade if j % 2 == 0 else body,
                            3,
                        )
                        path(p, pts[2:4], 1.65, pearl, 4, hd=True)
                        p0 = (x1, y1)
                        if j % 2 == 1:
                            p.dot(x1, y1, 4.4, pearl, 5)
                            p.glow(x1, y1, 18, 19, pearl, 6, 0.47, hd=True)
                sign = 1 if j % 3 == 1 else -1
                for k in range(3):
                    t = focus - 5.7 + k * 4.03 + (j % 3) * 0.2
                    p.rotate(t, g, c, sign * (12 + j * 0.38), 1.89, ease=1)
                    p.rotate(t + 1.92, g, c, -sign * (12 + j * 0.38), 2.07, ease=1)
        with p.place(g=(head := p.group()), z=7):
            # Pearled ribs over a translucent bell, scalloped lip and a drifting core.
            p.oval(0, 8, 99, 74, dark, 1)
            p.oval(0, 10, 97, 71, body, 2)
            p.oval(0, 11, 82, 66, shade, 3)
            p.oval(0, 23, 69, 42, body, 4)
            p.oval(0, -3, 100, 44, body, 4)
            p.oval(0, -9, 100, 23, shade, 5)
            p.oval(0, -12, 89, 17, dark, 6)
            p.oval(0, -12, 57, 12, pearl, 7)
            p.oval(0, 22, 42, 29, shade, 6)
            p.oval(0, 25, 19, 30, pearl, 7)
            p.glow(0, 24, 67, 72, pearl, 9, 0.77)
            p.glow(0, 10, 159, 139, p.aria, 15)
            star(p, 0, 24, 14, 23, highlight, 10)
            arc(p, 0, 7, 48, 5, 178, 2.2, pearl, 9, n=12, sy=0.81)
            for side in [-1, 1]:
                with mirrored(p, horizontal=side < 0):
                    for x in [17, 34, 46]:
                        curve(
                            p, (6, 45), (x, 42), (x + 5, 19), (x, -6), 1.17, pearl, 10, n=5, hd=x > 37
                        )
                        p.dot(x, 0, 5.7, highlight, 11)
                    for i in range(3):
                        p.dot(30 + i * 4, 28 - i * 4, 2.66, highlight, 10, hd=True)
            for i in range(11):
                x = -45 + i * 9
                y = -8 + 4 * cos(i * 0.59)
                p.dot(x, y, 11, body, 11)
                p.dot(x, y, 7, pearl, 12, hd=i % 2 == 1)
        c = at(p, 0, -9)
        for k in range(4):
            t = focus - 6.47 + k * 3.1
            p.scale(t, head, c, 0.86, 0.94, ease=1)
            p.scale(t + 0.96, head, c, 1 / 0.86, 1.95, ease=1)


def make(p):
    trench(p)
    medusa(p, 81.77, 49, 167, 0.82, 184)
    medusa(p, 84.39, 41, 212, 0.65, 34, True)
    medusa(p, 87.41, 56, 187, 1.14, 127)
    medusa(p, 91.52, 48, 189, 0.61, 3, True)
    school(p, 82.6, 96, 62, 138, 1, 345)
    school(p, 86, 243, 82, 64, -1, 566, small=True)
    school(p, 92.21, 135, 70, 58, -1, 201)
    school(p, 96.32, 209, 71, -7, 1, 867, small=True)
    school(p, 108.7, 316, 91, 27, -1, 641, small=True)
    school(p, 115, 72, 102, 35, 1, 974)
