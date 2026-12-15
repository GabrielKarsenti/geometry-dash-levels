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
    p.glow(0, 0, d * 2.19, d * 2.14, c if i != 1330 else "ffc769", 0, 0.34, hd=True)
    p.dot(0, 0, d + 2.44, INK, 1)
    p.dot(0, 0, d, edge, 2)
    p.dot(0, 0, d - 2.34, INK, 3)
    a = (122 if i not in DASH else 60) - o.get(6, 0)
    x, y = polar(0.478 * d, a)
    p.oval(x, y, 7.52, 1.38, p.lights["foam"], 4, a - 90, hd=True)
    # Oriental gilt clasps at the ecliptic. The native particle core stays
    # completely exposed, including the dark down orb and all dash arrows.
    if i in DASH or 62.9 < b < 74.86 or 143.6 < b < 154.86:
        return
    for k in (-1, 1):
        u, v = k * x, k * y
        p.oval(u, v, 10.42, 5.83, INK, 4, a - 90)
        p.oval(u, v, 9.05, 3.82, "c27b43", 5, a - 90)
        p.oval(u, v, 7.94, 2.83, "ffe5a1", 6, a - 90)
        p.oval(u, v, 3.94, 2.28, c, 7, a - 90, hd=True)
