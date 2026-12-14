"""Stationary masonry, rope stays, and the last four tidal causeways.

The gate moves *through* the fixed slot. A second contact is drawn onto
a nearby platform only at its settled pose, only underneath that platform
and behind every live object. No new collision or activation is introduced.
"""

from math import hypot

from canvas import T
from vectors import bezier, gem, mirrored

from .atelier import mist, poly, shape_size, taper


def abutments(p):
    """Recover the real signed X and Y travel of the platform approaches."""
    a = {q[51]: q for q in p.builtins if q[1] == 901}
    for i, q in enumerate(p.builtins):
        if q[1] != 207 or q[21] not in (2, 3):
            continue
        w, h = shape_size(q)
        if w < 19 or h < 12:
            continue
        moves = [a[g] for g in p.companions(q) if g in a]
        if any(q.get(11) or q.get(62) for q in moves):
            continue
        u = 1 if q[21] == 2 else -1
        x = q[2] + sum(e[28] for e in moves)
        y = q[3] + sum(e[29] for e in moves) + u * (h * 0.5 - min(9.5, 0.5 * h))
        yield i, x, w, y, u, moves


def landing(p, x, b, stud, u, offset):
    from layout import X

    if not hasattr(p, "wharfs"):
        p.wharfs = list(abutments(p))
    candidates = []
    for i, x1, w, y1, v, moves in p.wharfs:
        if v != u:
            continue
        side = 1 if x1 > x else -1
        near = x1 - side * (0.5 * w - 8)
        dx = side * max((near - x) * side, min((x1 - x) * side, 40))
        dy = y1 - stud
        if not 22 < abs(dx) < 96 or not -89 < dy * u < 34 or abs(dx - offset) > 111:
            continue
        if x + dx - offset > p.end_x - 8:
            continue
        settled = max((X.beat(e[2]) + e[10] / T for e in moves), default=0)
        if settled > b - 0.31:
            continue
        distance = hypot(abs(dx) - 12, dy * u + 14)
        if distance <= 83:
            candidates.append((distance, i, dx, dy, settled))
    return min(candidates, default=None)


def stay(p, j, u, berth, w, warm):
    """Slack braided shrine rope tied under a settled nearby landing."""
    _, i, dx, dy, settled = berth
    sig = 1 if dx > 0 else -1
    base = 1.18 * w * 0.5 * sig
    h = -u * 13
    sag = min(16, abs(dx - base) * 0.39)
    arch = bezier(
        (base, h),
        (base + 0.19 * (dx - base), h - u * sag),
        (dx * 0.85, dy - u * (sag + 4)),
        (dx, dy),
        10,
    )
    g = p.group(f"pier | lashing {j}")
    if settled:
        p.alpha(0.028, g, 0)
        p.alpha(settled - 0.24, g, 1, 0.33)
    else:
        p.alpha(0.052, g, 1)
    shadow = "1a1126" if warm else "03172b"
    timber = "663034" if warm else "24505b"
    light = "e59d55" if warm else "ab8c57"
    with p.place(g=g, z=-7):
        taper(p, arch, [4.57, 3.93], shadow, 0)
        taper(p, [(a, c + 0.38 * u) for a, c in arch], [2.23, 1.82], timber, 1)
        for a, c in arch[1:-1:2]:
            p.line(a - 0.74, c - u * 0.83, a + 0.76, c + u * 1.09, 1.14, light, 2, hd=True)
        p.rect(dx, dy, 5.31, 7.8, shadow, 2)
        p.rect(dx, dy, 1.35, 7.48, light, 3)
        gem(p, dx, dy, 5.02, 3.1, light, 4, hd=True)
    p.stays[j] = (i, g, round(settled, 4))


