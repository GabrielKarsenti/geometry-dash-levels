"""Lacquered bridge panels. Half fans use four pieces for a pair of rings."""

from random import Random

from vectors import gem

from .atelier import center, mist, streak
from .motifs import BLACK, BURNT, GILT, GLINT, HONEY, INK, WOOD, braid, mon, tassel

SEA = "0b373f"
SIDE = "071a27"
SHADOW = "051729"
HIGHLIGHT = "38e8dd"
FIN = "215764"
SUNSET = "aa4536"
BLUE = "534165"


def fan(p, x, y, r, u, c, z, *, n=3, body=None, ratio=1, main=True, hd=None):
    # Half of a seigaiha roundel. Each next row conceals the lower half
    # of the preceding row in the way a real wave pattern interlocks.
    with p.place(x, y, z=z, hd=hd):
        for s in (-1, 1):
            if body is not None:
                p.shape(1837, s * r * 0.5, u * ratio * r * 0.5, -s * r, u * r * ratio, body, 0)
            for k in range(n):
                size = r * (1 - k / (n + 0.19))
                if size < 0.95:
                    continue
                p.shape(
                    1830,
                    s * size * 0.5,
                    u * size * ratio * 0.5,
                    -s * size,
                    u * size * ratio,
                    c,
                    k + 1,
                    hd=p.high or (not main or k > 0),
                )
        if n >= 4:
            p.oval(0, u * 1.15, r * 0.16, r * 0.13, c, n + 2, hd=True)


def seigaiha(p, w, h, u, rich, j):
    leaf = p.lights["leaf"]
    lacquer = p.lights["panel"]
    depth = min(h - 7, 41 if rich else 33)
    y = -u * depth
    r = min(depth * 0.61, w * 0.141)
    if w < 79 or h < 24:
        fan(p, 0, y, max(2, min(w * 0.41, depth * 0.76)), u, leaf, 3, n=3)
        return
    if rich:
        r = min((w - 6) / 9.4, depth * 0.60)
        n = min(int((w * 0.49 - 2) / r) - 1, 9)
        for k in range(-n, n + 1, 2):
            t = (k * r) * 0.96
            dy = 0.5 if not k else 0.35 if abs(k) < 4 else 0.27
            a = HONEY if k == 0 else p.lights["leaf"] if abs(k) < 3 else "aa734a"
            fan(p, t, y + u * r * dy, r, u, a, 1, n=4 if abs(k) < 2 else 3, body=None, ratio=0.96)
        for k in range(-n + 1, n, 2):
            if abs(k) > 4 and j % 2:
                continue
            fan(
                p,
                k * r * 0.96,
                y,
                r,
                u,
                GILT if abs(k) >= 2 else HONEY,
                7,
                n=3,
                body=lacquer,
                ratio=0.92,
            )
        for k in (-1, 1):
            t = k * 0.56 * r
            fan(p, t, y, 0.57 * r, u, GLINT, 12, n=2, body=lacquer, hd=True)
    else:
        r = min(depth * 0.76, w * 0.155)
        offset = 0 if j % 2 else min(w * 0.075, 9)
        if w > 100:
            for s in (-1, 1):
                x = offset + s * r * 1.52
                fan(p, x, y, 0.93 * r, u, "b77846", 1, n=2, ratio=0.97)
        fan(p, offset, y, r, u, leaf, 5, n=3, body=lacquer)
        if w > 100:
            for k in (-1, 1):
                fan(p, offset + k * 0.845 * r, y, 0.67 * r, u, leaf, 10, n=2, body=lacquer, hd=True)
        for s in (-1, 1):
            gem(p, s * 0.366 * w, y + u * 0.24 * depth, w * 0.21, 0.77, "955338", 6, hd=True)
    p.glow(0, y + u * 3, w, depth * 1.74, "ff981a", 16, 0.15, hd=True)
    p.rect(0, y, w - 0.5, 1.1, "9d6140", 17)
    streak(p, -w * 0.38, y, w * 0.42, y, 1.16, HONEY, 18, hd=True)


