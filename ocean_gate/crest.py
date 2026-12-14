"""Manta herald: a carved bronze manta riding an inverted keystone.

Drop-in replacement for ``motifs.mon``. Local units are scaled so that 1 = r.
Y is up. The whole crest stays within x in [-1.6, 1.6] and y in [-1, 1], and
every local z stays in 0..6 above the z the caller passes in.

There are no circles, rays or teeth. The crest reads from the swept wing
curve, the notch between the two cephalic fins, and the keystone below.
"""

from vectors import gem

from .atelier import path, poly, streak

HONEY = "ffcc79"
GLINT = "ffedb5"
BLACK = "090d1e"
INK = "101a2c"
EARTH = "803e2c"


def _mirror(half):
    """Reflect points about x = 0, keeping their order."""
    return [(-x, y) for x, y in half]


# Fine cut. The right half of the manta outline, from the head notch round
# to the rear corner. It is concave between the wing tip and the body.
_NOTCH = (0.0, 0.42)
_RIGHT = [
    (0.20, 0.78),  # cephalic fin tip
    (0.34, 0.52),  # fin root and eye shoulder
    (0.92, 0.36),  # leading-edge hump
    (1.54, -0.04),  # swept wing tip
    (0.90, -0.16),  # concave trailing edge
    (0.30, -0.40),  # rear corner (sits on the keystone)
]
_MANTA = [_NOTCH, *_RIGHT, *reversed(_mirror(_RIGHT))]

_KEY_BACK = [(-0.49, -0.25), (0.49, -0.25), (0.27, -0.93), (-0.27, -0.93)]
_KEY_METAL = [(-0.45, -0.27), (0.45, -0.27), (0.245, -0.89), (-0.245, -0.89)]
_KEY_INLAY = [(-0.355, -0.33), (0.355, -0.33), (0.18, -0.81), (-0.18, -0.81)]

# The carved shadow under the trailing edge and the rear of the body.
_SHADOW_R = [(1.44, -0.095), (0.90, -0.19), (0.30, -0.43)]
_SHADOW = [*_mirror(_SHADOW_R), *reversed(_SHADOW_R)]  # left tip -> right tip

_BAND_R = [(0.38, 0.47), (0.92, 0.32), (1.36, 0.02)]  # honey leading edge
_GROOVE_R = [(0.42, 0.14), (0.80, 0.10), (1.22, -0.03)]  # inlaid wing channel


def _fine(p, brass, ground, light):
    # Keystone: a black backing, a bronze block, and an inlaid ground panel.
    poly(p, _KEY_BACK, BLACK, 0)
    poly(p, _KEY_METAL, brass, 1)
    poly(p, _KEY_INLAY, ground, 2)
    # The carved shadow below the wings, then the tail inlaid in the panel.
    path(p, _SHADOW, 0.09, BLACK, 3)
    streak(p, 0, -0.34, 0, -0.78, 0.09, brass, 3)
    # The manta, in one cut of bronze.
    poly(p, _MANTA, brass, 4)
    # Chasing: honey on the leading edges, a ground channel across each wing,
    # and a raised spine.
    for half in (_BAND_R, _mirror(_BAND_R)):
        path(p, half, 0.06, HONEY, 5)
    for half in (_GROOVE_R, _mirror(_GROOVE_R)):
        path(p, half, 0.05, ground, 5)
    gem(p, 0, 0, 0.13, 0.72, HONEY, 5)
    if light:
        streak(p, -0.40, 0.45, -0.88, 0.31, 0.06, GLINT, 6, hd=True)
        streak(p, 0.58, 0.40, 0.84, 0.335, 0.04, GLINT, 6, hd=True)
        streak(p, -0.11, 0.55, -0.19, 0.70, 0.045, GLINT, 6, hd=True)
        streak(p, -0.352, -0.45, -0.232, -0.79, 0.045, GLINT, 6, hd=True)


def _minimal(p, brass, ground, light):
    # Play-scale cut: broad swept wings, two fins with a clear notch, and a
    # keystone below. No more than 14 primitives.
    for t in (-1, 1):
        gem(p, 0.80 * t, 0.06, 1.62, 0.66, BLACK, 0, -14 * t)
    poly(p, [(-0.46, -0.26), (0.46, -0.26), (0.25, -0.92), (-0.25, -0.92)], brass, 1)
    p.rect(0, -0.64, 0.34, 0.40, ground, 2)
    for t in (-1, 1):
        gem(p, 0.80 * t, 0.11, 1.58, 0.60, brass, 3, -14 * t)
        streak(p, 0.10 * t, 0.44, 0.22 * t, 0.80, 0.17, brass, 3)
    gem(p, 0, 0.04, 0.60, 0.98, brass, 3)
    gem(p, 0, 0, 0.16, 0.62, HONEY, 4)
    if light:
        streak(p, -0.25, 0.31, -0.78, 0.36, 0.06, GLINT, 5, hd=True)


def mon(p, x, y, r, z=0, *, dark=False, small=False, hd=None, light=True, brass="db9153"):
    """A bronze manta over an inverted keystone, inlaid in the wood.

    r is the half-height. The crest is 3.2 r wide and 2 r tall. The cut is chosen at world scale so the distant inlay stays legible.
    """
    ground = INK if dark else EARTH
    tiny = small or r * abs(p.s) < 6.75
    with p.place(x, y, s=r, z=z, hd=hd):
        if tiny:
            _minimal(p, brass, ground, light)
        else:
            _fine(p, brass, ground, light)