def tidepool(p, kind, warm, u, d, w, j, b, amplitude):
    """Strata and ribbons of water crossing the base of the foot."""
    from .naruto import reef

    # A floor footing breaks into the sea. The roof returns to the same
    # shape reflected in the underside of the water, with a shorter echo.
    full = kind in ("flight", "split")
    s = (1.02 if full else 0.78 if kind == "key" else 0.59) * amplitude
    if b > 174 and u < 0:
        s *= 0.95
    ink = "160e23" if warm else "041327"
    shadow = "492037" if warm else "0b303c"
    edge = "ba6745" if warm else "296c79"
    lip = "ffd987" if warm else "87ccc5"
    with p.place(0, -u * d, s=s, z=-27):
        if u < 0:
            eave(p, warm, full, j)
        else:
            with mirrored(p, horizontal=j % 5 in (1, 3)):
                reef(p, warm, int(j % 7 in (1, 2, 6)))
            # Short masonry shoulders and a tide mark. Broken brushstrokes
            # run in front of the feet; there is never a screen-wide rail.
            for k, (length, y, h) in enumerate(((63, -1.4, 5.7), (49, 3.4, 4.8), (37.7, 8, 6.4))):
                p.rect(0, y, length, h, ink, 17)
                p.rect(-1.25, y + 0.8, length - 5, h * 0.51, shadow, 18)
                gem(p, -4.5 + k, y + h * 0.5 - 0.41, length - 9, 1.08, edge, 19)
            for side in (-1, 1):
                x = side * 13.9
                p.line(x, 7, x * 0.73, 15.2, 2.6, shadow, 19)
                p.line(x, 8, x * 0.73, 15.6, 0.86, edge, 20)
            p.shape(1888, 0, -5, 153, 32, (lip, 0.24, True), 21, hd=True)
            for k, (x, y, length) in enumerate(
                ((-32, -4, 45), (20, -6, 28), (4, -11, 36), (30, -15, 31), (-19, -16, 27), (7, -22, 17))
            ):
                gem(p, x, y, length, 1.45 if k < 2 else 0.97, (lip, 0.78 - k * 0.095), 22, hd=k > 1)
            if full:
                # Swept ends and a fine streak of reflected daylight.
                for sign in (-1, 1):
                    for k in (0, 1):
                        stem = bezier(
                            (sign * 15, 10),
                            (sign * 25, 4),
                            (sign * 42, 3.2 + k * 2),
                            (sign * (53 - 5 * k), 8.7 + k * 4),
                            8,
                        )
                        taper(
                            p,
                            stem,
                            [1.36 if not k else 0.83, 0.16],
                            edge if not k else lip,
                            23,
                            hd=k == 1,
                        )
    if full:
        # Darken and taper the back end *inside* the stationary casing.
        # Keep every collision edge represented all the way to the heel.
        with p.place(z=75):
            h = max(10, d - 11)
            mist(p, 0, -u * (11 + h / 2), w * 1.05, u * h, (ink, 0.82), 1)
            for sign in (-1, 1):
                x = sign * (w * 0.5 + 1.56)
                p.line(x, -u * 15, x, -u * (d + 2), 3.73, ink, 2)
                p.line(x, -u * 15, x, -u * (d + 2), 1.08, edge, 3)
                p.line(x, -u * (d - 3), x * 1.93, -u * (d + 4), 3.1, shadow, 4)
            for pct in (0.43, 0.84):
                p.rect(0, -u * (11 + h * pct), w + 5.92, 5.47, ink, 4)
                p.rect(0, -u * (10 + h * pct), w + 5.62, 1.61, edge, 5)
                gem(p, 0, -u * (10 + h * pct), w * 0.63, 1.29, lip, 6, hd=True)


def pier(p, j, gate, x, stud, w, b, shift, extra):
    u = gate.u
    warm = 16.4 < b < 26.8 or 111.5 < b < 128 or 145 < b < 159 or b > 170
    phase = gate.kind
    strong = phase in ("split", "flight")
    if not hasattr(p, "stays"):
        p.stays = {}
        p.piers = {}
    berth = landing(p, x, b, stud, u, shift)
    if berth:
        stay(p, j, u, berth, w, warm)
    d = (41.5 if strong else 32.5 if phase == "key" else 25.5) + max(0, extra - 11) * 0.76
    first = len(p.ob)
    tidepool(p, phase, warm, u, d, w, j, b, 0.9 if berth and not strong else 1)
    sleeve(p, j, gate, w, u, stud, d, warm)
    splash(p, gate, j, w, u, d, b)
    p.piers[j] = (first, len(p.ob), round(stud - u * d, 3))


