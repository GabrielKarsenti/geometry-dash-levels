"""Unbind the keeper. The same manta later catches the last ship.

Three real events in the level break three separate pieces. The score
controls the manta's swimming, gaze and attacks. Only the existing black
orb command and the two later catches release the visor.
"""

import itertools
from dataclasses import dataclass
from random import Random

from layout import X
from vectors import bezier, gem, mirrored

from .atelier import pivot, simulation, taper
from .clearwater import sweep
from .dissolve import ramp
from .homecoming import keys

ON = 93.7
OFF = 114.12
PITCH = 1.19


# The two eyes and the crest are kept clear at all three releases.
# Sample a continuous bend between measured safe pockets. Short linear
# moves preserve velocity at the joins, including through the high breach.
def passage(points):
    import numpy as np
    from scipy.interpolate import CubicSpline

    times, x, y = zip(*points, strict=True)
    spine = CubicSpline(times, np.column_stack([x, y]), bc_type="natural")
    t = [ON, *np.arange(94.0, OFF, 0.1875), OFF]
    return tuple(
        (float(b), round(float(u), 3), round(float(v), 3), 0)
        for b, (u, v) in zip(t, spine(t), strict=True)
    )


FOCUS = passage(
    (
        (93.7, 295.0, 134.0),
        (94.875, 266.4, 137.2),
        (95.375, 239.3, 135.6),
        (95.875, 189.8, 140.6),
        (96.375, 150.7, 157.7),
        (96.875, 141.0, 159.7),
        (97.375, 120.0, 166.0),
        (97.875, 124.7, 165.2),
        (98.375, 145.8, 146.7),
        (98.875, 145.2, 173.4),
        (99.375, 154.5, 236.08),
        (99.875, 155.0, 246.04),
        (100.375, 142.2, 245.53),
        (100.875, 119.9, 246.94),
        (101.375, 130.0, 222.5),
        (101.875, 170.1, 182.1),
        (102.375, 211.5, 118.8),
        (102.875, 215.5, 108.6),
        (103.375, 199.0, 107.5),
        (103.875, 176.3, 109.2),
        (104.375, 159.9, 100.1),
        (104.875, 154.3, 137.6),
        (105.375, 170.3, 195.9),
        (105.875, 195.6, 223.7),
        (106.375, 231.9, 194.8),
        (106.875, 241.8, 201.3),
        (107.375, 240.1, 204.7),
        (107.875, 239.6, 216.7),
        (108.375, 240.2, 213.1),
        (108.875, 239.9, 212.7),
        (109.375, 237.1, 218.2),
        (109.875, 228.9, 205.5),
        (110.375, 216.4, 216.9),
        (110.875, 203.7, 219.1),
        (111.375, 201.5, 222.1),
        (111.875, 217.7, 236.0),
        (112.375, 256.0, 245.3),
        (114.12, 361.0, 307.0),
    )
)
DIVE = (
    (ON, 0.47),
    (96, 0.95),
    (97.73, 1.17),
    (99.65, 0.94),
    (100.39, 1.11),
    (101.6, 0.96),
    (104.89, 1.131),
    (106.17, 0.98),
    (108.19, 0.934),
    (110.51, 0.99),
    (111.64, 1.12),
    (OFF, 0.37),
)
ROLL = (
    (ON, -12.0),
    (95.8, -3.0),
    (97.69, 8.0),
    (99.82, -5.0),
    (100.87, 5.3),
    (102.66, -4.0),
    (103.47, -3.0),
    (104.88, 8.0),
    (105.52, 4.0),
    (107.44, -7.5),
    (108.86, -4.0),
    (110.43, 3.0),
    (111.96, -6.0),
    (OFF, -23.0),
)
FLAPS = (
    (93.6, 0.86),
    (95.42, -0.76),
    (96.43, 0.93),
    (97.66, -0.87),
    (99.18, 0.83),
    (100.21, -1),
    (101.75, 0.88),
    (102.84, -0.93),
    (104.12, 0.91),
    (105.51, -0.88),
    (107.16, 0.84),
    (108.21, -1),
    (109.44, 0.84),
    (110.62, -0.92),
    (111.82, 1.0),
    (113.21, -0.72),
    (114.16, 0.63),
)


