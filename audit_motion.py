"""Offline design model. Uses our measured flight curves, published GD Docs and a 240 Hz solid sweep.
No input is sent anywhere. This is a geometric validator, not a game engine.
"""

import math
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

import carillon
import hardware
from canvas import Canvas, T
from route import X, camera, score, solids
from tunnel import HEIGHT, mechanics, sections

# Horizontal wave trail in the older, optically calibrated rehearsal.
# The 10-unit collision box is distinct from the center's boundary inset.
SKID = 8.65
# Representative vertical paths through the earlier rehearsals in world units.
# Smoothed by hand at flickering sprites and gaps in the optical grid.
FP = [
    (10.28, 75),
    (10.72, 75),
    (10.95, 107),
    (11.23, 116),
    (11.56, 101),
    (11.65, 101),
    (11.91, 139),
    (12.09, 149),
    (12.25, 129),
    (12.38, 96),
    (12.59, 45),
    (39.55, 15),
    (40.93, 15),
    (41.06, 15),
    (41.29, 26),
    (41.44, 44),
    (41.58, 65),
    (41.75, 99),
    (41.89, 127),
    (42.11, 151),
    (42.37, 166),
    (42.65, 157),
    (42.86, 176),
    (43.2, 205),
    (43.46, 228),
    (43.70, 232),
    (44.10, 222),
    (44.4, 236),
    (44.63, 246),
    (44.86, 255),
    (45.2, 239),
    (45.43, 218),
    (45.64, 205),
    (45.90, 220),
    (46.19, 244),
    (46.33, 237),
    (46.55, 218),
    (46.84, 220),
    (47.1, 205),
    (47.25, 190),
    (47.52, 217),
    (47.81, 224),
    (48.06, 214),
    (48.45, 167),
    (48.7, 202),
    (49.02, 217),
    (49.30, 199),
    (49.61, 161),
    (49.88, 200),
    (50.1, 214),
    (50.28, 206),
    (50.5, 189),
    (131.52, 45),
    (132.123, 45),
    (132.24, 40),
    (132.52, 79),
    (132.81, 87),
    (133, 85),
    (133.25, 59),
    (133.44, 87),
    (133.81, 112),
    (133.99, 111),
    (134.25, 81),
    (134.54, 116),
    (134.83, 128),
    (135.1, 118),
    (135.25, 94),
    (135.63, 135),
    (135.88, 143),
    (136.12, 128),
    (136.21, 113),
]
FB, FY = zip(*FP)
ORBS = (36, 141, 1333, 1330, 84, 1022, 1704, 1751, 3004)
MODES = {
    12: "cube",
    13: "ship",
    111: "ufo",
    745: "robot",
    1331: "spider",
    660: "wave",
    47: "ball",
    1933: "swing",
}


def motion_objects():
    r = score()
    p = Canvas(X, 1)
    sections(r)
    hardware.assemble(p, r)
    solids(p, r)
    hardware.register(p, r, False)
    mechanics(p, r)
    carillon.place(p, r, False)
    camera(p)
    return p, r


def translate(d, b0, b):
    t = np.minimum(1, np.maximum(0, (b - b0) * T / max(1e-10, d.get(10, 0))))
    if d.get(30) == 3:
        t = 1 - (1 - t) ** 2
    if d.get(30) == 2:
        t = t**2
    if d.get(30) == 1:
        t = np.where(t < 0.5, 2 * t * t, 1 - 2 * (1 - t) ** 2)
    return t * d.get(29, 0)


@dataclass
class State:
    y: float = 15.0
    vy: float = 0.0
    gravity: int = 1
    size: float = 1.0
    mode: str = "cube"
    footing: bool = True
    thrust: bool = False
    dash: float | None = None
    instant: bool = False

    @property
    def radius(self):
        return self.size * (5 if self.mode == "wave" else 13.75 if self.mode == "spider" else 15)


