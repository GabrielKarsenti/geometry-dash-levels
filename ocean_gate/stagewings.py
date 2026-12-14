"""Stage wings. Dark framing scenery in front of the player.

canopy(p, style): origin at screen top center, art inside x[-325, 325] y[-78, 0],
and y >= -33 wherever |x| <= 100. Every canopy drops deeper toward the corners.
wing(p, style, side): origin at the screen side at mid height, art inside
y[-218, 218] and x 0..108 inward (mirrored for side=-1). Each wing has a
near-black full-height mass and reaches about 90 to 108 somewhere.

harbor  underside of shrine eaves, rafter ends, heavy shimenawa ropes
deep    hand-painted breaking wave with curling foam claws
fire    festival maku drapery with ember-lit hems and paper lanterns
glass   shattered blue glass catching the sunrise along its breaks
dawn    reef ledge of coral branches and koi-scale relief
"""

from math import sin

from vectors import bezier, gem, mirrored

from .atelier import blade, path, streak

NIGHT = "03060d"
SHADE = "0b1322"
BRONZE = "4a3122"
ROPE = "3a2619"
TWIST = "6e4c2e"
WAVE = "0c1c33"
CREST = "17304f"
FOAM = "71889a"
CLOTH = "2a0c15"
STRIPE = "12050a"
EMBER = "5a1a12"
CORD = "5e3418"
LANT = "6e2a16"
LANTHI = "a9502a"
FLAME = "ff7a30"
GLASS = ("0d1f3d", "15305a", "1d4377")
GLINT = "f0aa72"
SUNRISE = "ff9a55"
CORAL = "3b1521"
RIM = "a65846"
SCALE = "180f1f"


def _sag(x0, y0, x1, y1, s, n):
    return [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a - 4 * s * a * (1 - a)) for a in (i / n for i in range(n + 1))]


def _rope(p, pts, w, z):
    from math import atan2, degrees

    path(p, pts, w, ROPE, z)
    for (x, y), (u, v) in zip(pts, pts[1:]):
        a = degrees(atan2(v - y, u - x))
        gem(p, (x + u) / 2, (y + v) / 2, w * 0.5, w * 1.02, TWIST, z + 1, a + 60, hd=True)


def _tassel(p, x, y, s, z):
    """Hanging rope tassel. y is the knot, fringe hangs below by about 26*s."""
    p.rect(x, y, 12 * s, 8 * s, ROPE, z)
    blade(p, x, y - 17 * s, 13 * s, 26 * s, ROPE, z, 180)
    streak(p, x - 2 * s, y - 5 * s, x - 3 * s, y - 26 * s, 1.2 * s, TWIST, z + 1, hd=True)


def _lantern(p, x, y, s, z):
    p.oval(x, y, 24 * s, 32 * s, LANT, z)
    p.oval(x - s, y + s, 13 * s, 24 * s, LANTHI, z + 1, hd=True)
    for k in (-1, 1):
        p.rect(x, y + k * 16 * s, 15 * s, 4 * s, NIGHT, z + 2)
    p.glow(x, y, 42 * s, 50 * s, FLAME, z + 3, 0.2, hd=True)


def _env(x):
    """Canopy depth guide: -33 over the center, -78 at the corners."""
    return -33 - 45 * min(1, max(0, abs(x) - 100) / 225)


# Canopies ---------------------------------------------------------------


def _harbor_canopy(p):
    p.rect(0, -10, 650, 20, NIGHT, 0)
    for s in (-1, 1):
        # Eave underside, (±100, -20) to (±325, -66).
        p.shape(693, s * 212.5, -43, s * 225, -46, NIGHT, 0)
    p.rect(0, -18.5, 650, 3, SHADE, 1)
    p.rect(0, -3, 650, 1.2, BRONZE, 2, hd=True)
    for x in range(-306, 307, 34):
        ys = -20 - 46 * max(0, abs(x) - 100) / 225
        p.rect(x, ys - 3.5, 9, 9, SHADE, 3)
        p.rect(x, ys - 7.2, 9, 1.6, BRONZE, 4, hd=True)
    _rope(p, _sag(-112, -24, 112, -24, 4, 6), 7, 10)
    for s in (-1, 1):
        _rope(p, _sag(s * 114, -24, s * 316, -40, 20, 8), 9, 10)
        p.rect(s * 113, -24, 13, 13, ROPE, 12)
        p.rect(s * 113, -24, 13, 3, TWIST, 13, hd=True)
        p.rect(s * 316, -44, 4, 6, ROPE, 12)
        _tassel(p, s * 316, -48, 0.8, 12)


