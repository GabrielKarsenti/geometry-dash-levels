"""A working escapement. The cutting surfaces share GD move groups with their collision."""

import turbine
from rails import palettes
from route import X, scene
from vectors import arc, at, gem, mirrored, polar, ring, spoke, star, tooth


def crystal(p, x, y, u, s, k):
    sh, _d, m, _q, br, iv, _co, hot = palettes[k]
    with p.place(x, y, s=s, z=37, layer=25), mirrored(p, vertical=u < 0):
        tooth(p, 0, 14.4, 31, 30, 0, iv, 1)
        tooth(p, 0, 12.4, 26, 26, 0, sh, 2)
        p.shape(693, 5.55, 10.5, -10.8, 21, p.spark[k], 3)
        p.shape(693, -4.3, 9.7, 8.8, 18.7, m, 3)
        p.line(0, 22, 0, 5, 1.3, br, 4, hd=True)
        gem(p, 0, 5, 6, 8, iv, 5)
        p.rect(0, 1, 25, 2.8, sh, 6)
        p.glow(0, 10, 44, 55, hot, 7, 0.25, hd=True)


def engine(p, w, k):
    sh, d, m, q, br, iv, _co, hot = palettes[k]
    warn = p.spark[k]
    R = w.radius
    kind = w.kind
    tags = [w.g] + ([w.parent] if w.parent else [])
    with p.place(w.x, w.y, g=tags, z=28, layer=24):
        p.glow(0, 0, R * 4.8, R * 4.8, hot, 0, 0.33, hd=True)
        if kind == "bell":
            # The yoke is on the far side of the lane. One narrow chain and a
            # sweeping lower lip turn the round pendulum into a moving harbor bell.
            with p.place(z=-111):
                p.rect(0, 126, 3.1, 260, ("2c1936", 0.72), 0)
                p.rect(-1.1, 126, 0.86, 260, (br, 0.78), 1, hd=True)
                for j in range(6):
                    y = R + 22 + j * 27
                    p.oval(0, y, 6, 8, ("20182e", 0.75), 2, hd=True)
                    p.rect(0, y, 1.7, 4.8, br, 3, hd=True)
            p.rect(0, R + 3, R * 0.81, 8, sh, 1)
            p.rect(0, R + 6, R * 0.56, 4, br, 2)
            turbine.bonnet(p, w, k)
            return
        if kind == "boil":
            turbine.brine(p, w, k)
            return
        if kind == "axle" and k == 6:
            turbine.paddle(p, w, k)
            return
        if kind == "axle" and k == 4:
            turbine.urchin(p, w, k)
            return
        with p.place(s=R / 20):
            p.dot(0, 0, 38, sh, 1)
            p.dot(0, 0, 35, m, 2, hd=True)
            with p.place(g=w.rotor):
                if kind in ("axle", "ratchet"):
                    # Two interleaved sets of milled teeth.
                    n = 9 if R >= 29 else 7
                    for j in range(n):
                        a = j * 360 / n + 90
                        x, y = polar(17.7, a)
                        tooth(p, x, y, 11, 10, a - 90, iv, 4)
                        x, y = polar(17.45, a - 5)
                        tooth(p, x, y, 9, 7.3, a - 90, warn, 5, hd=True)
                    p.dot(0, 0, 33.2, iv, 5)
                    p.dot(0, 0, 30.0, warn, 6)
                    p.dot(0, 0, 25.7, sh, 7)
                    if R > 23:
                        for j in range(3):
                            a = j * 120
                            arc(p, 0, 0, 10, a + 9, a + 96, 1.4, br, 9, n=4, hd=True)
                            x, y = polar(10, a)
                            p.dot(x, y, 2.8, iv, 9, hd=True)
                    else:
                        for j in range(3):
                            p.rect(0, 0, 26.5, 3, q, 8, j * 60, hd=True)
                else:
                    for a in range(0, 180, 60):
                        gem(p, 0, 0, 20, 47, iv, 4, a)
                        if kind == "crown":
                            gem(p, 0, 0, 17, 42, warn, 5, a)
                    p.dot(0, 0, 33, sh, 6)
                    p.dot(0, 0, 27, warn, 7)
                    p.dot(0, 0, 20, d, 8)
            p.dot(0, 0, 13, d, 9)
            if kind == "axle":
                p.dot(0, 0, 10, br, 11)
                p.dot(0, 0, 6, d, 12, hd=True)
                p.dot(0, 0, 3.8, iv, 13)
            else:
                gem(p, 0, 0, 7.4, 10.6, iv, 10)
            p.glow(0, 0, 43, 43, hot, 14, 0.21, hd=True)


