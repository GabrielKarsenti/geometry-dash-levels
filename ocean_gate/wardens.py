"""Folded red masks guard the memory locks and the outer courtyard.

Coordinates are local to the measured hull. The forward edge remains sharp,
even in silhouette. At rest the paired swept ears echo the roofs on the piers.
"""

from .garnet import _Sheet


def fox(s, d, c, tip):
    f = _Sheet(s, d, 1, relief=True)
    hot = 111 < c.beat < 129 or c.beat >= 144
    ivory = "fff1be" if hot else "ffe4a0"
    red = "d13221" if hot else "c91f29"
    lip = "ff8747" if hot else "f56a36"
    black = "190d20"
    r = c.radius
    top = 1 if d.angle % 360 < 90 or d.angle % 360 > 270 else -1

    def mark(x, y):
        v = y * top
        return (top * x * d.width, v * (d.top if v > 0 else d.foot))

    crown = mark(0, 0.608)
    nose = mark(0, -0.41)
    chin = mark(0, -0.93)
    for i in (-1, 1):
        cheek = mark(0.985 * i, 0.025)
        jaw = mark(0.56 * i, -0.47)
        ear = mark(i * 0.749, 0.77)
        brow = mark(i * 0.39, 0.21)
        # The two ink ears break the straight profile of a cut stone.
        f.tri(ear, mark(i * 0.86, -0.05), mark(0.11 * i, 0.27), lip, 4)
        f.tri(mark(i * 0.64, 0.53), mark(0.65 * i, -0.01), mark(i * 0.28, 0.16), "65112b", 5)
        f.tri(crown, cheek, nose, red if i < 0 else "992038", 5)
        f.tri(cheek, nose, jaw, "7c1126", 5)
        f.tri(jaw, nose, chin, "eb4320" if i < 0 else red, 5)
        f.tri(cheek, brow, crown, "ff5531" if i < 0 else "e6391e", 6)
        # A crescent of cream paper around either eye, with no center token.
        f.tri(mark(i * 0.82, -0.015), mark(0.13 * i, -0.18), nose, ivory, 6)
        f.tri(mark(i * 0.8, -0.05), mark(i * 0.32, -0.49), nose, "e18c63", 6)
        f.tri(mark(i * 0.76, 0.155), mark(i * 0.084, -0.064), mark(i * 0.32, -0.24), black, 7)
        f.tri(mark(i * 0.67, 0.02), mark(i * 0.2, -0.125), mark(i * 0.38, -0.194), ivory, 8)
        f.seam(crown, mark(i * 0.48, 0.27), min(1.3, r * 0.084), lip, 8)
        if r >= 15:
            f.tri(mark(i * 0.75, -0.22), jaw, mark(i * 0.31, -0.22), "ba2426", 8, hd=True)
            f.seam(ear, mark(0.2 * i, 0.335), min(1.07, 0.055 * r), tip if i < 0 else ivory, 8, hd=True)
        # Three lacquer cheek stripes and a curled whisker beside the eye.
        for n in range(3):
            f.seam(
                mark(i * (0.26 + 0.041 * n), -0.303 - 0.07 * n),
                mark(i * (0.54 + 0.096 * n), -0.26 - 0.053 * n),
                r * 0.046,
                ivory if n != 1 else lip,
                9,
                True,
            )
        f.seam(mark(i * 0.725, -0.027), mark(i * 0.912, 0.167), r * 0.062, ivory, 9)
        f.seam(mark(i * 0.61, 0.493), mark(i * 0.78, 0.64), r * 0.084, ivory, 10)
        f.seam(mark(i * 0.104, 0.296), mark(i * 0.277, 0.345), r * 0.066, tip, 8, True)
        f.seam(mark(i * 0.34, -0.086), mark(i * 0.388, -0.181), r * 0.064, black, 10)
    # One hammered ridge follows the muzzle to the sharp end of the mask.
    f.tri(mark(0, 0.36), mark(-0.115, -0.19), nose, lip, 9)
    f.tri(mark(-0.135, -0.355), mark(0.135, -0.355), mark(0, -0.507), black, 9)
    f.tri(mark(-0.19, -0.61), mark(0.07, -0.69), chin, tip, 9)


def reef(s, d, c, tip):
    """A red anemone with knifelike tapered tentacles in the stronger currents."""
    f = _Sheet(s, d, 1, relief=True)
    warm = 112 < c.beat < 130 or c.beat > 144
    edge = "ff8b47" if warm else "fb673c"
    lit = "ffdea2" if warm else "ffad69"
    shade = "701028" if warm else "740f2a"
    root = (0, -d.foot * 0.64)
    # Flutes interleave. The tallest point is the one closest to the route.
    swing = 1 if c.serial % 3 else -1
    r = c.radius
    for j in (2, -2, -1, 1, 0):
        s.limb(1 if j > 0 else -1 if j < 0 else None)
        sign = 1 if j > 0 else -1 if j < 0 else swing
        q = abs(j)
        x = j * 0.416 * d.width
        head = (x, (0.985, 0.81, 0.48)[q] * d.top)
        heel = ((j * 0.287 - 0.043 * sign) * d.width, -0.54 * d.foot)
        side = ((0.31 * j - 0.23 * sign) * d.width, (0.11 - q * 0.135) * d.top)
        ridge = ((0.33 * j + 0.113 * sign) * d.width, (0.49 - 0.19 * q) * d.top)
        flank = ((0.32 * j + 0.276 * sign) * d.width, (-0.22 - q * 0.052) * d.foot)
        z = 3 + 2 * (2 - q)
        f.tri(root, flank, heel, shade, z)
        f.tri(heel, flank, head, "981229" if sign > 0 else "c01e1d", z)
        f.tri(heel, side, head, edge if q == 2 else "e73c26", z)
        f.tri(ridge, head, side, edge, z + 1)
        f.seam(head, ridge, min(1.38, r * 0.085), tip if j == 0 else lit, z + 1, hd=q == 1)
    s.limb()
    # Feet settle into a bed of smaller curling leaves.
    for k in (-1, 1):
        leaf = (k * 0.835 * d.width, -0.17 * d.foot)
        end = (k * 0.374 * d.width, -0.85 * d.foot)
        f.tri(leaf, end, (0, -0.426 * d.foot), shade, 5)
        f.tri(end, (0, -0.944 * d.foot), root, "a31e2e", 6)
        f.seam(leaf, end, r * 0.092, edge, 8)
        f.seam((k * 0.635 * d.width, -0.522 * d.foot), end, r * 0.055, lit, 9, True)
        f.seam((k * 0.1 * d.width, -0.59 * d.foot), end, r * 0.058, edge, 9)
        f.seam(
            (k * 0.63 * d.width, -0.09 * d.foot),
            (k * 0.756 * d.width, 0.32 * d.top),
            r * 0.063,
            lit,
            10,
        )
    if r > 16:
        for i in (-1, 1):
            f.seam((i * 0.36 * d.width, -0.12 * d.foot), root, 1.15, shade, 10, hd=True)
        f.tri(
            (0, 0.96 * d.top),
            (0.102 * d.width, 0.63 * d.top),
            (-0.161 * d.width, 0.375 * d.top),
            tip,
            11,
        )