def _deep_canopy(p):
    p.rect(0, -11, 650, 22, NIGHT, 0)
    for s in (-1, 1):
        p.shape(693, s * 212.5, -42, s * 225, -42, NIGHT, 0)
    p.oval(0, -19, 150, 28, WAVE, 2)
    p.oval(0, -14, 84, 12, CREST, 3, hd=True)
    lumps = ((130, 76, 36), (200, 78, 46), (262, 74, 54), (305, 40, 60))
    for s in (-1, 1):
        for i, (x, w, h) in enumerate(lumps):
            cy = _env(x) + h / 2
            p.oval(s * x, cy, w, h, WAVE, 2)
            p.oval(s * (x - w * 0.08), cy + h * 0.12, w * 0.62, h * 0.5, CREST, 3, hd=True)
            p.oval(s * (x - w * 0.14), cy + h * 0.18, w * 0.3, h * 0.24, NIGHT, 4, hd=True)
            if i:
                # Foam claws break toward the center of the screen.
                for k in range(3):
                    fx = s * (x - w * 0.25 + k * w * 0.22)
                    blade(p, fx, cy - h * 0.3, 6, 13, FOAM, 5, 180 - s * 22, hd=k > 0)
        pts = [(s * (110 + 36 * i), -7 - 3 * sin(i * 1.3) - 2.2 * i) for i in range(6)]
        path(p, pts, 1.3, CREST, 5, hd=True)
    path(p, [(-90 + 36 * i, -9 - 2 * sin(i)) for i in range(6)], 1.3, CREST, 5, hd=True)


def _fire_canopy(p):
    for x, w, h in ((0, 210, 29), (178, 150, 53), (268, 114, 74)):
        for s in (1,) if x == 0 else (-1, 1):
            cx = s * x
            p.oval(cx, -(h + 3) / 2, w + (3 if x < 268 else 0), h + 3, EMBER, 0, hd=True)
            p.oval(cx, -h / 2, w, h, CLOTH, 1)
            for t in (-1, 1):
                p.oval(cx + t * w * 0.2, -h * 0.47, w * 0.16, h * 0.94, STRIPE, 2, hd=True)
    p.rect(0, -6, 650, 12, NIGHT, 5)
    p.rect(0, -12.5, 650, 1.4, CORD, 6, hd=True)
    for s in (-1, 1):
        for x, drop in ((104, 14), (228, 30)):
            p.rect(s * x, -9, 8, 8, CORD, 7)
            p.rect(s * x, -12 - drop / 2, 2.4, drop, CORD, 7)
            blade(p, s * x, -12 - drop - 0.25 * drop - 1.5, 7, 0.5 * drop, CORD, 7, 180)
            streak(p, s * x - 1, -13, s * x - 1, -10 - drop, 0.8, TWIST, 8, hd=True)
        p.rect(s * 300, -31, 1.6, 38, NIGHT, 9)
        _lantern(p, s * 300, -61, 0.62, 10)


def _glass_canopy(p):
    p.rect(0, -4, 650, 8, NIGHT, 6)
    for s in (-1, 1):
        for x, w, h in ((38, 60, 30), (114, 56, 34), (188, 60, 58), (260, 56, 66), (300, 44, 72)):
            blade(p, s * x, -h / 2, w, h, NIGHT, 1, 180)
        shards = ((16, 44, 26), (58, 40, 31), (96, 36, 28), (132, 50, 40), (170, 40, 50), (206, 52, 56), (242, 40, 63), (278, 46, 70), (310, 30, 76))
        for k, (x, w, h) in enumerate(shards):
            if (k + (s > 0)) % 3 == 0:
                h *= 0.84
            tone, z, cx = GLASS[(k + (s < 0)) % 3], 2 + k % 3, s * x
            if k % 2:
                # Right-angle break with its straight edge toward the center.
                p.shape(693, cx, -h / 2, -s * w, -h, tone, z)
                p.line(cx - s * w * 0.2, -1, cx - s * w * 0.24, -h * 0.5, 0.8, NIGHT, 6, hd=True)
            else:
                blade(p, cx, -h / 2, w, h, tone, z, 180)
                if k:
                    streak(p, cx - s * (w / 2 - 2), -1.5, cx - s, -h + 4, 1.1, GLINT, 6, hd=True)
        p.glow(s * 290, -40, 70, 70, SUNRISE, 0, 0.14, hd=True)


