"""Timing language. Touch-activated light circuits, mnemonic cylinders and the wave switches."""

from itertools import pairwise
from math import cos, radians, sin

from canvas import T, rgb
from rails import palettes
from route import X, scene
from vectors import gem, mirrored, ring, tooth


def contact_light(p, x, y, ch, color, w=1.0, h=1.3):
    r, g, b = rgb(color)
    p.obj(
        1006,
        x,
        y,
        {
            11: 1,
            36: 1,
            20: 81,
            51: ch,
            7: r,
            8: g,
            9: b,
            45: T * 0.018,
            46: T * 0.17,
            47: T * 0.54,
            52: 0,
            128: w,
            129: h,
        },
    )


def small_type(p, s, x, y, u, color, z):
    # Small instrumental legend. One coordinate grid keeps the labels legible in LD.
    marks = {
        "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
        "A": [[(0, 0), (2, 6), (4, 0)], [(1, 2), (3, 2)]],
        "P": [[(0, 0), (0, 6), (3.5, 6), (3.5, 3), (0, 3)]],
        "S": [[(3.5, 6), (0, 6), (0, 3), (3.5, 3), (3.5, 0), (0, 0)]],
        "K": [[(0, 0), (0, 6)], [(3.8, 6), (0, 3), (3.8, 0)]],
        "I": [[(1.6, 6), (1.6, 0)], [(0, 6), (3.2, 6)], [(0, 0), (3.2, 0)]],
    }
    for j, l in enumerate(s):
        for line in marks[l]:
            x0 = x + u * (5.7 * (j - (len(s) - 1) * 0.5) - 2)
            for (a, b), (c, d) in pairwise(line):
                p.line(x0 + u * a, y + u * (b - 3), x0 + u * c, y + u * (d - 3), u * 1.115, color, z)


def note(p, x, y, on, z, small=False):
    with p.place(x, y, s=0.72 if small else 1, z=z):
        if on:
            p.dot(0, 0, 19.5, "ffda74", 1)
            p.dot(0, 0, 11.8, "232039", 2)
            p.glow(0, 0, 39, 39, "ffb835", 4, 0.32, hd=True)
        else:
            for a in [-45, 45]:
                p.rect(0, 0, 22, 3.8, "8afaff", 2, a)


def banner(p, box, j):
    n = len(box.notes)
    start = box.reveal
    stop = box.start - 0.18
    g = p.group(f"{box.name} memory")
    y = 279 if not j else -27
    x = X(start) + 91
    p.move(start, g, 0, 0, stop - start + 0.11, lock=True)
    if j:
        lift = p.group()
        p.move(145.47, lift, 0, 43, 0.65, ease=1)
        p.move(147.57, lift, 0, 8, 0.43, ease=1)
    else:
        lift = 0
    p.alpha(start - 4, g, 0)
    p.alpha(start, g, 1, 0.17)
    p.alpha(stop - 0.38, g, 0, 0.36)
    with p.place(x, y, g=[g, lift] if j else g, z=142, layer=37):
        width = 37 * n + 16
        p.rect(0, 0, width + 112, 28, "10162d")
        for side in (-1, 1):
            p.rect(0, side * 14, width + 112, 1.3, "df9961", 1)
            gem(p, side * (width / 2 + 54), 0, 32, 31, "df9961", 2)
            gem(p, side * (width / 2 + 54), 0, 25, 29, "121529", 3)
            gem(p, side * (width / 2 + 54), 0, 11, 16, "fbdb88", 4)
            dx = side * (width / 2 + 22)
            note(p, dx, 6, side < 0, 5, True)
            small_type(p, "TAP" if side < 0 else "SKIP", dx, -6.4, 1.51, "f6f4df", 6)
        p.rect(0, 0, width, 42, "192342", 3)
        for side in (-1, 1):
            p.rect(0, 20 * side, width, 2.1, "ffd889", 4)
        for k, key in enumerate(box.notes):
            dx = 37 * (k - (n - 1) / 2)
            p.dot(dx, 0, 31, "0f0f28", 6)
            ring(p, dx, 0, 16, "85516a", 7, thin=True)
            note(p, dx, 0, key.switch, 9)
            light = p.group()
            p.dot(dx, 0, 32, ("ffec9e", 0.54, True), 15, g=light)
            p.alpha(start - 1, light, 0)
            at = start + 0.14 + 0.375 * k
            p.alpha(at, light, 1, 0.034)
            p.alpha(at + 0.079, light, 0, 0.29)