@dataclass(frozen=True)
class Blow:
    target: str
    switch: int
    origin: tuple[float, float]
    recoil: tuple[float, float]
    spin: float


BLOWS = (
    Blow("left", 1206, (-25, 5), (-99, 61), -102),
    Blow("right", 1305, (25, 5), (122, 62), 127),
    Blow("heart", 1313, (0, 12), (-9, 105), -139),
)
# The darting hazards actually present at the crossing, in reading order.
VOLLEYS = (1537, 1539, 1541, 1547, 1549, 1552, 1554, 1556, 1559, 1561, 1563, 1566, 1569)
HONEY = "ffdc8b"
PEARL = "fff6ce"
JADE = "6bf3e6"
INDIGO = "060f29"


def response(p, move, oid, g, data):
    """Duplicate just the physical activation of a door, target only paint."""
    m = p.builtins[move]
    assert oid in (901, 1007, 1346) and m[1] == 901 and g > p.original_groups
    props = {20: 79, 36: 1, 51: g, **data}
    if m.get(62):
        props.update({62: 1, 57: m[57]})
    else:
        assert m.get(11)
        props.update({11: 1, 128: m[128], 129: m[129]})
    p.boss_reactions[len(p.ob)] = move
    p.obj(oid, m[2], m[3] if m.get(11) else 930, props)


def curve(x, anchors, columns=1):
    from board import ease

    for a, b in itertools.pairwise(anchors):
        if x <= b[0]:
            f = ease((x - a[0]) / (b[0] - a[0] - 0.002), b[3] if columns == 2 else 1)
            return tuple(a[i] + (b[i] - a[i]) * f for i in range(1, columns + 1))
    return anchors[-1][1 : columns + 1]


def focus(t):
    return curve(t, FOCUS, 2)


def workspace(p, n, group, points):
    """Consecutive keyframes of scale or pitch, with a single local pivot."""
    for (a, v), (b, w) in itertools.pairwise(points):
        if points is ROLL:
            p.rotate(a, group, n, w - v, b - a - 0.002, ease=1)
        else:
            p.scale(a, group, n, w / v, b - a - 0.002, ease=1)


HINGE = 16.0


def trim(p, start, angle):
    """Subtract the native hinge angle from just this drawing.

    The common pivot means the two arm rotations commute with the
    overall roll, scale and X/Y translation in the editor.
    """
    from vectors import rot

    for q in p.ob[start:]:
        assert 36 not in q
        dx, dy = rot(q[2] - p.ox, q[3] - p.oy, -angle)
        q[2] = round(p.ox + dx, 3)
        q[3] = round(p.oy + dy, 3)
        q[6] = round(q.get(6, 0) + angle, 5)


def lift(p, axis):
    """The engine interpolates the leading edge continuously between
    seven distinct curved undersides. Never rotate 25 complete hidden
    paintings through a second, simultaneous camera bank and scale.
    """
    from .undertail import LEFT, RIGHT, _frame, _tail, _wing

    phases = 3
    clock = []
    for i in range(round((OFF - ON) * 72) + 1):
        t = ON + i / 72
        f = round(phases * curve(t, FLAPS)[0])
        if not clock or clock[-1][1] != f:
            clock.append((t, f))
    frames = {d: p.group("guardian | wings " + str(d)) for d in range(-phases, phases + 1)}
    for g in frames.values():
        p.alpha(84.06, g, 0)
    previous = None
    for t, pose in clock:
        if previous is not None:
            p.alpha(t, frames[previous], 0)
        p.alpha(t, frames[pose], 1)
        previous = pose
    p.boss_frames = (frames, clock)
    p.flap_axes = {}
    for side in (LEFT, RIGHT):
        sign = side["k"]
        wing = p.group("guardian | fin " + str(sign))
        p.flap_axes[sign] = wing
        p.rotate(ON - 0.36, wing, axis, -sign * HINGE * FLAPS[0][1], 0.12)
        for (t, f), (b, y) in itertools.pairwise(FLAPS):
            p.rotate(t, wing, axis, -sign * HINGE * (y - f), b - t - 0.002, ease=1)
        for pose, g in frames.items():
            f = pose / phases
            start = len(p.ob)
            with p.place(g=[g, wing]):
                _wing(p, _frame(f), f, side)
            trim(p, start, sign * HINGE * f)
    # The whip is separate, following the upstroke with a short delay.
    tail = p.group("guardian | whip")
    for (t, f), (b, y) in itertools.pairwise(FLAPS):
        p.rotate(t + 0.12, tail, axis, (y - f) * 3.4, b - t - 0.002, ease=1)
    with p.place(g=tail):
        _tail(p, 0)


