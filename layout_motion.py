"""Offline design model. Uses our measured flight curves, published GD Docs and a 240 Hz solid sweep.
No input is sent anywhere. This is a geometric validator, not a game engine.
"""

import math
from collections import defaultdict
from copy import copy
from dataclasses import dataclass

import numpy as np

from canvas import T
from layout_sunset import ENTRY, PHYSICS, advance
from route import X
from score_cuts import END
from tunnel import HEIGHT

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
    # Mini-ship changeover measured in A020, a successful ship pass.
    # Fixed camera, floor at row 525.5 and 1.273 pixels per world unit.
    (40.99, 15),
    (41.12, 16.3),
    (41.349, 32.6),
    (41.572, 58.8),
    (41.808, 91.3),
    (42.04, 135.4),
    (42.275, 150.5),
    (42.509, 158.3),
    (42.746, 156),
    (42.986, 172.5),
    (43.216, 199.4),
    (43.445, 223),
    (43.677, 228.3),
    (43.908, 221.8),
    (44.145, 208.4),
    (44.38, 212.2),
    (44.614, 231.5),
    (44.837, 240.3),
    (45.055, 237),
    (45.265, 222.3),
    (45.504, 201.9),
    (45.73, 199.2),
    (45.956, 215.7),
    (46.174, 224.6),
    (46.4, 224),
    (46.623, 215.9),
    (46.88, 194),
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
    from layout import make

    p, r = make(draw=False)
    return p, r


