"""Moon window: the light behind the carved gate opening in nightwater.wall.

aperture(p, late) paints the upper half of the opening (y 0..179): a
mist-veiled crescent moon (late=False) or a rising sun cut by ink clouds
(late=True), centred at (70, 107) with radius 36. Distant pagoda roofs sit
low on the shore and catch a rim of that light on the side facing it.
mirror(p, late) paints the broken, liquid reflection column below the
waterline (y -135..0).

Static art only: no groups, triggers or randomness outside a fixed seed.
Relative z 0..14, x within -220..220. The torii (postgate) is drawn in front
and the nightwater.lake mountains just behind, so neither is repeated here.
"""

import math
from random import Random

from vectors import bezier

from .atelier import mist, path, poly, streak

CX, CY, R = 70, 107, 36
TILT = -25  # direction of the lit limb (lower right); the horns open to the upper left
DROP, SQUASH = -86, 0.8  # centre and vertical scale of the reflected disc

NIGHT = {
    "halo": "2f9fc4",
    "halo2": "5fd6cf",
    "bloom": "c8fff0",
    "wash": "1b5a6c",
    "veil": "a6efe1",
    "cloud": "0b2232",
    "edge": "5fd2c4",
    "ghost": "1f5560",
    "body": "c4f3e3",
    "hi": "e2fcf1",
    "rim": "7dffd8",
    "mare": "93cfc2",
    "roof": "06121d",
    "wall": "0b1a28",
    "lamp": "ffc773",
    "mid": "5fcfc4",
    "spark": "d4fbef",
    "ripple": "3f9fa6",
    "ink": "071524",
}
LATE = {
    "halo": "fd9833",
    "halo2": "ffb95a",
    "bloom": "ffe2a6",
    "wash": "8a4a52",
    "veil": "ffd3a0",
    "cloud": "3a1d36",
    "edge": "ffc35e",
    "corona": "ff7a36",
    "disc": "ffa548",
    "disc2": "ffbe5e",
    "disc3": "ffd88c",
    "core": "ffecbe",
    "rim": "ffc35e",
    "roof": "1d1226",
    "wall": "291a33",
    "lamp": "ffd27e",
    "mid": "f39a4a",
    "spark": "ffe3a8",
    "ripple": "c0704a",
    "ink": "22142c",
}

# Ink-cut cloud bands: (x, y, length, thickness, z). Wide and deliberately lopsided.
CLOUDS = (
    (-150, 150, 130, 7, 2),
    (-58, 164, 100, 5, 2),
    (-176, 112, 80, 5, 2),
    (158, 158, 92, 6, 2),
    (188, 128, 52, 4, 2),
    (16, 142, 72, 4, 8),
    (104, 82, 78, 5, 8),
)
DAWN_CLOUDS = (
    (40, 100, 120, 6, 8),
    (100, 120, 84, 4, 8),
    (-118, 140, 110, 6, 2),
    (-36, 122, 80, 4, 2),
    (172, 168, 80, 5, 2),
    (150, 88, 90, 5, 2),
    (-196, 92, 40, 3, 2),
    (60, 158, 70, 4, 2),
)
# Pale vapour drawn across the light: (x0, y0, x1, y1, width, alpha).
WISPS = (
    (-196, 96, 128, 99, 2.2, 0.3),
    (-60, 115, 150, 111, 1.6, 0.375),
    (8, 87, 178, 92, 2.4, 0.3),
    (36, 121, 124, 125, 1.1, 0.5),
    (-212, 128, -30, 132, 1.4, 0.25),
    (82, 101, 206, 96, 1.8, 0.3),
    (-110, 79, 40, 83, 1.2, 0.25),
    (50, 131, 170, 136, 1.3, 0.375),
    (-20, 104, 70, 102, 0.9, 0.375),
    (96, 113, 214, 118, 1.0, 0.25),
    (-150, 62, -40, 60, 1.6, 0.25),
    (140, 74, 212, 71, 1.2, 0.25),
)
# Shore roofs: (x, y, width, levels). Two towers flank the gate's own shrines.
ROOFS = (
    (108, 6, 24, 3),
    (-104, 4, 22, 2),
    (140, 3, 15, 1),
    (162, 7, 12, 1),
    (186, 10, 10, 1),
    (-136, 2, 14, 1),
    (-160, 5, 11, 1),
)


def _q(a):
    """Quantise alpha so the reflection does not spend a colour channel per dash."""
    return round(min(1.0, max(0.125, a)) * 8) / 8


