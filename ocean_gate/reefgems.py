"""Thin coral outlines over deep garnet glass. One outline per collider."""

from vectors import gem

from .atelier import blade, center, streak

CORE = "250f29"
RUBY = "48132b"
LIT = "ff8059"
RIM = "ff4938"
FIRE = "ffc485"


def facet(p, r, rot, n, base, fill):
    # Each oriented rectangle is tangent to the exact obstacle. Distinct
    # silhouettes use the tightest height that circumscribes the native disk.
    span = 0.829 if n == 4 else 1.156
    t = min(1.65, 0.113 * r)
    for k in range(n):
        a = rot + 180 * k / n
        p.rect(0, 0, 2 * r, span * r, base, 0, a)
        p.rect(0, 0, 2 * (r - t), span * (r - t), fill, 1, a)


def hazard(p, r, b, j, kind, side):
    # Seabed crystals face away from their base. Their central planes are
    # cool/dark, so a dense row never becomes a bright band across the path.
    root = kind in ("crown", "barnacle", "boil")
    s = -1 if side < 0 else 1
    glass = 64 < b < 80 or 96 < b < 112 or 144 < b < 160
    angle = 90 * s + (0 if root else ((j * 7) % 3 - 1) * 12)
    face = angle - 90
    cool = 40 < b < 80 or 128 < b < 160
    fill = CORE if cool else "310f22"
    honey = "ffb470" if not cool else "ff9976"
    if root:
        # Broad, pointed hexagonal tide teeth with a lobed base.
        facet(p, r, face, 3, RIM, fill)
        blade(p, 0, s * r * 0.45, 1.05 * r, 1.2 * r, "f43a34", 2, face)
        blade(p, 0, s * r * 0.29, 0.82 * r, 1.17 * r, "7f162f", 3, face)
        gem(p, 0, s * r * 0.46, 0.125 * r, 0.91 * r, honey, 4, face, hd=True)
        p.rect(0, -s * 0.59 * r, r * 1.51, 0.086 * r, p.lights["embers"], 5, hd=True)
    elif kind in ("pin", "needle") or glass:
        # Two sparks refracted through an elongated double-pointed lens.
        facet(p, r, face, 3, LIT, fill)
        gem(p, 0, 0, 0.99 * r, 2.27 * r, RIM, 2, face)
        gem(p, 0, 0, 0.79 * r, 1.95 * r, RUBY, 3, face)
        gem(p, *center(0.18 * r, angle), 0.14 * r, 1.35 * r, honey, 4, face)
        gem(p, *center(0.67 * r, angle + 58), 0.087 * r, 0.51 * r, "ff6246", 4, face, hd=True)
    elif kind == "ratchet" or b < 10 or (80 < b < 96 and j % 3 == 0):
        # Folded red lotus. Three tips and three exposed deep facets.
        facet(p, r, face, 3, LIT, fill)
        for k in (-1, 0, 1):
            a = angle + k * 120
            gem(p, *center(0.57 * r, a), 1.06 * r, 0.49 * r, "df3036", 2, a)
            streak(p, *center(0.35 * r, a), *center(1.05 * r, a), 0.075 * r, FIRE, 3, hd=True)
        p.dot(0, 0, r * 0.21, FIRE, 3)
    elif kind == "bell" or 27.5 < b < 40 or 128 < b < 144:
        # A stylised red flying fish. The reflected flank always points left.
        facet(p, r, 22.5, 4, RIM, fill)
        gem(p, -0.21 * r, 0, 1.51 * r, 0.81 * r, "b42136", 3, 10)
        blade(p, r * 0.63, 0.064 * r, 0.94 * r, 0.71 * r, "ff5939", 3, 102)
        streak(p, -r * 0.91, -0.12 * r, 0.25 * r, 0.24 * r, 0.11 * r, honey, 4)
        p.dot(-r * 0.50, 0.09 * r, 0.14 * r, FIRE, 5, hd=True)
    else:
        # Glazed coral fragments. Off-center, sloping highlight on the
        # incoming facet, with dark open space on the other side.
        a = face + (23 if j % 2 else -23)
        facet(p, r, a, 3, "ff613b", fill)
        tilt = angle + (32 if j % 2 else -32)
        blade(p, *center(0.22 * r, tilt), r * 1.09, 1.14 * r, "8a1932", 2, tilt - 90)
        gem(p, 0, 0, r * 1.86, r * 0.23, RIM, 3, tilt + 41)
        streak(
            p, *center(0.81 * r, tilt + 40), *center(0.51 * r, tilt + 72), r * 0.093, FIRE, 4, hd=True
        )
    if r >= 19:
        p.glow(0, 0, 3.12 * r, 3.12 * r, "e42c28", -1, 0.26, hd=True)


def fang(p, w, h, flip, j):
    # A clean, warm triangular outline, without a secondary hazard shape.
    s = -1 if flip else 1
    a = 180 if flip else 0
    blade(p, 0, 0, w, h, "ff784e", 0, a)
    blade(p, 0, -s * h * 0.036, 0.92 * w, 0.895 * h, "ff352b", 1, a)
    blade(p, 0, -s * h * 0.057, 0.78 * w, 0.767 * h, "350d22", 2, a)
    p.rect(0, -s * h * 0.461, 0.93 * w, 0.088 * h, "ee412a", 3)
    streak(p, -w * 0.415, -s * h * 0.387, -w * 0.03, s * h * 0.42, 0.068 * w, "ffd982", 4, hd=True)
    if w > 20:
        p.glow(0, -s * h * 0.06, w * 1.43, h * 1.48, "fc3522", -1, 0.26, hd=True)


def pane(p, w, h, u, code, flight, b):
    # Tall door leaves have a transparent center. The coral/brass edge
    # and the crosspiece move as one with each actual jaw. No fixed shaft.
    base = "302235" if code else "083542" if flight else "391724"
    warm = "fed287" if code else "66eede" if flight else "ff9250"
    bright = "ffedc1"
    p.rect(0, 0, w, h, (base, 0.89 if code or h <= 88 else 0.53))
    t = u * h * 0.5
    cap = min(24.0, 0.36 * h)
    for s in (-1, 1):
        x = s * (w / 2 - 1.22)
        p.rect(x, 0, 2.1, h, "102039", 1)
        p.rect(x, 0, 1.16, h, warm, 2)
        if h >= 72 and not code:
            streak(p, x, t, x, -t, w * 0.15, warm, 3, hd=True)
    p.rect(0, -t + 1.2 * u, w, 2.4, base, 2)
    p.rect(0, -t + 2.63 * u, w, 1.19, warm, 3)
    p.rect(0, t - cap * 0.5 * u, w, cap, base, 4)
    p.rect(0, t - cap * u + 1.14 * u, w, 1.45, warm, 5)
    p.rect(0, t - 1.13 * u, w, 2.26, warm, 6)
    y = t - cap * u * 0.5
    # Folded arrowhead points toward the rail on release.
    blade(p, 0, y, w * 0.56, 0.39 * cap, bright, 7, 180 if u == 1 else 0)
    blade(p, 0, y + u * 0.115 * cap, w * 0.52, 0.36 * cap, base, 8, 180 if u == 1 else 0)
    if code:
        gem(p, 0, 0, w * 0.46, min(20, 0.29 * h), warm, 7)
        gem(p, 0, 0, w * 0.27, min(16, 0.21 * h), base, 8, hd=True)
    else:
        gem(p, 0, -t + u * cap * 0.78, w * 0.29, cap * 0.82, warm, 9, hd=True)
        p.glow(0, y, w * 1.25, cap * 1.36, warm, 9, 0.33, hd=True)
