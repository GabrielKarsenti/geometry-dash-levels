"""Silt: the drowned gate seen again in the still water under the horizon.

reflection(p, late) paints an inverted ink-wash reflection of the distant
torii (x 0, height about 70) and its two flank shrines (x about -67 and +67)
below the lowering half of the door, local origin (0, 0) on the horizon, y up.

The image is cut like a woodblock: seven fixed ripple lines slice every
upright, each slice is shifted a little sideways, and a few of those cuts
carry a thin tapered streak of light on the water. Below the gate the
pillars dissolve into fading drips. Verticals dominate on purpose, so the
reflection reads between the horizontal puzzle rails instead of copying them.

late=False: moonlit first visit, cold ink blue with silver-teal light.
late=True: molten sunrise second visit, plum ink with ember and amber light.

Bounds: x -245..245, y -150..-1, z 8..22, all clamped in the helpers.
Static art only. No lights, triggers, animation or full-area cover.
"""

import itertools

from vectors import poly as _cut

from .atelier import mist, streak

X0, X1, Y0, Y1 = -245.0, 245.0, -150.0, -1.0
EDGE = 0.6  # covers line end overhang and triangle bleed
K = 0.94  # reflections sit slightly flattened on the water

# Ripple lines (reflected y) and the sideways drift of each band between them.
CUTS = (-7.0, -20.0, -34.0, -53.0, -79.0, -106.0, -131.0)
SWAY = (0.0, 0.8, -1.1, 1.4, -1.7, 2.2, -2.6, 2.9)
GAP = 2.4

MOON = {
    "deep": "10304a",
    "wash": "0e2a40",
    "far": "0f283d",
    "body": "13324b",
    "rim": "235a6e",
    "cut": ("5fa4b0", 0.38),
    "cut2": ("3c7a8a", 0.34),
    "glint": ("a8dcd8", 0.42),
}
DAWN = {
    "deep": "34172e",
    "wash": "2c1429",
    "far": "2b1528",
    "body": "37192c",
    "rim": "7a3a26",
    "cut": ("e0843f", 0.4),
    "cut2": ("a8562f", 0.36),
    "glint": ("ffc27a", 0.46),
}

# Light on water: (x, reflected y, length, thickness, colour key).
LIGHT = (
    (-4, -7, 172, 1.4, "cut2"),
    (6, -20, 88, 1.5, "cut"),
    (-10, -34, 150, 1.2, "cut2"),
    (3, -53, 64, 1.6, "cut"),
    (-2, -79, 168, 1.1, "cut2"),
    (14, -106, 96, 1.0, "cut2"),
    (-20, -131, 58, 0.9, "cut2"),
)
# Brighter slivers riding a few of those cuts, high detail only.
GLINTS = ((-9, -20, 22, 0.9), (5, -53, 16, 0.9), (-62, -34, 14, 0.8), (72, -79, 18, 0.8))


def _z(z):
    return max(8, min(22, z))


def _band(y):
    return sum(1 for c in CUTS if c > y)


def _slices(top, bot):
    """Split a reflected vertical run into ripple slices: (top, bottom, drift)."""
    edges = [top] + [c for c in CUTS if bot < c < top] + [bot]
    out = []
    for a, b in itertools.pairwise(edges):
        hi = a - (GAP * 0.5 if a != top else 0)
        lo = b + (GAP * 0.5 if b != bot else 0)
        if hi - lo > 0.8:
            out.append((hi, lo, SWAY[_band((hi + lo) * 0.5)]))
    return out


def _vbar(p, x, top, bot, w, col, z, hd=None):
    top, bot = min(top, Y1 - EDGE), max(bot, Y0 + EDGE)
    if top - bot < 0.6:
        return
    x = max(X0 + w * 0.5 + EDGE, min(X1 - w * 0.5 - EDGE, x))
    p.line(x, top, x, bot, w, col, _z(z), hd=hd)


def _hbar(p, a, b, y, w, col, z, hd=None):
    a, b = max(min(a, b), X0 + EDGE), min(max(a, b), X1 - EDGE)
    if b - a < 0.6:
        return
    y = max(Y0 + w * 0.5 + EDGE, min(Y1 - w * 0.5 - EDGE, y))
    p.line(a, y, b, y, w, col, _z(z), hd=hd)


def _vdrip(p, x, top, bot, w, col, z, hd=None):
    top, bot = min(top, Y1 - EDGE), max(bot, Y0 + EDGE)
    if top - bot < 0.6:
        return
    x = max(X0 + w * 0.5 + EDGE, min(X1 - w * 0.5 - EDGE, x))
    streak(p, x, top, x, bot, w, col, _z(z), hd=hd)


def _hstreak(p, x, y, length, w, col, z, hd=None):
    a = max(x - length * 0.5, X0 + EDGE)
    b = min(x + length * 0.5, X1 - EDGE)
    if b - a < 0.6:
        return
    y = max(Y0 + w * 0.5 + EDGE, min(Y1 - w * 0.5 - EDGE, y))
    streak(p, a, y, b, y, w, col, _z(z), hd=hd)


