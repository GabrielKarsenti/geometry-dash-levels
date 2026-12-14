"""Anchorage: the shrine pier that receives each retracting gate blade.

A fixed fixture drawn behind the moving blade and under gameplay. Local (0, 0)
is the ROOT, where the closed gate meets its floor or ceiling. All geometry is
authored as depth d >= 0 running away from the playfield and mapped to
y = -u * d, so u=1 hangs downward and u=-1 rises upward from a ceiling.

Reading order, top to bottom:
- a dark slot under the root (the only art above d=0, and only for |x| <= w/2),
- two jade cheeks, each scored by a thin pale-brass incision that starts at the
  exact end of the gate (x = +-w/2, d = 0) and runs down the slot,
- a flared jade-and-indigo eave on each side, separated from the cheek by a gap,
  so nothing forms a continuous line across the top,
- stacked bracket blocks with open slits, a battered pier panel with one gold
  inlay line,
- stepped stone roots that fade, step by step, into the sea colour.

Kinds: touch = compact single roof; key = second (pent) roof and a narrowing
stepped base; flight = long upswept roof, swept fin and a keel; split = twin
legs with the slot gap carried all the way to the bottom.
"""

import math

from .atelier import path, poly

# Shared indexed palette: ink / indigo / cool jade / paler brass / sea fades.
PALETTE = (
    "040d1d",  # 0 ink
    "0b2238",  # 1 indigo, cheek throat
    "16395c",  # 2 indigo soffit
    "1b5257",  # 3 jade body (day)
    "2b8475",  # 4 jade lit (day)
    "77d2b6",  # 5 jade rim (day)
    "dccb94",  # 6 pale brass incision
    "fff3cc",  # 7 brass glint
    "b0925a",  # 8 restrained gold inlay
    "0f2d3d",  # 9 root fade 1
    "0c2334",  # 10 root fade 2
    "0a1b2d",  # 11 root fade 3, close to the sea key
    "16304d",  # 12 jade body (night)
    "296c85",  # 13 jade lit (night)
    "6fbfd0",  # 14 jade rim (night)
    "1d3b42",  # 15 jade body (furnace / late)
    "3a8873",  # 16 jade lit (furnace / late)
    "9bdcb8",  # 17 jade rim (furnace / late)
)

INK, THROAT, SOFFIT = 0, 1, 2
BRASS, GLINT, GOLD = 6, 7, 8
FADE = (9, 10, 11)
JADE = ((3, 4, 5), (12, 13, 14), (15, 16, 17))

KINDS = ("touch", "key", "flight", "split")

# Main eave per kind: inner top depth, sag, tip rise, inner and tip thickness.
# The tip depth is d0 - rise, always >= 0.4, so poly bleed stays below d = 0.
ROOF = {
    "touch": (1.8, 0.8, 1.3, 3.6, 1.8),
    "key": (1.9, 0.9, 1.45, 4.0, 1.6),
    "flight": (2.6, 1.3, 2.2, 3.2, 1.0),
    "split": (1.7, 0.8, 1.25, 3.8, 1.7),
}

FLOOR_LIMIT = 43.0


def variant(b):
    """Deterministic jade set from the beat, following the scene lighting."""
    b = float(b)
    if 27 <= b < 42 or 62 <= b < 80 or 96 <= b < 112 or 141 <= b < 155:
        return JADE[1]
    if 111 <= b <= 128 or b > 176:
        return JADE[2]
    return JADE[0]


