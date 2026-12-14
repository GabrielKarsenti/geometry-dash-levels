"""The same moving water reaches forward at the two kinds of passage.

Only at a lock does the ink follow a lane. In flight the dimmer wash
floats on the tide underneath the hazards and makes no lane predictions.
"""

import itertools
from dataclasses import dataclass
from math import cos, pi, sin

from layout import X
from vectors import bezier, mirrored

from .atelier import pivot, taper
from .dissolve import ramp
from .maki import curl


@dataclass(frozen=True)
class Sweep:
    label: str
    start: float
    full: float
    release: float
    stop: float
    top: float
    foot: float
    strength: float
    warm: bool


# top and foot are the permitted nearest levels of the two wave tips.
SURGES = (
    Sweep("ferry | rising", 9.36, 10.88, 11.82, 13.6, 225, 22, 0.50, False),
    Sweep("dive | rising", 38.28, 40.39, 45.94, 48.74, 214, -19, 0.48, False),
    Sweep("pearl | rising", 130.29, 132.48, 135.56, 137.64, 259, -11, 0.53, False),
    Sweep("sunset | rising", 175.07, 177.09, 182.86, 185.58, 271, -31, 0.57, True),
)


def glide(p, g, poses):
    for (a, x, y), (b, u, v) in itertools.pairwise(poses):
        assert b - a > 0.11
        p.move(a, g, u - x, v - y, b - a - 0.008, ease=1)


def ink_band(p, warm, flight, side):
    """Do not cross the player layer when painting the deepest edge."""
    index = len(p.ob)
    with mirrored(p, vertical=side < 0, horizontal=side < 0):
        curl(p, warm, int(flight))
        # The underside runs into sea mist. A second pale strand catches
        # the lamp once when the nearest knuckle crosses the lock.
        reach = 97 if flight else 117
        for i in (0, 1):
            points = bezier(
                (-211, 14 + 6 * i), (-21, 8 + 7 * i), (-58, reach - 9 * i), (23, reach - 8 * i), 13
            )
            taper(
                p,
                points,
                [0.16, 1.5 if i else 2.25],
                ("e48f65" if warm else "55c5c2", 0.32 if i else 0.48),
                19 + i,
                hd=bool(i),
            )
        water = "100b20" if warm else "050b20"
        p.shape(1888, 0, -18, 698, 191, (water, 0.92), -1)
        # These long brush hairs move with the wave, away from the player.
        contour = "7e493d" if warm else "1f596e"
        taper(
            p,
            bezier((-189, 4), (-42, -16), (-66, -82), (89, -34), 14),
            [0.18, 0.9, 1.2, 1.7, 2.7, 3.9, 5.2, 5.8, 5.4, 4.9, 3.7, 2.65, 1.17, 0.69, 0.18],
            (contour, 0.46),
            4,
            hd=True,
        )
        taper(
            p,
            bezier((-175, -2), (-88, -14), (-29, -117), (61, -55), 15),
            [0.2, 1, 1.2, 2.2, 2.8, 4.3, 6.1, 7.4, 8.1, 8.4, 8.1, 6.1, 4.3, 2.8, 1, 0.13],
            (water, 0.66),
            0,
        )
    # Maintain order when collapsing the engraving between the action markers
    # and the wash. The painter's curvature stays the same in reduced detail.
    for q in p.ob[index:]:
        assert q[24] == 1
        if flight:
            q[25] = -97 + round((q[25] + 50) * 0.63)
        else:
            q[25] = -12 + round((q[25] + 50) * 0.28)
        assert -100 <= q[25] < 0
    return index, len(p.ob)


def eddy(p, warm):
    """A pair of asymmetrical brush arcs. Even the inside tip stays well
    outside the clear area. There is deliberately no closed ring or border.
    """
    ink = "160d22" if warm else "040d20"
    edge = "ac5b39" if warm else "267d81"
    reflected = "ffca67" if warm else "b1fff4"
    for k in (0, 1):
        pts = []
        depths = []
        for j in range(22):
            t = j / 21
            a = -0.29 + k * pi + t * (2.54 if k == 0 else 2.23)
            r = 241 - (156 if not k else 149) * (1 - (1 - t) ** 1.55)
            pts.append((r * cos(a), r * sin(a)))
            depths.append(1.11 + sin(t * pi) ** 1.53 * 32.76)
        taper(p, pts, depths, (ink, 0.76), 0)
        # Shoals and their highlights stay on different cuts of the brush.
        for width, col, z, lo, hi, scale in (
            (2.74, (edge, 0.69), 1, 5, 19, 1.01),
            (1.45, (reflected, 0.54), 2, 13, 20, 0.979),
            (0.74, (edge, 0.71), 1, 8, 18, 1.15),
        ):
            taper(
                p,
                [(x * scale, y * scale) for x, y in pts[lo:hi]],
                [0.09 + width * sin(pi * j / (hi - lo - 1)) for j in range(hi - lo)],
                col,
                z,
                hd=z == 2,
            )