def lock(p, box, j):
    k = 3 if not j else 7
    sh, d, m, q, br, iv, _co, _hot = palettes[k]
    # Three equal height conduits. No glow distinguishes the answer before the tap.
    l, r = X(box.start), X(box.end)
    for lane, y in enumerate(box.lanes):
        with p.place(l, y, z=-88, layer=32):
            p.rect((r - l) * 0.5, 36, r - l, 72, (sh, 0.59), 1)
            for yy in (7, 60):
                p.rect((r - l) * 0.5, yy, r - l, 1.25, q, 2)
            for t in range(1, round((r - l) / 13)):
                x = t * 13
                p.rect(x, 49, 1.23, 8 if t % 4 else 15, ("ffd281", 0.32), 3, hd=t % 4 != 0)
        for n, key in enumerate(box.notes):
            x = key.x
            g = key.gates[lane]
            with p.place(x, y + 20, z=-31, layer=32):
                p.shape(3629, 0, 0, 51, 45, d)
                p.dot(0, 0, 35, sh, 1)
                ring(p, 0, 0, 17, br, 2)
                p.dot(0, 0, 20, m, 3)
                gem(p, 0, 0, 9, 14, q, 4)
                if lane == key.floor:
                    with p.place(g=key.group):
                        p.glow(0, 0, 85, 76, "ffd78e", 5, 0.52)
                        ring(p, 0, 0, 23, "ffdb91", 5, thin=True)
                        tooth(p, 0, 29, 11, 7, 180, "fff1a1", 6)
            with p.place(key.wall, y + 35.5, g=g, z=17, layer=32):
                p.rect(0, 0, 18, 72, sh, 1)
                p.rect(0, 0, 14, 71, br, 2)
                p.rect(0, 0, 9, 65, d, 3)
                for t in range(-2, 3):
                    p.rect(0, t * 11, 9, 3.7, p.spark[k], 4, 25, hd=t % 2 != 0)
                p.rect(0, -32, 21, 6, sh, 5)
                p.rect(0, -31, 17, 3.6, iv, 6)
                gem(p, 0, 0, 17, 22, sh, 7)
                gem(p, 0, 0, 7, 11, iv, 8)
    # Each correct contact answers with a bright vertical chord and fills the next gauge.
    for nn, key in enumerate(box.notes):
        ch = p.color(m, key=f"reed{j}.{nn}")
        y = box.under(key.answer)
        contact_light(p, key.x + 32, y + 16, ch, "fff4a8")
        p.alpha(key.b + 0.19, key.group, 0, 0.14)
        for lane, yy in enumerate(box.lanes):
            color = ch if lane == key.answer else m
            with p.place(key.x, yy, z=-16, layer=34):
                p.rect(24, 1.8, 47, 3.6, color, 8)
                for dx in [16, 28, 40]:
                    p.rect(dx, 13, 3, 14, color, 9, -23, hd=True)
                p.glow(30, 15, 72, 63, color, 10)

            with p.place(key.x, yy, z=-72, layer=32):
                p.rect(0, 38, 3, 71, ch, 1, hd=True)
                p.dot(0, 58, 6, ch, 2)
    banner(p, box, j)
    from reeds import hall

    hall(p, box, j)


