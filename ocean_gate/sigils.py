"""Ivory enamel shrine pins for the movement portal interiors. Local y is up, angles CCW.

glyph(p, i, c) draws one pin, static, centred on 0,0. The portal frame, its light
and the dark aperture panel come from the caller. Every pin is built from a pale
ivory core, deep navy cuts and a single small accent reflected from the portal
colour c. No frames, rings or hubs around the symbols, no letters or numerals.
Each pin retains its silhouette in Low Detail Mode.
"""

from canvas import mix
from vectors import gem

from .atelier import blade, streak

IVORY = "fff2d4"
PARCH = "d6bf95"
NAVY = "0a1432"


def wedge(p, x, y, w, h, c, z=0, a=0, **kw):
    """Right triangle filling half of a w x h box. With w, h > 0 the square corner
    sits at the bottom right; a negative w moves it left, a negative h moves it up."""
    return p.shape(693, x, y, w, h, c, z, a, **kw)


def cube(p, c):
    """Single ivory block, with a narrow amber bevel and a reflected glint."""
    p.glow(0, 0, 37, 38, "ff9f3b", 0, 0.51, hd=True)
    p.rect(0, 0, 14.2, 14.2, "e79537", 1)
    p.rect(0, 0, 12.7, 12.7, "ffe1a0", 2)
    wedge(p, 0, 0, -12.7, -12.7, IVORY, 3)
    p.rect(0, 6.2, 12.2, 0.92, "fffbde", 4, hd=True)


def ship(p, c):
    """A folded paper dart with a keel, nose to the right. 7 pieces, 20.9 x 15.4."""
    wedge(p, 0.9, 2.6, -20, 8, NAVY, 0)
    wedge(p, 2.9, -4.65, -16, -6.5, NAVY, 0)
    wedge(p, 0, 3.5, -20, 8, IVORY, 1)
    wedge(p, 2, -3.75, -16, -6.5, PARCH, 1)
    wedge(p, 0, 1.25, -20, 3.5, PARCH, 2)
    wedge(p, -8, -2.25, 4, -3.5, c, 2)
    streak(p, -9.6, 2.9, 9.2, -0.3, 1.1, NAVY, 3)


def ball(p, c):
    """A pearl on the orbit between two opposing gravity arrows."""
    p.dot(0, 0, 12.7, IVORY, 1)
    p.dot(0, 0, 8.8, mix(c, IVORY, 0.25), 2)
    p.dot(-1.5, 1.36, 3.49, "fffad8", 3, hd=True)
    for d in (-1, 1):
        blade(p, 0, 9.45 * d, 8.21, 4.17 * d, IVORY, 1)


def ufo(p, c):
    """A flat saucer with three ports, a tinted canopy and a thruster. 12 pieces, 21 x 14.2."""
    glass = mix(c, IVORY, 0.45)
    p.rect(0, -1, 12, 5, IVORY, 1)
    blade(p, -8.25, -1, 5, 4.5, IVORY, 1, 90)
    blade(p, 8.25, -1, 5, 4.5, IVORY, 1, -90)
    for x in (-4, 0, 4):
        gem(p, x, -1.2, 2, 2, NAVY, 2)
    p.rect(0, 4, 5, 5, glass, 2)
    wedge(p, -3.75, 4, 2.5, 5, glass, 2)
    wedge(p, 3.75, 4, -2.5, 5, glass, 2)
    p.rect(0, 1.5, 11, 1, NAVY, 3)
    gem(p, -1.2, 4.4, 1.2, 3.6, IVORY, 3, -25, hd=True)
    blade(p, 0, -5.6, 5, -4.2, PARCH, 1)


def robot(p, c):
    """A boxy walker in mid stride, one arm forward. 12 pieces, about 20.5 x 19.1."""
    p.line(-1.5, -2.5, -6.6, -8.4, 2.6, PARCH, 0)
    p.rect(-7.6, -9.2, 4.4, 1.8, PARCH, 0)
    p.line(-4, 2, -8.4, -0.4, 2.2, PARCH, 0)
    p.rect(1, 0.5, 10, 6, IVORY, 1)
    p.line(3.5, -2.5, 5.6, -8.4, 2.6, IVORY, 1)
    p.rect(6.8, -9.2, 4.4, 1.8, IVORY, 1)
    p.line(5.5, 1.5, 9.6, -1.2, 2.2, IVORY, 2)
    p.rect(2.5, 6.25, 8, 5.5, IVORY, 1)
    p.rect(2.5, 3.5, 8, 1, NAVY, 2)
    p.rect(3.6, 6.5, 5, 1.8, NAVY, 2)
    p.rect(5, 6.5, 1.8, 1, c, 3)
    p.rect(0.5, 0.6, 4.6, 1.3, NAVY, 2)


SPIDER_LEGS = (
    ((-3, 1), (-7, 6.5), (-10, -6.8)),
    ((-0.5, 1), (-3.8, 6), (-5.6, -6.8)),
    ((2.5, 1), (5.2, 6), (6.2, -6.8)),
    ((4.5, 1), (8, 6.5), (10, -6.8)),
)


def spider(p, c):
    """A low lozenge body on four high-kneed legs. 13 pieces, about 21.7 x 15."""
    for hip, knee, foot in SPIDER_LEGS:
        p.line(*hip, *knee, 1.7, PARCH, 0)
        p.line(*knee, *foot, 1.7, PARCH, 0)
    gem(p, -3, 0.5, 11, 6.5, IVORY, 1)
    p.rect(4.5, 0.5, 5, 4, IVORY, 1)
    gem(p, -3.5, 0.5, 6, 1.6, NAVY, 2)
    p.rect(5.4, 1, 2.8, 1.6, NAVY, 2)
    p.rect(6, 1, 1.4, 1, c, 3)


