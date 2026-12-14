"""Gilt joinery for runnable ledges and floating landing islands.

The top edge is always the literal collision line. All the carving, including
the spray and the passing light, lives in the volume below that line. Ceilings
are cut from the other side. The backing pattern varies by story chamber.
"""

from vectors import gem

from .atelier import mist, streak
from .pier import biome

JET = "04101e"
BRONZE = "a46137"
IVORY = "ffedb8"
# Enamel, light picked up on the plane under the lip, foil, lower ledge.
GLAZE = {
    "opening": ("07353a", "24a6a4", "f5bd62", "4e2222"),
    "harbor": ("063844", "2abca8", "ffbd64", "733024"),
    "koi": ("142846", "6f80b8", "ffbb72", "71324a"),
    "dive": ("062c42", "23c3c7", "94efd4", "114055"),
    "memory": ("1d1634", "805578", "ffc55b", "832632"),
    "manta": ("063837", "27be9f", "ffd276", "802c22"),
    "glass": ("0b2547", "45d8ff", "aefff0", "154476"),
    "furnace": ("28162a", "b0474a", "ffb14c", "9c261e"),
    "whale": ("0a2b49", "3876bf", "89eff9", "233577"),
    "bay": ("0d383e", "29bb96", "ffc467", "7d3027"),
    "ship": ("152534", "26837e", "ffcf6e", "6f2324"),
}


def waves(p, w, s, d, field, gold, shift, cool):
    """A broken bank of seigaiha, the overlapping waves on an obi."""
    r = min(d * 0.544, w * 0.18, 15)
    line = min(1.16, r * 0.129)
    space = min(0.43 * w, 4.7 * r)
    shift = min(max(shift, space - w * 0.49), w * 0.49 - space)
    y = -s * (d * 0.58)

    # Each closer wave covers its neighbor's hollow, so the arcs meet.
    def fan(x, a, color, layer, count):
        for j in range(count):
            rr = r * a * (1 - j / (count + 0.19))
            for t in (0, 1):
                size = rr - t * line
                if size > 0.35:
                    p.oval(
                        x + shift,
                        y,
                        2.53 * size,
                        1.30 * size,
                        field if t else color,
                        layer + j * 2 + t,
                        hd=bool(j),
                    )

    full = space / r
    if full >= 4.0:
        for j in (-1, 1):
            fan(j * 3.16 * r, 0.57, BRONZE if not cool else "3c959a", 3, 2)
    if full >= 2.74:
        for j in (-1, 1):
            fan(j * 1.72 * r, 0.79, p.lights["leaf"] if not cool else "61c4bc", 7, 2)
    fan(0, 1.0, gold, 11, 3)
    # Trim lower halves inside the casing. An open, stepped shadow remains.
    p.rect(shift, y - s * d * 0.179, 2 * space + 1, 0.365 * d, field, 17)
    p.rect(shift, y, 2 * space, line, gold, 18)
    for k in (-1, 1):
        cap = (space + min(0.46 * w - abs(shift), space + r * 1.32)) * 0.5
        gem(p, shift + k * cap, y, max(1.8, (cap - space) * 4 + 2), 1.23, gold, 18, hd=True)
    gem(p, shift, y - s * d * 0.124, min(w * 0.64, r * 4.41), 0.16 * d, p.lights["lacquer"], 18)
    gem(p, shift, y - s * d * 0.124, r * 1.98, 0.09 * d, gold, 19, hd=True)


def kikko(p, w, s, d, shade, gold, cold):
    """Half a chain of tortoiseshells along the keel, broken by a long cut."""
    h = min(d * 0.24, w * 0.08)
    z = d * -s * 0.51
    for u in (-1, 1):
        x = u * (w * 0.5 - h * 2.64)
        gem(p, x, z, h * 3.16, h * 1.89, gold, 6)
        gem(p, x, z, h * 2.45, h * 1.37, shade, 7)
        gem(p, x, z, h * 1.29, h * 0.64, cold, 8, hd=True)
        if w > h * 14:
            gem(p, x - u * h * 1.85, z, h * 2.22, h * 1.46, gold, 9, hd=True)
            gem(p, x - u * h * 1.85, z, h * 1.56, h * 1.04, shade, 10, hd=True)
    gem(p, 0, z, max(w - 9.69 * h, 2), 1.28, gold, 11, hd=True)