def _shape(p, pts, col, z, hd=None):
    pts = [(max(X0 + EDGE, min(X1 - EDGE, x)), max(Y0 + EDGE, min(Y1 - EDGE, y))) for x, y in pts]
    _cut(p, pts, col, _z(z), hd=hd)


def _shrine(p, cx, levels, c):
    """A small pagoda upside down: body slices, eaves flaring down, a fading spire."""
    eaves = [8 + 13 * i for i in range(levels)]
    ridge = eaves[-1] + 4
    for top, bot, dx in _slices(-1.6, -K * ridge):
        _vbar(p, cx + dx, top, bot, 7, c["far"], 15)
    for i, ye in enumerate(eaves):
        hw = 13.5 - 2.4 * i
        y = -K * ye
        dx = SWAY[_band(y - 1.5)]
        _shape(
            p,
            [
                (cx + dx - hw, y - 0.8),
                (cx + dx + hw, y - 0.8),
                (cx + dx + 0.42 * hw, y - 4),
                (cx + dx - 0.42 * hw, y - 4),
            ],
            c["far"],
            16,
        )
    y = -K * ridge
    _vdrip(p, cx + SWAY[_band(y - 4)], y - 0.5, y - 12, 1.6, c["far"], 16)
    # The shrine dissolves deeper in two short drips.
    _vdrip(p, cx + SWAY[_band(y - 18)], y - 15, y - 30, 2.4, c["far"], 15, hd=True)


def _kasagi(p, c):
    """Top beam reflected: tips sweep downward, broken by the water into three."""

    def sweep(u):
        return max(0.0, (abs(u) - 28) / 19) ** 2 * 5

    def upper(u):
        return -K * (65 + sweep(u) + max(0.0, abs(u) - 41) * 0.75)

    def lower(u):
        return -K * (69.5 + sweep(u))

    for xs, dx, dy in (
        ((-47, -40, -28, -13), -1.7, 0.0),
        ((-11, 11), -0.5, 0.4),
        ((13, 28, 40, 47), -2.4, -0.3),
    ):
        top = [(u + dx, upper(u) + dy) for u in xs]
        bottom = [(u + dx, lower(u) + dy) for u in reversed(xs) if abs(u) < 47]
        _shape(p, top + bottom, c["body"], 18)
    # Shimaki, the thin lower beam under the kasagi.
    y = -K * 62.5
    _hbar(p, -33, 33, y, 2, c["body"], 18)


def _gate(p, late, c):
    for s in (-1, 1):
        # Pillars lean in toward the top, so their reflections lean in going down.
        for i, (top, bot, dx) in enumerate(_slices(-1.6, -K * 63)):
            Y = -(top + bot) * 0.5 / K
            x = s * (24.5 - 0.035 * Y) + dx
            w = 5.4 - 0.012 * Y
            _vbar(p, x, top, bot, w, c["body"], 17)
            if i < 3:
                # Rim of light on the inner edge, the side facing the halo.
                _vbar(p, x - s * (w * 0.5 - 0.45), top, bot, 0.9, c["rim"], 19, hd=True)
        # Below the beam the pillar keeps falling into the dark as broken drips.
        for top, bot, w in ((-82, -103, 2.6), (-109, -128, 1.8), (-134, -146, 1.2)):
            dx = SWAY[_band((top + bot) * 0.5)]
            _vdrip(p, s * 22 + dx, top, bot, w, c["far"], 15, hd=w < 1.5)
    y = -K * 49
    dx = SWAY[_band(y)]
    _hbar(p, -35 + dx, 35 + dx, y, 2.8, c["body"], 17)
    for top, bot, dx in _slices(-K * 52, -K * 61):
        _vbar(p, dx, top, bot, 4, c["body"], 17)
    _kasagi(p, c)
    if late:
        # Sunrise catches the underside of the beam: one ember line on the water.
        _hstreak(p, -1.2, -K * 64.6, 58, 0.8, c["rim"], 19, hd=True)


def reflection(p, late=False):
    c = DAWN if late else MOON
    # Long faint smears under the dark water mist give the image depth.
    _vdrip(p, 0, -4, -146, 26, c["deep"], 9)
    for s in (-1, 1):
        _vdrip(p, s * 67, -4, -118, 14, c["deep"], 9)
    # One soft pool of ink binds the three reflections together.
    mist(p, 0, -48, 190, 88, (c["wash"], 0.5), 14)
    _shrine(p, -67, 2, c)
    _shrine(p, 67, 3, c)
    _gate(p, late, c)
    for x, y, length, w, key in LIGHT:
        _hstreak(p, x, y, length, w, c[key], 20)
    for x, y, length, w in GLINTS:
        _hstreak(p, x, y, length, w, c["glint"], 21, hd=True)