def _loc(u, v, a=TILT):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return CX + u * c - v * s, CY + u * s + v * c


def _crescent(r, k, span=90, n=10):
    """Lit limb from -span..span, closed by an elliptical terminator k*r wide."""
    outer = [math.radians(-span + 2 * span * i / n) for i in range(n + 1)]
    inner = outer[::-1] if span < 90 else outer[-2:0:-1]
    pts = [(r * math.cos(t), r * math.sin(t)) for t in outer]
    pts += [(k * r * math.cos(t), r * math.sin(t)) for t in inner]
    return [_loc(u, v) for u, v in pts]


def _disc(n=28):
    return [
        (CX + R * math.cos(2 * math.pi * i / n), CY + R * math.sin(2 * math.pi * i / n))
        for i in range(n)
    ]


def _cuts(pts, y):
    xs = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if y1 <= y < y2 or y2 <= y < y1:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return list(zip(xs[0::2], xs[1::2]))


def _sky(p, c):
    p.glow(40, 96, 340, 164, c["halo"], 0, 0.24)
    p.glow(-128, 74, 176, 104, c["halo"], 0, 0.13)
    p.glow(CX, CY, 190, 140, c["halo"], 1, 0.3)
    p.glow(CX - 6, CY - 4, 118, 112, c["halo2"], 2, 0.34)
    p.glow(CX, CY, 84, 84, c["bloom"], 2, 0.22)
    mist(p, -40, 132, 356, 36, (c["wash"], 0.25), 1)
    mist(p, 120, 60, 186, 50, (c["wash"], 0.25), 1, 6)
    mist(p, -150, 40, 136, 44, (c["wash"], 0.125), 1)
    mist(p, 30, 150, 150, 26, (c["veil"], 0.125), 1)


def _moon(p, c):
    p.glow(*_loc(R * 0.6, 0), 40, 92, c["rim"], 3, 0.3, TILT)
    # Earthshine: the unlit disc stays faintly legible against the halo.
    p.oval(CX, CY, 2 * R, 2 * R, (c["ghost"], 0.5), 3)
    # The mint contour is a slightly larger crescent whose terminator sits
    # inside the body, so it only shows along the lit limb and the horns.
    poly(p, _crescent(R + 1.5, 0.57), c["rim"], 4)
    poly(p, _crescent(R, 0.55), c["body"], 5)
    poly(p, _crescent(R * 0.95, 0.84, 64, 7), c["hi"], 6)
    for u, v, w, h in ((0.72, 0.1, 6, 2.6), (0.64, -0.36, 4.2, 2), (0.82, 0.42, 3, 1.6)):
        x, y = _loc(u * R, v * R)
        p.oval(x, y, w, h, (c["mare"], 0.5), 6, TILT + 90, hd=True)


def _sun(p, c):
    p.glow(CX, CY, 150, 140, c["corona"], 2, 0.36)
    for ang, length, w in ((158, 150, 7), (176, 214, 5), (194, 170, 4), (14, 132, 5), (32, 118, 3.5)):
        u, v = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        streak(
            p,
            CX + u * R * 0.8,
            CY + v * R * 0.8,
            CX + u * length,
            CY + v * length,
            w,
            (c["halo2"], 0.25),
            1,
        )
    p.dot(CX, CY, 2 * R + 5, (c["corona"], 0.5), 4)
    p.dot(CX, CY, 2 * R, c["disc"], 5)
    p.oval(CX - 4, CY + 4, 2 * R * 0.84, 2 * R * 0.84, c["disc2"], 5)
    p.oval(CX - 8, CY + 8, 2 * R * 0.56, 2 * R * 0.56, c["disc3"], 6)
    p.oval(CX - 10, CY + 10, 2 * R * 0.3, 2 * R * 0.3, c["core"], 6)
    p.glow(CX, CY, 70, 70, c["bloom"], 7, 0.18)


def _cloud(p, x, y, L, t, c, z):
    """A woodblock kasumi band: stacked ink lenses, lit along the upper edge."""
    streak(p, x - L / 2, y, x + L / 2, y, t, c["cloud"], z)
    streak(p, x - L * 0.42, y + t * 0.5, x + L * 0.16, y + t * 0.5, t * 0.78, c["cloud"], z)
    streak(p, x - L * 0.08, y - t * 0.42, x + L * 0.44, y - t * 0.42, t * 0.62, c["cloud"], z)
    streak(
        p, x - L * 0.36, y + t * 0.86, x + L * 0.08, y + t * 0.86, max(0.6, t * 0.12), c["edge"], z + 1
    )
    streak(
        p,
        x - L * 0.02,
        y - t * 0.7,
        x + L * 0.36,
        y - t * 0.7,
        max(0.45, t * 0.08),
        (c["edge"], 0.5),
        z + 1,
        hd=True,
    )


