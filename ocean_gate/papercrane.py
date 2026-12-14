"""The paper crane comes alive: a red-crowned crane on the wing, flying RIGHT.

bird(p)            body, trailing legs and the long arched neck and head, no wings.
wing(p, far=False) ONE wing hinged at the shoulder (0, 0). The near wing reaches
                   to the upper left, slightly back; far=True draws the dusky,
                   foreshortened far wing just beyond it.
Compose far wing, bird, near wing. Each group keeps its own local z in 0..16.

Ivory plumage with warm purple reflected shadow, black flight feathers, a small
vermilion cap, and golden light from ahead on the breast, beak and leading edges.
Local bounds x -90..91, y -47..86. Eye centre (59.5, 9.6), beak tip (90.5, 6.6).
Static art only.
"""

from math import atan2, cos, degrees, hypot, radians, sin

from vectors import bezier, gem

from .atelier import path, poly, taper

IVORY = "f1e9d8"
IVORY_LIT = "fbf4e6"
SHADE = "a493ad"
SHADE_DEEP = "7d6b8a"
PLUME = "1d1a29"
SHEEN = "3b3350"
GOLD = "eccb84"
CAP = "c2432d"
BEAK = "d7c69c"
BEAK_SHADE = "a8987a"
LEG = "3e3649"
LEG_FAR = "2c2638"
EYE = "c9a465"
PUPIL = "0c0a12"

NEAR = {"cover": IVORY, "lead": IVORY_LIT, "shade": SHADE, "plume": PLUME, "sheen": SHEEN, "edge": GOLD}
FAR = {
    "cover": "8c8096",
    "lead": "9c8fa6",
    "shade": "6a5e78",
    "plume": "29233a",
    "sheen": "3a3250",
    "edge": "a8916a",
}

# Near wing, drawn from the shoulder at (0, 0).
LEAD = [(3, 2), (-6.2, 13.9), (-12.9, 27.5), (-20.7, 40.4), (-29.6, 52.5), (-39.3, 64)]
TRAIL = [(-54, 62), (-56, 52), (-52, 40), (-48, 26), (-42, 12), (-34, 0), (-20, -2)]
COVERT_BACK = [(-44, 58), (-36, 44), (-30, 30), (-24, 16), (-16, 3), (-6, -1)]
PRIMARIES = (
    ((-36, 62), (-57, 85.5)),
    ((-40, 60), (-63, 84)),
    ((-44, 58), (-68, 80)),
    ((-47, 55), (-72, 75)),
    ((-50, 51), (-74, 68)),
)
SECONDARIES = (
    ((-10, 0), (-27, -1.5)),
    ((-19, 8), (-38, 5)),
    ((-22, 15), (-42, 13)),
    ((-26, 22), (-45, 19)),
    ((-29, 29), (-48, 26)),
    ((-32, 37), (-50, 34)),
    ((-35, 44), (-52, 41)),
    ((-39, 51), (-54, 49)),
)
SCALLOPS = (
    (-8, 9),
    (-13, 19),
    (-18, 29),
    (-23, 39),
    (-28, 48),
    (-34, 56),
    (-15, 7),
    (-20, 17),
    (-25, 27),
    (-30, 37),
    (-35, 46),
)


def neck_frames():
    """(x, y, nx, ny, w) from the chest to the head; n points up, over the nape."""
    pts = bezier((8, 1), (22, 9), (38, 14), (53, 10), 16)
    m = len(pts) - 1
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, m)]
        L = hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / L, (by - ay) / L
        out.append((x, y, -ty, tx, 11 - 5.5 * (i / m) ** 0.7))
    return out


def strip(p, fr, i0, i1, off, share, col, z, fade=0, **kw):
    pts, ws = [], []
    for i in range(i0, i1 + 1):
        x, y, nx, ny, w = fr[i]
        s = share * min(1, (i - i0 + 1) / (fade + 1)) if fade else share
        pts.append((x + nx * off * w / 2, y + ny * off * w / 2))
        ws.append(max(0.5, s * w))
    taper(p, pts, ws, col, z, **kw)


def legs(p):
    taper(p, bezier((-27, -10), (-46, -13.5), (-64, -18), (-82, -21), 6), [2, 1.1], LEG_FAR, 1)
    p.line(-82, -21, -88, -21.4, 0.6, LEG_FAR, 1)
    p.line(-82, -21, -87.5, -23.2, 0.6, LEG_FAR, 1)
    taper(p, bezier((-22, -11), (-40, -13), (-62, -15.5), (-84, -17), 6), [2.4, 1.3], LEG, 2)
    p.line(-84, -17, -89.5, -16.4, 0.7, LEG, 2)
    p.line(-84, -17, -89, -18.8, 0.7, LEG, 2)
    gem(p, -23, -11.5, 4, 9, SHADE, 2, 80)


