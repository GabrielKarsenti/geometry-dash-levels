"""Carved fittings for the volcanic narrows. Outer rails stay on the layout."""

from .atelier import taper
from .paper import tri

LACQUER = "c7452c"
FIRE = "ff9659"
GILT = "f1be74"
PEARL = "fff1c1"
INK = "0d1027"


def vent(q):
    """The same landing cut into a kiln, a split fin, or a bronze lantern."""
    a, d = q.w * 0.5, q.d
    c = q.c
    design = (q.step * 5 + q.step // 3) % 4
    side = -1 if q.step in (1707, 1712, 1716, 1717) else 1
    q.rail(0, min(5, d * 0.18), tone=c.shadow)
    q.block(0, d * 0.58, a * 0.81, d * 0.84, INK, 2)
    if design == 0:
        # Hollow sides. The two halves of the kiln are different shapes.
        for s in (-1, 1):
            x = a * s
            q.shape([(0, 3), (x, 3), (0.92 * x, 0.28 * d), (0.32 * x, 0.85 * d), (0, 0.94 * d)], INK, 3)
            q.shape(
                [(0.03 * x, 5), (0.87 * x, 5), (0.81 * x, 0.26 * d), (0.2 * x, 0.64 * d)],
                c.light if s == side else c.red,
                4,
            )
            q.line(
                [(0.93 * x, 0.32 * d), (0.42 * x, 0.67 * d), (0, 0.94 * d)], [1.55, 1.3, 0.56], GILT, 6
            )
        q.petal(0, 0.48 * d, 0.97 * a, 0.65 * d, INK, 7)
        q.petal(0, 0.48 * d, 0.54 * a, 0.43 * d, FIRE, 8)
        q.petal(0, 0.48 * d, 0.23 * a, 0.32 * d, PEARL, 9)
    elif design == 1:
        # Sweep one side into a deep scrolled fin.
        x = side * a
        q.shape(
            [
                (-x, 4),
                (x, 4),
                (0.95 * x, d * 0.45),
                (0.66 * x, d * 0.52),
                (-0.34 * x, d),
                (-0.66 * x, d * 0.64),
            ],
            INK,
            3,
        )
        q.shape([(-0.83 * x, 6), (0.86 * x, 6), (0.79 * x, d * 0.36), (-0.42 * x, d * 0.79)], c.body, 4)
        q.shape(
            [(0.84 * x, 6), (0.79 * x, d * 0.36), (-0.42 * x, d * 0.79), (0.22 * x, d * 0.30)],
            LACQUER,
            5,
        )
        q.line(
            [(0.87 * x, 5), (0.60 * x, d * 0.34), (0.05 * x, d * 0.53), (-0.46 * x, d * 0.81)],
            [2.3, 1.82, 1.23, 0.7],
            GILT,
            6,
        )
        q.brush(-0.79 * x, 5, -0.46 * x, 0.58 * d, 1.4, c.gold, 7)
    elif design == 2:
        # Stepped canopy over a narrow recessed light.
        q.block(0, 0.41 * d, 1.32 * a, 0.61 * d, INK, 3)
        q.block(0, 0.42 * d, 1.05 * a, 0.60 * d, c.body, 4)
        for s in (-1, 1):
            x = s * a
            q.shape([(x, 4), (0.37 * x, d * 0.44), (0, d * 0.47), (0, 4)], c.light, 5)
            q.brush(x, 4, 0, 0.54 * d, 1.47, GILT, 6)
            q.brush(0.52 * x, d * 0.34, 0.52 * x, 0.79 * d, 1.44, LACQUER, 6)
        q.petal(0, 0.55 * d, 0.72 * a, d * 0.45, INK, 7)
        q.petal(0, 0.55 * d, 0.34 * a, d * 0.26, c.lit, 8)
        q.block(0, 0.8 * d, 1.49 * a, 4, INK, 8)
        q.block(0, 0.81 * d, 1.35 * a, 1.15, c.copper, 9)
    else:
        for s in (-1, 1):
            x = a * s
            q.shape(
                [
                    (x, 4),
                    (0.72 * x, 0.42 * d),
                    (0.79 * x, 0.65 * d),
                    (0.36 * x, 0.93 * d),
                    (0, d),
                    (0, 4),
                ],
                INK,
                2,
            )
            q.shape(
                [(0.8 * x, 5), (0.45 * x, 0.44 * d), (0, 0.68 * d), (0, 5)],
                LACQUER if s == side else c.red,
                4,
            )
            q.line(
                [(0.82 * x, 6), (0.61 * x, 0.46 * d), (0.54 * x, 0.67 * d), (0, d * 0.9)],
                [1.42, 0.9],
                c.gold,
                6,
            )
            q.brush(0.51 * x, 0.29 * d, 0, 0.61 * d, 1.12, PEARL, 7)
        q.block(0, d * 0.38, 1.73, d * 0.38, INK, 7)
    q.p.glow(0, -q.s * d * 0.51, a * 2.43, d * 1.26, FIRE, 4, 0.22, hd=True)


def tailpiece(p, j, u, w, b, kind):
    """Turn the long shafts into tapered bracket arms or a vaulted arcade."""
    if (
        not (128 < b < 144 or 39.6 < b < 47.25 or 96 < b < 128)
        or w < 14
        or kind in ("strut", "cord", "pendant", "wire")
    ):
        return
    warm = b > 95
    rim = "914248" if warm else "266372"
    indigo = "391830" if warm else "0d2d3e"
    foil = "ed9566" if warm else "56abae"
    a = w / 2
    if w < 51:
        # The short root ends in a hewn shoulder well clear of the lip.
        y = 34 + j % 3 * 7
        for s in (-1, 1):
            x = a * s
            pts = [
                (x * 0.33, -u * 25),
                (x * 0.96, -u * (y + 1)),
                (x * 0.73, -u * (y + 19)),
                (x * 0.27, -u * (y + 47)),
            ]
            taper(p, pts, [w * 0.21, w * 0.27, w * 0.19, 1.33], INK, 4)
            taper(p, pts, [1.56, 1.72, 1.35, 0.53], foil if s * (j % 2 * 2 - 1) > 0 else rim, 5)
            tri(
                p,
                (x * 0.31, -u * (y + 6)),
                (x * 0.78, -u * (y + 4)),
                (x * 0.43, -u * (y + 28)),
                indigo,
                4,
            )
        if j % 3 != 0:
            p.rect(0, -u * (y + 9), w * 0.59, 3, INK, 5)
            p.rect(0, -u * (y + 8), w * 0.53, 1.2, rim, 6)
    elif w > 69 and kind in ("quay", "ashlar"):
        # Arcaded windows sunk into the old flat, square masonry.
        steps = 3 if w > 139 else 2
        span = (w - 10) / steps
        for k in range(steps):
            x = -a + 5 + (k + 0.5) * span
            amp = span * 0.4
            h = 41 + max(0, 1 - abs(x) / a) * 16
            with p.place(x, -u * h):
                p.rect(0, -u * 79, 2 * amp, 107, INK, 4)
                tri(p, (-amp, -u * 29), (amp, -u * 29), (0, -u * 7), INK, 4)
                for sign in (-1, 1):
                    path = [
                        (0, -u * 6),
                        (sign * amp * 0.64, -u * 14),
                        (sign * amp, -u * 25),
                        (sign * amp, -u * 88),
                    ]
                    taper(p, path, [3.2, 3.2, 2.32, 1.35], rim, 5)
                    taper(p, path, [1.4, 1.33, 1.14, 0.27], foil, 6, hd=True)
                    for n in range(2):
                        y = -u * (35 + n * 10)
                        p.rect(
                            sign * amp * 0.29, y, amp * 0.28, 6, indigo if (k + n + j) % 4 else rim, 5
                        )
