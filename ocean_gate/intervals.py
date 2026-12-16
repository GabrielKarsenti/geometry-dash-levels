"""Seven short rests in the playable score. Stable actor IDs refer to the raised course.

Edit the mechanical and the diagnostic surfaces together, before any of the
decoration is built. Keep the original tempo, speed changes, interactive
mask, memory choices and final flight. No disabled player controls.
"""

from collections import Counter
from dataclasses import dataclass, field, replace

from layout import X
from layout_groups import tags, targets
from route import Block, Item

from .shoals import final, shifts


@dataclass
class Rest:
    p: object
    r: object
    remove: set = field(default_factory=set)
    taps: set = field(default_factory=set)
    added: list = field(default_factory=list)

    def __post_init__(self):
        self.q = dict(zip(self.p.slots, self.p.ob, strict=True))
        self.delta = shifts(self.p)
        self.items = {}
        for item in self.r.items:
            match = [
                i
                for i, q in self.q.items()
                if item.i == q[1] and abs(item.x - q[2]) < 0.002 and abs(item.y - q[3]) < 0.002
            ]
            assert len(match) == 1, (item, match)
            self.items[match[0]] = item
        self.wheels = dict(
            zip((i for i, q in self.q.items() if q[1] == 1707), self.r.wheels, strict=True)
        )
        self.decks = {}

    def deck(self, i):
        if i not in self.decks:
            q = self.q[i]
            x, y = final(q, self.delta)
            matches = [
                b
                for b in self.r.blocks
                if abs(b.x - x) < 0.01
                and abs(b.w - 30 * q[128]) < 0.05
                and abs(y + 15 * q[129] * b.up - b.y) < 0.005
            ]
            assert len(matches) == 1, (i, x, y, matches)
            self.decks[i] = matches[0]
        return self.decks[i]

    def resize(self, i, *, left=None, right=None, height=None):
        deck = self.deck(i)
        q = self.q[i]
        x, y = final(q, self.delta)
        if left is not None:
            deck.l = left
        if right is not None:
            deck.r = right
        q[2] = round(q[2] + deck.x - x, 3)
        q[128] = round(deck.w / 30, 6)
        if height is not None:
            deck.y = height
            h = height if deck.up > 0 else 422 - height
            if deck.depth:
                deck.depth = h
            q[3] = round(q[3] + height - deck.up * h / 2 - y, 3)
            q[129] = round(h / 30, 6)
        assert 0.4 < q[128] < 12

    def pier(self, l, r, y, d=21):
        assert 21 < r - l < 300
        b = Block(l, r, y, 1, "pontoon", d)
        b.g = 0
        self.r.blocks.append(b)
        self.added.append(
            {
                **self.q[self.p.launch_index],
                2: round(b.x, 3),
                3: y - d / 2,
                128: round(b.w / 30, 6),
                129: round(d / 30, 6),
            }
        )

    def move_item(self, i, *, y=None, x=None, **kw):
        item = self.items[i]
        q = self.q[i]
        if y is not None:
            q[3] = item.y = y
        if x is not None:
            q[2] = item.x = round(x, 3)
        for k, v in kw.items():
            key = {"scale": 32, "tall": 129, "wide": 128}[k]
            item.d[key] = q[key] = v

    def spring(self, beat, y):
        x = round(X(beat) + 25, 3)
        self.r.items.append(Item(35, x, y, {}))
        self.added.append({**self.q[905], 2: x, 3: y})

    def close(self):
        p, r = self.p, self.r
        assert self.remove <= self.q.keys() and not self.remove.intersection(p.volley)
        removed_items = set()
        for i in self.remove:
            q = self.q[i]
            if q[1] == 207:
                r.blocks.remove(self.deck(i))
            elif q[1] == 1707:
                r.wheels.remove(self.wheels[i])
            elif q[1] == 216:
                x, y = final(q, self.delta)
                base = y - (1 if not q.get(6) else -1) * q.get(32, 1) * 15
                matches = [v for v in r.spines if abs(v[0] - x) < 0.01 and abs(v[1] - base) < 0.01]
                assert len(matches) == 1, (i, x, y, base)
                r.spines.remove(matches[0])
            elif i in self.items:
                removed_items.add(id(self.items[i]))
            else:
                assert q[1] in (3628, 3624), (i, q)
        r.items = [i for i in r.items if id(i) not in removed_items]
        assert self.taps <= {b for b, d in r.touches}
        r.touches = [(b, d) for b, d in r.touches if b not in self.taps]
        r.marks = [m for m in r.marks if not any(abs(m[0] - X(t)) < 0.005 for t in self.taps)]
        live = {j for i, q in self.q.items() if i not in self.remove for j in tags(q)}
        for i, q in self.q.items():
            if 51 in q and q[51] not in live:
                assert q[1] == 901 and not q.get(62)
                self.remove.add(i)
        p.rests = tuple(sorted(self.taps))
        p.excised = tuple(sorted(self.remove))
        p.rest_counts = dict(Counter(self.q[i][1] for i in self.remove))
        p.rest_start = max(self.q) + 1
        for i, q in enumerate(self.added, p.rest_start):
            self.q[i] = q
        p.slots = tuple(i for i in self.q if i not in self.remove)
        p.row_by_slot = {i: j for j, i in enumerate(p.slots)}
        p.ob = [self.q[i] for i in p.slots]
        p.events = [
            (X.beat(q[2]), q[1], q) for q in p.ob if q.get(36) and not q.get(11) and not q.get(62)
        ]
        targets(p.ob)