def torso(p):
    gem(p, -49, -7.5, 3.4, 9, IVORY, 3, 90)
    gem(p, -48, -9.6, 2.4, 7, SHADE, 3, 96)
    poly(
        p,
        [
            (16, -1),
            (12, 4),
            (2, 6.5),
            (-12, 7),
            (-26, 5),
            (-38, 0),
            (-46, -5),
            (-50, -8),
            (-44, -10),
            (-32, -12.5),
            (-16, -14),
            (-2, -12.5),
            (10, -8),
        ],
        IVORY,
        3,
    )
    poly(
        p,
        [
            (-46, -7),
            (-32, -11),
            (-16, -12.8),
            (-2, -11.4),
            (10, -7.4),
            (-2, -9),
            (-18, -9.6),
            (-34, -8.6),
        ],
        SHADE,
        4,
    )
    poly(p, [(16, -1), (12, 4), (4, 6), (0, 2), (4, -6), (10, -8)], IVORY_LIT, 4)
    path(p, [(10, -8), (15, -3), (16, -1), (13, 3)], 0.7, GOLD, 5)
    # Soft feather scallops on the back and belly.
    for x, y in ((-34, 1.5), (-24, 3.5), (-14, 4.5), (-28, -9), (-16, -10.5), (-4, -9.5)):
        path(
            p,
            bezier((x - 4, y), (x - 2, y - 1.6), (x + 2, y - 1.6), (x + 4, y), 4),
            0.5,
            SHADE,
            5,
            hd=True,
        )


def neck(p):
    fr = neck_frames()
    m = len(fr) - 1
    strip(p, fr, 0, m, 0, 1, IVORY, 6)
    strip(p, fr, 0, 6, -0.55, 0.45, SHADE, 7)
    strip(p, fr, 3, m, -0.25, 0.75, PLUME, 7, fade=4)
    strip(p, fr, 6, m, -0.15, 0.3, SHEEN, 8, fade=3, hd=True)
    path(
        p,
        [(x - nx * 0.95 * w / 2, y - ny * 0.95 * w / 2) for x, y, nx, ny, w in fr[6:]],
        0.6,
        GOLD,
        8,
        hd=True,
    )


def head(p):
    poly(
        p,
        [
            (51, 6),
            (52, 11),
            (55, 13.5),
            (60, 14.6),
            (65, 13.8),
            (68.5, 11.5),
            (70, 9.2),
            (68, 6.6),
            (63, 5.4),
            (56, 5.2),
        ],
        PLUME,
        9,
    )
    poly(p, [(67.5, 11), (76, 10), (84, 8.4), (90.5, 6.6), (84, 6.6), (76, 6.8), (68, 6.6)], BEAK, 9)
    poly(p, [(68, 6.6), (76, 6.8), (84, 6.6), (90.5, 6.6), (82, 7.6), (74, 8)], BEAK_SHADE, 10)
    path(p, [(68, 10.9), (76, 10), (84, 8.4), (90, 6.7)], 0.6, GOLD, 10)
    poly(
        p,
        [(50.5, 9.5), (51.5, 12.2), (54, 13.4), (56.6, 12.6), (57, 10.6), (55, 8.8), (52.5, 8.4)],
        IVORY,
        10,
    )
    poly(p, [(56.2, 13.2), (59, 14.7), (63.5, 14.4), (66.4, 12.6), (63, 12.4), (59, 12.6)], CAP, 11)
    p.oval(59.5, 9.6, 2, 1.6, EYE, 11)
    p.oval(59.7, 9.6, 0.9, 0.9, PUPIL, 12, hd=True)


def bird(p):
    legs(p)
    torso(p)
    neck(p)
    head(p)


def wing(p, far=False):
    k = FAR if far else NEAR
    rot, s = (-14, 0.82) if far else (0, 1)
    c, sn = cos(radians(rot)), sin(radians(rot))

    def T(pts):
        return [(s * (x * c - y * sn), s * (x * sn + y * c)) for x, y in pts]

    poly(p, T(LEAD + TRAIL), k["plume"], 2)
    # Long black primaries fanned beyond the hand, the leading one on top.
    for i, (base, tip) in enumerate(reversed(PRIMARIES)):
        (bx, by), (tx, ty) = base, tip
        dx, dy = tx - bx, ty - by
        L = hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        ctrl = (
            base,
            (bx + dx * 0.35 + nx * 1.5, by + dy * 0.35 + ny * 1.5),
            (bx + dx * 0.7 + nx * 1.2, by + dy * 0.7 + ny * 1.2),
            tip,
        )
        pts = T(bezier(*ctrl, 6))
        taper(p, pts, [4.6, 0.9], k["plume"] if i % 2 else k["sheen"], 3 + i)
        path(p, pts[:-1], 0.5, k["sheen"] if i % 2 else k["plume"], 3 + i, hd=True)
    # Black secondaries: separations and the scalloped trailing edge.
    for a, b in SECONDARIES:
        (ax, ay), (bx, by) = a, b
        ang = degrees(atan2(by - ay, bx - ax))
        L = hypot(bx - ax, by - ay)
        tip = T([(bx + (bx - ax) / L * 2, by + (by - ay) / L * 2)])[0]
        gem(p, *tip, 2.6, 6, k["plume"], 8, ang - 90 + rot)
        path(p, T([a, b]), 0.6, k["sheen"], 8, hd=True)
    # Ivory coverts with warm purple reflected shadow.
    poly(p, T(LEAD + COVERT_BACK), k["cover"], 9)
    poly(p, T(COVERT_BACK + [(x + 5, y) for x, y in reversed(COVERT_BACK)]), k["shade"], 10)
    for x, y in SCALLOPS:
        gem(p, *T([(x, y)])[0], 2.4, 4.4, k["shade"], 11, 105 + rot, hd=True)
    taper(p, T(LEAD), [3, 1.6], k["lead"], 12)
    taper(p, T(LEAD + [(-47, 73.5), (-56, 84.5)]), [1.8, 0.6], k["edge"], 13)
