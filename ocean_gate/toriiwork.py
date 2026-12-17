"""The last passage changes from wet lacquer to fire, then to moonlit bronze.

The wells are stationary. Every bright flared cap is tied to the original
retracting edge. Depth is measured outwards, away from the flight corridor.
"""

from .inkshore import Brush

# Unlit timber, field, illuminated stile, reflected side, brass, glint
FINISHES = {
    "kelp": ("140e22", "342039", "663448", "9e5653", "d6905d", "ffe4ab"),
    "ember": ("200e20", "521d2b", "973429", "da5932", "efa145", "fff3bc"),
    "glass": ("120f22", "291632", "582442", "99504d", "f6b865", "ffefb9"),
    "shrine": ("150f24", "421629", "8a342e", "c15039", "efa246", "ffe1a6"),
}


FERRULES = {1674: 1734, 1677: 2171, 1679: 1738}


def stiles(p, u, w, length, material, run, gate):
    """A turned sleeve, copper bindings and polished relief at the join."""
    key, base, lit, rim, brass, sun = FINISHES.get(material, FINISHES["shrine"])
    s = Brush(p, -1, -u)
    a = w * 0.5
    run(0, w * 0.81, base, 1)
    run(-a * 0.22, w * 0.46, lit, 2)
    run(-a * 0.49, w * 0.16, rim, 3)
    run(-a * 0.73, 0.82, brass, 4)
    run(a * 0.52, 0.83, key, 4)
    run(a * 0.76, 0.81, brass, 4)
    if not gate:
        # Inner timber visible in the high breakwaters below the landing.
        if w > 26:
            for t in (-1, 1):
                run(0.42 * t * a, 1.61, key, 5)
            run(0, w * 0.27, base, 5)
            s.rect(0, 28.1, w, 7, key, 6)
            s.rect(0, 28.1, w - 3, 4.5, lit, 7)
            s.rect(0, 30, w - 3, 1, brass, 8)
        return

    s.rect(0, 4, w + 3, 8, key, 6)
    s.rect(0, 4, w + 1, 5.4, base, 7)
    s.rect(0, 1.12, w + 2, 1.19, brass, 8)
    s.rect(0, 6.11, w + 1, 0.88, rim, 8)
    s.oval(0, 3.47, 4.02, 4.02, brass, 9)
    s.oval(0.35, 2.95, 2.2, 1.76, sun, 10)
    # A slender vertical print at eye height. Nothing repeats up the whole shaft.
    with p.place(hd=True):
        d = {"kelp": 57, "ember": 66, "glass": 53}.get(material, 62)
        s.cut((0, 8.5), (-a * 0.38, 18), (0, d), base, 5)
        s.cut((0, 8.5), (a * 0.38, 18), (0, d), key, 5)
        s.oval(0, 19, 1.27, 15, brass, 6)
        if material == "kelp":
            s.arc(
                [(-a * 0.24, 28), (-a * 0.40, 39), (-a * 0.21, 47), (a * 0.12, 56), (0, 63)],
                [0.32, 0.84, 1.17, 0.89, 0.21],
                brass,
                7,
            )
            s.oval(-a * 0.27, 42, 1.97, 8.42, rim, 7, -16)
        elif material == "ember":
            s.oval(0, 41, w * 0.35, w * 0.35, base, 6)
            s.oval(0, 41, w * 0.25, w * 0.25, brass, 7)
            s.rect(0, 42, w * 0.38, 1.31, base, 8)
            s.rect(1.2, 44.13, w * 0.23, 0.72, brass, 8)
        else:
            for k in (-1, 1):
                s.arc(
                    [(k * 0.41 * a, 27), (k * 0.35 * a, 32), (k * 0.17 * a, 37), (0, 52)],
                    [0.35, 1.23, 1.04, 0.41],
                    brass,
                    7,
                )
        # A distant band of black and gold at the upper mortise.
        for d in (87.8, 92.2):
            s.rect(0, d, w + 0.85, 3.12, key, 6)
            s.rect(0, d - 0.36, w, 0.87, brass, 7)


