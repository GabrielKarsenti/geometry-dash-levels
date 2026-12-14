"""Maki: one sinister indigo ink shore that breaks into a single Hokusai claw.

curl(p, warm=False, style=0) draws in local units only: x -244..244, y 0..126
(y up), relative z 0..22. The caller supplies rotation, mirroring, scale and
follow. There are no triggers, groups, randomness, circles, gems or glows.

Layers, back to front:
  z 0   ink body: one simple polygon. The curl's eye is open negative space
        (it opens to the lower right, between the claw and the front face).
  z 1   four ink claw fingers on the lip (silhouette, never hd)
  z 2   three ink streaks trailing off the back
  z 4   a deep-indigo grading band running up the body into the crest
  z 6   two faint striations (hd, tone only)
  z 10  jade-teal (cold) or muted copper (warm) rim around the eye
  z 20  one quiet lip highlight; z 22 a tiny hd glint on one finger

style=0: the large central wave, crest near (52, 119).
style=1: a smooth, monotone remap (stretched through the middle, squashed in
height) gives a longer, lower eddy for flight modes. Because the remap is
monotone in x and y separately, every simple outline stays simple.
"""

from math import pi, sin

from .atelier import poly, taper

HALF = 244.0
TOP = 126.0

# Shared indexed palette: ink, deep, mid, accent, glint.
PALETTE = {
    False: ("050e23", "0b1a37", "142a4b", "1a4a4f", "2e6863"),
    True: ("120c21", "1e1331", "2b1c3d", "4f3330", "74503f"),
}

# Style 1: x' = x - STRETCH*sin(2*pi*(x+244)/488) has slope 1 +- 0.45 and is
# fixed at both ends, and y' = SQUASH*y.
STRETCH = 0.45 * HALF / pi
SQUASH = 0.82
THIN = 0.9  # widths in style 1, so squashed margins still hold

# Body outline, in one direction around: left tip, the shaped underside, right
# tip, the front face back to the eye, the eye wall, the inner lip down to the
# claw tip, the outer lip up to the crest, then the back slope down.
OUTLINE = (
    (-244, 8),
    (-205, 2.5),
    (-120, 5.5),
    (-30, 1.0),
    (60, 4.5),
    (160, 1.5),
    (244, 6),
    (205, 13),
    (165, 24),
    (130, 36),
    (100, 44),
    (78, 49),
    (62, 52),
    (51, 56),
    (44, 63),
    (39, 72),
    (39, 82),
    (43, 92),
    (51, 100),
    (62, 104),
    (74, 103),
    (83, 97),
    (88, 88),
    (89, 78),
    (90, 67),
    (97, 72),
    (100, 84),
    (97, 98),
    (88, 109),
    (74, 116),
    (52, 119),
    (32, 114),
    (14, 104),
    (-6, 90),
    (-30, 72),
    (-60, 54),
    (-100, 40),
    (-150, 27),
    (-200, 16),
)

# Ribbons are (x, y, width) knots. Half widths stay well below each
# centreline's radius of curvature, so the tapers cannot fold.
FINGERS = (
    ((93, 101, 5.0), (103, 103, 4.0), (112, 100, 2.4), (117, 93, 0.4)),
    ((97, 90, 5.0), (107, 90, 3.8), (115, 85, 2.2), (119, 77, 0.4)),
    ((96, 79, 4.4), (105, 77, 3.4), (111, 71, 2.0), (113, 63, 0.4)),
    ((91, 71, 4.0), (93, 65, 3.0), (90, 60.5, 1.8), (84, 58.5, 0.4)),
)

STREAKS = (
    ((41, 118, 1.6), (0, 107, 1.0), (-55, 86, 0.3)),
    ((20, 108, 3.0), (-35, 88, 2.0), (-115, 60, 0.5)),
    ((-18, 81, 2.6), (-90, 58, 1.6), (-190, 30, 0.4)),
)

DEEP_BAND = (
    (-180, 11, 1.0),
    (-125, 21, 6.0),
    (-70, 36, 10.0),
    (-28, 55, 12.0),
    (6, 78, 11.5),
    (34, 101, 8.5),
    (60, 109.5, 4.5),
    (80, 106, 1.4),
)

STRIATIONS = (
    ((-150, 9, 0.4), (-85, 20, 2.0), (-35, 40, 0.4)),
    ((-40, 9, 0.4), (12, 24, 2.0), (32, 52, 0.4)),
)

EYE_RIM = (
    (41.3, 60.7, 0.4),
    (35.6, 76.0, 2.4),
    (38.5, 91.0, 3.0),
    (49.1, 102.9, 3.2),
    (66.5, 107.8, 3.2),
    (84.5, 100.2, 2.8),
    (91.8, 87.0, 1.8),
    (92.6, 77.0, 0.5),
)

LIP_LIGHT = (
    (97.2, 91, 0.3),
    (93, 100.6, 1.4),
    (84, 109.5, 2.0),
    (68, 115.5, 1.6),
    (50, 117, 0.4),
)

CLAW_LIGHT = ((107, 91, 0.3), (113.3, 86.4, 1.1), (117, 81, 0.3))


def _fit(pts, style):
    """Apply the style remap, then clamp into the local frame."""
    out = []
    for x, y in pts:
        if style:
            x -= STRETCH * sin(pi * (x + HALF) / HALF)
            y *= SQUASH
        out.append((max(-HALF, min(HALF, x)), max(0.0, min(TOP, y))))
    return out


def _ribbon(p, spec, color, z, style, hd=False):
    k = THIN if style else 1.0
    pts = _fit([(x, y) for x, y, _ in spec], style)
    taper(p, pts, [w * k for _, _, w in spec], color, z, hd=hd)


def curl(p, warm=False, style=0):
    """One indigo ink shore breaking into a single curl.

    warm=False: first memory, ink 050e23 with jade-teal accents.
    warm=True: second use, plum ink 120c21 with muted copper edges.
    style=0: large central wave. style=1: stretched, lower eddy for flight.
    """
    ink, deep, mid, accent, glint = PALETTE[bool(warm)]
    s = 1 if style else 0
    # Let the current trail off at both ends. A flat cut along the back
    # is visible even well past the nominal upper edge during free flight.
    underside = (
        (-244, 8),
        (-204, 2),
        (-168, -6),
        (-132, -19),
        (-83, -41),
        (-41, -67),
        (1, -77),
        (34, -71),
        (64, -53),
        (93, -31),
        (117, -19),
        (151, -13),
        (181, -12),
        (223, -1),
        (244, 6),
    )
    if s:
        # Stretch the tail along with the leading curl. Preserve the outer
        # end points so the join at the entrance to the eddy stays closed.
        underside = [(x - STRETCH * sin(pi * (x + HALF) / HALF), y * SQUASH) for x, y in underside]
    poly(p, [*underside, *_fit(OUTLINE[7:], s)], ink, 0, hd=False)
    for spec in FINGERS:
        _ribbon(p, spec, ink, 1, s)
    for spec in STREAKS:
        _ribbon(p, spec, ink, 2, s)
    _ribbon(p, DEEP_BAND, deep, 4, s)
    for spec in STRIATIONS:
        _ribbon(p, spec, mid, 6, s, hd=True)
    _ribbon(p, EYE_RIM, accent, 10, s)
    _ribbon(p, LIP_LIGHT, glint, 20, s)
    _ribbon(p, CLAW_LIGHT, glint, 22, s, hd=True)
