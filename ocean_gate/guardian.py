"""Unbind the keeper. The same manta later catches the last ship.

Three real events in the level break three separate pieces. The score
controls the manta's swimming, gaze and attacks. The three existing orb commands
are the only events capable of releasing the visor.
"""

import itertools
from dataclasses import dataclass
from random import Random

from layout import X
from vectors import bezier, gem, mirrored

from . import hunting, undertow_attack
from .atelier import pivot, simulation, taper
from .dissolve import ramp
from .homecoming import keys
from .pursuit import BANK, BEATS, DEPTH, SCORE, TURNS
from .shoals import plan as island_plan

ON = 93.7
OFF = 162.62
PITCH = 1.19


# The two eyes and the crest are kept clear at all three releases.
# Sample a continuous bend between measured safe pockets. Short linear
# moves preserve velocity at the joins, including through the high breach.
# Offsets between the original paired keyframes at each throw. Leave the
# brackets at both sides of every release untouched, including their easing.
# Rise with the jump orb, then fold beneath the swinging lamp in one dive.
SWELL = {
    97.5625: 12,
    97.75: 13,
    97.9375: 12,
    98.125: 9,
    98.3125: 5,
    98.50: 2,
    101.5: -42,
    101.6875: -39,
    117.8125: -12,
    118: -20,
    118.1875: -33,
    118.375: -39,
    118.5625: -29,
    127.9375: 10,
    128.125: 22,
    128.3125: 26,
    128.5: 16,
    136: 9,
    136.1875: 17,
    136.375: 23,
    136.5625: 21,
    136.75: 12,
    137.125: 6,
    137.3125: 15,
    137.5: 15,
    137.6875: 10,
    137.875: 4,
    138.0625: 1,
    139: -5,
    139.1875: -12,
    139.375: -11,
    139.5625: -4,
    141.25: -6,
    141.4375: -16,
    141.625: -26,
    141.8125: -34,
    142: -31,
    145.75: 6,
    145.9375: 21,
    146.125: 38,
    146.3125: 53,
    146.5: 51,
    146.6875: 28,
}


def passage(points):
    import numpy as np
    from scipy.interpolate import CubicSpline

    times, x, y = zip(*points, strict=True)
    spine = CubicSpline(times, np.column_stack([x, y]), bc_type="natural")
    t = [ON, *np.arange(94.0, OFF, 0.1875), OFF]
    return tuple(
        (
            float(b),
            round(float(u)),
            round(float(v)) + SWELL.get(float(b), 0),
            int(b in (101.5, 101.875)),
        )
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
        *TURNS,
    )
)
DIVE = (
    (ON, 0.47),
    (95.69, 0.89),
    (96.28, 1.23),
    (97.01, 1.04),
    (97.67, 1.21),
    (98.31, 0.90),
    (99.08, 1.18),
    (99.85, 0.96),
    (100.48, 1.29),
    (101.23, 1.05),
    (102.11, 1.26),
    (102.88, 0.945),
    (103.71, 1.23),
    (104.89, 1.08),
    (105.7, 1.22),
    (106.58, 0.87),
    (107.24, 1.19),
    (108.05, 0.96),
    (108.81, 1.09),
    (109.47, 1.26),
    (110.51, 0.975),
    (111.64, 1.12),
    *DEPTH,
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
    *BANK,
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
    *BEATS,
)


@dataclass(frozen=True)
class Blow:
    target: str
    switch: int
    origin: tuple[float, float]
    recoil: tuple[float, float]
    spin: float


# Keep IDs attached to the original event, independent of deck repacking.
def event_key(source):
    return island_plan().lookup[source]


BLOWS = (
    Blow("left", event_key(1206), (-25, 5), (-99, 61), -102),
    Blow("right", event_key(1215), (25, 5), (122, 62), 127),
    Blow("heart", event_key(1230), (0, 12), (128, -47), -148),
)
# The darting hazards actually present at the crossing, in reading order.
SOURCE_VOLLEYS = tuple(
    map(
        event_key,
        (
            1537,
            1539,
            1541,
            1547,
            1549,
            1552,
            1554,
            1556,
            1559,
            1561,
            1563,
            1567,
            1569,
            *(a[0] for a in SCORE),
        ),
    )
)
# The last shot clears the camera before the speed arrows. Resume only
# when both trails have become the spider again. Stable slots include
# the pre-wave and post-wave throws whose tells used to overlap its ends.
QUIET = frozenset((1599, 1602, 1609, 1618, 1622))
VOLLEYS = tuple(v for v in SOURCE_VOLLEYS if v not in QUIET)
assert len(SOURCE_VOLLEYS) == 42 and len(VOLLEYS) == 37

