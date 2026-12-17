"""Synchronize real moving hits with the manta's cephalic fins.

No new damage points. The forward edge coasts on its original X and the
release follows the rolled and scaled head. The full silhouette has settled
before the front of either player's box can arrive.
"""

from dataclasses import dataclass
from math import hypot

from canvas import T
from layout import X
from layout_groups import tags
from vectors import rot

from .pursuit import SCORE


@dataclass(frozen=True)
class Cast:
    index: int
    actor: int
    origin: tuple
    socket: tuple
    launch: float
    impact: float
    crossing: float
    height: float
    kind: str
    radius: float
    ease: int

    def pos(self, t):
        from board import ease

        u = ease((t - self.launch) / (self.impact - self.launch), self.ease)
        return X(self.crossing) - X(t), self.origin[1] + (self.height - self.origin[1]) * u


# The current from a fin, the bite under the jaw, the upstroke from the
# far wing. Each launch is attached to a local point on the boss.
PORTS = (
    (42, 17),
    (31, -7),
    (41, 6),
    (39, 5),
    (32, -7),
    (55, 6),
    (-33, 2),
    (41, 4),
    (0, -13),
    (19, -9),
    (-34, 5),
    (0, -13),
    (-43, 4),
    *(a[1] for a in SCORE),
)
TYPES = (
    "fin",
    "jaw",
    "fin",
    "plunge",
    "jaw",
    "fin",
    "rise",
    "rise",
    "plunge",
    "jaw",
    "fin",
    "rise",
    "plunge",
    *(a[2] for a in SCORE),
)


def socket(t, port):
    from .guardian import DIVE, PITCH, ROLL, curve, focus

    x, y = focus(t)
    a = curve(t, ROLL)[0]
    s = curve(t, DIVE)[0] * PITCH
    u, v = rot(*port, -a)
    return x + s * u, y + s * v


def arm(rows, *, resocket=None):
    """Input can be diagnostic, compact or directly serialized in GD."""
    from .guardian import SOURCE_VOLLEYS

    result = {}
    for j, port, kind in zip(SOURCE_VOLLEYS, PORTS, TYPES, strict=True):
        if resocket is not None:
            if j not in resocket:
                continue
            port = resocket[j]
        q = rows[j]
        assert q[1] in (1707, 742)
        ((k, d),) = [(k, u) for k, u in enumerate(rows) if u[1] == 901 and u[51] in tags(q)]
        assert [i for i, o in enumerate(rows) if d[51] in tags(o)] == [j]
        assert not d[28] and not d.get(11) and not d.get(62)
        beat = X.beat(round(q[2], 3))
        height = q[3] + d[29]
        r = q[32] * 13.5
        # X is strictly decreasing relative to the camera. Use the
        # intersection with an actual fin root instead of a timed fade.
        a, b = beat - 1.76, beat
        for _ in range(40):
            t = (a + b) * 0.5
            if X(beat) - X(t) > socket(t, port)[0]:
                a = t
            else:
                b = t
        launch = X.beat(round(X((a + b) * 0.5), 3))
        x, y = socket(launch, port)
        y = height - round(height - y)
        assert x > 98 and hypot(x - (X(beat) - X(launch)), y - socket(launch, port)[1]) < 0.52, (
            j,
            beat,
            launch,
            x,
            y,
        )
        impact = X.beat(X(beat) - (max(1.5 * r + 15 + 29, 77)))
        arc = round((impact - launch) * T, 5)
        assert arc > 0.046, (j, x, y, arc)
        # Integer deltas keep the stopping position exact on Mac.
        easing = 2 if kind in ("plunge", "rise") else 1 if kind == "fin" else 0
        result[j] = Cast(j, k, (x, y), port, launch, launch + arc / T, beat, height, kind, r, easing)
        assert abs(d[29] + q[3] - height) < 0.001
        q[3] = y
        d[2] = round(X(launch), 3)
        d[10] = arc
        d[29] = round(height - y)
        d[30] = easing
        assert d[29] and abs(d[29] + q[3] - height) < 0.001
    return result