def _veil(p, c):
    for x0, y0, x1, y1, w, a in WISPS:
        streak(p, x0, y0, x1, y1, w, (c["veil"], _q(a)), 7, hd=w < 1.5)
    mist(p, 64, 99, 180, 16, (c["veil"], 0.25), 7, -3)
    mist(p, 30, 120, 220, 12, (c["veil"], 0.125), 7, 2)
    mist(p, -120, 96, 190, 14, (c["veil"], 0.125), 7)


def _roof(p, x, y, w, h, s, c, z):
    """Upturned hip roof; s points toward the light, where the rim is drawn."""
    poly(
        p,
        [
            (x - 0.5 * w, y),
            (x + 0.5 * w, y),
            (x + 0.64 * w, y + 0.46 * h),
            (x + 0.4 * w, y + 0.6 * h),
            (x + 0.22 * w, y + h),
            (x - 0.22 * w, y + h),
            (x - 0.4 * w, y + 0.6 * h),
            (x - 0.64 * w, y + 0.46 * h),
        ],
        c["roof"],
        z,
    )
    e = 0.05 * h
    path(
        p,
        [
            (x + s * 0.66 * w, y + 0.47 * h + e),
            (x + s * 0.4 * w, y + 0.6 * h + e),
            (x + s * 0.22 * w, y + h + e),
            (x - s * 0.1 * w, y + h + e),
        ],
        0.8,
        c["rim"],
        z + 1,
    )
    p.dot(x + s * 0.65 * w, y + 0.47 * h, 1.2, c["rim"], z + 1, hd=True)
    streak(
        p,
        x - s * 0.64 * w,
        y + 0.46 * h,
        x - s * 0.24 * w,
        y + h,
        0.4,
        (c["rim"], 0.25),
        z + 1,
        hd=True,
    )


def _pagoda(p, x, y, W, levels, c, z):
    s = 1 if x < CX else -1
    base = top = y
    for i in range(levels):
        w = W * (1 - 0.17 * i)
        bh = 0.24 * W
        p.rect(x, base + bh * 0.5, w * 0.6, bh, c["wall"], z)
        if (i + levels) % 2 == 1:
            p.rect(x + s * w * 0.13, base + bh * 0.5, 1.1, bh * 0.42, (c["lamp"], 0.75), z + 3, hd=True)
        _roof(p, x, base + bh, w, 0.26 * W, s, c, z + 1)
        top = base + bh + 0.26 * W
        base += 0.44 * W
    if levels > 1:
        p.rect(x, top + 0.2 * W, 0.8, 0.4 * W, c["roof"], z + 1)
        p.line(x + s * 0.5, top, x + s * 0.5, top + 0.38 * W, 0.45, c["rim"], z + 2, hd=True)
        p.dot(x, top + 0.3 * W, 1.8, c["roof"], z + 1, hd=True)


def _village(p, c):
    p.glow(108, 30, 50, 46, c["halo2"], 8, 0.18)
    for x, y, W, levels in ROOFS:
        _pagoda(p, x, y, W, levels, c, 9)
    mist(p, 64, 9, 300, 14, (c["veil"], 0.125), 13)
    mist(p, -140, 7, 150, 10, (c["veil"], 0.125), 13)


def aperture(p, late=False):
    """Upper half of the gate opening: the light source, its sky and the shore roofs."""
    c = LATE if late else NIGHT
    _sky(p, c)
    if late:
        _sun(p, c)
    else:
        _moon(p, c)
    for x, y, L, t, z in CLOUDS + (DAWN_CLOUDS if late else ()):
        _cloud(p, x, y, L, t, c, z)
    _veil(p, c)
    _village(p, c)


