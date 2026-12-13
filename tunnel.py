"""The pressure escapement. Two real wave boundary skims drive the paired doors."""

import math
from dataclasses import dataclass

from canvas import T
from route import X

HEIGHT = 300 / 0.775


@dataclass
class Form:
    b: float
    y: float
    width: float
    height: float
    kind: str

    @property
    def x(self):
        return X(self.b)


@dataclass
class Door:
    b: float
    front: float
    side: int
    touch: bool
    retreat: float
    group: int = 0

    @property
    def x(self):
        return X(self.b)

    @property
    def base(self):
        return 0 if self.side == 1 else HEIGHT

    @property
    def y(self):
        return self.base + self.side * 192

    @property
    def strip(self):
        return self.base + self.side * (6 if self.side > 0 else 9)

    @property
    def sensor(self):
        return 1.52, 0.56


def sections(r):
    r.forms = []
    r.doors = []

    def fin(b, tip, half, top=False, h=HEIGHT):
        r.forms.append(Form(b, h if top else 0, half, tip - h if top else tip, "fin"))

    def heart(b, width, height, cy=HEIGHT / 2):
        r.forms.append(Form(b, cy, width, height, "diamond"))

    def twin(b, tip, half):
        fin(b, tip, half)
        fin(b, HEIGHT - tip, half, True)

    def airgate(b, bottom, top, span=67):
        if bottom > 0:
            r.forms.append(Form(b, 0, span, bottom, "wing"))
        if top > 0:
            r.forms.append(Form(b, HEIGHT, span, top - HEIGHT, "wing"))

    # Airship wake. Clearance alternates from below to above the envelope.
    airgate(41.06, 0, 126, 75)
    airgate(42.26, 73, 215, 68)
    airgate(43.74, 151, 294, 42)
    airgate(44.83, 169, 301, 62)
    airgate(46.01, 130, 255, 74)
    airgate(47.16, 141, 259, 43)
    airgate(47.84, 173, 296, 40)
    airgate(48.49, 110, 228, 39)
    airgate(49.12, 156, 286, 38)
    airgate(49.68, 106, 219, 41)
    # A fragment of the tune previews the long wave.
    fin(51.09, 174, 138, True)
    fin(51.80, 115, 107)
    fin(52.19, 189, 98, True)
    fin(52.55, 105, 108)
    fin(53.30, 126, 140, True)
    fin(54.01, 115, 107)
    fin(54.51, 154, 126, True)
    fin(54.91, 82, 87)
    # Full drop, each tooth is one response to a note.
    fin(96.91, 103, 201, True)
    for b, y, w in [
        (98, 127, 131),
        (99, 117, 126),
        (100.25, 163, 169),
        (101.5, 121, 126),
        (102.45, 114, 118),
    ]:
        fin(b, y, w)
    for b, y, w in [(98.5, 171, 193), (99.5, 167, 192), (101, 165, 198), (102, 163, 183)]:
        fin(b, y, w, True)
    # Boundary contacts and alternating crossover paths.
    heart(103.81, 130, 152)
    twin(104.74, 78, 74)
    heart(105.00, 44, 32)
    twin(105.808, 145, 144)
    heart(106.86, 134, 150)
    twin(108.07, 108, 110)
    heart(108.64, 35, 22)
    twin(109.00, 121, 113)
    heart(110.19, 133, 152)
    twin(110.99, 57, 61)
    heart(111.66, 68, 97)
    for b, d in r.wave[-5:]:
        fin(b + d, HEIGHT - 54, 61, True)
    for b in [112.48, 113.71, 114.98, 116.17, 117.77, 118.94]:
        heart(b, 90, 99, 201)
    # Two levers per door. The small touch trigger is at the indicated boundary.
    for contact, door, y in [(103.86, 104.77, 45), (106.91, 107.79, 68), (110.23, 111.05, 35)]:
        for side in (1, -1):
            r.doors.append(Door(door, contact, side, True, 192 - y))
    # The aerial return is sculpted around alternating flap heights.
    for b, bottom, top, w in [
        (132.28, 0, 107, 40),
        (132.77, 39, 166, 38),
        (133.25, 0, 128, 38),
        (133.89, 61, 189, 37),
        (134.3, 36, 162, 36),
        (134.92, 82, 196, 35),
        (135.42, 55, 165, 35),
        (136, 82, 210, 42),
    ]:
        airgate(b, bottom, top, w)