def cleat(p, w, s, d, field, gold, short=False):
    """Bent corner armor, brass on the outside and a hot central fold."""
    v = min(d * 0.40, w * 0.10, 10.25)
    for side in (-1, 1):
        x = side * (0.5 * w - 0.74)
        y = -s * min(3.46, d * 0.24)
        for n, col in enumerate((JET, gold, BRONZE, field)):
            a = v * (1.16 - 0.21 * n)
            p.shape(693, x - side * a * 0.5, y - s * a * 0.5, side * a, -s * a, col, 19 + n, hd=n > 1)
        p.rect(x, -s * d * 0.5, 1.45, d - 0.52, BRONZE, 23)
        p.rect(x, -s * d * 0.29, 0.74, d * 0.48, IVORY, 24, hd=True)
        if d >= 17 and not short:
            p.rect(x - side * 0.57 * v, -s * 0.87 * d, v * 1.23, 1.53, gold, 23, hd=True)
            p.dot(x - side * v * 0.28, y - s * v * 0.32, min(2.7, v * 0.36), gold, 24, hd=True)


def edge(p, w, s, d, y, b, light, glint):
    """A cyan/violet edge is the single constant across every material."""
    t = min(3.37, d * 0.21)
    col = p.lights["jade"] if s > 0 else "905fbe"
    ice = "ccfff0" if s > 0 else "f6daff"
    pulse = p.lights["crest"] if s > 0 else "d5aff6"
    if s < 0 and (65 < b < 72.7 or 145 < b < 152.7):
        col, ice, pulse = "664887", "d1b4ed", "be87d9"
    p.rect(0, y - s * t * 1.08, w, 0.93, JET, 25)
    p.rect(0, y - s * t * 0.5, w, t, col, 26)
    p.rect(0, y - s * t * 0.246, w, t * 0.493, ice, 27)
    gem(p, 0, y - s * t * 0.52, w * 0.91, t * 0.80, pulse, 28, hd=True)
    if light:
        p.rect(
            0, y - s * t * 0.46, w - 0.36, 0.61, p.lights["cold"] if s > 0 else "f0d8ff", 29, hd=True
        )
        p.glow(0, y, w * 1.28, 19.5, "44e9cc" if s > 0 else "b392ff", 29, 0.41, hd=True)
    # A short running highlight arrives just before the jump. Travel only
    # inside the painted portion, including on moving platforms.
    if glint and 1.5 < b < 184.1:
        g = p.group()
        a = min(0.344 * w, 67)
        start = b - 1.16
        p.alpha(max(0.03, start - 5.5), g, 0)
        p.alpha(start, g, 0.98, 0.26)
        p.move(start, g, 2 * a, 0, 1.23, ease=1)
        p.alpha(start + 0.94, g, 0, 0.3)
        with p.place(x=-a, y=y - s * t * 0.43, g=g, hd=True):
            gem(p, 0, 0, min(37, 0.28 * w), 2.38, "fffddc", 30)
            p.glow(0, 0, 39, 12, "e8ffc9", 31, 0.74)


def etched(p, w, d, s, b, kind, field, gold, shine, both):
    """Engrave the current landmark into one or two matching slabs.

    The art lives between the collision traces. A double-facing beam has
    a much smaller field. Give only the middle one a flat braid there.
    """
    from canvas import mix

    from .enamel import inlay

    if not hasattr(p, "inlays"):
        p.inlays = []
    if w < 112 or d < 15:
        return False
    motif = {
        "opening": "harbor",
        "harbor": "harbor",
        "koi": "twin",
        "dive": "twin",
        "memory": "seal",
        "manta": "flight",
        "glass": "twin",
        "furnace": "harbor",
        "whale": "twin",
        "bay": "flight",
        "ship": "flight",
    }[kind]
    if both:
        if kind != "memory" or abs(p.oy - 174) > 7:
            return False
        y, room = -s * d * 0.5, d - 2 * min(3.37, d * 0.21) - 1.9
    else:
        if 85.2 < b < 93.3 or b < 1.2 or s < 0 and kind == "opening":
            return False
        if kind == "memory" and 67.45 < (b - 80 if b > 100 else b) < 72.9:
            return False
        if kind == "glass" and b < 102:
            return False
        y, room = -s * d * 0.474, 0.752 * d - min(3.37, d * 0.21) - 1.42
    spacing = 145 if both else 472 if kind in ("memory", "glass") else 320
    if any(abs(q[0] - p.ox) < spacing for q in p.inlays):
        return False
    size = min(room / 10.9, (w - 18) / 116, 1.61)
    if size < 0.64:
        return False
    lo = len(p.ob)
    mid = mix(shine, gold, 0.46)
    gleam = mix(gold, "fffadc", 0.67)
    slide = 0 if both else min((w - size * 116) * 0.22, 23) * (1 if int(b) % 2 else -1)
    if motif == "flight":
        slide = min(w * 0.5 - 21 * size - 10, slide + 17 * size)
    if both:
        for side in (-1, 1):
            x = side * (0.5 * w - 12)
            gem(p, x, y, 9.4, 5.42, gold, 6)
            gem(p, x, y, 6.91, 3.32, field, 7)
            streak(p, x - side * 6, y, side * size * 53, y, 0.9, mid, 6, hd=True)
    offset_left = p.ox
    with p.place(slide, y, s=size, z=5, hd=True):
        inlay(p, motif, gold, field, mid, gleam)
    p.inlays.append((offset_left, p.oy, b, motif, lo, len(p.ob), w, d, s, both))
    return True