def ferry(a):
    # Drop onto the bow. There is no robot hop, no saw pair and no second
    # mode change to read while the little elevator rises under the ball.
    a.taps.add(16)
    a.remove.update([908, 2006, 1301, 1302, 1303])
    a.move_item(1012, y=44)
    a.move_item(1013, x=X(17.234))
    a.pier(X(15.31), a.deck(609).l - 2, 29)


def bridge(a):
    # One uninterrupted roll until the partner splits off. Settle on y=0
    # before spawning the reflected lane so its launch height is unchanged.
    a.taps.update([27.875, 28.375])
    a.remove.update([2023, 549, 938, 939, 2133, 1332, 1333])
    a.pier(X(27.19), X(28.15), 26)
    a.move_item(894, x=X(27.84))


def bloom(a):
    # Keep the ship-to-cube slam. The old jump, dash orb and stop block
    # made the first glimpse of the jellyfish depend on a blind hold.
    # Relax the last descending coral before the bell. Releasing in the
    # old two-frame window could clip the crown just before the handoff.
    lip = a.q[146]
    assert lip[51] == 166 and lip[29] == -48
    lip[29] += 8
    (wing,) = [v for v in a.r.forms if v.g == 166]
    (tips,) = [v for v in a.r.arrays if v.g == 166]
    wing.y += 8
    tips.points = [(x, y + 8, u, s) for x, y, u, s in tips.points]
    a.taps.update([47.5, 48])
    a.remove.update([2061, 963, 964, 1370, 1371, 577, 703, 704, 705, 706])
    a.resize(574, right=X(47.98))
    a.resize(576, left=X(47.98), right=X(49.09), height=48)
    a.spring(48.817, 48)
    # Match the broad vertical reach of the downward spider ring at 47.
    # The new arc is falling fast by this point. The cue tracks its center.
    assert a.q[965][32] == a.items[965].d[32] == 1.2
    del a.q[965][32], a.items[965].d[32]
    a.move_item(965, y=102, wide=1.29, tall=2.35)
    a.q[2139][3] = 130


def moon(a):
    # A low causeway carries the last ball slam into a single spider
    # entrance. Leave the first choice and every memory note intact.
    a.taps.update([64.375, 65])
    a.remove.update([985, 1396, 1397, 1398, 1399, 2055, 2056])
    a.move_item(984, y=95)
    a.move_item(896, y=89)
    a.pier(X(62.56), X(64.09), 80, 27)
    a.resize(570, left=X(64.09))
    a.resize(569, left=X(64.973))


def fire(a):
    # The guardian rises out of the dark. A launch from a level deck
    # replaces the jump/red-orb double and clears the first real shot.
    a.taps.update([96, 96.5])
    a.remove.update([2080, 1019, 1458, 1459, 1461, 615, 725, 726, 727, 728])
    a.pier(X(94.97), X(96.548), 54, 27)
    a.q[1065][3] = 69
    a.spring(96.34, 54)
    # Release from the underside of the mask. The golden charge used to
    # happen inside the pink dash, making the first active cue hard to read.
    from .strikes import arm

    rows = [a.q.get(i, {1: 0}) for i in range(max(a.q) + 1)]
    original = a.p.volley[1462]
    shot = arm(rows, resocket={1462: (0, -13)})[1462]
    assert shot.height == original.height and shot.crossing == original.crossing
    a.p.volley[1462] = shot


def palace(a):
    # Separate the two portals. Let the pink orb land on a high gallery,
    # then carry the cube under the same sequence of two head strikes.
    a.taps.add(112.5)
    a.remove.update([1498, 1499, 1500, 1501, 772, 773, 2102])
    a.move_item(1037, x=X(111.565), y=105)
    a.move_item(1038, x=X(112.93), y=109)
    a.pier(X(111.378), X(112.29), 88, 26)
    a.pier(X(112.326), a.deck(642).l - 3, 84, 27)
    shot = a.p.volley[1497]
    assert shot.height == 144
    a.q[shot.actor][29] += 32
    a.p.volley[1497] = replace(shot, height=176)
    a.wheels[1497].y = 176


def pearl(a):
    # Unwind the pair before the second mask. Its black ring remains
    # exactly on the old musical accent and the shot still meets the arc.
    a.taps.update([127.5, 128])
    a.remove.update([2003, 903, 1558, 1559, 1560, 1563])
    a.resize(488, right=X(128.028))
    a.spring(127.827, 30)
    a.move_item(935, y=187, scale=1.12)
    a.q[2131][3] = 159


CHANGES = (ferry, bridge, bloom, moon, fire, palace, pearl)


def arrange(p, r):
    rest = Rest(p, r)
    for change in CHANGES:
        change(rest)
    rest.close()
