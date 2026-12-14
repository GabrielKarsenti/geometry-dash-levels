"""Warm backlit skimming spray for Ocean gate.

curl(p, side): a twin-tailed, paper-cut arc of sea foam launched from the water
(y=0) behind a creature taking off. Local x runs from 0 toward side * 142,
y stays within -7..54, z within 0..22. The two sides use different seeds and
profiles so they never read as a mirror.

glint(p): one small ivory-copper skimming wave (about 56 x 10) for the wake.
"""

from random import Random

from vectors import bezier, gem, polar

from .atelier import blade, lens, path, poly, sparkle, streak, taper

INDIGO = "282239"
DUSK = "3d2b58"
PLUM = "6e3358"
ROSE = "a8464f"
PERSIMMON = "e0643a"
APRICOT = "f39a55"
CHAMPAGNE = "ffe2b4"
IVORY = "fff3dc"
GOLD = "ffc660"
COPPER = "c27a46"

U_MAX = 142
Y_LO = -7
Y_HI = 54

# Back to front: (body, lit rim) from deep indigo to warm champagne.
_TONES = (
    (INDIGO, COPPER),
    (DUSK, ROSE),
    (PLUM, PERSIMMON),
    (ROSE, APRICOT),
    (PERSIMMON, CHAMPAGNE),
    (APRICOT, IVORY),
)

# (launch u, launch y, crest u, crest y, tip u, tip y, max width, curl hook)
_PROFILES = {
    1: (
        (5, -4, 50, 46, 139, -5, 10.5, True),
        (12, -4, 64, 41, 131, 3, 8.5, False),
        (4, -4, 38, 35, 116, -3, 8.0, True),
        (20, -4, 76, 32, 138, 11, 6.5, False),
        (9, -4, 46, 27, 101, -5, 6.0, True),
        (26, -4, 66, 20, 124, 1, 4.5, False),
    ),
    -1: (
        (7, -4, 58, 45, 140, -2, 11.0, True),
        (3, -4, 44, 39, 124, -5, 9.0, True),
        (16, -4, 72, 36, 137, 6, 7.5, False),
        (6, -4, 34, 30, 98, -4, 7.0, True),
        (22, -4, 62, 25, 133, -1, 5.5, False),
        (12, -4, 50, 17, 112, -5, 4.0, True),
    ),
}


def _clamp(u, y, lo=0.0, hi=U_MAX, bot=Y_LO, top=Y_HI):
    return max(lo, min(hi, u)), max(bot, min(top, y))


def _side(pts, side):
    return [(side * u, y) for u, y in pts]


def _heading(side, a):
    return a if side > 0 else 180 - a


def _spine(u0, y0, uc, yc, ut, yt, lean):
    # S-curve: the root leans back before sweeping out, the tail flattens into a spear.
    rise = bezier((u0, y0), (u0 - 3 + lean, y0 + (yc - y0) * 0.62), (uc - 17, yc + 1.5), (uc, yc), 4)
    fall = bezier((uc, yc), (uc + 13, yc - 0.5), (ut - 22 - lean, yt + (yc - yt) * 0.3), (ut, yt), 4)
    return [_clamp(u, y, 2, 141, -5, 48) for u, y in rise[:-1] + fall]


def _hook(p, side, u, y, f, color, z):
    rel = ((-3, -0.6), (1, 1.5), (5, 1.1), (7.4, -1.6), (5.8, -4.2))
    pts = [_clamp(u + dx * f, y + dy * f) for dx, dy in rel]
    widths = [w * f for w in (1.1, 2.0, 1.8, 1.1, 0.2)]
    taper(p, _side(pts, side), widths, color, z, hd=True)