def eave(p, warm, full, j):
    """Curved slate lintel. Its concave edge faces into the water, so even
    the highest keys have a visible structural origin inside the frame."""
    ink = "170f20" if warm else "041123"
    tile = "37182b" if warm else "0d263a"
    post = "813336" if warm else "154450"
    light = "f1994c" if warm else "79b0a1"
    gold = "ffca74" if warm else "bf8146"
    for sign in (-1, 1):
        with mirrored(p, horizontal=sign < 0):
            x = 63 if full else 55
            wing = bezier((-1, 7), (21, 3), (x - 17, 4), (x, 16), 11)
            edge = bezier((-1, 16), (22, 14), (x - 19, 15), (x, 16), 11)
            poly(p, [*wing, *edge[-2::-1]], ink, 0)
            taper(p, wing, [3.54, 0.68], post, 1)
            taper(p, [(x, y + 1.4) for x, y in wing], [1.33, 0.4], light, 2)
            taper(p, edge, [2.44, 1.18], ink, 3)
            p.rect(15.1, -1.22, 30.4, 10, tile, 1)
            p.rect(15.5, 0.7, 31.2, 4.34, post, 2)
            p.rect(17.68, -4, 35.67, 1.82, ink, 3)
            p.rect(22.47, -2.83, 24.75, 1.02, gold, 4)
            p.rect(26, -2.74, 6.3, 12.07, ink, 5)
            p.rect(26, -2.74, 4.12, 11.5, tile, 6)
            p.line(16.8, -14.74, 25.38, -6.07, 4.2, ink, 3)
            p.line(17, -14.8, 24.8, -7, 1.1, light, 4)
            # Breaking roof tiles and side-facing cut of gold.
            for k in (4, 6, 8):
                a, b = wing[k]
                c, d = edge[k]
                p.line(a, b + 1.76, c, min(d, b + 9), 1.26, tile, 4, hd=True)
            if full:
                rise = bezier((-0.02, 30), (25, 30), (24, 12), (51, 11), 8)
                poly(p, [*rise, (-0.02, 12)], tile, 1)
                taper(p, rise, [3.1, 0.66], ink, 2)
                taper(p, [(x, y - 0.94) for x, y in rise], [1.31, 0.25], post, 3)
                p.rect(8.9, 30.24, 17.97, 4.74, ink, 5)
                p.rect(6, 29.7, 12.22, 1.3, gold, 6)
            elif (j % 2 == 1) == (sign > 0):
                p.line(39, 7, 39, -5.5, 1.59, ink, 6)
                p.rect(39, -6.6, 7.43, 3.23, ink, 7)
                gem(p, 39, -9.24, 5.43, 6.15, gold, 7)
                p.line(39, -11, 39, -16, 1.05, post, 7, hd=True)
    p.shape(1888, 0, 2, 99, 28, (light, 0.17, True), 8, hd=True)