HONEY = "ffdc8b"
PEARL = "fff6ce"
JADE = "6bf3e6"
INDIGO = "060f29"


def response(p, move, oid, g, data):
    """Only the three existing counterattacks illuminate the manta's mask."""
    from .drift import MASK

    assert move in p.mask_switches and oid in (901, 1007, 1346) and g > p.original_groups
    props = {20: 79, 36: 1, 51: g, **data, 62: 1, 57: str(p.mask_switches[move])}
    p.boss_reactions[len(p.ob)] = move
    p.obj(oid, X(MASK[move]), 930, props)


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
            with p.place(g=[g, wing, p.fin_stroke[sign]]):
                _wing(p, _frame(f), f, side)
            trim(p, start, sign * HINGE * f)
    # The whip is separate, following the upstroke with a short delay.
    tail = p.group("guardian | whip")
    for (t, f), (b, y) in itertools.pairwise(FLAPS):
        p.rotate(t + 0.12, tail, axis, (y - f) * 3.4, b - t - 0.002, ease=1)
    with p.place(g=[tail, p.scull]):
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
        p.glow(0, 0, 156, 139, "ff9949", 0, 0.57)
        p.glow(0, 0, 94, 25, PEARL, 1, 0.39)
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
    with p.place(*focus(ON), g=[move, p.drive]):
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
            hunting.hinges(p, a)
            lift(p, a)
            with p.place(z=30):
                face(p)
            with p.place(z=66):
                eye(p)
                undertow_attack.draw_charge(p)
            with p.place(z=72):
                for blow in BLOWS:
                    glint(p, blow, events[blow.switch])
            with p.place(z=86):
                hunting.pressure(p)
    p.boss_axis = (move, scale, roll, a)


def answer(p, blow):
    """The tide turns on contact. One white filament from the active body.

    Its shape is timed to the original beat, but it cannot illuminate until
    the original contact fires. The final hit comes from the solo route above the last shelf.
    """
    import math

    m, _, events = simulation()
    beat = events[blow.switch]
    lane = 0
    y = float(m.at(beat, lane))
    assert math.isfinite(y)
    start = 16, y
    aim = beat + 0.19
    x, v = focus(aim)
    ux, uy = hunting.translation(p, aim)
    x += ux
    v += uy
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


def currents(p):
    """Water from the two sides meets at the guardian and narrows on the hit."""
    # Uneven tapered trails and large negative spaces keep the rapid
    # changes legible against the saturated blue of the deep ocean.
    with p.place(z=-285):
        p.rect(0, 123, 1470, 1060, ("100d20", 0.075))
        p.shape(1888, 162, 167, 491, 231, ("080b21", 0.32), 1)
        p.glow(117, 88, 691, 234, "006e80", 2, 0.11, hd=True)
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
    with p.place(z=-143):
        undertow_attack.sequence(p)


def challenge(p):
    p.attacks = {}
    p.returns = {}
    p.boss_reactions = {}
    p.mask_switches = {}
    for move, template in p.mask_events.items():
        signal = p.group(f"guardian | answer {move}")
        p.mask_switches[move] = signal
        p.ob.append({**template, 51: signal})
    group = p.group("guardian | trial")
    lock = p.group("guardian | passage")
    p.trial = (group, lock)
    p.move(ON, lock, 0, 0, OFF - ON + 0.5, lock=True)
    p.alpha(81.667, group, 0)
    ramp(p, group, ON, 95.81, 0, 1)
    # Let the guardian dive away before the current splits. Return
    # over clear water, ahead of the next windup after spider mode.
    ramp(p, group, 142.92, 144.23, 1, 0)
    ramp(p, group, 152.235, 153.286, 0, 1)
    # The guardian stays below the water after the last strike.
    ramp(p, group, 159.53, 159.94, 1, 0)
    p.trial_start = len(p.ob)
    with p.place(X(ON), 0, g=[group, lock], layer=48):
        hunting.drive(p)
        currents(p)
        for blow in BLOWS:
            answer(p, blow)
        with p.place(z=-257):
            silhouette(p)
        from .undertide import return_light

        return_light(p)
    p.trial_last = len(p.ob)
