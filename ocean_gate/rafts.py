"""Openwork islands of dark jade and gilt. The ink is intermittent, the surface continuous.

All of the cutouts are optical. Nothing is allowed to extend the floor. A
low-valued trace still crosses the translucent glass between the lit strokes,
and the two ends of *each* real landing have visible corners. The glass
borrows light from the same color score that paints the water above it.
"""

from math import floor

from vectors import gem, tri

from .atelier import mist, streak
from .kirizuma import bridge
from .lacquer import GLAZE, IVORY, JET, biome


def sun(p):
    """A quiet version of the sky, refracted in the lip and each door."""
    from canvas import mix

    from .palette import PLAN

    for key, src, ground, lift in (
        ("tide reflection", 3, "0b3450", 0.63),
        ("wax", 1, "1c4670", 0.63),
        ("metal", 7, "ffe2a4", 0.49),
    ):

        def color(line, src=src, ground=ground, lift=lift):
            return mix(ground, line.split()[src], lift)

        channel = p.locked(key, color(PLAN[0][1]))
        prev = 0
        for b, line in PLAN[1:]:
            length = min(
                b - prev, 0.45 if b in (48, 96, 104, 112, 128, 144, 160) else 1.86 if b < 160 else 3.52
            )
            p.tint(b - length, channel, color(line), length)
            prev = b


def trace(p, w, s, b, thick=1.34):
    # Even a fully transparent joint has a physical upper *and* lower edge
    # when it can be used by either member of a dual.
    c = p.lights["jade"] if s > 0 else "513c76"
    if s < 0 and (65 < b < 73.1 or 146 < b < 153.1):
        c = "50396c"
    p.rect(0, -s * thick / 2, w, thick, c, 23)
    if 26 < b < 65 or 81 < b < 146 or b > 151:
        p.shape(1888, 0, 0, w * 1.54, 38, ("020924", 0.76), -99 - p.z, hd=True)


def rim(p, w, s, b, *, depth=2.75, part=0, run=True):
    """Asymmetric side light falls into a taper. No bar crossing the full scene."""
    sea = p.lights["tide reflection"]
    pearl = p.lights["crest"] if s > 0 else "bf93ec"
    ice = p.lights["cold"] if s > 0 else "f3d2ff"
    wash = "50dfc7" if s > 0 else "9364c9"
    margin = min(4.3, 0.07 * w)
    face = 0.74 if part % 3 == 1 else 0.63
    side = 1 if part % 2 else -1
    center = (w * (1 - face) * 0.5 - margin) * side
    p.rect(0, -s * (depth * 0.56 + 0.36), w, depth * 0.98, JET, 22)
    p.rect(0, -s * depth * 0.47, w - 0.46, depth * 0.88, ("399e9b" if s > 0 else "9067aa"), 24)
    gem(p, side * w * 0.023, -s * depth * 0.53, w * 0.948, depth * 0.88, sea, 25, hd=True)
    gem(p, center, -s * depth * 0.47, face * w, depth * 0.89, pearl, 26)
    streak(
        p,
        center - side * face * w * 0.48,
        -s * 0.46,
        center + side * face * w * 0.43,
        -s * 0.46,
        0.92,
        ice,
        27,
    )
    if w > 43:
        p.shape(1888, center, 0, w * 0.94, 12, (wash, 0.34, True), 28, hd=True)
        for sign in (-1, 1):
            # Tiny pins identify true ends, no new notches in the runway.
            x = sign * 0.49 * w
            p.rect(x - sign * 0.94, -s * 0.72, 2.74, 1.39, IVORY, 27)
    if w < 75 or not run or not 1.53 < b < 184.12:
        return
    # The crest goes under a passing shaft of light rather than pulsing
    # the entire platform. It stays within its parent moving group.
    take = b - 1.0
    g = p.group()
    a = min(0.323 * w, 59)
    p.alpha(max(0.03, take - 5.5), g, 0)
    p.alpha(take, g, 0.86, 0.31)
    p.move(take, g, 2 * a, 0, 1.28, ease=1)
    p.alpha(take + 0.89, g, 0, 0.39)
    with p.place(x=-a, y=-s * 1.13, g=g, hd=True):
        gem(p, 0, 0, min(28, 0.251 * w), 2.3, "fff5cd", 30)
        p.glow(0, 0, 42, 13, "ffd898", 31, 0.52)