def radial(p, x, y, r, u, j, z, c):
    """An open folding fan, tied at its foot. For the alternate ledges."""
    with p.place(x, y, z=z):
        fan(p, 0, 0, r, u, c, 0, n=2, body=SHADOW, ratio=0.84)
        for k in range(7):
            a = 17 + 24.33 * k
            a = a * u
            v, t = center(0.82 * r, a)
            p.line(0, 0, v, t * 0.86, 0.91 if r > 19 else 0.61, "bd7947", 4, hd=k % 2 == 1)
            if k % 2 == 1:
                gem(p, v * 0.936, t * 0.79, 1.8, r * 0.36, HONEY, 5, a - 90, hd=True)
        p.dot(0, 0, min(7, 0.37 * r), GILT, 6)
        p.dot(0, 0, min(3, 0.173 * r), GLINT, 7, hd=True)


def crossbeam(p, w, h, u, j, rich):
    """Y zero denotes the exposed playable edge. Keep the hardware behind it."""
    height = min(h - 5, 42 if rich else 37)
    drop = height + 1.4
    y = -u * drop
    c = p.lights["lacquer"]
    leaf = p.lights["leaf"]
    length = min(10, h - drop - 1)
    if length > 1:
        p.rect(0, y - u * length * 0.5, w - 2, length, "341b28", 1)
        p.rect(0, y - u * length * 0.52, w - 7, length * 0.76, c, 2)
        p.rect(0, y - u * length * 0.86, w - 7, 0.72, "b35030", 3, hd=True)
        p.glow(0, y - u * length * 0.52, w * 0.85, length * 1.85, "ff5c29", 4, 0.32, hd=True)
    if w > 85 and h > 43:
        for s in (-1, 1):
            a = s * w * 0.352
            b = -u * (h + drop) * 0.5
            p.rect(a, b, 13, h - drop, SHADOW, 0)
            p.rect(a, b, 10, h - drop, c, 1)
            p.rect(a - 2.2, b, 1.2, h - drop, SUNSET, 2, hd=True)
            p.rect(a, y - u * 7, 16.2, 3.1, "75443d", 3, hd=True)
            if h > 67:
                p.rect(s * w * 0.44, b, 3.6, h - drop, "203449", 1, hd=True)
                streak(p, a, y - u * 12, a, -u * h, 1.4, "d08c54", 3, hd=True)
        if rich or j % 3 == 1:
            mon(p, 0, y - u * 4.2, 9.2 if rich else 6.8, 6, small=not rich)
            if rich:
                for s in (-1, 1):
                    gem(p, 14 * s, y - u * 4, 12, 3.4, leaf, 8)
                    p.dot(20 * s, y - u * 4, 1.9, HONEY, 9, hd=True)
        else:
            p.rect(0, y - u * 4, 17, 7.4, INK, 4)
            gem(p, 0, y - u * 4, 14.7, 5.6, GILT, 5)
            gem(p, 0, y - u * 4, 6.1, 4.5, WOOD, 6, hd=True)
    if w > 104 and h > 86:
        if j % 2:
            for k in (-1, 1):
                p.line(k * w * 0.35, y - u * 38, k * w * 0.14, y - u * 11, 4.4, c, 3)
                p.line(k * w * 0.35, y - u * 32, k * w * 0.155, y - u * 8, 1.1, "945142", 4, hd=True)
            p.rect(0, y - u * 44, w - 6, 3.3, "2b1e30", 3)
        else:
            braid(p, -w * 0.35, y - u * 10, w * 0.35, y - u * 10, 23 * u, 2.3, 4, steps=7, hd=True)
            if u < 0:
                mon(p, 0, y - u * 33, 7, 5, small=True, hd=True)
            else:
                tassel(p, 0, y - u * 33, 0.89, 4, hd=True)


