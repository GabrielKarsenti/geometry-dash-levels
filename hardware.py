"""Mechanics and visual registration of carried solids, rotors, drops and locks."""

import math
from dataclasses import dataclass

from hardcraft import Axle, airwork, hardpoints
from route import X


@dataclass
class Array:
    points: list
    kind: str
    carrier: object
    g: int = 0

    @property
    def x(self):
        return (self.points[0][0] + self.points[-1][0]) * 0.5

    @property
    def b(self):
        return X.beat(self.x)

    @property
    def y(self):
        return self.points[0][1]

    @property
    def u(self):
        return self.points[0][2]

    @property
    def w(self):
        return sum(30 * a[3] for a in self.points)


def travel(p, group, a, b, dy, *, when=1.98, ready=0.57, after=0.47):
    # First park it outside the lane. The whole assembly, collision included,
    # then returns to the designed plane before the player reaches its edge.
    if not dy:
        return
    p.move(max(0.006, a - when - 1.48), group, 0, dy, 0)
    p.move(a - when, group, 0, -dy, when - ready, ease=3)
    p.move(b + after, group, 0, dy * 0.8, 1.18, ease=2)


def assemble(p, r):
    airwork(r)
    hardpoints(r)
    r.arrays = []
    for j, a in enumerate(r.blocks):
        left = X.beat(a.l)
        a.g = 0
        a.dy = 0
        if a.kind == "ferry":
            a.g = p.group("last ferry")
            p.move(164.56, a.g, 0, 0, 5.24, lock=True)
            continue
        if (
            a.kind in ("split", "gallery", "pool", "lockbase", "landing", "wake")
            or left < 2.7
            or not a.y
            and a.up == 1
        ):
            continue
        if a.w > 415:
            continue
        if a.up == 1:
            a.dy = -min(54, max(17, int(a.y * 0.74)))
        else:
            a.dy = 55 if a.y < 300 else 39
        a.g = p.group(f"sliding block {j}")
        travel(p, a.g, left, X.beat(a.r), a.dy, when=1.97, ready=0.49, after=0.66)
    for j, f in enumerate(r.forms):
        f.g = p.group(f"shuttle {j}")
        arr = f.width * (0.80 if f.kind == "wing" else 0.46)
        travel(p, f.g, X.beat(f.x - arr), X.beat(f.x + arr), f.dy, when=1.76, ready=0.38)
    banks = []
    for q in sorted(r.spines, key=lambda z: (z[1], z[2], z[0])):
        x, y, u, s = q
        if (
            not banks
            or banks[-1][-1][1:3] != (y, u)
            or x - banks[-1][-1][0] > 15 * (s + banks[-1][-1][3]) + 0.12
        ):
            banks.append([])
        banks[-1].append(q)
    r.spines = []
    for j, v in enumerate(sorted(banks, key=lambda c: c[0][0])):
        x = (v[0][0] + v[-1][0]) * 0.5
        y = v[0][1]
        u = v[0][2]
        carrier = next(
            (
                a
                for a in r.blocks
                if a.l <= x <= a.r
                and ((a.y == y and a.up == u) or (a.kind == "split" and a.y - a.depth == y and u == -1))
            ),
            None,
        )
        field = Array(v, "coral", carrier)
        b = field.b
        if carrier and carrier.kind == "pool":
            field.kind = "boil" if len(v) >= 3 else "barnacle"
        elif 64 <= b < 80 or 152 < b < 155.5:
            field.kind = ["ratchet", "coral", "crown", "ratchet"][j % 4]
        elif 28 <= b < 39:
            field.kind = ("ratchet" if u < 0 and y <= 182 else "crown") if j % 3 != 0 else "coral"
        elif 111 < b < 119:
            field.kind = "ratchet" if j % 2 else "coral"
        else:
            field.kind = ["coral", "ratchet", "crown", "coral", "barnacle"][j % 5]
        if b < 5:
            field.kind = "coral"
        if field.kind == "coral":
            r.spines.extend(v)
            field.g = carrier.g if carrier else 0
        else:
            n = max(1, math.ceil(field.w / (40 if field.kind == "boil" else 47)))
            diam = field.w / n
            for z in range(n):
                rotorr = min(22, diam * 0.51) if field.kind != "boil" else 16 + 2 * math.sin(z * 2.25)
                lift = 10 if field.kind == "boil" else max(6.0, min(13.0, 30 * v[0][3] - rotorr))
                if field.kind == "crown":
                    lift -= 2
                if (
                    93.9 < b < 94.9
                    or 129.5 < b < 130.3
                    or 26.8 < b < 27
                    or 6.3 < b < 7
                    or 84.4 < b < 85
                    or 123.1 < b < 123.8
                ):
                    rotorr *= 0.74
                    lift *= 0.66
                if 64 < b < 78.8 and field.w < 32:
                    rotorr *= 0.86
                    lift *= 0.92
                vert = y + u * lift
                pos = x + diam * (z + 0.5 - 0.5 * n)
                wheel = Axle(pos, vert, rotorr, field.kind, -u * (18 + z % 3 * 6))
                if carrier:
                    wheel.parent = carrier.g
                r.wheels.append(wheel)
        r.arrays.append(field)
    from etude import counterweights

    counterweights(r)
    for j, w in enumerate(r.wheels):
        w.g = p.group(f"{w.kind} {j}")
        w.rotor = p.group()
        w.pivot = p.group()
        lead = X.beat(w.x - w.radius)
        last = X.beat(w.x + w.radius)
        travel(p, w.g, lead, last, w.travel, when=1.67, ready=0.44, after=0.55)
        p.rotate(
            lead - 3, w.rotor, w.pivot, (1 if j % 2 else -1) * (365 if w.radius > 24 else 528), 5.2
        )
    r.wheels.sort(key=lambda w: w.x)


def register(p, r, debug):
    from interlock import fit

    fit(p, r)
    h = p.labels["natural surfaces"]
    for w in r.wheels:
        tags = [w.g] + ([w.parent] if w.parent else [])
        p.obj(
            742,
            w.x,
            w.y,
            {
                20: 0,
                # A public collision table estimates 12.6u for the core of 742.
                # Leave the outside of the drawn teeth slightly forgiving.
                32: round(w.radius / 13.5, 4),
                57: ".".join(map(str, [h, *tags])),
                135: 1,
                96: 1,
                98: 1,
            },
        )
        with p.place(w.x, w.y, g=tags):
            p.dot(0, 0, 1.5, "311f3a", 0, g=w.pivot)
            if debug:
                p.dot(0, 0, w.radius * 2, "e26b5b", 31)
                p.dot(0, 0, w.radius * 2 - 4, "3c2235", 32)
                for j in range(3):
                    p.rect(0, 0, 2 * w.radius - 4, 2, "e4b484", 33, j * 60, g=w.rotor)