def in_chamber(b):
    return 68.10 < b < 72.85 or 148.28 < b < 152.49


def corridor(p, w, d, s, b):
    from .marquetry import relief

    late = b > 120
    colnum = round((b - (148.73 if late else 68.94)) / (0.83 if late else 1.555))
    column = ([2, 0, 1, 2, 0] if late else [0, 1, 2])[colnum]
    row = round((p.oy - s * 0.5 * d - (139 if late else 79)) / 87)
    assert row in range(3)
    field = ("092638", "1a1b3c", "162438")[row] if not late else ("162440", "3b1c36", "2a2247")[row]
    gold = ("64c4c3", "c39575", "98a1d4")[row] if not late else ("c98163", "e6a75f", "faab84")[row]
    # Trace the real playable slab faintly, then paint three distinct narrow
    # islands. Never let the masonry in one row line up like a second gate.
    trace(p, w, s, b)
    with p.place(y=-s * d):
        trace(p, w, -s, b)
    k = (3 * row + colnum + late) % 5
    a = w * (0.635, 0.746, 0.689, 0.79, 0.64)[k]
    center = w * (-0.09, 0.066, -0.034, 0.045, 0.114)[k]
    with p.place(center, -s * d * 0.5):
        for level, off, col in ((1, 0, JET), (2, 1.07, field)):
            cut = 10 - off
            mid = a * 0.5 - 2 * cut - off
            depth = 0.5 * d - off
            p.rect(0, 0, 2 * mid, 2 * depth, col, level)
            for sign in (-1, 1):
                gem(p, sign * mid, 0, 4 * cut, 2 * depth, col, level)
        # The engraved horizon continues on the next patch of enamel.
        with p.place(s=(a - 18) / 204, z=4, hd=True):
            relief(p, row, column, late)
        for u in (-1, 1):
            offset = u * a * (0.10 if k % 2 else -0.12)
            with p.place(offset, u * d * 0.5):
                rim(p, a * (0.47 + 0.057 * ((k + u) % 3)), u, b, depth=1.71, part=k, run=False)
            gem(p, u * (a * 0.5 - 11), 0, 12, 2.12, gold, 14, hd=True)
    p.panels = getattr(p, "panels", [])
    p.panels.append((round(b, 3), row, colnum, a, w))


