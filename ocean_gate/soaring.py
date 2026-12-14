"""The bird printed on the sail now crosses the actual bay."""

from vectors import bezier

from .art import plane
from .atelier import pivot, taper
from .papercrane import bird, wing


def flight(p):
    # The crane rises into the empty sky above the last ship. Clear its
    # silhouette from the screen before the guardian returns for the catch.
    with plane(
        p,
        "bay | crane",
        173.54,
        183.55,
        177.46,
        y=183.2,
        cx=27,
        speed=-42.12,
        z=-202,
        layer=21,
        fade=1.82,
        scale=0.519,
    ):
        lift = p.group("bay | wingbeats")
        path = (
            (173.71, 7, 0.54),
            (174.36, 27, 1.49),
            (175.91, 15, 1.31),
            (177.27, 71, 1.29),
            (178.59, -11, 1.67),
            (180.34, 16, 1.87),
            (182.23, 15, 2.09),
        )
        for at, h, d in path:
            p.move(at, lift, 0, h, d, ease=1)
        with p.place(g=lift):
            root = pivot(p)
            for far in (True, False):
                g = p.group("bay | " + ("far" if far else "near") + " feathers")
                amplitude = 48.7 if far else 80
                lag = 0.094 if far else 0
                for beat, long in ((174.48, 2.55), (177.27, 2.65), (180.28, 2.82)):
                    p.rotate(beat + lag, g, root, -amplitude, long * 0.44, ease=1)
                    p.rotate(beat + lag + long * 0.45, g, root, amplitude, long * 0.54, ease=1)
                with p.place(g=g, z=1 if far else 38):
                    wing(p, far=far)
            with p.place(z=19):
                bird(p)
                p.glow(22, 5, 162, 63, "feaa69", -1, 0.18, hd=True)
            # A pair of ripples trace the current lifting the bird.
            for j in range(2):
                pts = bezier((-32, -7), (-81, -19), (-119, 19 - 5 * j), (-228, -20 + 27 * j), n=12)
                taper(p, pts, [1.38, 0.14], ("f8d092", 0.48, True), 4, hd=True)