def chamber(p, box, warm):
    # Follow the *spent* choice, never the preview card or the answer.
    start = box.start - 0.18
    stop = box.end + 1.2
    fadeout = box.notes[-1].b + 0.16
    layer = p.group(box.name + " | breaking ink")
    height = p.labels[box.name + " | lantern height"]
    p.move(start, layer, 0, 0, stop - start, lock=True)
    p.alpha(start - 10, layer, 0)
    ramp(p, layer, start, start + 0.61, 0, 0.86)
    ramp(p, layer, fadeout, box.end + 0.69, 0.86, 0)
    x = X(start) + (32 if warm else 23)
    y = box.lanes[0] + 32
    extents = []
    with p.place(x, y, g=[layer, height], layer=41, z=-50):
        for u in (-1, 1):
            flow = p.group(box.name + f" | ink {u}")
            # Curl towards one shoulder. Slide past slowly, then recoil.
            drift = 1 if warm else -1
            a = -u * 61
            poses = [
                (start, a - 63 * drift, -u * 262),
                (start + 0.74, a - 31 * drift, -u * 197),
                (start + 1.86, a - 6 * drift, -u * 181),
                (fadeout - 0.34, a + 39 * drift, -u * 187),
                (fadeout + 0.83, a + 74 * drift, -u * 281),
            ]
            glide(p, flow, poses)
            with p.place(poses[0][1], poses[0][2], s=1.079, g=flow):
                extents.append((flow, *ink_band(p, warm, False, u)))
        axis = pivot(p)
        turn = p.group(box.name + " | turning current")
        sense = 1 if warm else -1
        p.rotate(start, turn, axis, 57 * sense, 0.82, ease=3)
        p.rotate(start + 0.84, turn, axis, 92 * sense, fadeout - start - 0.87, ease=1)
        p.rotate(fadeout, turn, axis, 76 * sense, 1.1, ease=1)
        with p.place(z=40, g=turn):
            j = len(p.ob)
            eddy(p, warm)
            extents.append((turn, j, len(p.ob)))
    p.curls[box.name] = (layer, height, extents)


def flying(p, scene):
    s = scene
    group = p.group(s.label)
    p.move(s.start, group, 0, 0, s.stop - s.start, lock=True)
    p.alpha(max(0.002, s.start - 10), group, 0)
    ramp(p, group, s.start, s.full, 0, s.strength)
    ramp(p, group, s.release, s.stop, s.strength, 0)
    extents = []
    with p.place(X(s.start) + 81, 0, layer=42, g=group, z=-50):
        for side in (-1, 1):
            band = p.group(s.label + str(side))
            # Pull the image up several beats into the climb. Let it settle
            # before the next altitude change instead of following every tap.
            high = side < 0
            shoulder = 120 if high else -101
            level = s.top + 124 if high else s.foot - 124
            poses = [
                (s.start, shoulder + side * 153, level - side * 121),
                (s.full, shoulder + side * 44, level),
            ]
            if s.label == "dive | rising":
                poses.extend(
                    [(42.63, shoulder + side * 19, level + 68), (44.46, shoulder, level + 103)]
                )
                level += 100
            elif s.label == "sunset | rising":
                poses.extend(
                    [
                        (178.53, -48 if high else -2, level + (21 if high else 62)),
                        (180.57, 50 if high else 105, level + (17 if high else -8)),
                        (182.2, 144 if high else 163, level + (32 if high else 85)),
                    ]
                )
                level += 38 if high else 66
                shoulder = 184 if high else 155
            elif s.label == "pearl | rising":
                poses.append((133.99, shoulder + 6, level + (22 if high else 58)))
                level += 18 if high else 35
            poses.extend(
                [
                    (s.release, shoulder + side * 23, level),
                    (s.stop, shoulder - side * 94, level - side * 145),
                ]
            )
            glide(p, band, poses)
            with p.place(poses[0][1], poses[0][2], s=1.258, g=band):
                extents.append((band, *ink_band(p, s.warm, True, side)))
            # Penumbra on the side of the swell that is facing the water.
            with p.place(poses[0][1], poses[0][2], g=band, z=-48):
                p.shape(1888, -side * 58, side * 23, 865, 351, ("170e24" if s.warm else "040a22", 0.84))
                p.glow(
                    28,
                    side * 58,
                    336,
                    136,
                    "f78c48" if s.warm else "399eb7",
                    1,
                    0.14,
                    12 * side,
                    hd=True,
                )
    p.curls[s.label] = (group, None, extents)


def undertow(p):
    p.curls = {}
    for j, box in enumerate(p.route.musicboxes):
        chamber(p, box, bool(j))
    for scene in SURGES:
        flying(p, scene)