def glint(p, blow, t):
    """Three named breaks, with lances of light from inside the seam."""
    from .shackle import mask

    aim = blow.origin
    axis = pivot(p, *aim)
    j = p.group("guardian | " + blow.target)
    e = p.group("guardian | lifted edge " + blow.target)
    response(p, blow.switch, 901, j, {28: blow.recoil[0], 29: blow.recoil[1], 10: 0.437, 30: 3, 85: 2})
    response(p, blow.switch, 1346, j, {71: axis, 68: blow.spin, 10: 0.451, 30: 3, 85: 2})
    response(p, blow.switch, 1007, e, {35: 0, 10: 0.464})
    first = len(p.ob)
    with p.place(g=[j, e]):
        mask(p, blow.target)
    assert len(p.ob) - first > 9
    p.seals_broken[blow.target] = (blow.switch, j, e, first, len(p.ob))
    flare = p.group("guardian | gold seam " + blow.target)
    p.alpha(89.56, flare, 0)
    response(p, blow.switch, 1007, flare, {35: 1, 10: 0.023})
    p.alpha(t + 0.28, flare, 0, 0.64)
    rng = Random(248 + blow.switch)
    with p.place(*aim, g=flare, z=29):
        p.glow(0, 0, 156, 139, "ff9949", 0, 0.78)
        p.glow(0, 0, 94, 25, PEARL, 1, 0.62)
        gem(p, 0, 0, 9, 16, PEARL, 2)
        for side in (-1, 1):
            g = p.group()
            response(p, blow.switch, 901, g, {28: side * 68, 29: 26.0, 10: 0.39, 30: 3, 85: 2})
            with p.place(g=g, z=2):
                for i in range(7):
                    x = side * rng.uniform(2.3, 26)
                    y = rng.uniform(-14, 23)
                    length = rng.uniform(6.7, 16.65)
                    pts = bezier(
                        (x, y),
                        (x + 2 * side, y + 2),
                        (x + length * 0.76 * side, y + 5),
                        (x + length * side, y + rng.uniform(3, 13)),
                        4,
                    )
                    taper(
                        p,
                        pts,
                        [0.21, 1.31, 2.81 if i < 4 else 1.88, 1.54, 0.11],
                        PEARL if i < 3 else HONEY,
                        4 + (i % 2),
                        hd=i > 3,
                    )


def eye(p):
    """The glow behind the lacquer changes only on the third release."""
    dark = p.group("guardian | spell")
    free = p.group("guardian | clear current")
    source = BLOWS[-1].switch
    p.alpha(82.1, free, 0)
    response(p, source, 1007, dark, {35: 0, 10: 0.132})
    response(p, source, 1007, free, {35: 1, 10: 0.19})
    with p.place(g=dark):
        p.glow(0, 14, 118, 102, "ab240f", -65, 0.74)
        for s in (-1, 1):
            p.glow(s * 32, 4, 22, 15, "ff632a", 0, 0.46)
            p.oval(s * 32, 4, 8.2, 4.2, "ffad50", 1, 13 * s)
            p.oval(s * 32, 4, 2.17, 4.56, "6e0e19", 2)
            p.dot(s * 32 - 0.94, 4.92, 1.57, "fffdeb", 3)
    with p.place(g=free):
        p.glow(0, 10, 192, 65, JADE, 1, 0.23)
        p.glow(0, 9.5, 86, 95, PEARL, 2, 0.115)
        for s in (-1, 1):
            p.glow(s * 32, 4, 23, 15, "7aeed8", 3, 0.41)
            p.oval(s * 32, 4, 2.64, 1.65, PEARL, 4)
    p.eye_groups = (dark, free)