def face(p, w, h, u, b, j, span=False, shaft=False):
    """Clad a panel in place without moving either physical edge."""
    top = u * h * 0.5
    pal = p.lights
    # Elaborate fans on the calmer ledges. Heavy drama in the depth of
    # the fast chambers, where the extra engraving would reduce readability.
    rich = (88.7 < b < 94.2 or b < 5 or 161.5 < b < 169) and (w > 115 and h >= 25)
    plate = pal["panel"]
    trim = pal["leaf"]
    p.rect(0, 0, w + 0.07, h, SHADOW, 0)
    if h > 43 or w < 26:
        p.rect(0, 0, w - 1.21, h - 1.53, "182a40" if u < 0 else "112739", 1, hd=True)
    if h > 66 and w > 16:
        long_panel(p, w, h, u, top, j, b)
    if h > 18 and w > 25:
        depth = min(h - 0.64, 43 if rich else 38)
        with p.place(0, top, z=2):
            mid = -u * 0.5 * depth
            p.rect(0, mid, w - 0.75, depth, BLACK, 1, hd=True)
            p.rect(0, mid, w - 3, depth - 2, plate, 2)
            mist(p, 0, mid, w - 3, -u * depth, ("04142a", 0.74), 3)
            p.glow(0, -u * depth * 0.68, w * 1.22, depth, "25dacb", 4, 0.14, hd=True)
            x = w / 2 - 1.7
            if (rich or j % 3 == 0) and w > 41:
                with p.place(z=4):
                    seigaiha(p, w, h, u, rich, j)
            elif w > 77 and h >= 26:
                r = min(w * 0.158, depth * 0.88)
                if j % 3 == 1:
                    radial(p, 0, -u * (depth - 3), r, u, j, 5, trim)
                    for s in (-1, 1):
                        p.rect(s * w * 0.30, -u * depth * 0.60, w * 0.24, 0.95, "98613c", 7)
                        gem(p, s * w * 0.346, -u * depth * 0.6, 5.8, 5.8, trim, 8, hd=True)
                        streak(
                            p,
                            s * w * 0.21,
                            -u * depth * 0.57,
                            s * w * 0.40,
                            -u * depth * 0.57,
                            1.3,
                            HONEY,
                            8,
                            hd=True,
                        )
                else:
                    length = 0.295 * w
                    for s in (-1, 1):
                        fan(p, s * length, -u * (depth - 3), r * 0.72, u, "b77a40", 6, n=3)
                        gem(p, s * w * 0.116, -u * depth * 0.567, w * 0.126, 2.18, trim, 7, hd=True)
                    mon(
                        p,
                        0,
                        -u * (depth * 0.557),
                        min(9.4, depth * 0.328),
                        6,
                        dark=True,
                        small=bool(j % 4),
                    )
                p.rect(0, -u * (depth - 2), w - 2, 0.91, "b27747", 18)
            else:
                gem(p, 0, -u * depth * 0.53, min(w * 0.51, 16), depth * 0.53, trim, 8)
                gem(p, 0, -u * depth * 0.53, min(w * 0.33, 9.2), depth * 0.4, SIDE, 9)
            if h > 35:
                with p.place(z=22):
                    crossbeam(p, w, h, u, j, rich)
            if w > 51 and depth > 19:
                for s in (-1, 1):
                    p.rect(s * x, mid, 0.94, depth - 2, "97513a", 22, hd=True)
                    # Engraved corner bracket, with a single rivet.
                    x0 = s * (x - 6.1)
                    p.shape(693, x0, -u * 10, -11.9 * s, -10.4 * u, "b47641", 23, hd=not rich)
                    p.dot(s * (x - 3.2), -u * 8.4, 2.24, HONEY, 24, hd=True)
                    if rich:
                        p.rect(s * (x - 1.4), mid, 1.1, depth - 3, BLACK, 21)
                        gem(p, s * (x - 3.15), -u * 8.4, 1.4, 1.4, BURNT, 25, hd=True)
                if rich:
                    rng = Random(j)
                    for k in range(14):
                        a = rng.uniform(-1, 1) * x * 0.8
                        b1 = -u * rng.uniform(7, depth - 0.5)
                        gem(
                            p,
                            a,
                            b1,
                            rng.uniform(0.5, 3.6),
                            0.5,
                            ("edb55d", 0.6),
                            22,
                            rng.uniform(-45, 45),
                            hd=True,
                        )
    elif w > 33:
        p.rect(0, 0, w - 2.55, max(1, h - 7), pal["lacquer"], 2)
        p.rect(0, 0, w - 4, 0.79, "98613c", 3)
        gem(p, 0, 0, 9, min(h * 0.71, 7), trim, 4)
    elif h >= 12:
        p.rect(0, 0, w * 0.5, h - 6, pal["lacquer"], 3)
        p.rect(0, 0, 1.2, h - 3, trim, 4)
    # Single luminous edge for the intended surface. Also edge the underside
    # where a floating platform can be approached from both orientations.
    for sign in (u, -u) if span else (u,):
        y = sign * h * 0.5
        p.rect(0, y - sign * 2.66, w, 5.03, pal["jade"] if sign > 0 else "665077", 41, hd=True)
        p.rect(0, y - sign * 1.87, w, 2.91, pal["crest"] if sign > 0 else "b5a6ee", 42)
        p.rect(0, y - sign * 0.71, w, 1.38, "cefff9" if sign > 0 else "ffe2ff", 43)
        p.glow(0, y - sign * 1.6, w * 1.22, 19, "37e6d6" if sign > 0 else "ba89ff", 44, 0.45, hd=True)
        if w > 101 or rich:
            for t in (-1, 1):
                streak(
                    p,
                    t * w * 0.171,
                    y - sign * 2.61,
                    t * w * 0.41,
                    y - sign * 1.75,
                    1.26,
                    pal["cold"],
                    46,
                    hd=True,
                )
                if rich:
                    gem(p, t * w * 0.37, y - sign * 1.79, 8.21, 1.71, "e5ffff", 47, 10, hd=True)
                    gem(p, t * w * 0.28, y - sign * 2.41, 4.43, 1.42, "e5ffff", 47, -11, hd=True)


