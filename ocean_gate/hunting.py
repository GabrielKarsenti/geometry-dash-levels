"""Each attack begins with a loaded downstroke, followed by a recoil.

Move the guardian's own pivot with its body. Keep the centre of the jaw
and the leading fin exactly on the chosen release marks. Each stroke
returns to neutral before the next one's windup, even in the rapid pair.
"""

from dataclasses import dataclass
from itertools import pairwise
from math import dist

from board import ease, world


@dataclass(frozen=True)
class Stroke:
    index: int
    launch: float
    before: float
    after: float
    pull: float
    pitch: float
    kick: float
    lean: int

    @property
    def stretch(self):
        return self.launch - min(0.175, self.before * 0.465)

    @property
    def follow(self):
        return self.launch + min(0.143, self.after * 0.51)

    def spine(self):
        # Change the amount of compression for a bite, a dive and a fin throw.
        return [
            (self.launch - self.before, 0, 0, 0),
            (self.stretch, self.pull, -self.pitch, 1),
            (self.launch, 0, 0, 2),
            (self.follow, -round(self.pull * 0.55), round(self.pitch * 0.56), 3),
            (self.launch + self.after, 0, 0, 1),
        ]

    def fins(self, side):
        power = self.kick * (0.82 if side != self.lean else 1)
        return [
            (self.launch - self.before, 0, 0),
            (self.stretch, -side * power * 0.31, 1),
            (self.launch, side * power, 1),
            (self.launch + self.after * 0.78, 0, 1),
        ]

    def tail(self):
        return [
            (self.launch - 0.035, 0, 0),
            (self.follow + 0.027, self.lean * 7, 1),
            (self.launch + self.after, 0, 1),
        ]


def choreography(p):
    actors = sorted(p.volley.values(), key=lambda a: a.launch)
    dates = [-1, *[a.launch for a in actors], 200]
    strokes = []
    for i, cast in enumerate(actors, 1):
        b = cast.launch
        pre = min(0.465, (b - dates[i - 1]) * 0.49)
        post = min(0.448, (dates[i + 1] - b) * 0.46)
        pull, dy, power = {
            "rise": (21, 10, 12),
            "plunge": (29, -12, 14),
            "jaw": (23, -6, 7),
            "fin": (18, -7, 11),
        }[cast.kind]
        strokes.append(
            Stroke(cast.index, b, pre, post, pull, dy, power, 1 if cast.socket[0] > 0 else -1)
        )
    return strokes


def drive(p):
    from .homecoming import keys

    p.strokes = choreography(p)
    p.drive = p.group("guardian | pounce")
    p.fin_stroke = {s: p.group("guardian | downstroke " + str(s)) for s in (-1, 1)}
    p.scull = p.group("guardian | counterturn")
    for stroke in p.strokes:
        keys(p, p.drive, stroke.spine())


def hinges(p, axis):
    def rotate(g, frames):
        for (b, a, _), (e, v, curve) in pairwise(frames):
            assert e - b > 0.024
            p.rotate(b, g, axis, v - a, e - b - 0.002, ease=curve)

    for stroke in p.strokes:
        rotate(p.scull, stroke.tail())
        for sign, fin in p.fin_stroke.items():
            rotate(fin, stroke.fins(sign))


def translation(p, beat):
    for s in p.strokes:
        for (b, x, y, _), (t, u, v, k) in pairwise(s.spine()):
            if b <= beat < t:
                pct = ease((beat - b) / (t - b - 0.002), k)
                return (x + pct * (u - x), y + pct * (v - y))
    return 0, 0


