"""Enamel mode signs in gilt apertures, drawn over the original sensors.

A little crown rises. The thin lip catches light. A clear ripple dilates
at the first contact and pulled light then leaves to the back of the shot.
No screen tint or new interaction is used for the portal effects.
"""

from canvas import mix
from layout import X
from render_plan import PORTALS
from vectors import gem

from .atelier import lens, pivot, simulation, streak
from .sigils import glyph

NIGHT = "040c21"
BRONZE = "813f2a"
HONEY = "ffbd62"
IVORY = "fff0b7"


def entrances(p):
    p.entries = {}
    m, _, _ = simulation()
    for beat, _, event, _ in m.portal:
        assert event.i in PORTALS
        key = (event.i, round(event.x, 3))
        assert key not in p.entries
        p.entries[key] = float(beat)
    p.thresholds = {}
    p.narrow = set()
    p.ripples = {}
    p.speed_wakes = {}
    assert len(p.entries) == 52


def crown(p, h, s, c, group):
    with p.place(0, s * (h - 1.75), g=group, z=13):
        # A half-open lotus set into the two gilded ends.
        p.oval(0, 0, 24, 8.5, NIGHT)
        for t in (-1, 1):
            x = t * 6.55
            p.oval(x, -0.32 * s, 10.5, 5.58, BRONZE, 1, -s * t * 17)
            p.oval(x, 0, 10.0, 4.19, HONEY, 2, -s * t * 17)
            p.oval(x, 0.56 * s, 7.6, 1.08, IVORY, 3, -s * t * 16, hd=True)
        gem(p, 0, 1.55 * s, 13, 13.6, p.lights["embers"], 3)
        gem(p, 0, 1.75 * s, 9.6, 9.9, "693323", 4)
        gem(p, 0, 1.9 * s, 6.1, 6.3, c, 5)
        p.oval(-0.55, 2.65 * s, 1.85, 2.67, IVORY, 6, -s * 32, hd=True)


def wash(p, idx, i, c, at, w, h):
    # Follow the measured entry edge, not the middle of the tall portal.
    # Shorten paired exits so their trails do not obscure the next glyph.
    distance = min((t - at for t in p.entries.values() if t > at + 0.003), default=4)
    life = min(0.94, 0.30 + distance * 0.53)
    cold = mix(c, "ffefbd", 0.42)
    breath = p.group()
    chase = p.group()
    trail = p.group()
    origin = pivot(p)
    p.alpha(max(0.012, at - 9.25), breath, 0)
    p.alpha(at - 0.78, breath, 0.91, 0.69)
    p.alpha(at + 0.04, breath, 0, 0.45)
    p.alpha(max(0.012, at - 9.25), chase, 0)
    p.alpha(at - 0.08, chase, 0.93, 0.1)
    p.alpha(at + 0.05, chase, 0, 0.81 * life)
    p.scale(at - 0.01, chase, origin, 1.58, 0.94 * life, ease=3)
    p.alpha(max(0.012, at - 9.25), trail, 0)
    p.alpha(at - 0.02, trail, 1, 0.098)
    p.alpha(at + 0.1, trail, 0, life * 0.80)
    p.move(
        at + 0.006, trail, -40 if i in (99, 101) else -61, 6 if i in (745, 1331) else 0, life, ease=3
    )
    with p.place(z=-18, g=breath):
        p.glow(0, 0, 7.4 * w, 3.63 * h, c, 0, 0.44)
        for s in (-1, 1):
            p.oval(s * 0.95 * w, 0, w * 0.62, h * 1.71, (c, 0.18, True), 1, hd=True)
            p.glow(s * 0.98 * w, 0, 43, 2.67 * h, c, 2, 0.74, hd=True)
    with p.place(z=-14, g=chase):
        # A luminous pressure wave. Its transparent field remains below
        # the color rim, player, mode pin and the approach to the next orb.
        lens(p, 0, 0, 2.18 * w, 2.11 * h, (c, 0.34, True), 1)
        p.glow(0, 0, 4.75 * w, 2.5 * h, cold, 2, 0.46, hd=True)
        for s in (-1, 1):
            p.oval(w * s, 0, 2.68, 0.87 * h, (cold, 0.94, True), 2)
            p.oval(0.8 * w * s, 0.62 * h * s, 2.68, 0.34 * h, (cold, 0.7, True), 2, -7, hd=True)
    with p.place(z=-13, g=trail):
        for s in (-1, 1):
            if i in (286, 287):
                # The two streaks separate on entry to dual, converge on exit.
                a, b = (0.42, 0.09) if i == 286 else (0.08, 0.40)
                streak(p, 4, s * a * h, -46, s * b * h, 2.95, IVORY, 0)
            elif i in (47, 1331, 111):
                p.oval(-12, s * h * 0.64, 3.32, 13, cold, 0, -s * 28)
            else:
                streak(p, 6, s * 0.27 * h, -43, s * 0.25 * h, 2.58, cold, 0)
            gem(p, -20 - 5 * s, s * h * 0.68, 2.87, 5.27, IVORY, 1, hd=True)
            p.dot(-35, s * h * 0.43, 2.46, cold, 1, hd=True)
            p.glow(-14, s * h * 0.45, 54, 26, c, 0, 0.59, hd=True)
        streak(p, 10, 0, -63, 0, 3.91, ("ffefaf", 0.72, True), 1, hd=True)
    p.ripples[idx] = (at, breath, chase, trail, origin, life)


