"""Weeping undersides for solitary floor ledges.

Called inside a lacquer.runway local frame (origin on the collision line,
centred on the ledge, y up). Everything hangs from the jade underside:

* water scenes: a thread of water forms, lets one glimmer fall on the beat,
  and the glimmer opens into a small elliptical ripple below;
* temple / warm scenes: a small bronze censer on a cord wakes on the beat
  and lets two curls of luminous incense pool along the underside.

Inner frame is shifted to y = -d + 2, so all art lives in y in [-41, 0] there
(world local [-d - 39, -d + 2]), |x| < 0.41 * w, z 1..12. Moving pieces are
checked at both ends of their travel.
"""

from math import cos, radians, sin

from vectors import bezier

from .atelier import pivot, streak, taper

# Biomes where incense replaces water: the furnace shrine, the two seal
# temples (memory) and the sunset ship.
TEMPLE = ("furnace", "memory", "ship")

# Water: thread, bead, highlight, additive glow, ripple.
COOL = ("7fc4d6", "a6dceb", "e4f8ff", "8fdcf2", "93d6e6")
JADE = ("6fc8b6", "a3e3d6", "e2fff6", "86e8d2", "8fd8c8")
WATER = {"dive": COOL, "whale": COOL, "glass": COOL}

# Incense: smoke body and its lit edge.
SMOKE = {"memory": ("d3c8e3", "efe8fa")}
WARM_SMOKE = ("e4d0b2", "fbeed8")

CORD = "6b5235"
BODY = "4a3226"
BRASS = "9a6a3c"
EMBER = "d48f58"
EMBER_LOW = "b37548"
EMBER_GLOW = "ffb070"


def _ellipse(cx, cy, rx, ry, a0, a1, n=6):
    return [
        (cx + rx * cos(radians(a0 + (a1 - a0) * i / n)), cy + ry * sin(radians(a0 + (a1 - a0) * i / n)))
        for i in range(n + 1)
    ]


def _water(p, w, b, kind, x0, side, pre):
    thread, bead, hi, glow, ripple = WATER.get(kind, JADE)
    k = p.s

    # Threads forming on the underside. One long, one short and inward.
    g_thread = p.group()
    p.alpha(pre, g_thread, 0)
    p.alpha(b - 3.2, g_thread, 1, 2.2)
    p.alpha(b + 1.6, g_thread, 0, 1.8)
    x1 = x0 - side * 6.0
    with p.place(g=g_thread):
        p.oval(x0, -1.0, 3.4, 1.4, (thread, 0.5), 3)
        taper(
            p,
            [(x0, -0.5), (x0 + side * 0.35, -4.0), (x0 + side * 0.15, -8.0), (x0, -11.0)],
            [1.1, 0.8, 0.55, 0.35],
            (thread, 0.6),
            4,
        )
        p.line(x0 - 0.2, -1.4, x0 - 0.05, -7.5, 0.28, (hi, 0.5), 5, hd=True)
        p.oval(x1, -0.9, 2.4, 1.1, (thread, 0.5), 3)
        taper(p, [(x1, -0.5), (x1 - side * 0.2, -3.5), (x1, -6.2)], [0.8, 0.5, 0.3], (thread, 0.6), 4)
        p.dot(x1, -6.9, 1.5, (bead, 0.75), 6)

    # The single glimmer: swells at the tip, released exactly on the beat.
    g_drop = p.group()
    p.alpha(pre, g_drop, 0)
    p.alpha(b - 2.6, g_drop, 1, 1.8)
    p.move(b, g_drop, 0, -21 * k, 0.72, ease=2)
    p.alpha(b + 0.55, g_drop, 0, 0.25)
    with p.place(g=g_drop):
        streak(p, x0, -10.6, x0, -13.4, 1.5, (bead, 0.8), 7)
        p.dot(x0, -13.2, 2.4, (bead, 0.85), 8)
        p.dot(x0 - 0.45, -12.75, 0.7, (hi, 0.9), 9)
        p.glow(x0, -13.0, 6, 6, glow, 10, 0.22, hd=True)

    # A flat ripple where it lands, opening outward about its own centre.
    yr = -34.5
    hub = pivot(p, x0, yr)
    p.alpha(b + 2.4, hub, 0)
    g_rip = p.group()
    p.alpha(pre, g_rip, 0)
    p.alpha(b + 0.7, g_rip, 1, 0.12)
    p.scale(b + 0.7, g_rip, hub, 1.7, 1.5, ease=3)
    p.alpha(b + 1.0, g_rip, 0, 1.3)
    with p.place(g=g_rip):
        taper(
            p,
            _ellipse(x0, yr, 5.0, 1.25, 200, 340),
            [0.12, 0.4, 0.62, 0.7, 0.62, 0.4, 0.12],
            (ripple, 0.5),
            6,
        )
        taper(
            p,
            _ellipse(x0, yr, 5.0, 1.25, 25, 155),
            [0.1, 0.28, 0.42, 0.48, 0.42, 0.28, 0.1],
            (ripple, 0.28),
            6,
        )
        streak(p, x0 - 2.2, yr, x0 + 2.2, yr, 0.5, (hi, 0.45), 7, hd=True)


