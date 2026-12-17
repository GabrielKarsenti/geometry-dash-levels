"""Contact-based light and spray for the interior of each gate."""

from canvas import mix
from render_plan import PORTALS

from .atelier import pivot, simulation, streak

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
    p.ripples = {}
    p.speed_wakes = {}
    assert len(p.entries) == 53


def wash(p, idx, i, c, at, w, h):
    # Follow the measured entry edge, not the middle of the tall portal.
    # Shorten paired exits so their trails do not obscure the next glyph.
    distance = min((t - at for t in p.entries.values() if t > at + 0.003), default=4)
    life = min(0.94, 0.30 + distance * 0.53)
    twin = i in (286, 287) and 148 < at < 152
    if twin:
        life = min(life, 0.41)
    cold = mix(c, "ffefbd", 0.42)
    breath = p.group()
    chase = p.group()
    trail = p.group()
    origin = pivot(p)
    p.alpha(max(0.012, at - 9.25), breath, 0)
    p.alpha(at - 0.78, breath, 0.67 if twin else 0.91, 0.69)
    p.alpha(at + 0.04, breath, 0, 0.45)
    p.alpha(max(0.012, at - 9.25), chase, 0)
    p.alpha(at - 0.08, chase, 0.48 if twin else 0.74, 0.1)
    p.alpha(at + 0.05, chase, 0, 0.81 * life)
    p.scale(at - 0.01, chase, origin, 1.35, 0.94 * life, ease=3)
    p.alpha(max(0.012, at - 9.25), trail, 0)
    p.alpha(at - 0.02, trail, 0.43 if twin else 0.62, 0.098)
    p.alpha(at + 0.1, trail, 0, life * 0.80)
    p.move(
        at + 0.006, trail, -40 if i in (99, 101) else -61, 6 if i in (745, 1331) else 0, life, ease=3
    )
    # A shaft of light, followed by a brief splash inside the open bay.
    with p.place(z=-18, g=breath):
        p.glow(0, 0, 4.8 * w, 2.88 * h, c, 0, 0.42)
        p.rect(0, 0, 1.72 * w, 1.75 * h, (c, 0.071, True), 1)
    with p.place(z=-14, g=chase):
        p.glow(0, 0, 2.37 * w, 2.76 * h, cold, 1, 0.55)
        for side in (-1, 1):
            streak(p, side * 0.63 * w, -h * 0.65, side * 0.65 * w, h * 0.66, 1.7, (cold, 0.7, True), 2)
            streak(p, side * 0.30 * w, h * 0.54, side * 0.33 * w, -h * 0.13, 1.15, IVORY, 2, hd=True)
    with p.place(z=-13, g=trail):
        for s in (-1, 1):
            if i in (286, 287):
                # The two streaks separate on entry to dual, converge on exit.
                a, b = (0.42, 0.09) if i == 286 else (0.08, 0.40)
                hue = ("ffbc6d" if s > 0 else "77eee8") if twin else IVORY
                streak(p, 4, s * a * h, -46, s * b * h, 2.95, hue, 0)
            elif i in (47, 1331, 111):
                p.oval(-12, s * h * 0.64, 3.32, 13, cold, 0, -s * 28)
            else:
                streak(p, 6, s * 0.27 * h, -43, s * 0.25 * h, 2.58, cold, 0)
    p.ripples[idx] = (at, breath, chase, trail, origin, life)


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