def skiff(p, a, d, s, b, kind, seed, both):
    """Short enamel insets. The two light strokes meet only at a real edge."""
    field, lit, gold, heel = GLAZE[kind]
    d = min(d, 26.5)
    z = -s * d
    if both:
        p.rect(0, z * 0.5, a - 2, d, JET, 1)
        p.rect(0, z * 0.5, a - 4, d * 0.7, field, 2)
        gem(p, 0, z * 0.5, a * 0.756, d * 0.51, heel, 3)
        with p.place(y=z):
            rim(p, a * 0.89, -s, b, depth=1.82, part=seed, run=False)
    elif a > 57:
        # Two long tapered planes and an inlaid border. No repeated
        # individual scales along a platform.
        p.shape(3628, 0, z * 0.56, a, 0.88 * z, JET, 1)
        p.shape(3628, 0, z * 0.50, a * 0.94, 0.79 * z, heel, 2)
        p.shape(3628, 0, z * 0.44, a * 0.936, 0.70 * z, field, 3)
        p.rect(0, z * 0.136, a, d * 0.238, field, 3)
        for k in (-1, 1):
            streak(p, k * a * 0.462, z * 0.22, k * a * 0.045, z * 0.798, 1.35, gold, 4)
        if kind in ("koi", "glass", "whale", "dive"):
            for k in (-1, 1):
                p.oval(k * a * 0.084, z * 0.405, a * 0.202, d * 0.12, lit, 5, 14 * s * k)
            gem(p, 0, z * 0.482, d * 0.29, d * 0.45, gold, 6)
        elif kind in ("furnace", "bay", "ship"):
            p.rect(0, z * 0.29, a * 0.772, 1.39, gold, 5)
            gem(p, 0, z * 0.61, a * 0.16, d * 0.325, gold, 5)
            gem(p, 0, z * 0.61, a * 0.094, d * 0.217, heel, 6)
        else:
            # One crest reflected in a smaller gold crest.
            for k in (-1, 1):
                p.oval(k * d * 0.284, z * 0.525, d * 0.611, d * 0.49, gold, 5)
                p.oval(k * d * 0.284, z * 0.54, d * 0.51, d * 0.388, field, 6)
            p.rect(0, z * 0.595, min(a * 0.6, d * 1.21), d * 0.191, field, 7)
            gem(p, 0, z * 0.555, min(a * 0.54, d * 1.11), 1.23, gold, 8)
    else:
        p.rect(0, z * 0.139, a, d * 0.27, JET, 1)
        p.rect(0, z * 0.18, a * 0.879, d * 0.223, field, 2)
        p.shape(3628, 0, z * 0.448, a * 0.855, z * 0.62, JET, 2)
        p.shape(3628, 0, z * 0.39, a * 0.72, z * 0.472, heel, 3)
        gem(p, 0, z * 0.352, a * 0.698, 1.71, gold, 5)
    rim(p, a, s, b, depth=min(2.73, d * 0.17), part=seed, run=False)


def raft(p, w, d, s, b, *, both=False, simple=False, ground=False):
    """Fit the face and bevels inside the exact physical slab."""
    kind = biome(b)
    if both and in_chamber(b) and 220 < w < 235 and 15 < d < 17:
        corridor(p, w, d, s, b)
        return
    field, lit, gold, heel = GLAZE[kind]
    seed = floor(b * 12.32 + p.oy * 0.17) + int(s < 0) * 3
    shade = p.lights["wax"]
    tall = w >= 98 and d >= 14
    trace(p, w, s, b)
    # Lightly mark the two physical ends even on the quiet submerged pieces.
    if both:
        with p.place(y=-s * d):
            trace(p, w, -s, b)
    values = (0.21, 0.135, 0.06, 0.18, 0.12, 0.185)
    left, right = (w * values[(seed + i) % 6] for i in (0, 3))
    if in_chamber(b):
        left += 0.02 * w
        right += 0.045 * w
    if not tall:
        left = right = min(1.26, w * 0.051)
    if w > 84:
        for u in (-1, 1):
            depth = min(d * 0.48, 6.91)
            if not ground:
                x = u * (w * 0.5 - 1.22)
                p.rect(x, -s * depth * 0.43, 1.23, depth * 0.84, shade, 5)
                p.rect(x - u * 1.62, -s * 0.76, 4.94, 1.51, "91d9ce" if s > 0 else "bd9cdc", 26)
            if both:
                p.rect(u * (w * 0.5 - 2.63), -s * (d - 0.71), 4.23, 1.4, "7e82ad", 26)
    a = min(w - left - right, 159.5)
    center = (left - right) * 0.5
    new_d = min(d, 28.9)
    if tall and not both and not ground and not simple:
        # A broken tide-line of varying heights, never 2 identical long bars.
        new_d *= (0.81, 0.91, 0.99, 0.83, 0.96)[seed % 5]
    # One engraved anchor in each longer phrase is enough. Keep
    # room for the painted backdrop on smaller and neighbouring pieces.
    detailed = (
        not simple
        and a > 78
        and (b > 80 and b < 93 or seed % 6 == 2 or 15 < b < 21 or 40 > b > 36 or 159 < b < 165)
    )
    with p.place(center, 0):
        if not detailed:
            skiff(p, a, new_d, s, b, kind, seed, both)
        elif both:
            ferry(p, a, d, s, b, field, lit, gold, heel, seed, True)
            with p.place(y=-s * d):
                rim(p, a * 0.86, -s, b, part=seed + 1, run=False)
        else:
            arch = (
                not simple
                and a >= 78
                and min(26, a * 0.23) <= d + 0.01
                and not in_chamber(b)
                and (seed % 5 < 2 or 7 < b < 27 or 111 < b < 129 or 158 < b < 175)
            )
            if arch:
                bridge(p, a, s, b, field, lit, gold)
                p.bridges = getattr(p, "bridges", [])
                p.bridges.append((round(b, 3), round(a, 2), s))
            else:
                single(p, a, new_d, s, b, kind, field, lit, gold, heel, seed, simple)
        rim(p, a, s, b, depth=min(2.82, d * 0.2), part=seed, run=not simple and not in_chamber(b))
    p.islets = getattr(p, "islets", [])
    p.islets.append((round(b, 3), round(w, 2), round(a, 2), kind, ground))