def roof(p, u, w, material, gate, mark, *, joint=False):
    """The outer tips curl up away from the measured opening."""
    from .points import Tooth
    from .wakes import Ink

    ink, base, _lit, rim, brass, sun = FINISHES[material]
    s = Brush(p, 1, -u)
    k = w / 18
    a = w * 0.5
    depth = (20 if material == "glass" else 17.5 if material == "kelp" else 15.5) * k
    s.rect(0, depth * 0.49, w, depth * 0.98, ink, 1)
    s.rect(0, depth * 0.58, w - 2.6, depth * 0.70, base, 2)
    s.rect(0, depth * 0.54, w - 5.3, depth * 0.69, ink, 3)
    if joint:
        # A flush bronze shoe fits the adjacent lantern without crossing it.
        s.rect(0, depth * 0.79, w - 2, 1.94, brass, 8)
        for sign in (-1, 1):
            s.cut(
                (0, depth * 0.3), (sign * a * 0.7, depth * 0.56), (sign * a * 0.7, depth * 0.69), rim, 8
            )
        s.rect(0, 1.41, w * 0.94, 2.82, sun, 11)
        s.rect(0, 1.12, w * 0.71, 1.83, gate.channel, 12)
        return
    for v in (-1, 1):
        d = a * v
        s.rect(d * 0.85, depth * 0.60, 0.86, depth * 0.63, brass, 4)
        s.cut((0.49 * d, depth - 0.94), (0.84 * d, depth - 4), (0.84 * d, depth - 0.94), sun, 5)
    with p.place(y=-u * 3.6, z=4):
        mark.crest(Ink(Tooth(p, 0), min(7.6, w * 0.404), depth=-u))
    s.rect(0, depth - 1.12, w + 2.5, 3.1, ink, 13)
    s.rect(0, depth - 1.33, w + 1, 0.94, brass, 14)
    # Relief of three eave profiles in ascending order of brightness.
    horn = 1.41 if material == "kelp" else 1.55 if material == "ember" else 1.68
    for v in (-1, 1):
        d = a * v
        if material == "kelp":
            s.cut((d * 0.42, 0.2), (d * 1.37, 6.5), (d * 0.86, 6.22), ink, 12)
            s.oval(d * 1.11, 5.07, 1.95, 4.51, brass, 14, -42 * v)
        elif material == "glass":
            s.cut((d * 0.49, 10), (d, 10), (d * 1.31, 16.44), ink, 12)
            s.cut((d * 0.83, 11), (d * 0.98, 11), (d * 1.28, 16.08), brass, 13)
        s.arc(
            [(0, 2.9), (0.63 * d, 3.1), (0.97 * d, 4.5), (horn * d, 7.85)],
            [5.76, 5.67, 5.2, 1.22],
            ink,
            15,
        )
        s.arc(
            [(0, 2.15), (0.62 * d, 2.62), (0.94 * d, 3.87), (horn * d, 7.88)],
            [2.56, 2.86, 2.36, 0.42],
            brass,
            16,
        )
        s.arc(
            [(0, 4.23), (0.61 * d, 4.71), (0.95 * d, 5.94), ((horn - 0.14) * d, 7.21)],
            [1.41, 1.57, 1.02, 0.24],
            rim,
            17,
        )
        s.oval(horn * d, 7.87, 2.09, 2.09, sun, 18)
        s.oval(0.85 * d, 4.02, 2, 1.63, gate.channel, 19)
    # Directly on the real lip, narrow and bright even on the setting sun.
    s.rect(0, 0.66, w * 0.92, 1.32, sun, 18)
    s.rect(0, 0.59, w * 0.76, 1.18, gate.channel, 19)
    s.oval(0, 1.72, 0.62 * w, 1.91, sun, 19)
    p.shape(1888, 0, -u * 1.98, 2.21 * w, 15, gate.channel, 20, hd=True)