def cradle(p, w, u, travel, b, kind, channel):
    """Draw the receiver for one gate root. Returns nothing; adds ~35-86 objects."""
    w = min(33.0, max(16.0, float(w)))
    u = -1 if u < 0 else 1
    travel = float(travel)
    if not math.isfinite(travel):
        travel = 30.0
    kind = kind if kind in KINDS else "touch"
    rich = kind != "touch"

    body, lit, rim = (PALETTE[i] for i in variant(b))
    ink, throat, soffit = PALETTE[INK], PALETTE[THROAT], PALETTE[SOFFIT]
    brass, glint, gold = PALETTE[BRASS], PALETTE[GLINT], PALETTE[GOLD]
    f1, f2, f3 = (PALETTE[i] for i in FADE)

    s = 0.5 * w
    reach = 30.6 + (w - 16.0) * 10.0 / 17.0  # 30.6 .. 40.6
    cut = min(24.0, 12.0 + 0.2 * max(30.0, travel))  # incision length 18 .. 24
    cw = 4.2 + 0.06 * w  # cheek width
    floor = cut + 4.6  # where pier and cheeks meet the stone roots
    deep = FLOOR_LIMIT - floor

    # -- drawing helpers in (x, depth) space -------------------------------
    def box(x0, x1, d0, d1, c, z, **kw):
        p.rect(0.5 * (x0 + x1), -0.5 * u * (d0 + d1), x1 - x0, d1 - d0, c, z, **kw)

    def pair(x0, x1, d0, d1, c, z, **kw):
        box(x0, x1, d0, d1, c, z, **kw)
        box(-x1, -x0, d0, d1, c, z, **kw)

    def shape(pts, c, z, mirror=True):
        for k in (-1, 1) if mirror else (1,):
            poly(p, [(k * x, -u * d) for x, d in pts], c, z)

    def stroke(pts, width, c, z):
        for k in (-1, 1):
            path(p, [(k * x, -u * d) for x, d in pts], width, c, z)

    def roof(x0, x1, d0, sag, rise, th0, th1, tops, bots, c, z):
        def ex(t):
            return x0 + (x1 - x0) * t

        def top(t):
            return d0 + sag * t - (sag + rise) * t**3

        def under(t):
            return top(t) + th0 + (th1 - th0) * t

        outline = [(ex(t), top(t)) for t in tops] + [(ex(t), under(t)) for t in bots]
        shape(outline, c, z)
        return ex, top, under

    # -- slot: dark recess, sill and the lit contact line ------------------
    box(-(s - 0.05), s - 0.05, -1.0, cut + 2.4, ink, 2)
    box(-(s - 0.4), s - 0.4, cut + 2.4, cut + 3.4, lit, 6)
    box(-0.6 * s, 0.6 * s, cut + 1.2, cut + 1.9, channel, 18)

    # -- cheeks and the brass incisions at the gate ends ---------------------
    pair(s, s + cw + 0.9, 0.5, floor, ink, 7)
    pair(s + 0.95, s + cw, 1.3, floor - 0.5, body, 8)
    if rich:
        pair(s + 0.45, s + 1.6, 1.3, floor - 0.5, throat, 9)
        pair(s + 1.6, s + cw, 1.3, 2.0, rim, 9)
    pair(s - 0.42, s + 0.42, 0.0, cut, brass, 16)
    pair(s - 0.22, s + 0.22, 0.0, 2.6, glint, 17, hd=True)
    if rich:
        pair(s - 0.42, s + 2.8, cut - 0.8, cut, brass, 16)
        pair(s + 0.8, s + 2.6, cut + 0.6, cut + 1.3, channel, 18)

    # -- main flared eave, one per side, never touching the cheek ------------
    x0 = s + cw + 1.9
    x1 = reach - 0.3
    d0, sag, rise, th0, th1 = ROOF[kind]
    if rich:
        tops, bots = (0.0, 0.4, 0.75, 1.0), (0.82, 0.42, 0.0)
    else:
        tops, bots = (0.0, 0.55, 1.0), (0.6, 0.0)
    ex, top, under = roof(x0, x1, d0, sag, rise, th0, th1, tops, bots, lit, 13)
    if rich:
        shape(
            [
                (ex(0.03), under(0.03) - 0.5),
                (ex(0.78), under(0.78) - 0.5),
                (ex(0.74), under(0.78) + 0.8),
                (ex(0.03), under(0.03) + 1.5),
            ],
            soffit,
            12,
        )
        stroke([(ex(t), top(t) + 0.4) for t in (0.08, 0.5, 0.92)], 0.55, rim, 14)
    else:
        stroke([(ex(0.05), under(0.05) + 0.3), (ex(0.55), under(0.55) + 0.3)], 1.2, soffit, 12)
        stroke([(ex(0.1), top(0.1) + 0.4), (ex(0.85), top(0.85) + 0.4)], 0.55, rim, 14)

    # -- bracket stack (arm, bearing block, capital) with open slits ---------
    bw = 0.5 * (x1 - x0)
    xa, xw = x0, x0 + bw
    xb = xa + 0.5 * bw  # t = 0.25 along the eave
    db = under(0.25)
    if rich:
        pair(xb - 3.2, xb + 3.2, db + 1.1, db + 2.5, lit, 11)
        pair(xb - 1.6, xb + 1.6, db + 2.85, db + 3.9, body, 11)
        pair(xb - 2.4, xb + 2.4, db + 4.25, db + 5.6, lit, 11)
        top_body = db + 5.6
    else:
        pair(xb - 3.2, xb + 3.2, db + 0.6, db + 1.9, lit, 11)
        pair(xb - 2.2, xb + 2.2, db + 2.25, db + 3.6, body, 11)
        top_body = db + 3.6

    # -- pier panel: ink only shows as cast shadow on the outer and lower side
    pair(xa, xw, top_body, floor, ink, 3)
    pair(xa, xw - 0.9, top_body, floor - 0.6, body, 4)
    if rich:
        pair(xw - 1.8, xw - 0.9, top_body, floor - 0.6, lit, 5)
    pair(xa + 1.8, xw - 2.4, top_body + 2.4, top_body + 3.1, gold, 6, hd=True)

    # -- kind accents above the roots ------------------------------------
    if kind == "key":
        ex2, top2, _ = roof(
            xw - 1.2,
            x1 - 2.6,
            top_body + 4.2,
            0.6,
            1.0,
            2.8,
            1.2,
            (0.0, 0.55, 1.0),
            (0.6, 0.0),
            lit,
            13,
        )
        stroke([(ex2(0.1), top2(0.1) + 0.35), (ex2(0.85), top2(0.85) + 0.35)], 0.5, rim, 14)
    elif kind == "flight":
        ex2, top2, _ = roof(
            xw - 1.0,
            x1 - 1.2,
            top_body + 3.4,
            1.4,
            1.4,
            2.2,
            0.6,
            (0.0, 0.6, 1.0),
            (0.55, 0.0),
            soffit,
            13,
        )
        stroke([(ex2(0.1), top2(0.1) + 0.35), (ex2(0.88), top2(0.88) + 0.3)], 0.5, rim, 14)

    # -- stepped stone roots, fading into the water ------------------------
    def level(a):
        return FLOOR_LIMIT if a >= 1 else floor + deep * a

    if kind == "touch":
        box(-(xw + 1.6), xw + 1.6, floor, level(0.45), f1, 1)
        box(-(xw - 2.8), xw - 2.8, level(0.45) - 0.1, level(1), f3, 0)
    elif kind == "key":
        box(-(xw + 2.4), xw + 2.4, floor, level(0.34), f1, 2)
        box(-(xw - 0.6), xw - 0.6, level(0.34) - 0.1, level(0.68), f2, 1)
        box(-(xw - 4.5), xw - 4.5, level(0.68) - 0.1, level(1), f3, 0)
        pair(s + 1.0, xw + 1.4, floor, floor + 0.7, lit, 3)
    elif kind == "flight":
        hk = s + cw - 0.5
        box(-(xw + 1.0), xw + 1.0, floor, level(0.3), f1, 2)
        box(-(xw - 2.6), xw - 2.6, level(0.3) - 0.1, level(0.56), f2, 1)
        box(-hk, hk, level(0.56) - 0.1, level(0.8), f3, 0)
        kd = level(0.8) - 0.2
        shape([(-(hk - 1.5), kd), (hk - 1.5, kd), (0.0, FLOOR_LIMIT - 0.3)], f3, 0, mirror=False)
        pair(s + 1.0, xw, floor, floor + 0.7, lit, 3)
    else:  # split: twin legs, the slot gap runs through to the bottom
        g = max(2.0, 0.4 * s)
        pair(g, xw + 1.0, floor, level(0.36), f1, 2)
        pair(g + 1.4, xw + 3.4, level(0.36) - 0.1, level(0.7), f2, 1)
        pair(g + 2.8, xw + 5.8, level(0.7) - 0.1, level(1), f3, 0)
        pair(g + 0.6, xw, floor, floor + 0.7, lit, 3)