def _echo(p, x, W, H, c, rng):
    """A pagoda's dark, broken reflection with a few dashes of its rim."""
    s = 1 if x < CX else -1
    rows = max(2, int(H / 3.2))
    for k in range(rows):
        y = -2 - 3.2 * k
        f = 1 - k / (rows + 2)
        w = W * (1.0 if k % 3 == 1 else 0.6) * f
        jit = rng.uniform(-1.5, 1.5)
        streak(p, x + jit - w / 2, y, x + jit + w / 2, y, 1.7, (c["roof"], 0.75), 6, hd=k % 2 == 1)
        if k % 3 == 1:
            u = x + jit + s * w * 0.45
            streak(p, u - 2.5, y + 0.6, u + 2.5, y + 0.6, 0.5, (c["rim"], 0.625), 7, hd=True)


def mirror(p, late=False):
    """Below the waterline: a liquid, fractured column continuing the light."""
    c = LATE if late else NIGHT
    rng = Random(7013 if late else 7012)
    p.glow(CX, -46, 130, 84, c["halo"], 0, 0.3)
    p.glow(CX, -82, 64, 96, c["halo2"], 1, 0.24)
    p.glow(-70, -26, 240, 44, c["halo"], 0, 0.12)
    p.glow(150, -18, 120, 30, c["halo"], 0, 0.1)
    mist(p, CX, -60, 120, 100, (c["veil"], 0.125), 1)

    for x, W, H in (
        (108, 30, 40),
        (-104, 26, 26),
        (140, 18, 10),
        (162, 15, 9),
        (186, 12, 8),
        (-136, 17, 9),
        (-160, 14, 7),
    ):
        _echo(p, x, W, H, c, rng)

    # Broken column: short and dense at the horizon, longer and wider below.
    for j in range(130):
        d = (j + rng.random()) / 130
        y = -2.5 - 127 * d
        hw = 7 + 27 * d
        x = CX + 4 * math.sin(d * 13 + 1) + rng.uniform(-hw, hw) * (0.4 + 0.6 * rng.random())
        L = rng.uniform(3, 9 + 18 * d)
        t = 0.7 + 1.3 * d * rng.random()
        hot = rng.random() < 0.55 - 0.4 * d
        col = (c["spark"] if hot else c["mid"], _q(0.85 - 0.45 * d))
        streak(
            p,
            x - L / 2,
            y,
            x + L / 2,
            y + rng.uniform(-0.3, 0.3),
            t,
            col,
            5 if hot else 4,
            hd=j % 3 == 0,
        )

    # The disc itself, squashed and sliced by the swell.
    shape = _disc() if late else _crescent(R, 0.55)
    ref = [(x, DROP - SQUASH * (y - CY)) for x, y in shape]
    p.glow(CX, DROP, 84, 66, c["bloom"], 6, 0.2)
    yy = DROP + SQUASH * R - 1
    k = 0
    while yy > DROP - SQUASH * R + 1:
        shift = 3.2 * math.sin(k * 1.7) + rng.uniform(-1.6, 1.6)
        if rng.random() > 0.18:
            for a, b in _cuts(ref, yy):
                m = (a + b) / 2 + shift
                half = (b - a) * 0.58 + 1.2
                streak(
                    p,
                    m - half,
                    yy,
                    m + half,
                    yy,
                    rng.choice((1.3, 1.7, 2.1)),
                    c["spark"],
                    8,
                    hd=k % 4 == 3,
                )
                if k % 2 == 0:
                    streak(
                        p, m + half - 5, yy - 0.9, m + half + 1.5, yy - 0.9, 0.7, c["rim"], 8, hd=True
                    )
        yy -= 2.3
        k += 1

    # Faint ripples spread wide, mostly to the left of the light.
    for j in range(56):
        L = rng.uniform(18, 84)
        if j % 5 < 3:
            x = rng.uniform(-218 + L / 2, 40)
        else:
            x = rng.uniform(100, 218 - L / 2)
        y = -4 - 126 * rng.random() ** 1.3
        streak(
            p,
            x - L / 2,
            y,
            x + L / 2,
            y,
            rng.choice((0.5, 0.7, 0.9)),
            (c["ripple"], _q(0.5 + 0.25 * y / 130)),
            3,
            hd=j % 2 == 0,
        )

    # Slow ink currents cut the column into liquid bands.
    for j in range(3):
        y0 = -30 - 32 * j
        pts = bezier((-210, y0), (-90, y0 + 9), (60, y0 - 11), (210, y0 + 4), 10)
        path(p, pts, 1.1, (c["ink"], 0.5), 9, hd=True)

    for x, L in ((52, 10), (66, 18), (84, 12), (99, 6), (38, 5), (118, 7)):
        streak(p, x - L / 2, -1.4, x + L / 2, -1.4, 0.8, c["spark"], 10, hd=L < 8)
