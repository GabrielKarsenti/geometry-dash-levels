"""Song clock and movement test sequences."""

import bisect
import itertools
import math
from pathlib import Path

from canvas import SPEED, T


class Clock:
    def __init__(self, changes):
        self.changes = changes
        self.beats = [b for b, v in changes]
        self.at = [0.0]
        for (b, v), (e, _) in itertools.pairwise(changes):
            self.at.append(self.at[-1] + (e - b) * T * SPEED[v])

    def speed(self, b):
        return self.changes[max(0, bisect.bisect_right(self.beats, b) - 1)][1]

    def __call__(self, b):
        i = max(0, bisect.bisect_right(self.beats, b) - 1)
        t, v = self.changes[i]
        return self.at[i] + (b - t) * T * SPEED[v]

    def beat(self, x):
        i = max(0, bisect.bisect_right(self.at, x) - 1)
        t, v = self.changes[i]
        return t + (x - self.at[i]) / (T * SPEED[v])

    def gates(self, p, heights=None):
        heights = heights or {}
        for b, v in self.changes[1:]:
            y = heights.get(b, 50)
            p.obj((201, 200, 202, 203, 1334)[v], self(b) + 19, y, {13: 1, 20: 0, 64: 1, 67: 1})


def plan(name, touches, stop, base=0, lead=0.018, action="retry", post=True, extra=None):
    events = []
    if action in ["retry", "start", "editor"]:
        x, y = {"retry": (656, 326), "start": (406, 319), "editor": (0, 0)}[action]
        for a, e in [(-0.10, "move"), (-0.05, "press"), (0, "release")]:
            events.append((a, f"{e} {x} {y}"))
    elif action == "key":
        events.append((0, "restart"))
    elif action != "none":
        raise ValueError(action)
    for b, n in touches:
        if b < base or b >= stop:
            continue
        d = lead + (b - base) * T
        events.extend([(d, "down"), (d + n * T, "up")])
    if extra:
        events += extra
    end = lead + (stop - base) * T
    if post:
        events.append((end, "esc"))
    events.sort()
    assert all(v[0] != w[0] for v, w in itertools.pairwise(events))
    Path(f"checks/{name}.plan").write_text("".join(f"{t:.6f} {event}\n" for t, event in events))
    print("test length", math.ceil((end + 0.42) * 10) * 0.1)