def translate(d, b0, b, axis=29):
    t = np.minimum(1, np.maximum(0, (b - b0) * T / max(1e-10, d.get(10, 0))))
    if d.get(30) == 3:
        t = 1 - (1 - t) ** 2
    if d.get(30) == 2:
        t = t**2
    if d.get(30) == 1:
        t = np.where(t < 0.5, 2 * t * t, 1 - 2 * (1 - t) ** 2)
    return t * d.get(axis, 0)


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
    def __init__(self, p=None, r=None, fps=240, *, finish=END):
        if not p:
            p, r = motion_objects()
        self.p, self.r = p, r
        self.fps = fps
        self.step = 1.0 / (fps * T)
        self.b = np.arange(math.ceil(finish / self.step) + 1) * self.step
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
        # Staged collision objects start at their arrival coordinates in the
        # builder and at their initial offset in the export.
        self.sides = defaultdict(list)
        self.relx = {}
        self.track_end = {}
        self.landx = {}
        self.landy = {}
        lifts = {g for name, g in p.labels.items() if name.startswith("elevator ")}
        for a in r.blocks:
            depth = a.depth or (a.y if a.up > 0 else 422 - a.y)
            if depth <= 0.001:
                continue
            moves = self.moving.get(a.g, ())
            reach = 0
            for at, d in moves:
                if d.get(10, 0) <= 0:
                    continue
                if d.get(28):
                    dx = translate(d, at, self.b, 28)
                    setup = sum(q.get(28, 0) for _, q in moves if q.get(10, 0) == 0)
                    self.relx[a.g] = self.x - dx - setup
                    self.track_end[a.g] = setup + d[28]
                    self.landx[a.g] = self.x - dx + d[28]
                    assert np.all(np.diff(self.relx[a.g]) >= 0)
                    reach = abs(d[28])
                if a.g in lifts:
                    self.landy[a.g] = translate(d, at, self.b) - d[29]
                    assert np.max(abs(np.diff(self.landy[a.g]))) < 1.30
            y = a.y - a.up * depth
            for k in range(int((a.l - 20 - reach) // 100), int((a.r + 20 + reach) // 100) + 1):
                self.sides[k].append((a.l, a.r, max(a.y, y), min(a.y, y), a.kind, a.g))
        self.ring = {
            (round(X.beat(a.x), 4), int(getattr(a, "second", False))): a for a in r.items if a.i in ORBS
        }
        self.critical = [a for a in p.ob if a[1] == 901 and a.get(11)]
        # Read activation links from the native objects, independent of
        # the planned orb beat. They also survive group compaction.
        listeners = {o[51]: (X.beat(o[2]), o[430]) for o in p.ob if o[1] == 3604}
        self.valves = [(q, *listeners[int(q[57])]) for q in p.ob if q[1] == 901 and q.get(62)]
        assert len(listeners) == len(self.valves) == len(self.r.valves)
        self.start = 0
        self.fullN = len(self.b)
        self._speeds = tuple(X.speed(t) for t in self.b)
        self._vertical = np.interp(self.b, FB, FY)
        from layout_air import change

        late = (self.b > 132) & (self.b < 136.21)
        self._vertical[late] += change(self.b[late])
        self._velocity = np.gradient(self._vertical) * T**-1 / self.step

    def run(
        self,
        offsets=None,
        changes=None,
        *,
        early=-0.003,
        gravity=3168,
        ship_physics=PHYSICS,
        skid=SKID,
        step1=None,
        record=False,
        reference=None,
        physical=False,
        added=None,
        skip=None,
    ):
        self.notes = []
        offsets = offsets or {}
        changes = changes or {}
        fps = self.fps
        end = step1 or self.fullN
        self.start = 0
        self.changed = None
        tick = lambda b: round(b / self.step)
        n = self.fullN
        stride = 32
        inputs = sorted(self.r.touches + list(added or []))
        if record:
            assert reference is None and step1 is None
            self.snapshots = {}
        if reference is not None:
            assert reference is not self and reference.r is self.r
            assert (early, gravity, skid, step1) == (-0.003, 3168, SKID, None)
            affected = set(offsets) | set(changes) | set(skip or ()) | {t for t, d in (added or [])}
            assert affected and affected <= {t for t, d in inputs}
            bounds = []
            for at, dur in inputs:
                if at not in affected:
                    continue
                delta = offsets.get(at, 0) / (1000 * T)
                extra = changes.get(at, 0) / (1000 * T)
                bounds.extend((at, at + delta, at + dur, at + dur + delta + extra))
            self.start = max(0, (tick(min(bounds) + early) - 1) // stride * stride)
            last = tick(max(bounds) + early) + 1
            self.ys = reference.ys.copy()
            self.rad = reference.rad.copy()
            self.inv = reference.inv.copy()
            self.warp = reference.warp.copy()
            self.modes = reference.modes.copy()
        else:
            self.ys = np.full((2, n), np.nan, np.float64)
            self.rad = np.zeros((2, n), np.float64)
            self.inv = np.zeros((2, n), np.int8)
            self.warp = np.zeros((2, n), np.int8)
            self.modes = np.empty((2, n), object)
        self.result = []
        self.rings = []
        self.fired = reference.fired.copy() if reference is not None else {}
        for at in skip or ():
            self.fired.pop(at, None)
        self.taps = defaultdict(list)
        self.portal = []
        self.codes_hit = []
        self.stops = []
        self.activated = {}
        self.memory_choice = {}
        self.floor_trace = []
        self.bad = {}
        events = defaultdict(list)
        down = False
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
        splined = self._vertical
        F = self.b
        velocities = self._velocity
        if physical:
            from layout_air_response import flight_track

            splined, velocities = flight_track(self, offsets, changes, skip, early)
        states = [State(y=getattr(self.p, "spawn_y", 15.0))]
        speedsteps = self._speeds
        if reference is not None:
            down, prev = reference.snapshots[self.start]
            states = [copy(a) for a in prev]
            self.changed = (self.x[self.start], self.x[-1])

        def fail(key, *args):
            if key not in self.bad:
                self.bad[key] = (round(b, 4), *args)

        for j in range(self.start, end):
            if record and j % stride == 0:
                self.snapshots[j] = (down, [copy(a) for a in states])
            if reference is not None:
                # Once both avatars and the held button have returned to
                # the nominal state, the rest of the stored path is exact.
                if j >= last and j % stride == 0 and (down, states) == reference.snapshots[j]:
                    self.changed = (self.x[self.start], self.x[j])
                    break
                self.warp[:, j] = 0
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
                    for lane, a in enumerate(states):
                        if a.dash is None:
                            continue
                        dy = abs(a.y - event.y)
                        if physical and dy > 15 * event.d.get(129, 1) + a.radius:
                            fail(("missed dash stop", round(b, 2)), round(dy, 2))
                            continue
                        self.stops.append((b, lane, event, a.y))
                        a.dash = None
                if kind == "pad":
                    a = states[0]
                    if abs(a.y - event.y) > 24:
                        fail(("pad", event.y, b), round(a.y, 1))
                    a.vy = 960 * a.gravity
                    a.footing = False
                if kind == "portal":
                    i = event.i
                    lane = int(getattr(event, "second", False))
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
                        orb = self.ring.get((round(at, 4), idx))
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
                            # Real first tap arrives inverted, at the ceiling by the second press.
                            a.gravity = -1
                            a.vy = v * 0.30
                            a.footing = False
                            self.warp[idx, j] = 2
                            continue
                        if orb:
                            self.fired.pop(at, None)
                            delta = a.y - orb.y
                            self.rings.append((orb.i, at, round(delta, 2), round(x - orb.x, 2)))
                            if (
                                abs(delta) > 12 * orb.d.get(129, orb.d.get(32, 1)) + a.radius
                                or abs(x - orb.x) > 12 * orb.d.get(128, orb.d.get(32, 1)) + a.radius
                            ):
                                fail(("reach orb", at), round(delta, 2), round(x - orb.x, 2))
                                if physical:
                                    # A click after the ring has been missed cannot take its impulse.
                                    orb = None
                        if orb:
                            self.fired[at] = (b, orb.i)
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
                                if idx and a.mode in ("cube", "robot"):
                                    continue
                                fail(("in air", at, idx), a.mode, round(a.y, 1), round(a.vy))
                                if physical:
                                    continue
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
                active = []
                for left, right, top, bot, kind, gg in group:
                    rel = self.landx[gg][j] if gg in self.landx else x
                    if not left - rad + 0.01 <= rel <= right + rad - 0.01:
                        continue
                    if gg in self.landy:
                        offset = self.landy[gg]
                        top += offset[j]
                        bot += offset[j]
                    active.append((top, bot, kind))
                if a.mode == "ship" and b > ENTRY - 0.2:
                    advance(a, 1 / fps, dx, down, active, ship_physics)
                elif a.mode in ("ship", "ufo"):
                    a.y = float(splined[j])
                    a.vy = velocities[j]
                    a.footing = False
                elif a.mode == "wave":
                    slope = 1 if a.size == 1 else 2
                    a.y += dx * (a.dash if a.dash is not None else slope * (1 if down else -1) * i)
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
                                [
                                    (
                                        270 / 0.777
                                        if 28 < b < 39
                                        else 270 / 0.812
                                        if 72.9 < b < 79
                                        else HEIGHT
                                    )
                                ]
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
                                [
                                    (
                                        270 / 0.777
                                        if 28 < b < 39
                                        else 270 / 0.812
                                        if 72.9 < b < 79
                                        else HEIGHT
                                    )
                                ]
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
