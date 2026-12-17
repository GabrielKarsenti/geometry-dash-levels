"""Offscreen gate pillars and a small number of grounded platforms.

All artwork here is passive. The original moving face is the only point of
entry. The depth of its stationary well is computed from the *open* stroke.
Even if a key door withdraws more than its own height, its sliding tongue
overlaps the well at both ends. The upper and lower memory sockets are
mounted to the outside of the three lanes and never cover a choice.
"""

from dataclasses import dataclass
from math import ceil

from layout import X

from . import w12_dawn, w12_tide, w12_wing
from .atelier import shape_size
from .drift import ORDER
from .moorings import Seat, react
from .pier import biome

ABYSS = -490
SKY = 772
# Dark substrate, timber, lit stile, glint, sill.
MATERIAL = {
    "harbour": ("061627", "13354a", "31667d", "ffdfa8", "bf7650"),
    "kelp": ("140e22", "342039", "663448", "ffe4ab", "d6905d"),
    "glass": ("120f22", "291632", "582442", "ffefb9", "f6b865"),
    "shrine": ("160f22", "451b2e", "933335", "ffdf97", "e89649"),
    "ember": ("190d23", "3c1831", "7f2932", "ffedbc", "ec7246"),
    "moon": ("100e27", "201939", "544073", "e2d7ff", "b6a6f0"),
}


def region(b):
    return {
        "harbor": "harbour",
        "opening": "harbour",
        "koi": "kelp",
        "dive": "kelp",
        "memory": "moon",
        "manta": "harbour",
        "whale": "glass",
        "glass": "glass",
        "furnace": "ember",
        "bay": "shrine",
        "ship": "shrine",
    }[biome(b)]


def limit(u):
    return ABYSS if u > 0 else SKY


@dataclass(frozen=True)
class Shaft:
    row: int
    x: float
    side: int
    start: float
    stop: float
    width: float
    material: str
    trunk: tuple
    style: str