class Motion:
    def __init__(self, p=None, r=None, fps=240):
        if not p:
            p, r = motion_objects()
        self.p, self.r = p, r
        self.fps = fps
        self.step = 1.0 / (fps * T)
        self.b = np.arange(0, 168.01, self.step)
        self.x = np.array(list(map(X, self.b)))
        self.codes = {k.b: (box, k) for box in r.musicboxes for k in box.notes}
        self.objects = sorted(r.items, key=lambda item: item.x)
        self.lifts = {}
        targets = defaultdict(list)
        for q in self.p.ob:
            if 57 in q and q[1] == 3621:
                for g in str(q[57]).split("."):
                    targets[int(g)].append(q)
        for q in self.p.ob:
            if q[1] == 3027:
                (dst,) = targets[q[51]]
                assert not q.get(103, 0) and not dst.get(103, 0)
                assert q.get(352, 0) == 1 and q.get(354, 0) == 1
                self.lifts[round(X.beat(q[2]), 4)] = q, dst
        assert self.lifts.keys() == self.codes.keys()
        self.moving = defaultdict(list)
        for at, i, d in p.events:
            if i == 901 and d.get(29):
                self.moving[d[51]].append((at, d))
        self.sides = defaultdict(list)
        self.relx = {}
        for at, i, d in p.events:
            if i == 901 and d.get(58) and d[51] == p.labels.get("last ferry"):
                finish = X(at + d[10] / T)
                self.relx[d[51]] = self.x - np.clip(self.x - X(at), 0, finish - X(at))
        for a in r.blocks:
            depth = a.depth or (a.y if a.up > 0 else 444 - a.y)
            if depth <= 0.001:
                continue
            y = a.y - a.up * depth
            hi = a.r if a.g not in self.relx else self.x[-1]
            for k in range(int((a.l - 20) // 100), int((hi + 20) // 100) + 1):
                self.sides[k].append((a.l, a.r, max(a.y, y), min(a.y, y), a.kind, a.g))
        self.ring = {round(X.beat(a.x), 4): a for a in r.items if a.i in ORBS}
        self.critical = [a for a in p.ob if a[1] == 901 and a.get(11)]
        self.start = 0
        self.fullN = len(self.b)

    def run(
        self,
        offsets=None,
        changes=None,
        *,
        early=-0.003,
        gravity=3168,
        skid=SKID,
        step0=0,
        step1=None,
        added=None,
        skip=None,
    ):
        self.notes = []
        offsets = offsets or {}
        changes = changes or {}
        fps = self.fps
        end = step1 or self.fullN
        self.start = step0
        tick = lambda b: round(b / self.step)
        if step0:
            raise ValueError("use a snapshot for partial replay")
        n = self.fullN
        self.ys = np.full((2, n), np.nan, np.float64)
        self.rad = np.zeros((2, n), np.float64)
        self.inv = np.zeros((2, n), np.int8)
        self.warp = np.zeros((2, n), np.int8)
        self.modes = np.empty((2, n), object)
        self.result = []
        self.rings = []
        self.taps = defaultdict(list)
        self.portal = []
        self.codes_hit = []
        self.activated = {}
        self.memory_choice = {}
        self.floor_trace = []
        self.bad = {}
        events = defaultdict(list)
        down = False
        inputs = sorted(self.r.touches + list(added or []))
        for at, dur in inputs:
            if skip and at in skip:
                continue
            base = at + early + offsets.get(at, 0) / 1000 / T
            events[tick(base)].append(("press", at))
            events[tick(base + dur + changes.get(at, 0) / 1000 / T)].append(("release", at))
        for o in self.objects:
            i = o.i
            at = X.beat(o.x)
            if i in MODES or i in (101, 99, 286, 287, 10, 11):
                x = o.x - (12.5 if i == 286 else 18)
                events[tick(X.beat(x))].append(("portal", o))
            elif i == 35:
                events[tick(X.beat(o.x - 25))].append(("pad", o))
            elif i == 1829:
                events[tick(X.beat(o.x - 15))].append(("stop", o))
        self.trajectory_inputs = inputs
        # Metered flight interpolation avoids guessing the acceleration of the game ship.
        splined = np.interp(self.b, FB, FY)
        F = self.b
        velocities = np.gradient(splined) * T**-1 / self.step
        states = [State()]
        speedsteps = [X.speed(b) for b in self.b]

        def fail(key, *args):
            if key not in self.bad:
                self.bad[key] = (round(b, 4), *args)

        for j in range(end):
            b = float(F[j])
            x = float(self.x[j])
            dx = float(self.x[j] - self.x[j - 1]) if j else 0
            group = self.sides[int(x // 100)]
            v0 = (11.18, 10.62, 11.42, 11.23, 11.23)[speedsteps[j]] * 60
            # Expected action on a specific lane, checked against the actual orb and the physical surfaces.
            for kind, event in events.get(j, ()):
                if kind == "release":
                    down = False
                    for a in states:
                        a.thrust = False
                        a.dash = None
                if kind == "stop":
                    for a in states:
                        a.dash = None
                if kind == "pad":
                    a = states[0]
                    if abs(a.y - event.y) > 24:
                        fail(("pad", event.y, b), round(a.y, 1))
                    a.vy = 960 * a.gravity
                    a.footing = False
                if kind == "portal":
                    i = event.i
                    lane = 1 if 29 < X.beat(event.x) < 38 and event.y > 200 else 0
                    a = states[lane]
                    self.portal.append((b, lane, event, a.y))
                    if i == 286:
                        states.append(
                            State(
                                a.y,
                                -a.vy,
                                -a.gravity,
                                a.size,
                                a.mode,
                                False,
                            )
                        )
                    elif i == 287:
                        states = states[:1]
                    elif i in (10, 11):
                        a.gravity = 1 if i == 10 else -1
                    elif i in (101, 99):
                        old = a.radius
                        a.size = 0.60 if i == 101 else 1.0
                        if a.footing:
                            a.y += (a.radius - old) * a.gravity
                    else:
                        prev = a.mode
                        old = a.radius
                        a.mode = MODES[i]
                        if a.footing:
                            a.y += (a.radius - old) * a.gravity
                        if a.mode == "wave":
                            a.vy = 0
                            a.y = max(a.radius, a.y)
                        if prev == "wave" and a.mode == "cube":
                            a.y = max(a.y, 15)
                            a.vy = 0
                        if a.mode in ("ball", "spider", "robot") and (a.y - a.radius) < 0.3:
                            a.y = a.radius
                            a.footing = True
                            a.vy = 0
                        if a.mode in ("ufo", "ship", "swing"):
                            a.footing = False
                            if a.mode == "swing":
                                a.vy = max(-215, min(215, a.vy * 0.48))
                if kind == "press":
                    down = True
                    at = event
                    for idx, a in enumerate(states):
                        self.taps[at].append((idx, a.mode, round(a.y, 2), a.gravity, a.footing))
                        i = a.gravity
                        v = v0 * (0.80 if a.size < 1 else 1.0)
                        orb = self.ring.get(round(at, 4)) if idx == 0 else None
                        if at in self.codes and idx == 0:
                            source, target = self.lifts[at]
                            dx1 = x - source[2]
                            dy1 = a.y - source[3]
                            if (
                                abs(dx1) > 14 * source[128] + a.radius
                                or abs(dy1) > 14 * source[129] + a.radius
                            ):
                                fail(("missed fork", at), round(dx1, 2), round(dy1, 2))
                                continue
                            self.codes_hit.append(at)
                            a.y = target[3]
                            a.gravity = 1 if source[354] == 1 else -1
                            a.vy = 0
                            a.footing = False
                            self.warp[idx, j] = 2
                            continue
                        if orb:
                            delta = a.y - orb.y
                            self.rings.append((orb.i, at, round(delta, 2), round(x - orb.x, 2)))
                            if abs(delta) > 26 or abs(x - orb.x) > 26:
                                fail(("reach orb", at), round(delta, 2), round(x - orb.x, 2))
                            a.thrust = False
                            a.footing = False
                            if orb.i == 3004:
                                i = 1 if orb.d.get(6, 0) == 180 else -1
                                a.gravity = i
                                a.instant = True
                            elif orb.i in (1704, 1751):
                                a.dash = -math.tan(math.radians(orb.d.get(6, 0)))
                                a.vy = 0
                                if orb.i == 1751:
                                    a.gravity = -i
                            elif orb.i == 1330:
                                a.vy = -900 * i
                            else:
                                ratio = {36: 1, 141: 0.72, 1333: 1.38, 1022: -1, 84: 0.4}[orb.i]
                                a.vy = (
                                    i * v * ratio * (0.90 if a.mode == "robot" and orb.i == 36 else 1.0)
                                )
                                if orb.i in (1022, 84):
                                    a.gravity = -i
                        elif a.mode == "swing":
                            a.gravity = -i
                            a.vy *= 0.8
                        elif a.mode in ("cube", "robot", "ball", "spider"):
                            if not a.footing:
                                fail(("in air", at, idx), a.mode, round(a.y, 1), round(a.vy))
                            a.footing = False
                            if a.mode == "spider":
                                a.gravity = -i
                                a.instant = True
                            elif a.mode == "ball":
                                a.gravity = -i
                                a.vy = i * v * 0.30
                            elif a.mode == "robot":
                                a.thrust = True
                                a.vy = i * v * 0.5
                            else:
                                a.vy = i * v
            for idx, a in enumerate(states):
                rad = a.radius
                i = a.gravity
                y0 = a.y
                active = [
                    (top, bot, kind)
                    for l, r, top, bot, kind, gg in group
                    if l - rad + 0.01 <= (self.relx[gg][j] if gg in self.relx else x) <= r + rad - 0.01
                ]
                if a.mode in ("ship", "ufo"):
                    a.y = float(splined[j])
                    a.vy = velocities[j]
                    a.footing = False
                elif a.mode == "wave":
                    slope = 1 if a.size == 1 else 2
                    a.y += dx * slope * (1 if down else -1) * i
                    a.y = min(HEIGHT - skid * a.size, max(skid * a.size, a.y))
                    a.footing = False
                elif a.mode == "swing":
                    a.vy = min(480, max(-480, a.vy - i * 1030 / fps))
                    a.y += a.vy / fps
                    if a.y < rad or a.y > HEIGHT - rad:
                        a.y = max(rad, min(a.y, HEIGHT - rad))
                        a.vy = 0
                else:
                    if a.instant:
                        a.instant = False
                        self.warp[idx, j] = 1
                        if i == 1:
                            a.y = rad + max(
                                [0.0] + [top for top, bot, k in active if top < y0 - rad + 1]
                            )
                        else:
                            a.y = -rad + min(
                                [310 if 28 < b < 39 else HEIGHT]
                                + [bot for top, bot, k in active if bot > y0 + rad - 1]
                            )
                        a.footing = True
                        a.vy = 0
                    elif a.dash is not None:
                        a.y += dx * a.dash
                    else:
                        if not a.thrust:
                            grav = gravity * (0.64 if a.mode == "ball" else 1)
                            a.vy = i * max(-900, a.vy * i - grav / fps)
                        a.y += a.vy / fps
                        a.footing = False
                        if i == 1 and a.vy <= 0:
                            floor = max(
                                [0.0] + [top for top, bot, k in active if top <= y0 - rad + 1.35]
                            )
                            if a.y <= floor + rad + 0.001:
                                a.y = floor + rad
                                a.vy = 0
                                a.footing = True
                        elif i == -1 and a.vy >= 0:
                            ceil = min(
                                [310 if 28 < b < 39 else HEIGHT]
                                + [bot for top, bot, k in active if bot >= y0 + rad - 1.35]
                            )
                            if a.y >= ceil - rad - 0.001:
                                a.y = ceil - rad
                                a.vy = 0
                                a.footing = True
                self.ys[idx, j] = a.y
                self.rad[idx, j] = rad
                self.inv[idx, j] = i
                self.modes[idx, j] = a.mode
        return self

    def at(self, b, idx=0):
        return self.ys[idx, round(b / self.step)]

    def summary(self):
        print(
            "Actions",
            len(self.taps),
            "portals",
            len(self.portal),
            "rings",
            len(self.rings),
            "codes",
            len(self.codes_hit),
            "notes",
            len(self.bad),
        )
        print("Problems", self.bad)
        print("Rings", " ".join(f"{b:.2f}/{y:+.0f}" for i, b, y, x in self.rings))
        seen = []
        for b, k, o, y in self.portal:
            if abs(o.y - y) > o.d.get(129, 1) * 45 + 6:
                seen.append([round(X.beat(o.x), 2), o.i, round(o.y), round(y)])
        print("Portals to check", seen)
        print("Speeds", [(b, round(self.at(b))) for b, v in X.changes[1:]])


if __name__ == "__main__":
    import sys

    a = Motion().run()
    a.summary()
    if len(sys.argv) > 2:
        for b in np.arange(
            float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.125
        ):
            j = round(b / a.step)
            print(
                f"{b:.3f}",
                *(f"{a.modes[k, j]} {z:.0f}" for k, z in enumerate(a.ys[:, j]) if math.isfinite(z)),
            )