def plumb(s, idx):
    """Gilded counterweights. Their profiles meet the cap as a pair closes."""
    narrow = idx in (1682, 1683)
    finish = "glass" if idx > 1679 else "ember" if idx > 1674 else "kelp"
    ink, base, lit, rim, brass, sun = FINISHES[finish]
    if idx in FERRULES:
        # Fitted lantern on a shared pole. The core covers the entire disc.
        s.oval(0, 0, 2.014, 2.014, ink, 0)
        s.rect(0, 0, 1.35, 1.66, ink, 1)
        s.rect(0, 0, 1.08, 1.22, base, 2)
        for side in (-1, 1):
            s.cut((side * 0.85, -0.18), (side * 0.48, 0.77), (side * 0.36, -0.62), lit, 2)
            s.cut((side * 0.60, 0.36), (0, 0.99), (0, 0.6), brass, 3)
            s.cut((0, -0.49), (side * 0.27, 0.06), (0, 0.48), sun if side < 0 else rim, 4)
        s.rect(0, -0.62, 1.66, 0.11, brass, 5)
        s.rect(0, -0.84, 1.24, 0.06, rim, 6)
        return
    t = 1.022 if narrow else 1.21
    a = 0.93 if narrow else 1.015
    s.oval(0, 0, 2.014, 2.014, ink, 0)
    s.rect(0, -0.12, 2 * a, 1.14, ink, 0)
    s.rect(0, -0.22, 1.85, 1.03, base, 1)
    s.cut((-a, 0.29), (0, t), (a, 0.29), ink, 1)
    for k in (-1, 1):
        s.cut((0.86 * k, 0.24), (0, t), (0.05 * k, 0.29), lit, 2)
        s.cut((0.84 * k, 0.26), (0, t), (0.36 * k, 0.36), brass, 3)
        s.cut((0.46 * k, 0.57), (0, t), (0.22 * k, 0.54), sun, 4)
        s.cut((0.92 * k, -0.36), (0.69 * k, -0.97), (0.22 * k, -0.52), ink, 1)
        s.cut((0.79 * k, -0.14), (0.65 * k, -0.91), (0.57 * k, -0.17), brass, 2)
        s.rect(0.81 * k, -0.04, 0.062, 0.58, brass, 4)
        s.rect(0.47 * k, -0.11, 0.026, 0.73, rim, 4)
    s.oval(0, -0.08, 0.84, 0.93, ink, 4)
    s.oval(0, -0.08, 0.625, 0.82, lit, 5)
    s.oval(0, -0.08, 0.45, 0.67, rim, 6)
    s.cut((0, -0.41), (-0.19, -0.05), (0, 0.28), sun, 7)
    s.cut((0, -0.41), (0.19, -0.05), (0, 0.28), brass, 7)
    s.rect(0, -0.56, 1.98, 0.19, ink, 8)
    s.rect(0, -0.62, 1.96, 0.048, brass, 9)
    s.rect(0, 0.345, 2.04, 0.091, ink, 8)
    s.rect(0, 0.327, 1.91, 0.037, sun, 9)


def stays(p, idx, c):
    """Flame-shaped weights grow out of the same stationary jamb."""
    if idx not in (1672, 1674, 1677, 1678, 1679, 1680, 1682, 1683):
        return
    u = 1 if c.above else -1
    side = 1 if idx in (1672, 1678, 1682) else -1
    r = c.radius
    w = r * 0.46
    with p.place(0, -u * 0.64 * r, z=-91, layer=38):
        s = Brush(p, side, -u)
        # Continue all the way out of frame on the side away from the gap.
        if idx != 1677:
            s.rect(0, 191, w, 392, "160f21", 1)
            s.rect(0, 584, w, 399, "160f21", 1)
            s.rect(-w * 0.12, 191, w * 0.55, 392, "5c2433", 2)
            s.rect(-w * 0.27, 191, w * 0.073, 392, "d59149", 3)
        s.rect(0, 0.15 * r, 1.11 * r, 0.56 * r, "1c1023", 4)
        s.rect(0, 0.17 * r, 0.98 * r, 0.31 * r, "763147", 5)
        s.rect(0, 0.31 * r, r, 0.049 * r, "fcbe61", 6)
        s.rect(0, 0.51 * r, 0.79 * r, 0.17 * r, "150d24", 4)
        s.rect(0, 0.5 * r, 0.64 * r, 0.043 * r, "f1b567", 5)
