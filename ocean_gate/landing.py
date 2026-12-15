"""A single real launch hull over open water. Nothing is anchored at Y=0."""


def projection(p, base):
    # Preview the game's natural follow above ground. There is no opening
    # camera offset, custom zoom or transfer trigger in the exported level.
    points = [(0, 147), (1.66, 147), (2.9, 162), (5, 160), (6.18, 128), (9.25, 139)]
    p.bands = list(zip(*points, *base[2:]))


def launch(p, w):
    """Small lacquered hydrofoil, the exact width of the start platform."""
    from .atelier import poly
    from .drift import DRAFT, LEFT, RIGHT

    assert abs(w - (RIGHT - LEFT)) < 0.001 and DRAFT == 24
    half = w * 0.5
    shadow = "041424"
    lapis = "0a3442"
    gilt = "ffcd89"
    p.rect(0, -12, w, 24, ("092637", 0.06), 0)
    p.rect(0, -6.2, w, 12.4, shadow, 0)
    p.rect(0, -7.4, w - 3, 7.6, lapis, 1)
    p.rect(0, -11.4, w - 1.2, 0.8, "39847c", 2)
    p.rect(0, -2.6, w, 5.2, "105459", 3)
    p.rect(0, -1.22, w, 2.44, p.lights["jade"], 4)
    p.rect(0, -0.49, w, 0.98, "ddffef", 5)
    p.oval(-19, -1.34, w * 0.54, 1.27, "f4ffdf", 6)
    for sign in (-1, 1):
        with p.place():

            def facet(coords, c, z, sign=sign):
                poly(p, [(sign * x, y) for x, y in coords], c, z)

            facet([(-0.16, -10.8), (half, -10.8), (half - 27, -20), (24, -24), (-0.16, -24)], shadow, 3)
            facet(
                [(-0.16, -11.6), (half - 3, -11.6), (half - 32, -17.6), (26, -21.8), (-0.16, -21.8)],
                "651f29",
                4,
            )
            facet(
                [(-0.16, -11.7), (half - 6, -11.7), (half - 40, -14.6), (22, -18.5), (-0.16, -18.5)],
                "c65337",
                5,
            )
            p.line(sign * 32, -17.9, sign * (half - 10), -12.2, 0.83, gilt, 6)
            for d in (4, 29):
                p.line(sign * (half - d), -3.4, sign * (half - d - 6), -10.8, 1.3, gilt, 5)
            p.line(sign * (half - 9), -5.7, sign * (half - 23), -5.7, 0.9, "58b9ac", 4)
            p.oval(sign * 123, -29.4, 47, 0.9, ("57ece3", 0.38), 2)
            p.oval(sign * 109, -32.2, 14, 0.67, ("57ece3", 0.29), 2)
    p.shape(3624, 0, -14.3, 40, 16, shadow, 6)
    p.shape(3624, 0, -14.3, 30, 12, gilt, 7)
    p.shape(3624, 0, -14.3, 21, 8, "1a605e", 8)
    p.shape(3624, 0, -14.3, 6, 4, "a3fff0", 9)
    p.islets = getattr(p, "islets", [])
    p.islets.append((0, w, w, "opening", True))