def wave_gates(p, r):
    # Red/blue are player-customizable, so both skids consistently use mint and brass.
    for j, d in enumerate(r.doors):
        k = 5
        sh, base, m, _q, br, iv, _co, _hot = palettes[k]
        ch = p.color("3abfaf", key=f"switch{j}")
        contact_light(p, X(d.front), d.strip, ch, "ffffcb", *d.sensor)
        if j % 2 == 0:
            contact_light(p, X(d.front), d.strip, p.gauge[j // 2], "60fff2", *d.sensor)
        with p.place(d.x, d.base, g=d.group, z=23, layer=33), mirrored(p, vertical=d.side < 0):
            p.rect(0, 96, 28, 192, sh, 1)
            p.rect(0, 94, 22, 187, m, 2)
            p.rect(0, 94, 12, 184, base, 3)
            for i in (-1, 1):
                p.rect(i * 13, 94, 2.6, 189, br, 3)
                p.rect(i * 7, 96, 1.5, 184, ch, 4)
            for u in range(8):
                y = 16 + 21 * u
                for s in [-1, 1]:
                    p.line(s * 9, y, 0, y - 8, 4.2, ch, 5)
            p.rect(0, 184, 32, 14, sh, 6)
            p.rect(0, 189, 33, 5, p.spark[k], 7)
            p.rect(0, 191, 32, 2.6, iv, 8)
            gem(p, 0, 178, 26, 25, br, 8)
            gem(p, 0, 178, 16, 18, sh, 9)
            gem(p, 0, 178, 10, 12, ch, 10)
            p.glow(0, 183, 68, 61, ch, 11)
        with p.place(X(d.front), d.base, z=34, layer=34), mirrored(p, vertical=d.side < 0):
            p.rect(0, 1.3, 83, 6.1, "102137", 1)
            p.rect(0, 1, 79, 4.4, ch, 2)
            p.rect(0, 2.6, 70, 1.7, "fffbd9", 3)
            for s in [-1, 1]:
                p.line(s * 45, 2, s * 36, 11, 3.3, iv, 4)
                p.dot(s * 36, 11, 5.2, ch, 5)
            for i in range(4):
                p.rect(-19 + i * 12, 8, 5, 4.4, ch, 6)
            p.glow(0, 1, 145, 51, "78ffeb", 6, 0.43)
            p.glow(0, 3, 102, 36, ch, 7, hd=True)
        # The angle of the little sails shows where to release the boundary.
        b = (104, 107, 110.375)[j // 2]
        with p.place(X(b) + 17, d.base + 24 * d.side, z=48, layer=36):
            for n in [0, 1]:
                x = n * 9
                tooth(p, x, x * d.side, 9, 9, -45 * d.side if d.side > 0 else -135, p.hit, 3)


def markers(p, r):
    # Unique rose diamond per input. The longer robot holds get a physical time bar.
    touches = {round(b, 4): d for b, d in r.touches}
    for x, y, angle, kind in r.marks:
        b = round(X.beat(x), 4)
        k = scene(b)
        c = p.hit
        sign = 1 if angle >= 0 else -1
        with p.place(x, 353 if y > 360 else y, z=49, layer=35):
            gem(p, 0, 1, 14, 17, "141128", 0)
            gem(p, 0, 1, 10, 13, c, 1)
            gem(p, 0, 1, 5, 7, "fff7bf", 2)
            p.glow(0, 0, 38, 35, "ff972b", 3, 0.26, hd=True)
            if kind in ("long", "short") or b in (36.875, 38, 90, 92, 129.5):
                length = X(b + touches[b]) - x
                p.rect(length * 0.5, 0, length, 2.7, c, 4)
                gem(p, length, 0, 6, 11, "fff4d9", 5)
            if kind in ("ball", "spider"):
                tooth(p, 0, 14 * sign, 8, 6, 0 if sign > 0 else 180, c, 3)
    # Small prismatic windows make the anticipated shaft legible from both sides.
    for b, lo, hi, sign in r.shaft:
        x = X(b)
        g = p.group()
        start, end = lo + 37 * sign, hi - 26 * sign
        k = scene(b)
        with p.place(x, start, z=-26, layer=36):
            n = max(3, round(abs(end - start) / 17))
            p.rect(0, (end - start) / 2, 1.4, abs(end - start), ("ffe5ab", 0.21), 2)
            for j in range(n):
                y = (end - start) * (0.5 + j) / n
                gem(p, 0, y, 4, 7, ("ffda90", 0.61), 3, hd=j % 2 == 0)
                gem(p, 0, y, 8, 13, p.rim[k], 4, g=g)
            p.glow(0, (end - start) / 2, 26, abs(end - start) * 1.8, "8bf5ec", 1, 0.56, g=g)
        p.alpha(b - 3, g, 0)
        p.alpha(b - 0.058, g, 1, 0.061)
        p.alpha(b + 0.043, g, 0, 0.39)
    for b, e, y in [*r.dash, (24.75, 25.305, 110)]:
        dest = y if b != 24.75 else y + 25.6
        a = X(b) + 22
        width = X(e) - a
        p.line(a, y, a + width, dest, 1.5, ("dcffee", 0.53), -10)
        for j in range(max(3, round(width / 23))):
            t = (j + 0.5) / max(3, round(width / 23))
            x = a + width * t
            v = y + (dest - y) * t
            gem(p, x, v, 9, 5, "feebbe" if b != 24.75 else "ffb9f2", -8)
            p.glow(x, v, 27, 21, "ffe87d", -7, 0.35, hd=True)
    for q in r.items:
        if q.i not in [36, 141, 1333, 1330, 84, 1022, 3004, 1704, 1751]:
            continue
        b = X.beat(q.x)
        g = p.group()
        x, y = q.x, q.y
        col = {
            36: "ffd572",
            141: "ef81fc",
            1333: "ff5b47",
            1330: "fbab84",
            84: "58e4ff",
            1022: "88ed38",
            3004: "b572ff",
            1704: "62ff97",
            1751: "ff8fde",
        }[q.i]
        with p.place(x, y, z=-7, layer=36):
            p.glow(0, 0, 81, 81, col, 0, 0.35)
            if q.i in [1330, 3004]:
                s = 1 if q.i == 3004 and not q.d.get(6) else -1
                tooth(p, 0, s * 27, 11, 7, 0 if s > 0 else 180, "25122a", 1)
                tooth(p, 0, s * 27, 8, 5, 0 if s > 0 else 180, "ffebb2", 2)
            for j in range(4):
                x0, y0 = cos(radians(45 + 90 * j)) * 23, sin(radians(45 + 90 * j)) * 23
                gem(p, x0, y0, 4, 6, "fff1cb", 1, 45 + 90 * j, hd=True)
            # A one-shot resonance ring follows the note.
            center = p.group()
            p.dot(0, 0, 1.4, col, 0, g=center)
            ring(p, 0, 0, 18, "ffeccb", 3, g=g, thin=True)
            p.alpha(b - 4, g, 0)
            p.alpha(b - 0.057, g, 0.73, 0.05)
            p.alpha(b + 0.023, g, 0, 0.43)
            p.scale(b - 0.043, g, center, 2.41, 0.57, ease=3)


def make(p, r):
    for j, a in enumerate(r.musicboxes):
        lock(p, a, j)
    wave_gates(p, r)
    markers(p, r)