def aperture(p, idx, i, x, h, width):
    c = PORTALS[i]
    # One cube gate shares its exit side with all four native speed arrows.
    # Use a narrower enamel setting there without moving the original sensor.
    narrow = i == 12 and any(q[1] == 1334 and 0 < q[2] - x < 45 for q in p.builtins)
    f = 0.66 if narrow else 1
    if narrow:
        p.narrow.add(idx)
    w = 18.95 * width * f
    at = p.entries[i, round(x, 3)]
    start = len(p.ob)
    assert 0.025 < X.beat(x) - at < 0.23
    wash(p, idx, i, c, at, w, h)
    p.oval(0, 0, 2 * w + 3.3 * f, 2 * h + 3.4, NIGHT, 1)
    p.oval(0, 0, 2 * w, 2 * h, HONEY, 2)
    p.oval(0, 0, 2 * w - 2.75 * f, 2 * h - 3.14, "171027", 3)
    p.oval(0, 0, 2 * w - 4.65 * f, 2 * h - 6, c, 4)
    p.oval(0, 0, 2 * w - 10.13 * f, 2 * h - 13.3, mix(c, NIGHT, 0.76), 5, hd=True)
    p.oval(0, 0, 2 * w - 11.9 * f, 2 * h - 16.4, NIGHT, 6)
    for s in (-1, 1):
        p.oval(
            s * (w - 3.75 * f), 0, 1.48 * f, 0.78 * h, IVORY if s < 0 else ("fff6e1", 0.58), 8, hd=True
        )
        p.oval(s * (w - 0.44 * f), 0, 1.22 * f, 0.71 * h, "ffdaa0", 10, hd=True)
        pin = p.group()
        p.move(at - 0.217, pin, 0, 5.65 * s, 0.34, ease=3)
        p.move(at + 0.23, pin, 0, -5.65 * s, 0.52, ease=1)
        with p.place(s=0.82 if narrow else 1):
            crown(p, h / (0.82 if narrow else 1), s, c, pin)
    if not narrow:
        with p.place(z=7, hd=True):
            watermark(p, w, h, c, p.ripples[idx][1])
    with p.place(z=23, s=0.84 if narrow else 1):
        glyph(p, i, c)
    p.thresholds[idx] = (start, len(p.ob), at, i)


def slipstream(p, idx, i, b, hue, n, h):
    """Speed gates shed two ribbons of foam. Slower currents flow inward."""
    at = round(b)
    assert 0 < b - at < 0.30
    first = len(p.ob)
    swell = p.group()
    p.alpha(at - 7.5, swell, 0)
    p.alpha(at - 0.41, swell, 0.78, 0.38)
    p.alpha(at + 0.08, swell, 0, 0.77)
    p.glow(0, 0, 118, 4.3 * h, hue, 0, 0.56, g=swell)
    trails = []
    for s in (-1, 1):
        g = p.group()
        trails.append(g)
        # Native chevrons stay visible even at the strongest accent.
        gem(p, 0, s * h, 19 + n * 4, 2.13, "d99443", 1)
        gem(p, 0, s * (h + 1), 5.7, 5.9, "ffd584", 2)
        dx = -(28 + 8 * n)
        dy = s * (9 + 3 * n)
        if i == 200:
            dy = -s * 15
        p.move(at - 0.025, g, dx, dy, 0.78, ease=3)
        with p.place(0, h * s, z=1, g=[g, swell]):
            streak(p, 14, 0, -33 - 4 * n, -3 * s, 2.82, p.lights["foam"], 0)
            p.glow(-14, 0, 88, 20, hue, 0, 0.66, hd=True)
            streak(p, 0, 5 * s, -24, 3 * s, 1.18, IVORY, 1, hd=True)
            p.dot(-34, 5.37 * s, 2.83, IVORY, 1, hd=True)
    p.speed_wakes[idx] = (first, len(p.ob), at, swell, *trails)


def watermark(p, w, h, c, approach):
    """Two engraved waves on the inner wall of the gate, lit on entry."""
    # The glyph lives above everything, inside the empty middle third.
    for j in (-1, 1):
        y = j * h
        r = w - 5.8
        a = -j
        p.glow(0, y * 0.64, 2 * r, 0.41 * h, c, 0, 0.39)
        for side in (-1, 1):
            x = 0.75 * side * r
            streak(p, x, 0.502 * y, 0.15 * x, 0.788 * y, 1.33, "e9ac5a", 1)
            streak(p, 0.67 * x, 0.476 * y, 0.33 * x, 0.653 * y, 0.82, IVORY, 1)
            p.dot(x * 0.67, 0.415 * y, 1.31, HONEY, 1)
            p.oval(side * w * 0.915, 0.37 * y, 2.77, 8.3, BRONZE, 2, j * side * 9)
            p.oval(side * w * 0.915, 0.37 * y, 1.82, 6.4, IVORY, 3, j * side * 9)
        gem(p, 0, 0.655 * y, r * 0.61, 0.189 * h, "cf8242", 3)
        gem(p, 0, 0.655 * y, r * 0.395, 0.133 * h, NIGHT, 4)
        with p.place(g=approach):
            p.oval(0, 0.638 * y, 1.7, 0.13 * h, c, 5)
            p.glow(0, y * 0.637, 1.61 * r, 0.52 * h, c, 5, 0.91)
            for k in (-1, 1):
                p.oval(k * (w + 0.69), j * h * 0.31, 1.9, h * 0.205, IVORY, 4, -a * k * 7)
                p.dot(k * w * 0.808, j * h * 0.591, 2.68, "fff8ce", 4)