def housing(p, idx, seat, u, w, material, style):
    dark, base, lit, foil, edge = MATERIAL[material]
    stop = limit(u)
    length = (seat - stop) * u
    assert length > 130
    broad = style in ("quay", "gallery", "landing")
    silk = material == "kelp"
    temple = material in ("shrine", "ember")
    lunar = material in ("moon", "glass")
    half = w * 0.5
    # One opaque body across the entire range. Keep scale under 16x
    # with a small overlap along any subdivision hidden in solid ink.
    n = ceil(length / 440)
    trunk = []
    with p.place(y=seat):

        def run(x, width, color, z):
            for i in range(n):
                d = length / n
                p.rect(x, -u * d * (i + 0.5), width, d + 0.16, color, z)

        for j in range(n):
            d = length / n
            trunk.append(len(p.ob))
            p.rect(0, -u * (j + 0.5) * d, w, d + 0.2, dark, 0)
        if style in ("gate", "gallery", "landing", "quay"):
            from .toriiwork import stiles

            stiles(p, u, w, length, material, run, style == "gate")
            p.pylons.append(
                Shaft(idx, p.ox, u, p.oy, p.oy - seat + stop, w, material, tuple(trunk), style)
            )
            return
        run(-w * 0.055, w * 0.74, base, 1)
        run(-w * 0.237, w * 0.16 if temple else w * 0.109, lit, 2)
        if not broad:
            run(half - 1.52, 1.06, edge, 2)
        if temple:
            # A doubled vermilion post, brass ties, upturned eave.
            run(w * 0.08, w * 0.27, lit, 2)
            run(-w * 0.362, 0.91, edge, 3)
            p.rect(0, -u * 12, w + 5.5, 16, dark, 4)
            p.rect(0, -u * 10, w + 4, 4, lit, 6)
            p.rect(0, -u * 14, w + 4, 1.1, edge, 7)
            if material == "ember":
                p.shape(3624, 0, -u * 31, w * 0.48, 20, lit, 6)
                p.shape(3624, 0, -u * 31, w * 0.21, 13, foil, 7)
            for side in (-1, 1):
                p.line(side * half, -u * 4, side * (half + 7), -u * 6.17, 2.7, dark, 8)
                p.line(side * half, -u * 3.5, side * (half + 7), -u * 5.67, 0.78, edge, 9)
        elif silk:
            # An unfurling kelp stem, changing side on the way up the post.
            for k, d in enumerate((13, 33, 59)):
                side = -1 if k % 2 else 1
                p.oval(side * w * 0.27, -u * d, w * 0.37, 24 + k * 4, lit, 4, -u * side * 32)
                p.oval(side * w * 0.26, -u * (d + 2), 1.09, 19 + k * 3, edge, 5, -u * side * 32)
            p.rect(0, -u * 3.6, w + 2, 4.8, base, 6)
        elif lunar:
            # Silver lattice in a narrow crescent-moon well.
            run(w * 0.24, 1.18, lit, 2)
            for d in (13, 36.7):
                p.shape(3624, 0, -u * d, w * 0.78, 24, lit, 4)
                p.shape(3624, 0, -u * d, w * 0.64, 21, base, 5)
            if material == "moon":
                p.dot(0, -u * 13, 7, edge, 6)
                p.dot(1, -u * 14, 6.1, base, 7)
            p.rect(0, -u * 4, w + 3, 3, lit, 8)
        else:
            # Short brass braces and a stepped cap evoke the harbour piers.
            run(0, w * 0.07, lit, 3)
            for side in (-1, 1):
                p.line(side * (half + 2), -u * 6, side * w * 0.18, -u * 21, 2, edge, 4)
            p.rect(0, -u * 6, w + 5, 5, dark, 5)
            p.rect(0, -u * 7, w + 4, 1.4, edge, 6)
            p.rect(0, -u * 17, w - 2, 2.3, lit, 4)
        p.rect(0, -u * 1.63, w + 3.0, 3.46, dark, 11)
        p.rect(0, -u * 0.84, w + 1.1, 1.22, foil, 12)
    p.pylons.append(Shaft(idx, p.ox, u, p.oy + seat, p.oy + stop, w, material, tuple(trunk), style))


def flight_style(p, j):
    k = ORDER.index(p.gallery[j])
    if k < 3:
        return "kelp", w12_tide
    if k < 7:
        return "ember", w12_dawn
    return "glass", w12_wing


def mount(p, j, gate, shift):
    obj = p.builtins[j]
    w, h = shape_size(obj)
    u = gate.u
    x, y = obj[2], obj[3]
    beat = X.beat(x)
    root = y - u * h * 0.5
    travel = abs(p.builtins[gate.move][29])
    end = y + u * (h * 0.5 - travel)
    assert abs(p.ox + shift - x) < 0.04
    wet = react(p, gate) if gate.kind in ("key", "touch") else None
    a = len(p.ob)
    if gate.kind == "code":
        # Fixed rails extend only from the outside of the lane stack.
        floor = 60 if beat > 110 else 0
        stud = root
        for side, at in ((1, floor - 0.4), (-1, floor + 256.8)):
            housing(p, j, at, side, w + 2, "moon", "code")
    else:
        # Place the joint beyond the opened point, never in the free gap.
        shelf = max(13, min(42, (h - travel) * 0.58)) if not wet else 6.8
        stud = end - u * shelf
        # Cover the heel with a fixed collar. Only the inner lip moves.
        with p.place(z=51):
            housing(p, j, stud, u, w + 1.5, flight_style(p, j)[0], "gate")
    p.seats[j] = Seat(root, stud, end, wet, (a, len(p.ob)))