def grow(p, c):
    """Normal size: a large block with four arrows bursting outward from its corners.
    8 pieces, about 21.3 x 19.7."""
    p.rect(0.8, -0.8, 9.5, 9.5, NAVY, 0)
    p.rect(0, 0, 9.5, 9.5, IVORY, 1)
    gem(p, 0, 0, 4.6, 4.6, NAVY, 2)
    gem(p, 0, 0, 2, 2, c, 3)
    for u in (-1, 1):
        for v in (-1, 1):
            blade(p, u * 7.4, v * 6.6, 5.2, 4, IVORY, 1, -u * (45 if v > 0 else 135))


def shrink(p, c):
    """Mini size: a tiny block with four arrows closing in on it along the axes.
    7 pieces, 19.6 x 18.8."""
    p.rect(0.6, -0.6, 5.5, 5.5, NAVY, 0)
    p.rect(0, 0, 5.5, 5.5, IVORY, 1)
    p.rect(0, 0, 2, 2, c, 2)
    blade(p, -7.6, 0, 6, 4.4, IVORY, 1, -90)
    blade(p, 7.6, 0, 6, 4.4, IVORY, 1, 90)
    blade(p, 0, 7.2, 6, -4.4, IVORY, 1)
    blade(p, 0, -7.2, 6, 4.4, IVORY, 1)


def split(p, c):
    """Enter dual: one stem forks into an ivory block and its tinted twin. 8 pieces, 19.5 x 18."""
    p.rect(-7, 0, 6, 2.4, IVORY, 1)
    p.line(-4, 0, 3.6, 5.6, 2.4, IVORY, 1)
    p.line(-4, 0, 3.6, -5.6, 2.4, PARCH, 1)
    gem(p, -4, 0, 4, 4, IVORY, 2)
    p.rect(6.5, 6, 6, 6, IVORY, 2)
    p.rect(6.5, -6, 6, 6, c, 2)
    p.rect(6.5, 6, 2.4, 2.4, NAVY, 3)
    p.rect(6.5, -6, 2.4, 2.4, NAVY, 3)


def merge(p, c):
    """Exit dual: the two twins converge into one larger two-tone block. 10 pieces, 20.7 x 17."""
    p.rect(-7.5, 6, 5, 5, IVORY, 2)
    p.rect(-7.5, -6, 5, 5, c, 2)
    p.rect(-7.5, 6, 2, 2, NAVY, 3)
    p.rect(-7.5, -6, 2, 2, NAVY, 3)
    p.line(-5.5, 4.5, 3, 0, 2.4, IVORY, 1)
    p.line(-5.5, -4.5, 3, 0, 2.4, PARCH, 1)
    gem(p, 3, 0, 4, 4, IVORY, 2)
    p.rect(7.2, 0, 7, 7, IVORY, 2)
    p.rect(7.2, -1.75, 7, 3.5, c, 3)
    p.rect(7.2, 0, 2.6, 2.6, NAVY, 4)


def wave_pin(p, opening):
    """The twin tips point along the two exits. Same amber / sea-glass as the banks."""
    from .atelier import poly

    # One clear keel. The merged glyph has its own forward-pointing tip,
    # so neither sign ever asks for a movement against the scroll.
    if opening:
        p.line(-10, -6.5, -4, 0, 3.15, IVORY, 1)
        gem(p, -4, 0, 4.9, 4.9, IVORY, 3)
        for s, col in ((1, "ffbc6d"), (-1, "77eee8")):
            p.line(-4, 0, 4.3, 10.4 * s, 3.1, col, 1)
            poly(p, [(9.5, 18 * s), (-2.6, 11 * s), (4, 10 * s), (8, 5 * s)], col, 2)
            poly(p, [(9.5, 18 * s), (-2.6, 11 * s), (4, 10 * s)], IVORY, 3)
    else:
        for s, col in ((1, "ffbc6d"), (-1, "77eee8")):
            p.line(-8, s * 15, -8, s * 10, 3.5, col, 1)
            p.line(-8, s * 11, 1.5, 0, 3.5, col, 1)
            gem(p, -8, 16 * s, 5.2, 7.6, col, 2)
        poly(p, [(11, 0), (-1, 8.5), (1.2, 0), (-1, -8.5)], IVORY, 3)
        poly(p, [(10, 0), (1.2, 0), (-1, -8.5)], PARCH, 4)


def wave(p, c):
    # Clipped white sail with a short, folded wake.
    from .atelier import poly

    poly(p, [(-8, 0), (-2, 6), (0, -2), (8, 0), (0, -6), (-4, 2)], IVORY, 2)
    poly(p, [(10, 8), (0, 4), (5, 0)], IVORY, 3)
    poly(p, [(8, 6), (4, 4), (5, 3)], c, 4)


def down(p, c):
    for dy, color in [(2, IVORY), (-3, c)]:
        for sign in (-1, 1):
            streak(p, sign * 6, dy + 3, 0, dy - 2, 2.7, color, 2)


GLYPHS = {
    660: wave,
    10: down,
    12: cube,
    13: ship,
    47: ball,
    111: ufo,
    745: robot,
    1331: spider,
    99: grow,
    101: shrink,
    286: split,
    287: merge,
}


def glyph(p, i, c):
    """Draw the pin for portal object id i at 0,0. c is the portal's hex colour."""
    if i not in GLYPHS:
        raise KeyError(f"no sigil for portal {i}")
    GLYPHS[i](p, mix(c, IVORY, 0.12))