def silhouette(p):
    from .sentinel import face

    _, _, events = simulation()
    p.boss_frames = {}
    p.seals_broken = {}
    move = p.group("guardian | current")
    scale = p.group("guardian | approach")
    roll = p.group("guardian | bank")
    keys(p, move, FOCUS)
    with p.place(*focus(ON), g=move):
        a = pivot(p)
        workspace(p, a, scale, DIVE)
        workspace(p, a, roll, ROLL)
        # Scale runs relative to the first illustrated pose.
        p.scale(ON - 0.13, scale, a, DIVE[0][1], 0.062)
        with p.place(s=PITCH, g=[scale, roll]):
            # Bank begins at zero: the first absolute value is applied here.
            p.rotate(ON - 0.1, roll, a, ROLL[0][1], 0.04)
            p.glow(0, 0, 461, 211, "050d29", -4, 0.83)
            p.shape(1888, 0, 0, 379, 166, ("071128", 0.94), -3)
            p.shape(1888, 0, 0, 261, 127, ("080d22", 0.84), -2)
            p.glow(0, 0, 327, 181, "47659c", -1, 0.18, hd=True)
            lift(p, a)
            with p.place(z=30):
                face(p)
            with p.place(z=66):
                eye(p)
            with p.place(z=72):
                for blow in BLOWS:
                    glint(p, blow, events[blow.switch])
    p.boss_axis = (move, scale, roll, a)


def hazard_pos(p, j, t):
    """Position in the X-locked space shared with the swimming animal."""
    from layout_groups import tags
    from layout_motion import translate

    q = p.builtins[j]
    x, y = q[2] - X(t), q[3]
    for g in tags(q):
        for move in p.builtins:
            if move[1] != 901 or move[51] != g:
                continue
            assert not (move.get(11) or move.get(62))
            at = X.beat(move[2])
            x += float(translate(move, at, t, 28))
            y += float(translate(move, at, t, 29))
    return x, y


def answer(p, blow):
    """The tide turns on contact. One white filament from the active body.

    Its shape is timed to the original beat, but it cannot illuminate until
    the original contact fires. The third opening is on the other lane.
    """
    import math

    m, _, events = simulation()
    beat = events[blow.switch]
    lane = int(blow.target == "heart")
    y = float(m.at(beat, lane))
    assert math.isfinite(y)
    start = 16, y
    aim = beat + 0.19
    x, v = focus(aim)
    s = curve(aim, DIVE)[0] * PITCH
    a = math.radians(-curve(aim, ROLL)[0])
    x += s * (blow.origin[0] * math.cos(a) - blow.origin[1] * math.sin(a))
    v += s * (blow.origin[0] * math.sin(a) + blow.origin[1] * math.cos(a))
    end = (x, v)
    line = bezier(start, (x * 0.42, y - 38), (x * 0.62, v + 41), end, 16)
    light = p.group("guardian | returning current " + blow.target)
    p.alpha(86.98, light, 0)
    response(p, blow.switch, 1007, light, {35: 1, 10: 0.037})
    p.alpha(beat + 0.245, light, 0, 0.435)
    with p.place(z=-116, g=light):
        taper(
            p,
            line,
            [2, 8, 10, 11, 10.5, 10, 9, 8, 10, 12, 11, 8, 9, 11, 12, 12, 3],
            ("0d7899", 0.69),
            0,
        )
        taper(p, line, [2.4, 7.35], ("05a69d", 0.7, True), 1)
        taper(p, line, [1.2, 3.7], "b2fff4", 2)
        for n in (1, -1):
            path = [(a, b + n * math.sin(i * 0.77) * 8) for i, (a, b) in enumerate(line)]
            taper(p, path, [0.7, 1.4], ("80ffe7", 0.8), 3, hd=True)
        fix = p.group()
        response(p, blow.switch, 901, fix, {28: x - start[0], 29: v - y, 10: 0.096})
        with p.place(*start, g=fix):
            p.glow(0, 0, 85, 80, JADE, 4, 0.57)
            p.glow(0, 0, 41, 39, PEARL, 4, 0.75)
            gem(p, 0, 0, 15.5, 3.61, PEARL, 5)
            gem(p, 0, 0, 4.7, 10.1, PEARL, 5)
        for i in (4, 9, 12, 15):
            x0, y0 = line[i]
            p.glow(x0, y0, 34, 33, "6adccb", 4, 0.26, hd=True)
    p.returns[blow.switch] = (lane, light, fix, start, end)
    mark = p.redeemed[blow.target]
    p.alpha(84.73, mark, 0)
    response(p, blow.switch, 1007, mark, {35: 1, 10: 0.17})


