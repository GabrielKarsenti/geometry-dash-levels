"""Mechanics and visual registration of carried solids, rotors, drops and locks."""

import math
from dataclasses import dataclass

from hardcraft import Axle, airwork, hardpoints
from layout_current import banks as animate_banks
from layout_current import deck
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
    # Keep the finished geometry parked as the camera passes it.


def assemble(p, r):
    airwork(r)
    hardpoints(r)
    from layout import sculpture

    sculpture(r)
    r.arrays = []
    for j, a in enumerate(r.blocks):
        a.g = 0
        a.dy = 0
        deck(p, a, j)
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
                and (
                    (a.y == y and a.up == u)
                    or (a.kind in ("split", "pontoon") and a.y - a.depth == y and u == -1)
                )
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
        if (
            b < 10
            or 17.2 < b < 21.03
            or 46.65 < b < 63.4
            or 95.55 < b < 119.55
            or 140.3 < b < 143.85
            or b > 164
        ):
            field.kind = "coral"
        if field.kind == "coral":
            r.spines.extend(v)
            field.g = carrier.g if carrier else 0
        else:
            # Fit wider, partially submerged wheels to the pool. Keep the
            # shallow mini pocket and the two narrow landing lips unchanged.
            wide = field.kind == "boil" and not (84 < b < 85 or 123.1 < b < 123.8 or 156.3 < b < 156.8)
            pitch = 55 if wide else 40 if field.kind == "boil" else 47
            n = max(1, math.ceil(field.w / pitch))
            diam = field.w / n
            for z in range(n):
                if wide:
                    rotorr = min(24, diam * 0.51)
                    lift = 26.0 - rotorr
                elif field.kind == "boil":
                    rotorr, lift = 16 + 2 * math.sin(z * 2.25), 10
                else:
                    rotorr = min(22, diam * 0.51)
                    lift = max(6.0, min(13.0, 30 * v[0][3] - rotorr))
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
    from layout import finish_wheels

    finish_wheels(r)
    for j, w in enumerate(r.wheels):
        w.g = p.group(f"{w.kind} {j}")
        w.spin = False
        w.rotor = p.group() if w.spin else None
        w.pivot = p.group() if w.spin else None
        if w.parent or w.kind in ("boil", "barnacle", "crown") or w.radius < 21:
            continue
        lead = X.beat(w.x - w.radius)
        last = X.beat(w.x + w.radius)
        travel(p, w.g, lead, last, w.travel, when=1.67, ready=0.44, after=0.55)
        if not w.spin:
            continue
        p.rotate(
            max(0.01, lead - 2),
            w.rotor,
            w.pivot,
            (1 if j % 2 else -1) * (288 if w.radius > 29 else 360),
            3.95,
        )
    r.wheels.sort(key=lambda w: w.x)
    animate_banks(p, r)


def register(p, r, debug):
    from layout import fit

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
            if debug and w.spin:
                p.dot(0, 0, 1.5, "311f3a", 0, g=w.pivot)
            if debug:
                p.dot(0, 0, w.radius * 2, "e26b5b", 31)
                p.dot(0, 0, w.radius * 2 - 4, "3c2235", 32)
                for j in range(3):
                    p.rect(0, 0, 2 * w.radius - 4, 2, "e4b484", 33, j * 60, g=w.rotor)


def solids(p, r):
    for a in r.blocks:
        depth = a.depth or (a.y if a.up > 0 else 422 - a.y)
        if depth <= 0.1:
            continue
        nx = math.ceil(a.w / 246)
        for j in range(nx):
            p.obj(
                146,
                a.l + a.w * (j + 0.5) / nx,
                a.y - a.up * depth * 0.5,
                {
                    20: 0,
                    128: (a.w / nx + 0.04) / 30,
                    129: depth / 30,
                    **({57: a.g} if a.g else {}),
                },
            )
    widths = {f.g: f.tooth_width for f in r.forms if hasattr(f, "tooth_width")}
    for field in r.arrays:
        if field.kind == "coral":
            for x, y, u, s in field.points:
                p.obj(
                    144,
                    x,
                    y + u * 15 * s,
                    {
                        6: 0 if u > 0 else 180,
                        20: 0,
                        **({128: widths[field.g] / 30, 129: s} if field.g in widths else {32: s}),
                        **({57: field.g} if field.g else {}),
                    },
                )
    collision = p.group("natural surfaces")
    for piece in p.ob:
        if piece[1] in {146, 144, 673, 674, 740, 741, 742}:
            piece[57] = f"{collision}.{piece[57]}" if piece.get(57) else collision
            piece[135] = 1
    p.alpha(0.003, collision, 0)
    for q in r.items:
        p.obj(q.i, q.x, q.y, {20: 0, 64: 1, 67: 1, **q.d})
    from score_cuts import PACING

    # All portals use the same clock as the exported music cues.
    for b, v in X.changes[1:]:
        y = PACING[b][1]
        p.obj(
            [201, 200, 202, 203, 1334][v],
            X(b) + 33,
            y,
            {13: 1, 20: 0, 64: 1, 67: 1, 129: 1.65 if b in (40, 144, 128) else 1.32},
        )
