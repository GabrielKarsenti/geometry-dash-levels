"""Awash: light moving through a submerged surface, drawn inside a dark field.

Two snaking rows of broken ripple streaks, a few bright cores, one ripple
shadow and three filtered slanting caustic planes. Static art only; the
client animates it. Local x is centred, depth u grows away from the
playable surface, and local y = -s * u (s=+1 floor, s=-1 ceiling).
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin

from vectors import gem

# Per variant, in normalised coordinates: xn in [-1, 1] of the half span,
# f in [0, 1] of the depth band. Angles are in (x, u) space, degrees.
LOOKS = (
    {
        # Caustic planes: (xn, f, angle, width as a fraction of d).
        "planes": ((-0.60, 0.50, 60, 0.12), (-0.02, 0.52, 64, 0.085), (0.50, 0.48, 57, 0.11)),
        # A filtered hairline beside one plane: (xn, f, angle).
        "edge": (0.07, 0.50, 64),
        # Upper row: centre, amplitude, frequency, phase, then the broken spans.
        "upper": (0.30, 0.13, 1.7, 0.2),
        "upper_spans": (
            (-0.92, -0.64, 0.90),
            (-0.50, -0.20, 1.10),
            (-0.07, 0.17, 1.00),
            (0.33, 0.66, 1.05),
        ),
        "lower": (0.70, 0.10, 1.3, 1.1),
        "lower_spans": ((-0.80, -0.52), (-0.28, 0.02), (0.20, 0.48), (0.64, 0.90)),
        "cores": (1, 2, 3),
        "shadow": (-0.45, 0.35, 0.47),
    },
    {
        "planes": ((-0.42, 0.50, -58, 0.11), (0.12, 0.50, -63, 0.09), (0.66, 0.52, -55, 0.12)),
        "edge": (-0.50, 0.50, -58),
        "upper": (0.34, 0.12, 1.5, 0.9),
        "upper_spans": (
            (-0.86, -0.55, 1.00),
            (-0.38, -0.10, 0.92),
            (0.06, 0.38, 1.10),
            (0.55, 0.84, 0.95),
        ),
        "lower": (0.68, 0.11, 1.9, 0.3),
        "lower_spans": ((-0.66, -0.36), (-0.10, 0.16), (0.40, 0.70)),
        "cores": (0, 2, 3),
        "shadow": (-0.20, 0.60, 0.50),
    },
)


def pool(p, w, d, s, field, lit, shine, variant):
    look = LOOKS[int(variant) % 2]
    half = 0.43 * w
    top = 0.21 * d
    bottom = 0.64 * d
    band = bottom - top
    pad = 0.08
    stroke = min(1.6, max(1.0, 0.058 * d))

    def put(xn, f, length, width, angle, color, z, line=False):
        """Fit the whole rotated rectangle, overhang included, inside the band."""
        c = abs(cos(radians(angle)))
        n = abs(sin(radians(angle)))
        extra = 0.12 if line else 0.0
        room_x = 2 * (half - pad) - width * n
        room_u = band - 2 * pad - width * c
        if room_x <= 0 or room_u <= 0:
            return
        limit = min(room_x / c if c > 1e-6 else 1e9, room_u / n if n > 1e-6 else 1e9) - extra
        length = min(length, limit)
        if length < 0.6:
            return
        ex = (length + extra) * 0.5 * c + width * 0.5 * n
        eu = (length + extra) * 0.5 * n + width * 0.5 * c
        x = min(max(xn * half, -half + pad + ex), half - pad - ex)
        u = min(max(top + f * band, top + pad + eu), bottom - pad - eu)
        ca, sa = cos(radians(angle)), sin(radians(angle))
        if line:
            dx, dy = length * 0.5 * ca, -s * length * 0.5 * sa
            p.line(x - dx, -s * u - dy, x + dx, -s * u + dy, width, color, z)
        else:
            gem(p, x, -s * u, length, width, color, z, degrees(atan2(-s * sa, ca)))

    def wave(params):
        mid, amp, freq, phase = params
        return lambda xn: mid + amp * sin(pi * (freq * xn + phase))

    def span(curve, a, b, width, color, z, shrink=1.0):
        if shrink < 1:
            m, r = (a + b) * 0.5, (b - a) * 0.5 * shrink
            a, b = m - r, m + r
        fa, fb = curve(a), curve(b)
        dx, du = (b - a) * half, (fb - fa) * band
        put((a + b) * 0.5, (fa + fb) * 0.5, hypot(dx, du), width, degrees(atan2(du, dx)), color, z)

    # Filtered slanting caustic planes, faint and long; the band clips them.
    for j, (xn, f, angle, frac) in enumerate(look["planes"]):
        put(xn, f, 2 * band, frac * d, angle, (lit, 0.15), 1 + j)
    xn, f, angle = look["edge"]
    put(xn, f, 2 * band, 0.8, angle, (shine, 0.17), 4, line=True)

    # One ripple shadow filters the planes where it crosses them.
    upper = wave(look["upper"])
    lower = wave(look["lower"])
    a, b, f = look["shadow"]
    put((a + b) * 0.5, f, (b - a) * half, 0.8 * stroke, 0, (field, 0.5), 5)

    # Deeper, dimmer snaking row.
    for k, (a, b) in enumerate(look["lower_spans"]):
        span(lower, a, b, 0.85 * stroke, (lit, 0.27), 6 + k % 2)

    # Upper row of broken streaks near the surface.
    spans = look["upper_spans"]
    for k, (a, b, m) in enumerate(spans):
        span(upper, a, b, m * stroke, (lit, 0.39), 8 + k % 2)

    # Bright cores riding the upper row only.
    for k in look["cores"]:
        a, b, _ = spans[k]
        span(upper, a, b, max(0.72, 0.6 * stroke), (shine, 0.32), 11 + k % 2, shrink=0.55)