_CORAL_TOP = (
    (((300, -14), (296, -34), (286, -52), (290, -70)), 9),
    (((296, -34), (312, -50), (318, -66)), 6),
    (((298, -26), (276, -38), (258, -46)), 6),
    (((286, -52), (270, -62), (262, -72)), 5),
    (((258, -46), (244, -58)), 4),
    (((276, -38), (272, -56)), 4),
    (((196, -14), (190, -30), (178, -42), (172, -52)), 7),
    (((190, -30), (208, -40), (216, -54)), 5),
    (((178, -42), (160, -46), (150, -38)), 4),
    (((208, -40), (226, -44)), 3),
)


def _coral(p, branches, s, lit):
    for i, (pts, w) in enumerate(branches):
        pts = [(s * x, y) for x, y in pts]
        path(p, pts, w, CORAL, 3)
        p.dot(*pts[-1], w * 1.15, CORAL, 3)
        if i in lit:
            path(p, [(x - s * 1.3, y + 1.3) for x, y in pts], w * 0.32, RIM, 4, hd=True)


def _dawn_canopy(p):
    p.rect(0, -9, 650, 18, NIGHT, 0)
    for s in (-1, 1):
        p.shape(693, s * 215, -32, s * 220, -28, NIGHT, 0)
        _coral(p, _CORAL_TOP, s, (0, 2, 6))
    for i in range(25):
        p.oval(-300 + 25 * i, -13, 24, 13, SCALE, 1, hd=True)


# Wings, drawn for side=1 (x inward from the left edge) --------------------


def _harbor_wing(p):
    p.rect(19, 0, 38, 436, NIGHT, 0)
    p.rect(36, 0, 2, 436, SHADE, 1, hd=True)
    p.rect(30, -200, 60, 36, SHADE, 2)
    p.rect(30, -183, 60, 1.6, BRONZE, 3, hd=True)
    # Bracket tiers carrying an eave beam off-screen.
    p.rect(54, 212, 108, 12, NIGHT, 1)
    p.rect(44, 194, 88, 14, NIGHT, 2)
    p.rect(52, 172, 104, 16, NIGHT, 2)
    p.rect(92, 156, 20, 16, SHADE, 3)
    p.rect(70, 184, 18, 10, SHADE, 3)
    p.rect(52, 164.6, 104, 1.2, BRONZE, 4, hd=True)
    p.rect(44, 187.6, 88, 1.2, BRONZE, 4, hd=True)
    for y in (38, 50, 62):
        p.rect(19, y, 36, 7, ROPE, 5, 18)
        gem(p, 19, y + 1, 30, 2, TWIST, 6, 18, hd=True)
    _rope(p, bezier((34, 58), (74, 46), (100, 8), (86, -64), 7), 9, 7)
    _rope(p, [(86, -64), (84, -98)], 8, 7)
    _tassel(p, 84, -102, 1.1, 9)
    p.rect(78, 130, 1.6, 36, NIGHT, 4)
    _lantern(p, 78, 96, 0.9, 5)


def _deep_wing(p):
    p.rect(16, 0, 32, 436, NIGHT, 0)
    for cx, cy, w, h in ((26, 170, 52, 96), (34, 52, 68, 110), (22, -46, 44, 100), (40, -150, 80, 120)):
        p.oval(cx, cy, w, h, WAVE, 1)
    crests = (((56, 118, 104, 84), ((98, 86), (86, 80), (72, 78), (58, 80))), ((52, -116, 76, 54), ((84, -136), (72, -140), (60, -141))))
    for (cx, cy, w, h), claws in crests:
        p.oval(cx, cy, w, h, WAVE, 2)
        p.oval(cx + w * 0.06, cy - h * 0.07, w * 0.64, h * 0.66, CREST, 3, hd=True)
        p.oval(cx + w * 0.12, cy - h * 0.12, w * 0.34, h * 0.36, NIGHT, 4)
        for k, (x, y) in enumerate(claws):
            blade(p, x, y, 6.5, 15, FOAM, 5, 200 - 6 * k, hd=k > 1)
    path(p, [(20, 150), (45, 159), (75, 158), (100, 146)], 2, FOAM, 5, hd=True)
    for y0, ph in ((-10, 0), (-200, 2), (20, 4)):
        path(p, [(12 + 6 * sin(1.1 * i + ph), y0 + 18 * i) for i in range(6)], 1.3, CREST, 3, hd=True)


