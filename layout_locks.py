"""The two carillon locks. A memory code moves the player through real stacked routes."""

from dataclasses import dataclass, field

from layout_channels import solid_rect
from route import X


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
        return X(self.b + (0.375 if self.b < 100 else 0.25))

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


def place(p, r, debug):
    h = p.labels["natural surfaces"]
    for box in r.musicboxes:
        # Use local wall offsets without changing the decorated level’s Note class.
        box.notes = [Note(k.b, k.floor, k.to, k.switch, k.layer) for k in box.notes]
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
                    128: 0.72,
                    129: 1.10,
                },
            )
            p.alpha(k.b - 2.75, k.group, 0)
            # Open access to one note at a time so the next orb cannot give away
            # which floor leads out. All floors have the same brass socket.
            p.alpha((box.notes[j - 1].b + 0.13) if j else k.b - 1.37, k.group, 1, 0.085)
            # Two closed lanes sharing a divider can use one uninterrupted
            # slab. Only the correct lane needs a separate moving shutter.
            floor = 0
            while floor < len(box.lanes):
                tall = floor + 1 < len(box.lanes) and k.answer not in (floor, floor + 1)
                span = 2 if tall else 1
                gate = p.group(f"{box.name} {j + 1} shutter {floor}")
                k.gates.extend([gate] * span)
                height = box.lanes[floor + span - 1] - box.lanes[floor]
                solid_rect(p, k.wall, box.lanes[floor] + 35.5 + height / 2, 15, 69.7 + height, h, gate)
                if floor == k.answer:
                    # The gate is entirely open once an icon can reach it.
                    p.move(k.b - 0.10, gate, 0, 82, 0.188, ease=3)
                floor += span
            assert len(k.gates) == len(box.lanes)
