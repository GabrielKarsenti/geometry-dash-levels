"""The two carillon locks. A memory code moves the player through real stacked routes."""

from dataclasses import dataclass, field

from canvas import T
from develop import clear
from route import X
from tunnel import solid_rect


@dataclass
class Note:
    b: float
    floor: int
    to: int
    switch: bool
    layer: int
    gates: list = field(default_factory=list)
    group: int = 0

    @property
    def answer(self):
        return self.to if self.switch else self.floor

    @property
    def x(self):
        return X(self.b)

    @property
    def wall(self):
        return X(self.b + (0.442 if self.b < 100 else 0.38))

    @property
    def delay(self):
        return 0.202 if self.b < 100 else 0.174


@dataclass
class Box:
    reveal: float
    start: float
    end: float
    lanes: tuple
    notes: list
    name: str

    @property
    def phrase(self):
        return "".join("O" if k.switch else "x" for k in self.notes)

    def under(self, y):
        return self.lanes[y]


def instrument(r, name, reveal, begin, end, base, pattern):
    notes = []
    at = 0
    for j, (b, dest, act) in enumerate(pattern):
        assert at != dest
        key = Note(b, at, dest, act, j)
        notes.append(key)
        if act:
            r.tap(b)
            at = dest
    assert at == 0
    lanes = (base, base + 87, base + 174)
    r.musicboxes.append(Box(reveal, begin, end, lanes, notes, name))
    r.platform(begin, end, base, kind="lockbase")
    for k in range(1, 4):
        r.platform(begin, end, base + k * 87, kind="gallery", depth=16)


def compose(r):
    r.musicboxes = []
    clear(r, 64, 79)
    r.rail(
        64,
        67.96,
        0,
        [64.5, 65.25, 65.75, 66.25, 66.6875, 67.375],
        [0, 196, 72, 245, 56, 177, 0],
        "spider",
    )
    r.mode(67.94, 47, 41, 1.07)
    instrument(
        r,
        "Undertide",
        64.25,
        68.16,
        72.83,
        0,
        [(68.625, 2, True), (69.5, 1, False), (70.25, 1, True), (71, 0, True), (71.875, 2, False)],
    )
    r.mode(73.04, 1331, 44, 1.01)
    r.rail(
        72.83,
        78.95,
        0,
        [73.5, 74, 74.625, 75.0625, 75.5, 76.125, 76.6875, 77.125, 77.5625, 78.125],
        [0, 237, 53, 175, 37, 226, 68, 190, 38, 158, 0],
        "spider",
    )
    clear(r, 148.36, 152.44)
    # Hand the player straight from the high dash to the second carillon.
    for a in r.blocks:
        if a.kind == "quay" and abs(X.beat(a.r) - 148.22) < 0.001:
            a.r = X(148.31)
    instrument(
        r,
        "Daybreak",
        144.21,
        148.31,
        152.47,
        60,
        [
            (148.675, 1, False),
            (149.25, 1, True),
            (149.875, 2, True),
            (150.5, 0, False),
            (151.125, 1, True),
            (151.80, 0, True),
        ],
    )
    r.platform(152.47, 152.69, 30, kind="landing")
    for a in r.blocks:
        if a.kind == "spider" and abs(X.beat(a.l) - 152.47) < 0.001:
            a.l = X(152.69)
    for a in r.items:
        if a.i == 1331 and abs(X.beat(a.x) - 152.46) < 0.05:
            a.x = X(152.61)
            a.y = 92
            a.d[129] = 1.15


def place(p, r, debug):
    h = p.labels["natural surfaces"]
    for box in r.musicboxes:
        for j, k in enumerate(box.notes):
            g = p.group(f"{box.name} {j + 1} output note")
            k.group = p.group(f"{box.name} {j + 1} fork")
            # A single fixed target on another floor. Use the native ignore-X flag
            # so early and late presses stay on the original horizontal clock.
            p.dot(k.x, box.under(k.to) + 17, 1.1, ("bdcbb4", 0), -12, g=g)
            p.obj(
                3027,
                k.x,
                box.under(k.floor) + 20,
                {
                    11: 1,
                    36: 1,
                    51: g,
                    352: 1,
                    354: 1,
                    64: 1,
                    67: 1,
                    20: 0,
                    57: k.group,
                    128: 0.87,
                    129: 0.87,
                },
            )
            p.alpha(k.b - 2.75, k.group, 0)
            # Open access to one note at a time so the next orb cannot give away
            # which floor leads out. All floors have the same brass socket.
            p.alpha((box.notes[j - 1].b + 0.13) if j else k.b - 1.37, k.group, 1, 0.085)
            for floor, y in enumerate(box.lanes):
                gate = p.group(f"{box.name} {j + 1} shutter {floor}")
                k.gates.append(gate)
                solid_rect(p, k.wall, y + 35.5, 15, 69.7, h, gate)
                if floor == k.answer:
                    p.obj(
                        901,
                        k.x + 32,
                        y + 16,
                        {
                            11: 1,
                            36: 1,
                            20: 81,
                            10: k.delay * T,
                            30: 3,
                            85: 2,
                            28: 0,
                            29: 54,
                            51: gate,
                            128: 1.0,
                            129: 1.3,
                        },
                    )
                if debug:
                    p.rect(k.wall, y + 35.5, 16, 71, "bd6d50", 30, g=gate)
                    p.rect(k.wall, y + 2, 16, 4, "ffe5a7", 31, g=gate)
                    p.dot(k.x, y + 19, 23, "364969", 1)
                    p.dot(k.x, y + 19, 18, "0d1827", 2)
        if debug:
            # Explicit rehearsal code. The final treatment is a traveling music strip.
            for n, k in enumerate(box.notes):
                x = X(box.start - 0.32) + 26 * (n - (len(box.notes) - 1) * 0.5)
                if k.switch:
                    p.dot(x, 277, 18, "fcbd4d", 48)
                    p.dot(x, 277, 10, "151a2e", 49)
                else:
                    for z in (-43, 43):
                        p.rect(x, 277, 16, 3.7, "a6e3ec", 48, z)