def _wisp(p, x, y, k, sc, body, edge, z):
    pts = bezier(
        (x + k * 0.8 * sc, y),
        (x + k * 4.0 * sc, y + 2.0 * sc),
        (x + k * 1.5 * sc, y + 4.6 * sc),
        (x + k * 9.0 * sc, y + 5.6 * sc),
        n=8,
    )
    widths = [v * sc for v in (0.25, 0.7, 1.2, 1.6, 1.8, 1.7, 1.4, 1.0, 0.45)]
    taper(p, pts, widths, (body, 0.32), z)
    taper(p, pts, [v * 0.35 for v in widths], (edge, 0.4), z + 1, hd=True)


def _incense(p, w, b, kind, xc, side, pre):
    body, edge = SMOKE.get(kind, WARM_SMOKE)
    k = p.s

    # The censer itself is still; only its breath moves.
    p.line(xc, -0.4, xc, -8.4, 0.6, CORD, 2)
    p.oval(xc, -12.2, 7.2, 5.6, BODY, 3)
    streak(p, xc - 2.4, -8.9, xc + 2.4, -8.9, 1.5, BRASS, 4)
    streak(p, xc - 1.8, -15.2, xc + 1.8, -15.2, 1.0, CORD, 4)
    p.rect(xc, -10.4, 7.6, 1.0, BRASS, 5)
    streak(p, xc - 3.0, -11.4, xc - 1.2, -14.2, 0.5, (edge, 0.35), 6, hd=True)

    # Embers wake on the beat.
    g_ember = p.group()
    p.alpha(pre, g_ember, 0)
    p.alpha(b - 0.6, g_ember, 1, 0.6)
    p.alpha(b + 1.2, g_ember, 0, 2.2)
    with p.place(g=g_ember):
        p.rect(xc, -12.0, 3.4, 0.55, EMBER, 6)
        p.rect(xc, -13.1, 2.2, 0.45, EMBER_LOW, 6)
        p.glow(xc, -12.4, 9, 7, EMBER_GLOW, 7, 0.2, hd=True)

    # Two curls of incense: one long inward, one short outward, half a beat apart.
    g_in = p.group()
    p.alpha(pre, g_in, 0)
    p.alpha(b, g_in, 0.85, 0.9)
    p.move(b, g_in, -side * 7 * k, 2.0 * k, 3.0, ease=3)
    p.alpha(b + 1.6, g_in, 0, 1.4)
    with p.place(g=g_in):
        _wisp(p, xc, -9.2, -side, 1.0, body, edge, 8)

    g_out = p.group()
    p.alpha(pre, g_out, 0)
    p.alpha(b + 0.45, g_out, 0.75, 0.9)
    p.move(b + 0.45, g_out, side * 3 * k, 1.6 * k, 2.8, ease=3)
    p.alpha(b + 1.9, g_out, 0, 1.3)
    with p.place(g=g_out):
        _wisp(p, xc, -9.4, side, 0.7, body, edge, 10)


def weep(p, w, d, s, b, kind):
    """A quiet reaction hanging beneath a solitary floor ledge, timed to beat b."""
    if s != 1 or w < 90 or not 4.0 <= b <= 183.0:
        return
    if p.ox + 0.41 * w * abs(p.s) > 34811:
        return
    side = 1 if int(b) % 2 == 0 else -1
    x0 = side * min(0.2 * w, 22.0)
    pre = max(0.03, b - 6.6)
    with p.place(0, -d + 2):
        if kind in TEMPLE:
            _incense(p, w, b, kind, x0, side, pre)
        else:
            _water(p, w, b, kind, x0, side, pre)
