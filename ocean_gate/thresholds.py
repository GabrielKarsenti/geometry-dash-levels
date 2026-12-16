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
    assert len(p.entries) == 50


def crown(p, h, s, c, group):
    # Twin up-swept flukes nest precisely on the existing sensor.
    with p.place(0, s * (h - 1.75), g=group, z=12):
        for k in (-1, 1):
            a = -k * s * 24
            p.oval(k * 6.25, -s * 1.47, 14.74, 5.32, NIGHT, 1, a)
            p.oval(k * 6.64, -s * 1.22, 12.62, 3.82, HONEY, 2, a)
            p.oval(k * 8.01, -s * 1.50, 7.94, 1.66, BRONZE, 3, a, hd=True)
            p.dot(k * 11.85, -s * 3.38, 1.9, IVORY, 5, hd=True)
        gem(p, 0, 1.32 * s, 16.83, 14.51, NIGHT, 3)
        gem(p, 0, 1.62 * s, 13.53, 11.89, HONEY, 4)
        gem(p, 0, 1.81 * s, 10.37, 8.72, BRONZE, 5)
        gem(p, 0, 1.82 * s, 7.69, 6.31, c, 6)
        p.oval(-0.59, 2.49 * s, 3.37, 1.46, IVORY, 7, -s * 14, hd=True)


def glass(p, w, h, c, i, f):
    """A pool of pigment, wave reflection and glints on the curved brass."""
    from .atelier import path

    well = mix(c, "102450", 0.60)
    glow = mix(c, "7ccedf", 0.42)
    warm = mix(c, HONEY, 0.7)
    d = w * 0.67
    for u in (1, -1):
        p.shape(1888, 0, u * h * 0.51, 1.39 * w, 0.79 * h, (well, 0.88), 7)
        p.shape(1888, -0.12 * w, u * h * 0.56, 0.91 * w, 0.43 * h, (glow, 0.34), 8, hd=True)
        # A strip of reflection confined to the glass.
        p.oval(-0.526 * w, u * 0.46 * h, 1.3 * f, h * 0.44, (IVORY, 0.41), 9, -u * 6, hd=True)
        if f < 0.88:
            continue
        j = -u
        p.oval(j * 0.956 * w, u * 0.27 * h, 5.28 * f, 8.56, BRONZE, 9, 4 * j * u)
        p.oval(j * 0.956 * w, u * 0.27 * h, 3.36 * f, 6.84, HONEY, 10, 4 * j * u)
        p.oval(j * 0.956 * w, u * 0.27 * h, 2.04 * f, 3.07, IVORY, 11, 4 * j * u, hd=True)
    with p.place(hd=True):
        # Broken contours use one point of light. No line through the pictogram.
        path(
            p,
            [
                (-0.90 * d, -0.48 * h),
                (-0.44 * d, -0.61 * h),
                (-0.16 * d, -0.62 * h),
                (0.21 * d, -0.57 * h),
                (0.48 * d, -0.56 * h),
                (0.81 * d, -0.64 * h),
            ],
            0.84 * f,
            (warm, 0.82),
            10,
        )
        path(
            p,
            [
                (-0.73 * d, -0.575 * h),
                (-0.38 * d, -0.676 * h),
                (-0.06 * d, -0.68 * h),
                (0.39 * d, -0.625 * h),
                (0.71 * d, -0.67 * h),
            ],
            0.52 * f,
            (IVORY, 0.67),
            11,
        )
        gem(p, 0, 0.627 * h, 1.74 * f, 6.45, IVORY, 11)
        gem(p, -0.18, 0.627 * h, 5.53 * f, 0.82, warm, 11)
        p.dot(0, 0.442 * h, 1.52 * f, warm, 10)
        p.dot(0.23 * d, 0.523 * h, 0.88 * f, IVORY, 10)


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
    p.alpha(at - 0.08, chase, 0.74, 0.1)
    p.alpha(at + 0.05, chase, 0, 0.81 * life)
    p.scale(at - 0.01, chase, origin, 1.35, 0.94 * life, ease=3)
    p.alpha(max(0.012, at - 9.25), trail, 0)
    p.alpha(at - 0.02, trail, 0.62, 0.098)
    p.alpha(at + 0.1, trail, 0, life * 0.80)
    p.move(
        at + 0.006, trail, -40 if i in (99, 101) else -61, 6 if i in (745, 1331) else 0, life, ease=3
    )
    # The entry catches only its own pool of light. A low-opacity ink wash
    # recedes on contact, behind the frame, floor and dangers.
    p.shape(1888, 0, 0, 8.95 * w, 4.8 * h, ("020921", 0.34), -99 - p.z, g=breath, hd=True)
    with p.place(z=-18, g=breath):
        p.glow(0, 0, 7.4 * w, 3.63 * h, c, 0, 0.44)
    with p.place(z=-14, g=chase):
        # A luminous pressure wave. Its transparent field remains below
        # the color rim, player, mode pin and the approach to the next orb.
        lens(p, 0, 0, 2.18 * w, 2.11 * h, (c, 0.34, True), 1)
        p.glow(0, 0, 4.75 * w, 2.5 * h, cold, 2, 0.26, hd=True)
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
    glass(p, w, h, c, i, f)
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
    """An enamel collar catches the player's light. Keep the center empty."""
    from .damascene import shrinepins

    shrinepins(p, w, h, c)
    with p.place(g=approach):
        for j in (-1, 1):
            p.glow(0, j * h * 0.721, w * 1.56, h * 0.5, c, 5, 0.83)
            for k in (-1, 1):
                p.oval(k * (w + 0.47), j * h * 0.31, 1.85, h * 0.211, IVORY, 4, j * k * 7)
                streak(p, k * 0.42 * w, j * h * 0.76, k * 0.27 * w, j * h * 0.86, 0.89, "fff4be", 6)