def check(p):
    from layout import X
    from layout_groups import tags
    from vectors import rot

    from .guardian import DIVE, PITCH, ROLL, curve, focus

    # Check the actual face transform, including the moving common pivot
    # and the scaled, banked charge mounted on it.
    pivot = p.boss_axis[-1]
    face, _, _ = p.boss_axis[:3]
    base = next(q for q in p.ob[p.trial_start : p.trial_last] if pivot in tags(q))
    assert p.drive in tags(base) and face in tags(base)
    for k in (*p.fin_stroke.values(), p.scull):
        assert any(
            k in tags(q) and p.drive in tags(q) and not q.get(103)
            for q in p.ob[p.trial_start : p.trial_last]
        )
    lengths = []
    origins = []
    for stroke in p.strokes:
        actor = p.volley[stroke.index]
        for t, x, y, _ in stroke.spine():
            groups = world(p, t)[1]
            assert dist((x, y), groups[p.drive][:2]) < 0.003
        _, g, wheels, _ = world(p, stroke.launch)
        assert g[p.expressions[actor.kind]][2] > 0.959
        for side, fin in p.fin_stroke.items():
            angle = sum(rot for _, rot, _ in wheels[fin])
            assert abs(angle + stroke.fins(side)[2][1]) < 0.002
        loc = [base[j + 2] + sum(g[t][j] for t in tags(base)) for j in (0, 1)]
        loc[0] -= X(stroke.launch)
        assert dist(loc, focus(stroke.launch)) < 0.055, (loc, focus(stroke.launch))
        brow = p.draw_charges[stroke.index]
        assert any(
            {brow, p.drive, p.boss_axis[1], p.boss_axis[2]} <= set(tags(q))
            for q in p.ob[p.trial_start : p.trial_last]
        )
        bank = sum(a for _, a, _ in wheels[p.boss_axis[2]])
        scale = PITCH
        for _, _, sz in wheels[p.boss_axis[1]]:
            scale *= sz
        assert abs(scale - curve(stroke.launch, DIVE)[0] * PITCH) < 0.003
        assert abs(bank + curve(stroke.launch, ROLL)[0]) < 0.006
        x, y = rot(*actor.socket, bank)
        origin = loc[0] + scale * x, loc[1] + scale * y
        origins.append(dist(origin, actor.origin))
        lengths.append(stroke.pull + round(stroke.pull * 0.55))
    assert max(origins) < 0.56
    assert all(world(p, 110.49)[1][v][2] == 0 for v in p.expressions.values())
    return {
        "body_lunges": len(p.strokes),
        "releases_checked_against_head": len(origins),
        "max_socket_distance": round(max(origins), 4),
        "lunge_span": [min(lengths), max(lengths)],
    }


def pressure(p):
    """Anticipation in the mask. The mouth opens with the long attacks.
    Thin bright gill rakes appear only as the throat builds pressure.
    All of this relaxes before the player can unbind the final plate.
    """
    from vectors import gem

    from .atelier import path, poly
    from .undertow_attack import light

    groups = {}
    for label in ("jaw", "plunge", "rise", "fin"):
        start = p.group("guardian | breathe " + label)
        p.alpha(85.24, start, 0)
        groups[label] = start
        stroke = next(a for a in p.volley.values() if a.kind == label)
        warm, pale, mid = light(stroke)
        with p.place(g=start, z=1):
            if label != "fin":
                drop = {"plunge": 10, "rise": 8, "jaw": 6}[label]
                # Broaden the natural upper lip to a hooked grimace.
                rim = [
                    (-26, -9),
                    (-16, -10),
                    (-6, -11.7),
                    (0, -12.5),
                    (12, -10.7),
                    (24, -9.2),
                    (20, -15),
                    (8, -17 - drop),
                    (0, -19 - drop),
                    (-14, -16 - drop * 0.66),
                    (-22, -13.7),
                ]
                poly(p, rim, "070d29", 1)
                path(p, rim[5:] + rim[:1], 1.16, "ffeaba", 2)
                poly(
                    p,
                    [
                        (-20, -12),
                        (-2, -13.5),
                        (17, -12),
                        (8, -16 - drop),
                        (-2, -16 - drop),
                        (-11, -14 - drop * 0.6),
                    ],
                    mid,
                    2,
                )
                poly(
                    p,
                    [
                        (-14, -13),
                        (11, -13.2),
                        (6, -16 - drop),
                        (-4, -17 - drop),
                        (-8, -16 - drop * 0.55),
                    ],
                    warm,
                    3,
                )
                gem(p, -2, -15 - drop * 0.63, 19, drop * 0.83, pale, 4, 3)
                for k in (-1, 1):
                    for i in range(3):
                        xx = k * (10 + 3.4 * i)
                        p.line(
                            xx, -11.2 + 0.18 * i, xx - k * 2, -16.1 + 0.95 * i, 1.05, pale, 5, hd=i > 1
                        )
                    poly(p, [(21 * k, -10), (16 * k, -10.6), (14 * k, -17.2)], "ffedbe", 6)
            for sign in (-1, 1):
                # The bright blade above the eye sweeps up toward the horns.
                path(p, [(20 * sign, 9.7), (34 * sign, 15), (43 * sign, 24)], 1.7, warm, 3)
                poly(
                    p,
                    [(22 * sign, 9.1), (34 * sign, 14.6), (40 * sign, 22.5), (32 * sign, 13.3)],
                    pale,
                    5,
                )
                if label == "fin":
                    for h in range(3):
                        p.line(
                            sign * (37 - h * 3), -5.7 - h, sign * (47 - h * 2), -2.8 - h, 1.15, pale, 3
                        )
    for s in p.strokes:
        cast = p.volley[s.index]
        g = groups[cast.kind]
        p.alpha(s.stretch - 0.104, g, 1, 0.133)
        p.alpha(s.launch + 0.047, g, 0, min(0.201, s.after - 0.056))
    p.expressions = groups