def _fire_wing(p):
    p.rect(20, 0, 40, 436, CLOTH, 0)
    # The curtain is gathered at the waist and flares top and bottom.
    p.shape(693, 67.5, 104, -55, -228, CLOTH, 0)
    p.shape(693, 65, -124, -50, 188, CLOTH, 0)
    p.rect(12, 0, 6, 436, STRIPE, 1)
    p.rect(30, 0, 4, 436, STRIPE, 1, hd=True)
    p.line(80, 214, 42, -6, 3, STRIPE, 1, hd=True)
    p.line(78, -214, 42, -32, 3, STRIPE, 1, hd=True)
    p.line(94, 216, 41, -8, 2, EMBER, 2, hd=True)
    p.line(89, -216, 41, -32, 2, EMBER, 2, hd=True)
    p.rect(27, -20, 52, 10, CORD, 3, -8)
    gem(p, 27, -19, 44, 2.2, TWIST, 4, -8, hd=True)
    p.rect(50, -40, 3, 30, CORD, 4)
    blade(p, 50, -66, 12, 22, CORD, 4, 180)
    streak(p, 48, -57, 47, -74, 1.2, TWIST, 5, hd=True)
    for x, y, s, top in ((84, 118, 1, 218), (76, -150, 0.8, -26)):
        p.rect(x, (top + y + 16 * s) / 2, 1.6, top - y - 16 * s, NIGHT, 5)
        _lantern(p, x, y, s, 6)


def _glass_wing(p):
    p.rect(14, 0, 28, 436, NIGHT, 0)
    for y, sp, L in ((140, 70, 76), (20, 80, 70), (-90, 70, 80), (-170, 60, 66)):
        blade(p, L / 2, y, sp, L, NIGHT, 1, -90)
    shards = ((196, 44, 62), (160, 52, 92), (118, 40, 70), (82, 56, 104), (40, 38, 58), (6, 48, 80), (-30, 36, 54), (-66, 54, 96), (-108, 40, 66), (-146, 52, 88), (-188, 40, 60))
    for k, (y, sp, L) in enumerate(shards):
        tone, z = GLASS[k % 3], 2 + k % 3
        if k % 2:
            # Flat top edge, break running back to the wall.
            p.shape(693, L / 2, y, -L, -sp, tone, z)
            streak(p, 2, y + sp / 2 - 1, L - 4, y + sp / 2 - 1, 1, GLINT, 6, hd=True)
            if k in (1, 5, 9):
                p.line(L * 0.1, y + sp / 2 - 2, L * 0.5, y + sp * 0.2, 0.8, NIGHT, 6, hd=True)
        else:
            blade(p, L / 2, y, sp, L, tone, z, -90)
            streak(p, 1.5, y + sp / 2 - 1.5, L - 3, y + 0.4, 1.1, GLINT, 6, hd=True)
    p.glow(46, 60, 80, 200, SUNRISE, 0, 0.1, hd=True)


_CORAL_SIDE = (
    (((22, -122), (48, -104), (70, -82), (88, -54)), 10),
    (((48, -104), (66, -126), (84, -140)), 7),
    (((70, -82), (96, -92)), 5),
    (((30, 28), (54, 44), (74, 70), (92, 86)), 9),
    (((54, 44), (66, 22), (88, 12)), 6),
    (((74, 70), (80, 98), (96, 114)), 5),
    (((30, 172), (56, 160), (76, 176), (88, 198)), 7),
    (((56, 160), (72, 138)), 5),
)


def _dawn_wing(p):
    p.rect(15, 0, 30, 436, NIGHT, 0)
    p.oval(24, -172, 48, 90, NIGHT, 0)
    p.oval(22, 96, 44, 130, NIGHT, 0)
    for i in range(14):
        p.oval(15 if i % 2 else 21, -195 + 30 * i, 22, 14, SCALE, 1, hd=True)
    _coral(p, _CORAL_SIDE, 1, (0, 3, 6))


_CANOPY = {"harbor": _harbor_canopy, "deep": _deep_canopy, "fire": _fire_canopy, "glass": _glass_canopy, "dawn": _dawn_canopy}
_WING = {"harbor": _harbor_wing, "deep": _deep_wing, "fire": _fire_wing, "glass": _glass_wing, "dawn": _dawn_wing}


def canopy(p, style):
    _CANOPY[style](p)


def wing(p, style, side):
    with mirrored(p, horizontal=side < 0):
        _WING[style](p)