def latch(p, w, h, up, code=False, flight=False, b=0):
    """Movable painted screen, with the light across the closing face."""
    u = up
    rich = 87 < b < 94 or 16 < b < 17 or 164 < b < 168
    face = "e75b2c" if not flight else "207a87"
    back = "ac3425" if not flight else "176578"
    rim = "ffc87f" if not flight else "84fcea"
    c = "ee7843" if not flight else "34aaba"
    p.rect(0, 0, w, h, BLACK, 0)
    p.rect(0, 0, w - 1.33, h - 1.63, GILT if not flight else "327395", 1)
    p.rect(0, 0, w - 2.62, h - 2.67, back, 2)
    p.rect(0, 0, w * 0.619, h - 3.5, face, 3)
    if not rich:
        p.rect(0, 0, w * 0.525, h - 4.3, c, 4, hd=True)
    else:
        p.rect(0, 0, w * 0.522, h - 4.3, "fb6c30", 4)
    p.rect(0, 0, 1.08, h - 6, rim, 5, hd=True)
    p.glow(0, 0, w * 1.77, h * 1.09, "ff710f" if not flight else "44e8ff", 5, 0.37, hd=True)
    d = min(w, h * 0.32)
    k = u * (h * 0.5 - 0.44 * d)
    for side in (-1, 1):
        p.rect(side * w * 0.364, 0, 0.7, h - 4, "ffbf74" if not flight else "1f97a7", 6, hd=True)
        if rich:
            gem(p, side * w * 0.29, 0, 0.94, h * 0.756, rim, 6, hd=True)
    if not code and h > 75:
        if rich:
            for j in range(6):
                y = u * (0.255 * h - j * 0.089 * h)
                n = 1 if j % 2 == 0 else 2
                for i in range(n):
                    x = (i - (n - 1) * 0.5) * w * 0.325
                    fan(
                        p,
                        x,
                        y,
                        w * (0.33 if n == 1 else 0.232),
                        u,
                        rim,
                        8,
                        n=2,
                        body=face,
                        ratio=0.859,
                        hd=True,
                    )
            gem(p, 0, -k * 0.78, w * 0.47, w * 0.83, HONEY, 15)
            gem(p, 0, -k * 0.78, w * 0.32, w * 0.58, WOOD, 16)
        else:
            for yy in (-1, 1):
                gem(p, 0, yy * h * 0.32, w * 0.404, w * 0.863, rim, 7)
                gem(p, 0, yy * h * 0.32, w * 0.29, w * 0.62, back, 8, hd=True)
    # A real aperture has a single end, not two keys on opposing faces.
    p.rect(0, k, w * 0.99, d * 0.83, INK, 15)
    p.rect(0, k, w * 0.89, d * 0.64, "302237", 16, hd=True)
    p.rect(0, k + u * d * 0.36, w * 0.95, 1.07, rim, 17)
    p.rect(0, k - u * d * 0.37, w * 0.95, 0.78, rim, 17, hd=True)
    if rich or not flight and not code and w > 17.7:
        mon(p, 0, k, d * 0.293, 18, small=not rich)
        if up < 0 and rich:
            # The fringe hangs clear of the live icon. The rim itself
            # coincides with the bottom edge of the physical screen.
            tassel(p, 0, k - u * 3, 0.66, 18, mode=1, hd=True)
    else:
        gem(p, 0, k, d * 0.676, d * 0.66, rim, 18)
        gem(p, 0, k, d * 0.359, d * 0.376, back, 19, hd=True)
    p.glow(0, u * (h * 0.5 - 0.69), w * 1.47, 9, "ffb45f" if not flight else "3be8ec", 25, 0.4, hd=True)
    p.rect(0, u * (h * 0.5 - 0.55), w, 0.97, rim, 26)


