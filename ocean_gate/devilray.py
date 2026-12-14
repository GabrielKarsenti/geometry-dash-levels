"""Little curse bearers cast from the manta at the drop.

The forks and the pale centre seam echo the large guardian's mask.
The whole silhouette is fitted to its original circular hit surface.
"""

from .garnet import _Sheet

CORAL = "f04b23"
RED = "be2029"
SUN = "ffb447"
TIP = "fff1b1"
OX = "71132a"
INK = "240d24"


def carve(s, d, c, tip):
    f = _Sheet(s, d, 1, relief=True)
    w, u, v = d.width, d.top, d.foot

    def at(x, y):
        return x * w, y * (u if y >= 0 else v)

    def facet(a, b, e, col, z, hd=False):
        f.tri(at(*a), at(*b), at(*e), col, z, hd)

    def line(a, b, t, col, z, hd=False):
        f.seam(at(*a), at(*b), t * w * 0.059, col, z, hd)

    # Undulating tail, hot on one edge, splits into the trailing two fins.
    sign = 1 if c.serial % 2 else -1
    facet((0, -0.998), (0.218 * sign, -0.643), (-0.066 * sign, -0.351), CORAL, 2)
    line((0.179 * sign, -0.666), (0, -0.972), 1.34, SUN, 3)
    line((0, -0.331), (0.179 * sign, -0.666), 1.78, RED, 3)
    for k in (-1, 1):
        wing = (0.982 * k, 0.333)
        shoulder = (0.4 * k, 0.351)
        sweep = (0.803 * k, -0.344)
        heel = (0.26 * k, -0.705)
        crown = (0.39 * k, 0.738)
        # Wing tips catch the light, while the underwings stay deep red.
        facet(wing, shoulder, (0, -0.315), OX, 3)
        facet(wing, (0, -0.323), sweep, RED if k < 0 else OX, 3)
        facet(sweep, heel, (0, -0.135), RED, 3)
        facet(wing, (0.285 * k, -0.126), (0.671 * k, -0.023), CORAL, 4)
        facet(sweep, (0.437 * k, -0.34), heel, CORAL, 4)
        facet(wing, (0.343 * k, 0.129), shoulder, CORAL if k < 0 else RED, 4)
        line(wing, shoulder, 1.47, SUN, 5)
        line(wing, sweep, 1.12, CORAL, 5)
        line(sweep, heel, 0.89, SUN, 5)
        line((0.91 * k, 0.304), (0.653 * k, 0.312), 1.22, TIP, 6, True)
        # Pattern of three swept lamellae is repeated on the large ray.
        for i in range(3):
            x = 0.693 - 0.148 * i
            line((x * k, -0.11 - 0.082 * i), ((x + 0.113) * k, -0.021 - 0.082 * i), 0.81, SUN, 6, True)
        # The ivory-tipped forward fins curl into a horned brow.
        facet(shoulder, (0, 0.438), crown, CORAL, 5)
        facet((0, 0.423), crown, (0, 0.984), RED, 5)
        line(shoulder, crown, 1.29, CORAL, 6)
        line(crown, (0, 0.968), 1.06, SUN, 6)
        facet((0.23 * k, 0.687), (0.02 * k, 0.943), (0.092 * k, 0.532), TIP, 7)
        facet(shoulder, (0, 0.558), (0, -0.606), OX, 7)
        facet(shoulder, (0, -0.606), (0.44 * k, -0.097), CORAL, 7)
        facet((0.464 * k, 0.231), (0, 0.359), (0, -0.535), INK, 8)
        line((0.475 * k, 0.247), (0.058 * k, 0.071), 1.97, RED, 9)
        line((0.344 * k, 0.17), (0.154 * k, 0.088), 1.81, TIP, 10)
        line((0.33 * k, -0.169), (0, -0.514), 1.07, SUN, 10)
        line((0.227 * k, -0.218), (0, -0.414), 0.75, tip, 11, True)
    facet((0, 0.592), (-0.115, 0.381), (0.115, 0.381), tip, 10)
    facet((0, 0.175), (-0.115, 0.381), (0.115, 0.381), SUN, 10)