def _claw(p, side, u, y, size, heading, rng, colors, z):
    """Fan of flat-cut foam teeth with a paper chip at the root."""
    y = min(y, Y_HI - size * 1.25 - 1)
    s = size * 0.32
    chip = [(u - s, y - 0.6 * s), (u + 1.3 * s, y - 0.3 * s), (u + 0.2 * s, y + 1.1 * s)]
    poly(p, _side([_clamp(*q) for q in chip], side), colors[0], z - 1, hd=True)
    n = 3 + rng.randrange(2)
    for k in range(n):
        a = heading + (k - (n - 1) / 2) * 24 + rng.uniform(-6, 6)
        length = size * rng.uniform(0.75, 1.15)
        dx, dy = polar(length * 0.5, a)
        cu, cy = _clamp(u + dx, y + dy, 1, U_MAX - 1)
        blade(p, side * cu, cy, size * 0.34, length, colors[k % 2], z, _heading(side, a) - 90, hd=True)


def _drop(p, side, u, y, length, color, z, rng):
    y2 = max(Y_LO + 1.5, y - length)
    if y - y2 < 2:
        return
    u2 = min(U_MAX - 1, u + rng.uniform(0.4, 2.6))
    streak(p, side * u, y, side * u2, y2, 0.8, color, z, hd=True)
    gem(p, side * u2, y2, 1.3, 2.4, CHAMPAGNE, z + 1, hd=True)