def ferry(p, w, d, s, b, field, lit, gold, heel, seed, both=False):
    """A short enamel setting, widest at the top. Cut corners reveal the water."""
    from .lacquer import etched

    kind = biome(b)

    def step(side, z, col, off):
        tip = w * 0.5 - off
        deep = d - off
        if tip < 0.5 or deep < 1.82:
            return
        cut = 0 if both else min(0.29 * w, (0.78 if (side + seed) % 3 else 1.55) * d)
        start = d * 0.52 if d > 14 else d * 0.28
        p.rect(side * (tip - cut) * 0.5, -s * (deep + off) * 0.5, tip - cut + 0.07, deep - off, col, z)
        if cut > 0.01:
            p.rect(side * (tip - cut * 0.5), -s * (start + off) * 0.5, cut + 0.02, start - off, col, z)
            tri(
                p,
                (side * (tip - cut), -s * start),
                (side * tip, -s * start),
                (side * (tip - cut), -s * deep),
                col,
                z,
                bleed=0.02,
            )

    for side in (-1, 1):
        step(side, 0, JET, 0)
        step(side, 1, field, 1)
    mist(p, 0, -s * d * 0.339, w - 2, -s * d * 0.62, (lit, 0.59), 2, hd=True)
    kept = (
        etched(p, w, d, s, b, kind, field, gold, lit, both)
        if d > 16 and w > 112 and not both
        else False
    )
    if not kept:
        # A stylised roof joint with uneven reflections. No repeating medallion.
        wide = min(w * 0.57, 78)
        shift = 0.077 * w * (1 if seed % 2 else -1)
        y = -s * d * (0.49 if both else 0.574)
        gem(p, shift, y, wide, min(d * 0.19, 3.8), p.lights["metal"], 6)
        gem(p, shift + 0.032 * w, y, wide * 0.62, min(d * 0.13, 1.87), field, 7)
        if w > 50:
            gem(p, -shift * 2, y + s * d * 0.126, wide * 0.42, 0.89, lit, 5)
    low = d - 0.88
    a = w * (0.31 if both else 0.19)
    gem(p, 0, -s * low, a * 2, 1.59, gold, 16)
    if not both:
        for sign in (-1, 1):
            k = min(0.29 * w, (0.78 if (sign + seed) % 3 else 1.55) * d)
            u = sign * (0.5 * w - 1.09)
            streak(p, u, -s * d * 0.462, u - sign * k, -s * low, 1.17, heel, 15)
            streak(
                p,
                u,
                -s * d * 0.462,
                u - sign * k * 0.71,
                -s * (0.711 * low + 0.289 * d * 0.462),
                0.91,
                gold,
                16,
                hd=True,
            )