def panel(p, w, h, u, b, j, gate):
    """Full contact footprint plus a retracting leaf, indexed by real trigger."""
    material = region(b)
    ink, base, lit, _foil, edge = MATERIAL[material]
    if not gate or gate.kind == "code":
        # Cipher shutters move independently inside a three-level guide.
        # The lower track is continuous behind the closed shutter.
        # The moonlock has three stacked seats separated by the thickness
        # of the glass walkway. Inset tongues meet through those old seams.
        # At full travel each side uncovers one continuous opening.
        floor = 60 if b > 110 else 0
        top = p.oy + h * 0.5 - floor
        heel = p.oy - h * 0.5 - floor
        up = 13.3 if top > 240 else 12.0
        down = 1.25 if heel < 3 else 5.72
        p.rect(0, (up - down) * 0.5, w * 0.71, h + up + down, ink, -2)
        p.rect(-0.13 * w, (up - down) * 0.5, w * 0.23, h + up + down, lit, -1)
        p.rect(0, 0, w, h, ink, 0)
        p.rect(0, 0, w - 2.3, h - 1.6, base, 1)
        for side in (-1, 1):
            p.rect(side * (w * 0.5 - 1.58), 0, 0.83, h - 2, lit, 2)
            p.rect(0, side * (h * 0.5 - 1.6), w, 2.4, edge, 3)
        for y in [-43.5, 43.5] if h > 90 else [0]:
            p.shape(3624, 0, y, w * 0.65, 19, lit, 4)
            p.shape(3624, 0, y, w * 0.43, 14.4, ink, 5)
            if gate:
                p.rect(0, y, w * 0.36, 1.25, gate.channel, 7)
        return
    seat = p.seats[j]
    travel = abs(p.builtins[gate.move][29])
    length = (p.oy + u * h * 0.5 - seat.keeper) * u + 9
    assert length > travel + 12
    p.sleeves[j] = (length, travel)
    from .toriiwork import FERRULES, FINISHES, roof

    material, mark = flight_style(p, j)
    ink, base, lit, _, edge, _foil = FINISHES[material]

    with p.place(y=u * h * 0.5):
        centre = -u * length / 2
        # Edge of the moving pigment is the edge of the collider. The
        # shaft overlaps the opaque well throughout the full stroke.
        p.rect(0, centre, w, length, ink, 1)
        p.rect(0, centre, w - 2.5, length, base, 2)
        p.rect(-w * 0.18, centre, w * 0.31, length, lit, 3)
        p.rect(-w * 0.372, centre, 1.31, length, edge, 4)
        p.rect(w * 0.315, centre, 0.77, length, lit, 4)
        # The lit joint slides over the fixed ferrule as it recedes.
        with p.place(z=25):
            roof(p, u, w, material, gate, mark, joint=j in FERRULES.values() or j in (1736, 2185, 2187))


def gallery(p, j):
    """Anchor the solitary tips. Keep air around neighbouring door pairs."""
    from .clearwater import sweep

    if j not in (1671, 1673, 1675, 1681):
        return
    c = sweep()[j]
    u = 1 if c.above else -1
    with p.place(z=-92, layer=38):
        housing(p, j, -u * c.radius * 0.39, u, c.radius * 0.88, "shrine", "gallery")


def foot(p, j, b, w, h, u, span):
    """Selective breakwaters anchored at existing physical platforms."""
    if span or w < 21 or 64.3 < b < 76 or 146.9 < b < 153.3:
        return
    if b < 176.42:
        return
    # The front rim and the true height stay in the floating deck pass.
    # The wall falls away behind that rim, sharing its exact transform.
    post = w if w < 70 else w * 0.86
    y = u * (0.5 * h - min(12, h * 0.34))
    with p.place(z=-18):
        housing(p, j, y, u, post, region(b), "quay")
        if w > 74:
            for side in (-1, 1):
                x = side * post * 0.31
                p.rect(x, y - u * 140, post * 0.115, 279, "050e22", 4)
                p.rect(x + 1.6, y - u * 133, 1.4, 265, MATERIAL[region(b)][2], 5)