def inkjet(p, k, j):
    """A departing stroke animates along the path from the real wing
    to the existing hazard. The animal, trail and impact share coordinates."""
    c = sweep()[j]
    t = c.beat
    strike = t - 0.285
    duration = (0.585, 0.644, 0.563, 0.619)[k % 4]
    leave = strike - duration
    x, y = focus(leave)
    end = hazard_pos(p, j, strike)
    # This is pressure in the middle distance; no red or white point appears
    # out on the path ahead of the player. The creature is the only danger.
    sign = 1 if end[1] > y else -1
    bend = 1 if k % 3 == 1 else -1
    origin = (x - 36, y + 2)
    way1 = (x - 60, y + 37 * bend)
    way2 = (end[0] + 39, end[1] - 28 * sign)
    if abs(x - end[0]) < 98:
        origin = (x + 29, y - 3)
        way1 = (x + 62, y + 55 * bend)
        way2 = (end[0] + 41, end[1] + 51 * bend)
    knots = bezier(origin, way1, way2, end, 12)
    col = "ffbc6a" if k % 4 != 1 else "ffec99"
    dim = "eb531f" if k % 4 != 1 else "f28729"
    # The faint prediction brightens front to back. The wake breaks before
    # hitting the near lane, with the longest light on the reef at the end.
    cue = p.group(f"guardian | charge {j}")
    p.alpha(86.4, cue, 0)
    p.alpha(leave - 0.41, cue, 0.67, 0.387)
    p.alpha(leave + 0.023, cue, 0, 0.21)
    with p.place(*origin, z=1, g=cue):
        p.glow(0, 0, 81, 71, dim, 0, 0.68)
        for d in (-1, 1):
            pts = bezier((33 * d, 14 * d), (12 * d, 27 * d), (-22 * d, 5 * d), (0, 0), 8)
            taper(p, pts, [0.11, 0.89, 1.6, 2.26, 2.15, 1.61, 1.27, 0.88, 0.21], (col, 0.7, True), 3)
        gem(p, 0, 0, 9.4, 2.2, PEARL, 3)
    # A wide light running along a broken crescent makes the direction
    # readable even in reduced detail. No extra solid or indicator.
    segments = []
    for i in range(4):
        knot = knots[i * 3 : i * 3 + 4]
        dt = duration / 4
        at = leave + i * dt
        g = p.group()
        p.alpha(87.1, g, 0)
        p.alpha(at - 0.025, g, 0.91, dt)
        p.alpha(at + dt + 0.03, g, 0, 0.345)
        with p.place(g=g, z=3):
            taper(p, knot, [9.4, 7.1] if i < 2 else [7.1, 4.6], ("9c3b22", 0.61), 0)
            taper(p, knot, [6.41, 4.4] if i < 2 else [4.4, 2.66], (dim, 0.69, True), 0)
            taper(p, knot, [3.34, 1.44], (col, 0.88), 1)
            taper(p, knot, [1.64, 1.03], (PEARL, 0.83, True), 2, hd=True)
            taper(
                p,
                [(a + 3, b + 8 * (1 - i * 0.17) * bend) for a, b in knot],
                [1.37, 0.47],
                (col, 0.6),
                2,
                hd=True,
            )
        segments.append(g)
    bolt = p.group("guardian | traveling tide " + str(j))
    p.alpha(87.21, bolt, 0)
    p.alpha(leave - 0.095, bolt, 1, 0.11)
    p.alpha(strike + 0.03, bolt, 0, 0.17)
    for i, (a, b) in enumerate(itertools.pairwise(knots[::2])):
        p.move(leave + duration * i / 6, bolt, b[0] - a[0], b[1] - a[1], duration / 6 - 0.001)
    with p.place(*origin, z=7, g=bolt):
        p.glow(0, 0, 72, 72, dim, 0, 0.67)
        p.glow(0, 0, 28, 28, PEARL, 1, 0.61, hd=True)
        gem(p, 0, 0, 15.1, 4.4, PEARL, 3)
        gem(p, 0, 0, 3.1, 10.8, col, 4, hd=True)
    # Illuminate the existing silhouette, tracking all the way through the
    # hit and onto its way out of frame.
    g = p.group("guardian | undertow " + str(j))
    p.alpha(86.53, g, 0)
    p.alpha(strike - 0.14, g, 0.76, 0.131)
    p.alpha(strike + 0.02, g, 0, 0.46)
    p.move(strike - 0.19, g, X(strike - 0.19) - X(strike + 0.535), 0, 0.725)
    rim = hazard_pos(p, j, strike - 0.19)
    with p.place(*rim, g=g, z=10):
        r = c.radius
        p.glow(0, 0, 5.26 * r, 4.5 * r, dim, 1, 0.54)
        for side in (-1, 1):
            pts = bezier(
                (r * 0.61, r * side * 0.92),
                (-r * 0.8, r * 1.38 * side),
                (-r * 2, side * r * 1.21),
                (-r * 2.59, side * r * 0.58),
                7,
            )
            taper(p, pts, [5.18, 0.2], (col, 0.91, True), 3)
            gem(p, -r * 1.32, side * 1.7 * r, 8.1, 1.47, col, 4, -17 * side, hd=True)
    p.attacks[j] = (leave, strike, origin, end, bolt, g, segments)