def sleeve(p, j, gate, w, u, stud, d, warm):
    """Paint a dusk reflection inside the heel so the extending ends are
    still solid but visibly disappear into their masonry instead of through it."""
    q = p.builtins[j]
    _, h = shape_size(q)
    travel = abs(p.builtins[gate.move][29])
    depth = max(0, travel + (stud - q[3]) * u + h * 0.5)
    full = gate.kind in ("split", "flight")
    ink = "160e23" if warm else "031428"
    shadow = "442036" if warm else "0b2537"
    edge = "e0894e" if warm else "619995"
    # A cap cannot extend onto the working side of the mouth.
    with p.place(z=58):
        if full and depth > d:
            # The same dark glass covers the back of a caught blade at
            # both extremes. End faces vanish inside broken water light.
            y = -u * (d + depth) * 0.5
            p.rect(0, y, w + 0.6, depth - d + 2, (ink, 0.91), 0)
            mist(p, 0, y, w + 0.57, u * (depth - d + 1), (shadow, 0.83), 1)
            for v in (-1, 1):
                p.line(v * w * 0.47, -u * d, v * w * 0.47, -u * depth, 0.89, (edge, 0.22), 1)
            for i in range(5):
                t = d + 2 + i * 4
                if t > depth:
                    break
                gem(
                    p,
                    (-1 if i % 2 else 1) * (3.31 + i * 0.95),
                    -u * t,
                    w * (1.58 - i * 0.18),
                    1.94 - i * 0.18,
                    (edge, 0.78 - 0.104 * i),
                    4,
                    hd=i > 1,
                )
        if full or gate.kind == "key":
            z = max(17, min(d + 8, depth * 0.83))
            with p.place(z=4):
                p.rect(0, -u * (z - 1.47), w + 4.69, 6.87, ink)
                p.rect(0, -u * z, w + 3.91, 1.49, edge, 2)
                p.rect(0, -u * (z - 3.4), w - 1.28, 2.42, shadow, 2)
    p.burials = getattr(p, "burials", {})
    p.burials[j] = (round(depth, 3), round(d, 3))


def splash(p, gate, j, w, u, d, b):
    """The same pulse that brightens the heading finds the still water
    beneath it. Sliding either way leaves a pair of broken brush arcs."""
    full = gate.kind in ("split", "flight")
    color = gate.channel
    warm = 16.4 < b < 26.8 or 111.5 < b < 128 or 145 < b < 159 or b > 170
    light = "f4a668" if warm else "85cfcc"
    dark = "72302d" if warm else "0c4757"
    ink = "271125" if warm else "041326"
    if u < 0:
        # Tiled roofs pick up a warm echo underneath their eaves.
        with p.place(0, d, z=61):
            for sign in (-1, 1):
                a = sign * w * 0.39
                p.line(a, -5, sign * (w * 0.5 + 4), -2, 1.26, color, 0)
                p.rect(sign * (w * 0.5 + 4.3), -3.1, 1.49, 4.1, light, 1)
        return
    span = 58 if full else 37 if gate.kind == "key" else 29
    v = gate.kind == "touch"
    with p.place(0, -d - 3, z=59):
        # Drape a sheet of ink across the post exactly at the waterline.
        # It covers only the sleeve behind the moving face.
        for s in (-1, 1):
            with mirrored(p, horizontal=s < 0):
                h = span * (1.08 if (j % 3 == 0) == (s < 0) else 0.94)
                wake = bezier((-1, 1), (h * 0.27, 3.65), (h * 0.54, -9.2), (h, 3.8), 9)
                taper(p, wake, [9, 8.49, 7.6, 6.72, 5.92, 4.6, 3.3, 2.18, 1.26, 0.16], ink, 0)
                taper(p, wake, [4.8, 0.16], dark, 1)
                taper(p, [(x, y + 1.92) for x, y in wake], [1.12, 0.21], light, 2)
                taper(p, [(x, y - 0.4) for x, y in wake], [1.58, 0.25], color, 3)
                pts = bezier((w * 0.18, 3), (h * 0.34, 5), (h * 0.46, 11), (h * 0.63, 9.13), 7)
                taper(p, pts, [3.84, 0.2], color, 2, hd=v)
                for i in range(2 if v else 4):
                    gem(
                        p,
                        h * (0.22 + i * 0.118),
                        -5 - i * 3 - s,
                        h * 0.5 - i * 2,
                        1.16,
                        (light, 0.76 - i * 0.13),
                        4,
                        hd=i > 1,
                    )
        p.shape(1888, 0, 0, 2.82 * span, 25, color, 5, hd=True)
        if full:
            gem(p, 0, -15.3, 1.34 * span, 1.58, (light, 0.58), 4)
            p.shape(1888, -12, -6, 1.8 * span, 14, (light, 0.23, True), 6, hd=True)