def long_panel(p, w, h, u, top, j, b):
    # Tall gates have a deep interior between the load-bearing posts.
    # Ship channels have a narrower, brighter line at the exposed edge.
    level = p.lights
    upright = 1 if u < 0 else -1
    k = h - 36
    y = top + upright * (36 + k * 0.5)
    small = w < 68
    width = w * 0.78 if small else w * 0.62
    with p.place(0, y, z=3):
        p.rect(0, 0, width, k, ("060e22" if u < 0 else "0b1930"), 0)
        mist(p, 0, 0, width, -upright * k, ("1a4062", 0.57), 1)
        if small:
            p.rect(0, 0, width * 0.38, k, level["lacquer"], 2)
            p.rect(0, 0, width * 0.26, k, "572038", 3)
            for s in (-1, 1):
                p.rect(s * width * 0.278, 0, 1.05, k, "9f6241", 3, hd=True)
            h1 = min(k - 8, w * 1.8)
            v = -upright * (k - h1) * 0.37
            gem(p, 0, v, width * 0.97, h1, "8d5445", 4)
            gem(p, 0, v, width * 0.84, h1 * 0.89, "1b213b", 5)
            gem(p, 0, v, width * 0.22, h1 * 0.63, level["leaf"], 6, hd=True)
            gem(p, 0, v, width * 0.19, h1 * 0.444, "402737", 7, hd=True)
        else:
            # Cut the fluting behind the colored framing or a single emblem.
            d = min(width * 0.4, k * 0.45, 38)
            for s in (-1, 1):
                p.rect(s * width * 0.39, 0, 1.36, k, "2e4564", 2, hd=True)
                p.rect(s * width * 0.365, 0, 0.81, k, "83463d", 3, hd=True)
            p.rect(0, 0, 1.12, k, "734238", 2, hd=True)
            p.glow(0, 0, width, k, "06558f", 2, 0.17, hd=True)
            if j % 3 == 0 or (177 < b < 189 and j % 2 == 1):
                for q in (1, 0.78):
                    gem(
                        p,
                        0,
                        0,
                        d * 1.24 * q,
                        d * 2 * q,
                        "774338" if q == 1 else "131f37",
                        4 + int(q < 1),
                    )
                gem(p, 0, 0, d * 0.24, d * 1.14, "c78353", 6, hd=True)
            elif j % 3 == 1:
                fan(
                    p, 0, -upright * (d * 0.46), d * 0.8, upright, "794842", 3, n=4, ratio=1.18, hd=True
                )
                gem(p, 0, 0, d * 0.28, d * 0.68, "a95244", 6, hd=True)
            else:
                for t in (-1, 1):
                    p.line(t * d * 0.61, 0, 0, -upright * d * 0.58, 1.1, "884440", 3, hd=True)
                    p.line(t * d * 0.61, 0, 0, upright * d * 0.58, 1.1, "884440", 3, hd=True)
                mon(p, 0, 0, d * 0.32, 4, dark=True, small=True, hd=True, brass="aa6849")