def currents(p):
    """Water from the two sides meets at the guardian and narrows on the hit."""
    # Uneven tapered trails and large negative spaces keep the rapid
    # changes legible against the saturated blue of the deep ocean.
    with p.place(z=-285):
        p.rect(0, 123, 1470, 1060, ("03162a", 0.31))
        p.shape(1888, 162, 167, 859, 557, ("020e26", 0.84), 1)
        p.glow(117, 88, 691, 234, "006e80", 2, 0.26, hd=True)
    for i, (b, sy, d) in enumerate(
        ((94.6, 1, 3.94), (98.82, -1, 4.74), (102.77, 1, 4.08), (106.22, -1, 4.54), (109.78, 1, 4.12))
    ):
        group = p.group()
        p.alpha(88.6, group, 0)
        p.alpha(b, group, 0.7, d * 0.36)
        p.alpha(b + d * 0.61, group, 0, d * 0.38)
        p.move(b, group, -158, sy * 28, d)
        with p.place(31, 147, g=group, z=-264), mirrored(p, vertical=sy < 0):
            for k in range(3):
                pts = bezier(
                    (-415, 13 + k * 18), (-218, 266 + k * 5), (12, 177 - k * 18), (186, 63 - k * 7), 21
                )
                taper(
                    p,
                    pts,
                    [8 if not k else 3, 0.21],
                    ("198394" if i < 3 else "c46c4a", 0.24, True),
                    1 + k,
                    hd=k > 0,
                )
    for k, j in enumerate(VOLLEYS):
        with p.place(z=-143):
            inkjet(p, k, j)


def challenge(p):
    p.attacks = {}
    p.returns = {}
    p.boss_reactions = {}
    group = p.group("guardian | trial")
    lock = p.group("guardian | passage")
    p.trial = (group, lock)
    p.move(ON, lock, 0, 0, OFF - ON + 0.5, lock=True)
    p.alpha(81.667, group, 0)
    ramp(p, group, ON, 95.81, 0, 1)
    ramp(p, group, 112.22, OFF, 1, 0)
    p.trial_start = len(p.ob)
    with p.place(X(ON), 0, g=[group, lock], layer=48):
        currents(p)
        for blow in BLOWS:
            answer(p, blow)
        with p.place(z=-257):
            silhouette(p)
    p.trial_last = len(p.ob)