def curl(p, side):
    side = 1 if side > 0 else -1
    rng = Random(5207 if side > 0 else 9341)
    p.glow(side * 60, 27, 104, 42, "ff8a3d", 0, 0.26)
    crests = []
    for i, (u0, y0, uc, yc, ut, yt, wmax, hook) in enumerate(_PROFILES[side]):
        body, rim = _TONES[i]
        z = 1 + 2 * i
        uc += rng.uniform(-3, 3)
        yc += rng.uniform(-2.5, 0.5)
        ut += rng.uniform(-3, 1)
        yt += rng.uniform(-1, 1)
        pts = _spine(u0, y0, uc, yc, ut, yt, rng.uniform(-1.5, 3))
        # Break the finger just past the crest; foam fills the cut.
        a = pts[:5]
        cu, cy = pts[4]
        nu, ny = pts[5]
        bp = (cu + 0.42 * (nu - cu), cy + 0.42 * (ny - cy))
        b = [bp, *pts[5:]]
        wa = [wmax * (0.3 + 0.7 * (j / 4) ** 0.8) for j in range(5)]
        taper(p, _side(a, side), wa, body, z)
        taper(p, _side(b, side), [wmax * 0.8, 0.3], body, z)
        # Backlit rim along the rising top edge.
        lit = [(u, y + 0.3 * w) for (u, y), w in zip(a[2:], wa[2:])]
        taper(p, _side(lit, side), [0.5, 0.3 * wmax], rim, z + 1, hd=True)
        if i >= 3:
            lit = [(u, y + 0.27 * wmax * (1 - k / 3)) for k, (u, y) in enumerate(b[:3])]
            taper(p, _side(lit, side), [0.25 * wmax, 0.3], rim, z + 1, hd=True)
        if hook:
            _hook(p, side, cu, cy, 1.2 * wmax / 9, rim, z + 1)
        crests.append((cu, cy, bp, wmax, pts, b))

    # Paper-cut foam claws at every break.
    for i, (cu, cy, bp, wmax, pts, b) in enumerate(crests):
        colors = (APRICOT, CHAMPAGNE) if i < 2 else (CHAMPAGNE, IVORY)
        size = 3 + wmax * 0.45
        _claw(p, side, bp[0] + 2, bp[1] - 1, size, rng.uniform(18, 58), rng, colors, 14)

    # Stringy gold threads running through the fingers, across the breaks.
    for i in (0, 2, 4) if side > 0 else (1, 3, 5):
        cu, cy, bp, wmax, pts, b = crests[i]
        thread = [_clamp(u, y + 0.12 * wmax) for u, y in pts[2:-1]]
        path(p, _side(thread, side), 0.55, GOLD, 15, hd=True)
    for k in range(2):
        cu, cy = crests[k][0], crests[k][1]
        end = min(140, cu + rng.uniform(55, 80))
        arc = bezier(
            (cu + 3, cy - 2),
            (cu + 26, cy + 3 - 4 * k),
            (end - 24, cy - 18),
            (end, rng.uniform(-2, 8)),
            5,
        )
        arc = [_clamp(u, y, 0, U_MAX, -5, 51) for u, y in arc]
        path(p, _side(arc, side), 0.5 - 0.1 * k, GOLD if k == 0 else CHAMPAGNE, 16, hd=True)

    # Deliberate long drops falling from the spears.
    for i, (cu, cy, bp, wmax, pts, b) in enumerate(crests):
        if rng.random() < 0.75:
            _drop(p, side, *b[2], rng.uniform(7, 20), APRICOT if i % 2 else GOLD, 17, rng)
        if i % 2:
            _drop(p, side, *b[3], rng.uniform(5, 14), CHAMPAGNE, 17, rng)
        tu, ty = pts[-1]
        if ty > 1:
            _drop(p, side, tu, ty, ty + 5, GOLD, 17, rng)

    # Ripples where the water leaves and lands. Short, never a baseline.
    for k in range(2):
        w = rng.uniform(12, 20)
        u = max(w / 2, rng.uniform(6, 24) + 10 * k)
        lens(p, side * u, -3.2 - 0.6 * k, w, 1.8, (CHAMPAGNE, 0.7), 18, hd=True)
    for cu, cy, bp, wmax, pts, b in crests[::2]:
        tu, ty = pts[-1]
        if ty < 0:
            w = 10 + wmax
            u = max(w / 2, min(U_MAX - w / 2, tu - 4))
            lens(p, side * u, -3.8, w, 1.6, (ROSE, 0.75), 18, hd=True)

    # Spray chips and sparkles off the brightest crests.
    for i, (cu, cy, bp, wmax, pts, b) in enumerate(crests):
        for _ in range(2 + i % 2):
            u, y = _clamp(bp[0] + rng.uniform(-4, 9), bp[1] + rng.uniform(-2, 7), 1, U_MAX - 1, -5, 52)
            gem(
                p,
                side * u,
                y,
                rng.uniform(0.8, 1.6),
                rng.uniform(1.6, 3.2),
                (CHAMPAGNE, GOLD, IVORY)[rng.randrange(3)],
                19,
                side * rng.uniform(-60, 60),
                hd=True,
            )
    for i in (1, 3, 4):
        cu, cy = crests[i][0], crests[i][1]
        h = rng.uniform(3, 5)
        u, y = _clamp(cu + rng.uniform(-3, 5), cy + 3, 2, U_MAX - 2, -4, Y_HI - h / 2 - 0.5)
        sparkle(p, side * u, y, h, IVORY, 20, hd=True)
    cu, cy = crests[4][0], crests[4][1]
    p.glow(side * cu, cy, 40, 22, "ffd08a", 21, 0.32, hd=True)


def glint(p):
    body = [(-28, -2.4), (-15, -1.4), (-3, 1.2), (7, 3.0), (16, 1.0), (28, -2.0)]
    p.line(-24, -3.3, 22, -3.0, 0.9, ("7c4236", 0.8), 0, hd=True)
    taper(p, body, [0.3, 1.7, 3.0, 3.4, 1.9, 0.3], COPPER, 1)
    path(p, [(-15, -0.6), (-3, 2.0), (7, 4.0), (16, 1.8)], 0.7, IVORY, 2, hd=True)
    streak(p, -12, -0.4, 4, 2.4, 0.6, GOLD, 2, hd=True)
    blade(p, 17.5, 3.4, 1.3, 4.2, IVORY, 3, -35, hd=True)
    blade(p, 20.5, 2.0, 1.1, 3.4, CHAMPAGNE, 3, -50, hd=True)
    gem(p, 24, 4.2, 1.0, 1.8, IVORY, 4, -20, hd=True)
    gem(p, -22, 1.2, 0.8, 1.4, "e9b07a", 4, 15, hd=True)
    lens(p, -10, -4.2, 18, 1.4, ("e9b07a", 0.6), 0, hd=True)
    p.glow(5, 1, 50, 10, "ffb66a", 5, 0.3)