def single(p, w, d, s, b, kind, field, lit, gold, heel, seed, simple):
    # Use one dominant profile per place, with a second on an off-beat.
    choice = seed % 5
    if kind in ("opening", "harbor", "whale", "bay") and choice == 1:
        choice = 3
    if not (55 <= w <= 160 and 14 <= d <= 29):
        choice = 0
    if (
        47 <= w <= 159.5
        and 14 <= d <= 28.9
        and not simple
        and (seed % 5 in (1, 3) or 4.5 < b < 9.8 or 12 < b < 27 or 94 < b < 108 or 163 < b < 172)
    ):
        from .nishiki import panel

        panel(p, w, d, s, b, seed)
        p.barges = getattr(p, "barges", [])
        p.barges.append((round(b, 3), w, d, s))
    elif (
        w > 79
        and d >= 21.6
        and (kind == "manta" or (kind in ("opening", "harbor", "bay", "ship") and seed % 3 == 0))
    ):
        sanctuary(p, w, d, s, b, field, lit, gold, seed)
    else:
        if choice == 3 or (
            choice == 4 and s > 0 and kind in ("opening", "harbor", "whale", "ship", "bay")
        ):
            from .ukifune import keel as crescent

            crescent(p, w, d, s, JET, field, lit, gold, IVORY)
        elif choice in (1, 2) or (choice == 4 and s < 0):
            from .kasumi import keel

            keel(p, w, d, s, JET, field, lit, gold, IVORY)
        else:
            ferry(p, w, d, s, b, field, lit, gold, heel, seed)
    if not simple and (kind in ("dive", "whale", "manta", "glass") or seed % 3 == 0):
        reflection(p, w, d, s, b, field, lit, seed)
    if w > 50:
        v = 1 if seed % 2 else -1
        gem(p, v * 0.19 * w, -s * 3.37, 0.34 * w, 0.83, p.lights["wax"], 21, hd=True)


def reflection(p, w, d, s, b, field, lit, seed):
    """Local, drifting sun streaks visible only on broad dark islands."""
    from .awash import pool

    first = b - 1.44
    if b <= 1.58 or b >= 182.81 or w < 80 or d < 18:
        return
    g = p.group()
    p.alpha(max(0.025, first - 5), g, 0)
    p.alpha(first, g, 0.86, 0.83)
    p.alpha(first + 1.38, g, 0, 0.76)
    p.move(first, g, w * 0.114, 0, 2.04, ease=1)
    with p.place(-w * 0.057, 0, z=5, g=g, hd=True):
        pool(p, w, d, s, field, lit, "e9e7bc" if b > 145 or b < 32 else "acfff2", seed % 2)


def sanctuary(p, w, d, s, b, field, lit, gold, seed):
    """Overlapping waves and a cut crest, repeated at the release of the sun."""
    from .lacquer import scallop, waves

    depth = d * 0.73
    p.rect(0, -s * depth * 0.5, w, depth, JET)
    p.rect(0, -s * depth * 0.5, w - 1.38, depth - 1.6, field, 1)
    mist(p, 0, -s * depth * 0.414, w - 2, -s * depth * 0.78, (lit, 0.56), 2, hd=True)
    # Water and trim are cut back at each end of the individual block.
    with p.place(z=0):
        waves(p, w - 3, s, depth, field, gold, 0, False)
    scallop(p, w, depth, s, b, d - depth)
    gem(p, 0, -s * (depth - 1.14), w - 0.7, 1.41, gold, 20)
    for sign in (-1, 1):
        a = min(8.74, 0.41 * depth)
        x = sign * (0.5 * w - 0.72)
        for j, color in enumerate((gold, JET, gold)):
            k = a * (1 - 0.31 * j)
            tri(
                p,
                (x, -s * 2.14),
                (x - sign * k, -s * 2.14),
                (x, -s * (k + 2.14)),
                color,
                17 + j,
                bleed=0.024,
                hd=j > 0,
            )
        p.rect(x, -s * 0.4 * depth, 1.2, 0.67 * depth, p.lights["metal"], 20, hd=True)
        streak(
            p, x, -s * (depth - 2.8), x - sign * min(17, w * 0.125), -s * (depth - 1.27), 1.12, gold, 20
        )
