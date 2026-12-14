"""Pearl settings behind native interactives. Memory pearls stay neutral."""

from canvas import mix
from render_plan import ORBS
from vectors import polar

from .pier import INK, MAT

MEMORY = 3027
DASH = (1704, 1751)


def pearl(p, i, b, o):
    """One glint and a narrow enamel edge leave the native orb readable."""
    if i == MEMORY:
        body, line = MAT["memory"]
        p.dot(0, 0, 44, body, 0)
        p.dot(0, 0, 42, line, 1)
        p.dot(0, 0, 40, body, 2)
        return
    c = ORBS[i]
    # Render beneath the real ring. No extra trail or target on a dash.
    edge = mix(c, "ffe5a6", 0.47)
    d = 40.1 if i in DASH else 38.6
    # Avoid bright haze around simultaneous inputs. This shadow belongs to
    # the background. The live orb and its exact clickable area stay put.
    if 0.91 < b < 185 and not (63.8 < b < 72.42 or 143.9 < b < 152.32):
        ink = p.group()
        p.alpha(max(0.015, b - 6.11), ink, 0)
        p.alpha(b - 0.76, ink, 1, 0.46)
        p.alpha(b + 0.01, ink, 0, 0.35)
        p.shape(1888, 0, 0, d * 3.49, d * 3.33, ("030822", 0.31), -99 - p.z, g=ink, hd=True)
    p.glow(0, 0, d * 2.19, d * 2.14, c if i != 1330 else "ffc769", 0, 0.50, hd=True)
    p.dot(0, 0, d + 2.44, INK, 1)
    p.dot(0, 0, d, edge, 2)
    p.dot(0, 0, d - 2.34, INK, 3)
    a = (122 if i not in DASH else 60) - o.get(6, 0)
    x, y = polar(0.486 * d, a)
    p.oval(x, y, 7.52, 1.38, p.lights["foam"], 4, a - 90, hd=True)
    # Two brass petals cup each live pearl. The central game color and the
    # double-tap switches stay exposed. No straight whiskers on dash orbs.
    from vectors import gem

    from .atelier import streak

    pitch = 69 - o.get(6, 0) if i in DASH else (57 if i in (1330, 1594) else 126)
    for j in (-1, 1):
        angle = pitch if j > 0 else pitch + 180
        x, y = polar(d * 0.497, angle)
        p.oval(x, y, 12.77, 5.65, INK, 5, angle - 90, hd=True)
        p.oval(x, y, 11.26, 3.92, "cb7a38", 6, angle - 90, hd=True)
        p.oval(x, y, 10.41, 2.13, "ffe3a7", 7, angle - 90, hd=True)
        gem(p, x, y, 4.97, 5.95, edge, 8, angle - 90, hd=True)
        gem(p, x, y, 2.35, 3.6, INK, 9, angle - 90, hd=True)
        x1, y1 = polar(d * 0.487, angle + 23)
        x2, y2 = polar(d * 0.49, angle + 44)
        streak(p, x1, y1, x2, y2, 1.72, "ffefd0", 8, hd=True)
