"""The same three strokes travel with the guardian.

One latch per piece of lacquer. The rescue motion always works. The
three embossed gills light independently, only on the player's contact.
"""

from vectors import bezier, gem

from .atelier import taper

KEYS = ("left", "right", "heart")


def begin(p):
    p.redeemed = {name: p.group("oath | current " + name) for name in KEYS}
    p.sigils = {}


def marks(p, place):
    """Turquoise wave, pale foam, deep border. Each has a different tilt."""
    p.sigils[place] = {}
    back = place == "sun"
    for i, name in enumerate(KEYS):
        g = p.redeemed[name]
        if place == "lantern":
            x, y, s = 61 - i * 9, 2 - i * 1.32, 1.17 - 0.095 * i
        elif place == "grip":
            x, y, s = 46 - i * 7.7, -14.8 - i * 2, 1.17 - 0.13 * i
        elif back:
            x, y, s = 5.0 - i * 5.0, 8.5 - abs(1 - i) * 1.55, 0.61
        else:
            raise KeyError(place)
        start = len(p.ob)
        with p.place(x, y, s, g=g):
            # Shallow gill arcs are vertical in profile and converge over
            # the rider's head when the view turns toward the horizon.
            dx = (i - 1) * 2.7 if back else 2 - 0.3 * i
            curl = bezier((-0.6, 4.6), (-3.1, 0.4), (dx - 3.5, -3.6), (dx + 1.77, -6.1), 5)
            taper(p, curl, [1.7, 5.3, 5.7, 4.8, 3.1, 1.0], "10213c", 0)
            taper(p, curl, [0.4, 2.41, 3.21, 2.58, 1.53, 0.18], "43ffe7", 1)
            taper(
                p,
                [(a + 0.28, b - 0.3) for a, b in curl],
                [0.3, 1.28, 1.37, 1.16, 0.73, 0.13],
                "e8fff7",
                2,
                hd=True,
            )
            p.glow(0, -0.39, 16, 26, "05ddb7", 3, 0.37, hd=True)
            gem(p, -0.6, 5.26, 1.51, 2.68, "f9f6cd", 2, 13, hd=True)
        p.sigils[place][name] = (start, len(p.ob))


def profile(p):
    """The now-clear eye and gills face the sunset."""
    with p.place(z=35):
        marks(p, "grip")
        with p.place(g=p.redeemed["heart"]):
            p.oval(54.2, -6.4, 10.7, 9.4, "3deee4", 0, 14)
            p.oval(55, -5.9, 6.87, 7.3, "10102c", 1, 12)
            p.dot(56.63, -4.6, 2.48, "f8ffef", 2)
            p.glow(54, -6.4, 25, 19, "01e1d7", 2, 0.29, hd=True)
    p.sigils["grip"]["heart"] = (p.sigils["grip"]["heart"][0], len(p.ob))