def solid_rect(p, x, y, w, h, group, extra=None):
    if min(w, h) < 0.5:
        return
    nx = math.ceil(w / 132)
    ny = math.ceil(h / 142)
    for j in range(nx):
        for k in range(ny):
            gs = str(group) + ("." + str(extra) if extra else "")
            p.obj(
                146,
                x - w / 2 + w * (j + 0.5) / nx,
                y - h / 2 + h * (k + 0.5) / ny,
                {20: 0, 128: (w / nx + 0.01) / 30, 129: h / (ny * 30), 57: gs, 135: 1},
            )


def mechanics(p, r):
    hidden = p.labels["natural surfaces"]
    for f in r.forms:
        h, w = f.height, f.width
        height = abs(h)
        if f.kind == "wing":
            sign = 1 if h > 0 else -1
            solid_rect(p, f.x, f.y + (h - 10 * sign) * 0.5, w * 1.75, height - 10, hidden, f.g)
            solid_rect(p, f.x, f.y + (h - 7 * sign), w * 1.4, 12, hidden, f.g)
            continue
        n = max(4, math.ceil(w / 12.5))
        for j in range(n):
            width = (n - j - 1) * w / n * 2
            if not width:
                continue
            # A horizontal strip inset at each narrowing edge makes every graze player-favorable.
            z = (j + 0.5) * h / n
            solid_rect(p, f.x, f.y + z, width, height / n, hidden, f.g)
            if f.kind == "diamond":
                solid_rect(p, f.x, f.y - z, width, height / n, hidden, f.g)
    for door in r.doors:
        g = p.group(f"iris {door.front} {door.side}")
        door.group = g
        solid_rect(p, door.x, door.base + door.side * 95, 28, 190, hidden, g)
        if door.touch:
            p.obj(
                901,
                X(door.front),
                door.strip,
                {
                    11: 1,
                    36: 1,
                    20: 81,
                    10: 0.53 * T,
                    30: 3,
                    85: 2,
                    28: 0,
                    29: -door.side * door.retreat,
                    51: g,
                    128: door.sensor[0],
                    129: door.sensor[1],
                },
            )
        else:
            p.move(door.front, g, 0, -door.side * door.retreat, 0.52, ease=3)


def wedge(p, x, y, w, h, c, z):
    p.shape(693, x - w / 2 + 0.18, y + h / 2, w + 0.68, h, c, z)
    p.shape(693, x + w / 2 - 0.18, y + h / 2, -w - 0.68, h, c, z)


def wire(p, r):
    for f in r.forms:
        with p.place(g=f.g):
            h, w = f.height, f.width
            if f.kind == "wing":
                p.rect(f.x, f.y + h / 2, w * 1.75, abs(h), "161b24", 22)
                p.rect(f.x, f.y + h, w * 1.75, 3.5, "ff8969", 24)
                continue
            for sign in [1, -1] if f.kind == "diamond" else [1]:
                wedge(p, f.x, f.y, w, h * sign, "0d1425", 10)
                for side in [1, -1]:
                    p.line(f.x + side * w, f.y, f.x, f.y + h * sign, 3, "70e8ef", 12)
    for door in r.doors:
        p.rect(door.x, door.base + door.side * 96, 30, 192, "d75446", 20, g=door.group)
        p.rect(X(door.front), door.base + door.side * 2, 70, 5, "ffcf56", 20)