def runway(p, w, d, s, b, *, both=False, light=False, simple=False):
    """Two usable faces for short floating ledges. Gold always sits inside."""
    kind = biome(b)
    field, shine, gold, heel = GLAZE[kind]
    cold = kind in ("dive", "whale", "glass")
    y = -s * d
    p.rect(0, y * 0.5, w, d, JET)
    p.rect(0, y * 0.5, w - 1.25, d - 1.5, field, 1)
    mist(p, 0, y * 0.445, w - 2, -s * 0.78 * d, (shine, 0.62), 2, hd=True)
    engraved = etched(p, w, d, s, b, kind, field, gold, shine, both)
    if not both:
        if engraved:
            pass
        elif d >= 15 and w >= 48 and kind not in ("memory", "glass"):
            # Offset foil runs to avoid repeating a centered stamp.
            sign = (-1, 0, 1, 0)[int(b * 0.85) % 4]
            waves(p, w - 2, s, d, field, gold, sign * w * 0.125, cold)
        elif d >= 11.5 and w >= 42:
            kikko(p, w, s, d, field, gold, shine)
        else:
            gem(p, 0, y * 0.59, w * 0.74, min(2.1, d * 0.12), gold, 12)
        p.rect(0, y * 0.88, w - 1, 0.17 * d, heel, 19)
        p.rect(0, y * 0.792, w - 0.62, 1.18, gold, 20)
        p.rect(0, y * 0.954, w * 0.99, 0.86, BRONZE if not cold else shine, 20, hd=True)
        if w >= 44:
            streak(p, -w * 0.45, y * 0.812, w * 0.13, y * 0.812, 1.45, IVORY, 21, hd=True)
    elif not engraved and d >= 12 and w > 35:
        kikko(p, w, s, d, field, gold, shine)
    if w > 26 and d > 9:
        cleat(p, w, s, d, field, gold, both)
    if both:
        edge(p, w, -s, d, y, b, light, False)
    edge(p, w, s, d, 0, b, light, w >= 100 and not simple and kind != "memory")


def scallop(p, w, d, s, b, free):
    """Undulating gold mount beneath a true landing. Stops at the solid's
    rear edge, and is entirely absent where both faces are playable."""
    from vectors import bezier

    from .atelier import path, poly

    kind = biome(b)
    if w < 67 or d < 15.1 or free < 4.75 or kind in ("memory", "glass"):
        return
    field, shine, gold, heel = GLAZE[kind]
    height = min(13.73, 0.528 * d, free - 0.6)
    half = min(w * 0.391, 64.3, 6.7 * height)
    # Carve one familiar scroll into the underside. Its two upper tips
    # tuck under the brass collar instead of crossing the collision edge.
    with p.place(0, -s * (d - 1.12), z=-8):
        for layer, f, paint in ((0, 1, JET), (1, 0.944, gold), (2, 0.825, field)):
            a = half * f
            v = -s * height * f
            first = bezier(
                (-a, -v * 0.17),
                (-a * 0.82, v * 0.68),
                (-a * 0.62, v * 0.426),
                (-a * 0.39, v * 0.565),
                n=6,
            )
            lines = (
                first
                + bezier(first[-1], (-a * 0.194, v * 0.54), (-a * 0.131, v * 0.903), (0, v), n=4)[1:]
            )
            poly(p, lines + [(-x, y) for x, y in reversed(lines[:-1])], paint, layer)
        y = -s * height
        for sign in (-1, 1):
            pts = bezier(
                (0.246 * sign * half, -0.12 * y),
                (0.17 * sign * half, 0.19 * y),
                (0.05 * sign * half, 0.33 * y),
                (0, 0.65 * y),
                n=6,
            )
            path(p, pts, 0.87, shine, 4, hd=True)
        gem(p, 0, y * 0.217, 0.69 * height, 0.78 * height, gold, 5)
        gem(p, 0, y * 0.193, 0.314 * height, 0.54 * height, heel, 6, hd=True)