def rollers(p, r):
    for field in r.arrays:
        with p.place(g=field.g):
            if field.kind == "coral":
                for x, y, u, s in field.points:
                    crystal(p, x, y, u, s, scene(X.beat(x)))
    for w in r.wheels:
        engine(p, w, scene(w.b))


def glasswork(p, f, k, w, h):
    sh, d, m, q, br, iv, co, _hot = palettes[k]
    cap = -min(59, h * 0.53)
    if h < 48:
        return
    if k == 6:
        # The hanging gardens pump glass tubes of luminous water. The return stroke
        # shows up as a moving row of bubbles far inside the hitbox.
        p.rect(0, -h * 0.5, w * 0.7, h, (co, 0.23, True), 8)
        for dx in [-0.26, 0.26]:
            p.rect(w * dx, -h * 0.52, 1.33, h * 0.94, (iv, 0.38, True), 8, hd=True)
        with p.place(g=(bubbles := p.group())):
            for j in range(max(1, round((h - 38) / 29))):
                x = w * 0.20 * [-1, 1, 0, 1][j % 4]
                v = -40 - 27 * j
                p.dot(x, v, 3.8 if j % 3 else 5.6, p.rim[k], 9, hd=j % 2 == 0)
                p.dot(x + 2, v - 5, 1.78, iv, 9, hd=True)
        p.move(f.b - 1.62, bubbles, 0, 13, 3.59, ease=1)
        if h > 84:
            for j in [-1, 1]:
                p.oval(w * 0.33 * j, cap, 6, h * 0.17, (co, 0.57), 9, 15 * j, hd=True)
                p.line(0, cap - 17, w * 0.43 * j, cap + 6, 1.27, br, 10)
            p.glow(0, cap, w * 2.5, 71, co, 10, 0.4, hd=True)
    if k == 2:
        if w > 50:
            for side in (-1, 1):
                p.rect(side * w * 0.35, -h * 0.52, w * 0.09, 0.94 * h, q, 7)
                p.rect(side * w * 0.35, -h * 0.51, 1.42, 0.87 * h, br, 8)
            for v in range(47, round(h - 18), 67):
                p.rect(0, -v, w * 0.5, 39, sh, 7)
                p.rect(0, -v, w * 0.44, 36, m, 8)
                for side in (-1, 1):
                    p.line(side * w * 0.18, -v - 13, -side * w * 0.18, -v + 13, 1.8, br, 9, hd=True)
            p.dot(0, cap, w * 0.49, sh, 10)
            ring(p, 0, cap, w * 0.21, br, 11)
            p.dot(0, cap, w * 0.31, d, 12)
            gem(p, 0, cap, w * 0.21, w * 0.24, p.rim[k], 13, g=(g := p.group()))
            p.rotate(f.b - 1.86, g, at(p, 0, cap), 272, 3.36, ease=1)
        else:
            p.rect(0, -h * 0.50, w * 0.39, 0.96 * h, sh, 6)
            # Segmented ribbon fills just before the bell lands.
            p.rect(0, -h * 0.5, 2.1, h * 0.87, br, 7)
            for j in range(max(1, int((h - 44) // 22))):
                y = -36 - j * 22
                lit = p.group()
                gem(p, 0, y, w * 0.21, 11, q, 8)
                gem(p, 0, y, w * 0.21, 11, p.rim[k], 9, g=lit, hd=j % 2 != 0)
                p.alpha(f.b - 3, lit, 0)
                p.alpha(f.b - 0.35 - 0.08 * j, lit, 0.87, 0.083)
                p.alpha(f.b + 0.07, lit, 0, 0.36)
    if k == 0:
        p.rect(0, -h * 0.5, w * 0.5, h * 0.945, sh, 8)
        for j in range(1, int((h - 20) // 15)):
            tooth(p, 0, -15 - 15 * j, w * 0.31, 4.9, 0, br if j % 3 else co, 9, hd=j % 3 > 0)


def shuttle(p, f, k):
    # Decorative, non-solid cylinder assembly on the same shifting rod as its hitbox.
    sh, d, m, q, br, iv, _co, hot = palettes[k]
    w = f.width * 1.75
    h = abs(f.height)
    with p.place(f.x, f.y + f.height, g=f.g, z=-4, layer=26), mirrored(p, vertical=f.height < 0):
        p.rect(0, -h * 0.5, w, h, sh)
        p.rect(0, -h * 0.5, w * 0.77, h, d, 1)
        p.rect(0, -h * 0.5, w * 0.45, h, m, 2)
        p.rect(-w * 0.12, -h * 0.5, w * 0.11, h, q, 3)
        for s in [-1, 1]:
            p.rect(w * 0.455 * s, -h * 0.5, 2.3, h, br, 5)
            p.rect(w * 0.297 * s, -h * 0.51, 3, h * 0.92, sh, 6, hd=True)
        for i in range(int(h // 76)):
            y = -h + 7 + i * 76
            if y > -35:
                continue
            p.rect(0, y, w * 1.08, 12, sh, 4)
            p.rect(0, y, w * 1.03, 6, br, 5)
            p.rect(0, y - 1, w * 0.91, 3, m, 6, hd=True)
            for s in (-1, 1):
                p.dot(s * w * 0.32, y, 3.7, iv, 8, hd=True)
        glasswork(p, f, k, w, h)
        # An enamel bonnet over the leading piston, tipped with a clear line.
        p.rect(0, -13, w + 4, 21, sh, 7)
        p.rect(0, -12, w, 17, m, 8)
        p.rect(0, -15, w * 0.87, 9, d, 9)
        p.rect(0, -3.2, w, 6.6, p.spark[k], 10)
        p.rect(0, -1, w + 1, 2.7, iv, 11)
        p.rect(0, -8, w - 2, 1.8, br, 12)
        for s in [-1, 1]:
            p.rect(s * w * 0.4, -19, w * 0.12, 19, sh, 10)
            p.rect(s * w * 0.4, -16, w * 0.075, 11, br, 11)
            p.dot(s * w * 0.4, -13, 2.4, iv, 12, hd=True)
        gem(p, 0, -16, 17, 17, sh, 10)
        gem(p, 0, -16, 10, 10, p.rim[k], 11)
        p.glow(0, -1, w * 1.32, 45, hot, 20, 0.39, hd=True)


def diamond(p, f, k):
    sh, d, m, q, br, iv, _co, hot = palettes[k]
    w, h = f.width, f.height
    with p.place(f.x, f.y, g=f.g, z=-14, layer=26):
        for dw, c, layer in [(0, iv, 0), (4, p.rim[k], 1), (7, sh, 2), (13, m, 3), (15, d, 4)]:
            gem(p, 0, 0, 2 * (w - dw), 2 * (h - dw), c, layer)
        if min(w, h) < 43:
            gem(p, 0, 0, w, h, sh, 6)
            star(p, 0, 0, w * 0.8, h, iv, 8)
            return
        for s in (-1, 1):
            for t in (-1, 1):
                p.line(s * w * 0.67, t * h * 0.1, s * w * 0.12, t * h * 0.66, 2, q, 5, hd=True)
                p.line(s * w * 0.61, t * h * 0.13, s * w * 0.13, t * h * 0.61, 1.35, br, 6, hd=True)
            gem(p, s * w * 0.66, 0, w * 0.37, 7, br, 7)
            gem(p, 0, s * h * 0.69, 6, h * 0.36, p.rim[k], 6)
        R = min(w, h) * 0.46
        p.dot(0, 0, 2 * R, sh, 7)
        ring(p, 0, 0, R, br, 8)
        p.dot(0, 0, 1.8 * R, d, 9)
        g = p.group()
        pivot = p.group()
        p.dot(0, 0, 3, d, 2, g=pivot)
        p.rotate(f.b - 2.91, g, pivot, 167 if f.b % 2 < 1 else -163, 5.1)
        with p.place(g=g, z=10):
            for j in range(12):
                a = j * 30
                spoke(p, 0, 0, R * 0.68, R * 0.92, a, 2, iv if j % 3 == 0 else q, 2, hd=j % 3 != 0)
            for a in (26, 71, 116, 161):
                gem(p, 0, 0, R * 0.39, R * 1.41, br if a in (26, 116) else q, 4, a)
            p.dot(0, 0, R * 0.72, sh, 5)
        p.glow(0, 0, R * 3.1, R * 3.1, hot, 15, 0.34, hd=True)
        if f.b < 111:
            # One, two and three enamel notches show how many switches have sounded.
            legs = 1 if f.b < 105 else 2 if f.b < 109 else 3
            ch = p.gauge[legs - 1]
            for side in [-1, 1]:
                for no in range(legs):
                    u = (no - (legs - 1) * 0.5) * 14
                    gem(p, u, side * h * 0.577, 8, 16, ch, 17)
            for j in [0, 1]:
                arc(p, 0, 0, R * 1.12, 21 + 180 * j, 159 + 180 * j, 1.76, ch, 15, n=9, hd=True)
            p.oval(0, 0, R * 0.99, R * 0.54, p.spark[k], 16)
            p.oval(0, 0, R * 0.96, R * 0.095, iv, 17)
            with p.place(g=(eye := p.group())):
                p.oval(0, 0, R * 0.62, R * 0.52, ch, 18)
                gem(p, 0, 0, R * 0.17, R * 0.52, d, 19)
                p.dot(R * 0.1, 0.085 * R, R * 0.09, iv, 20)
            p.scale(f.b - 2.7, eye, pivot, 0.14, 0)
            p.scale(f.b - 0.56, eye, pivot, 1 / 0.14, 0.53, ease=3)
        elif round(f.b, 2) in (111.66, 113.87, 117.76):
            # An hourglass opening toward the finale.
            p.dot(0, 0, R * 1.1, sh, 16)
            for side in (-1, 1):
                p.rect(0, side * R * 0.401, R * 0.67, 2.1, iv, 17)
                tooth(
                    p, 0, side * R * 0.178, R * 0.61, R * 0.405, 180 if side == 1 else 0, p.rim[k], 18
                )
                tooth(p, 0, side * R * 0.191, R * 0.43, R * 0.32, 180 if side == 1 else 0, q, 19)
            p.dot(0, 0, R * 0.15, iv, 21)
        elif round(f.b, 2) in (112.4, 114.99, 118.94):
            # A miniature compass whose gimbal unwinds with the faster wave.
            p.dot(0, 0, R * 1.07, d, 16)
            ring(p, 0, 0, R * 0.5, br, 17, thin=R > 30)
            star(p, 0, 0, R * 0.79, R * 1.12, iv, 18, g=g)
            gem(p, 0, 0, R * 0.21, R * 0.68, p.spark[k], 19, g=g)
            p.dot(0, 0, R * 0.17, iv, 20)
        else:
            p.oval(0, 0, R * 0.99, R * 0.53, p.spark[k], 16)
            p.oval(0, 0, R * 0.62, R * 0.52, iv, 17)
            gem(p, 0, 0, R * 0.17, R * 0.52, d, 18)
            p.dot(R * 0.1, 0.085 * R, R * 0.09, iv, 19)


def cut(f, g, x):
    return abs(g.height) * (1 - abs(x - g.x) / g.width)


def visible(f, allf, s):
    # Stop the bright fillet precisely where its neighbor's envelope takes over.
    h = abs(f.height)
    lo = 0.0
    hi = 1.0
    for other in allf:
        if other.kind != "fin" or other == f or other.height * f.height < 0:
            continue
        dx = s * (other.x - f.x)
        if not 0 < dx < f.width + other.width:
            continue
        m = (h - abs(other.height) * (1 - dx / other.width)) / (
            h + abs(other.height) * f.width / other.width
        )
        if 0 < m < hi and m < dx / f.width + 0.015:
            hi = m
    return lo, max(0.1, hi)


def fin(p, f, allf, k):
    sh, _d, m, q, br, iv, co, _hot = palettes[k]
    w, h = f.width, abs(f.height)
    with p.place(f.x, f.y + f.height, g=f.g, z=-44, layer=25), mirrored(p, vertical=f.height < 0):
        # The transparent interior leaves room to see the creature behind the teeth.
        tooth(p, 0, -h / 2, w * 2, h, 0, (sh, 0.54 if k == 5 else 0.66), 0)
        for s in [-1, 1]:
            _lo, hi = visible(f, allf, s)
            u = s * w * hi
            v = -h * hi
            length = (u * u + v * v) ** 0.5
            nx, ny = -s * h / (w * w + h * h) ** 0.5, -w / (w * w + h * h) ** 0.5

            def strip(t1, t2, t, r, col, z, hd=False, u=u, v=v, nx=nx, ny=ny):
                p.line(
                    t1 * u + t * nx, t1 * v + t * ny, t2 * u + t * nx, t2 * v + t * ny, r, col, z, hd=hd
                )

            strip(0, 1, 6, 12, sh, 5)
            strip(0.005, 1, 3, 5, p.rim[k], 6)
            strip(0, 1, 1.1, 2.35, iv, 7)
            if hi < 0.995:
                # An interlocking brass extension hides changing intersections
                # of the two rails as the pistons move independently.
                extra = 34.5 / max(length, 1)
                strip(0.98, 1 + extra, 6, 11, sh, 4)
                strip(0.98, 1 + extra, 3.3, 4.6, br, 5)
                strip(0.98, 1 + extra, 1.43, 1.73, iv, 6)
                endx, endy = u * (1 + extra) + nx * 3, v * (1 + extra) + ny * 3
                p.dot(endx, endy, 8, sh, 7)
                p.dot(endx, endy, 4.34, br, 8)
                p.dot(endx, endy, 2.3, iv, 9, hd=True)
            if length > 27:
                strip(0.08, 0.92, 8, 2, br, 8, True)
                if length > 58:
                    strip(0.21, 0.89, 13, 1.4, q, 8, True)
                for j in range(round(length / 39)):
                    t = (j + 0.53) / round(length / 39)
                    x = u * t + nx * 11
                    y = v * t + ny * 11
                    p.line(x, y, x + nx * 15, y + ny * 15, 4.2, m, 2, hd=True)
                    p.dot(x, y, 3.4, br, 9, hd=True)
                if length > 78:
                    p.glow(0.25 * u, 0.25 * v, 73, 73, co, 8, 0.24, hd=True)
        if h > 45:
            gem(p, 0, -21, 13, 32, br, 9)
            gem(p, 0, -21, 7, 20, sh, 10)
            gem(p, 0, -19, 4, 10, p.rim[k], 11)
        p.dot(0, -1.2, 4.6, iv, 12)
        p.glow(0, 0, 51, 52, co, 13, 0.39, hd=True)


def flight(p, r):
    p.gauge = [p.color("ffcb89", key=f"gauge{j}") for j in range(3)]
    for f in r.forms:
        k = scene(f.b)
        if f.kind == "wing" and 136.25 < f.b < 140.2:
            from calyx import valve

            valve(p, f, k)
        elif f.kind == "wing":
            shuttle(p, f, k)
        elif f.kind == "fin":
            fin(p, f, r.forms, k)
        elif f.kind == "diamond":
            diamond(p, f, k)
