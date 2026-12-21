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
            from .riptides import CIRCUIT

            if i in CIRCUIT:
                continue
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
            if i not in self.remove and 51 in q and q[51] not in live:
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


def blackwater(a):
    # Once the violet slam has landed the ferry throws the cube up into the night.
    a.taps.update((14.5, 15.25))
    a.remove.update((1010, 1011, 2149, 1297, 1298, 1299, 1300))
    a.resize(496, right=X(14.96))
    a.spring(14.6, 30)

    # The partners chase one another up and down. Reunite on the ceiling,
    # return gravity automatically and let the ship leave the darkness.
    a.taps.add(38.25)
    a.remove.update((2041, 2042, 1361, 1362, 1363))
    a.move_item(946, x=X(38.24), y=263)
    xx = round(X(38.50), 3)
    a.r.items.append(Item(10, xx, 260, {}))
    a.added.append({**a.q[946], 1: 10, 2: xx, 3: 260})

    # Keep the boat visible and let the player play both notes. The first
    # bridge ends early, the second rises by half a block. Preserve the two
    # source slot numbers as jump cues instead of repurposing nearby gear.
    a.remove.update((575, 702))
    a.resize(574, right=X(47.78))
    a.resize(576, left=X(48.275), right=X(49.465), height=63)
    marker = a.q[2061]
    assert marker[1] == 3624
    (pad,) = [o for o in a.r.items if o.i == 35 and abs(X.beat(o.x - 25) - 48.817) < 0.001]
    a.r.items.remove(pad)
    (j,) = [i for i, q in enumerate(a.added) if q[1] == 35 and q[2] == pad.x]
    a.added[j] = {**marker, 2: round(X(47.5), 3), 3: 58}
    a.added.append({**marker, 2: round(X(49.25), 3), 3: 73})


def normal_mode(a):
    # Clear the suspended gable over the blue ring at the ferry.
    # Removing it here also retires its move trigger and both struts.
    gable = a.deck(611)
    assert gable.up == -1 and abs(gable.y - 212) < 0.01
    assert gable.l < a.q[1014][2] < gable.r and a.q[1014][1] == 84
    a.remove.add(611)
    # Keep both icons above the bottom edge on a wider screen. Move
    # the return zoom to the far side of the double passage.
    for j, value in ((1829, 0.696), (1831, 0.750), (1840, 0.699)):
        assert a.q[j][1] == 1913
        a.q[j][371] = value
    a.q[1830][2] = round(X(41.83), 3)
    a.q[1832][2] = round(X(79.15), 3)
    # Tested against the actual UFO, which crests higher than the spline.
    for idx, dy in (
        (127, 19),
        (129, 12),
        (147, 10),
        (148, -2),
        (149, 8),
        (150, -7),
        (151, 2),
        (152, -4),
        (153, 6),
        (154, -14),  # Leave clearance on the rising side of the fourth flap.
        (155, 6),
        (156, 5),
        (157, 3),
        (159, -5),
        (160, 6),
    ):
        lip = a.q[idx]
        assert lip[29] != 0 and abs(lip[29] + dy) > 1
        lip[29] += dy
        (wing,) = [v for v in a.r.forms if v.g == lip[51]]
        (tips,) = [v for v in a.r.arrays if v.g == lip[51]]
        wing.y += dy
        tips.points = [(x, y + dy, u, s) for x, y, u, s in tips.points]
    # The final descending mini-ship beat can undershoot at lower frame
    # rates. Move the cap, pillar and actual tip in the same carrier.
    rail = a.q[143]
    assert rail[29] == 48
    rail[29] -= 16
    (mast,) = [v for v in a.r.forms if v.g == rail[51]]
    (points,) = [v for v in a.r.arrays if v.g == rail[51]]
    mast.y -= 16
    points.points = [(x, y - 16, u, s) for x, y, u, s in points.points]
    # Widen the upside-down orb at the first transfer so that the
    # vertical impulse from the preceding blue orb can arrive early.
    a.move_item(1008, scale=1.25)
    # A shallow approach to the blue orb can miss the underside of its
    # sensor. Seat it between the low live arc and the ideal takeoff.
    a.move_item(1048, scale=1.21)
    a.move_item(1039, y=67, scale=1.26)
    a.move_item(1040, y=116, scale=1.29)
    a.move_item(1041, scale=1.225)
    # Catch a slightly later input as the avatar rises into the slam.
    a.move_item(1022, y=153, scale=1.57)
    a.remove.add(1468)
    # Leave a pair of teeth after the roof reversal. The first member
    # of the triplet caught a late inversion on the live ball.
    a.remove.update((747, 750))
    # Allow a little more time for the 42% gravity reversal. This lamp
    # used to catch the ball before the first knee after the attack.
    a.q[1478][3] += 40
    a.wheels[1478].y += 40
    a.q[1478][2] += 13
    a.wheels[1478].x += 13
    # Leave air above the ball when it starts to rise.
    a.q[1470][3] += 19
    a.wheels[1470].y += 19
    # Post-portal fish at 40%. Move the collision center, repaint the
    # target and recompute the dive from the guardian's animated fin.
    from .strikes import arm

    fish = a.p.volley[1472]
    a.q[1472][2] += 24
    a.q[fish.actor][29] -= 28
    a.wheels[1472].x += 24
    a.wheels[1472].y -= 28
    rows = [a.q.get(i, {1: 0}) for i in range(max(a.q) + 1)]
    shot = arm(rows, resocket={1472: fish.socket})[1472]
    # Make the split tolerant of a few extra frames of descending motion.
    # Keep both attack launches at the animated fin, stowing the second one
    # above the two balls while the new inverted player accelerates.
    for j, dx, dy in (
        (1477, 0, -20),
        (1479, -10, 53),
        (1481, 2, -17),
        (1484, 22, -18),
        (1488, 18, 14),
        (1492, 18, 1),
        (1576, 24, 1),
    ):
        a.q[j][2] += dx
        a.q[a.p.volley[j].actor][29] += dy
        a.wheels[j].x += dx
        a.wheels[j].y += dy
        a.p.volley[j] = arm(rows, resocket={j: a.p.volley[j].socket})[j]
    # The second ball can reach the roof before the old left jamb.
    # Give it a continuous ceiling before the next change of gravity.
    roof = a.q[626]
    left = final(roof, a.delta)[0] - 15 * roof[128]
    (surface,) = [b for b in a.r.blocks if b.g == 102 and abs(b.l - left) < 0.03]
    surface.l = X(104.19)
    apron = left - surface.l
    roof[2] = round(roof[2] - apron / 2, 5)
    roof[128] = round(roof[128] + apron / 30, 6)
    # The ball moves through the two outside shoulders. Real 60 Hz
    # trajectories cut both corners later than the continuous line.
    for j, dx, dy in ((1483, 7, -29), (1485, 25, 24)):
        a.q[j][2] += dx
        a.q[j][3] += dy
        a.wheels[j].x += dx
        a.wheels[j].y += dy
    a.move_item(1028, x=X(103.84), y=43)
    a.move_item(1029, x=X(104.80), y=216, tall=1.62)
    a.q[1480][2] += 19
    a.wheels[1480].x += 19
    # Opening slam. Leave both sides of the vertical line legible at 60Hz.
    for j, dx, dy in (
        (1273, -6, -7),
        (1274, 11, 7),
        (1286, -8, 18),
        (1487, 28, 0),
        (1489, 19, 3),
        (1491, 12, 18),
        (1495, 18, 3),
        (1504, 8, -14),
        (1505, 4, -18),
        (1514, 5, -21),
        (1551, 17, 19),
        (1568, -13, -14),
        (1574, -21, 12),
        (1575, -20, 7),
        (1577, -3, 8),
        (1620, -16, 3),
        (1621, 12, 0),
        (1475, -12, 7),
        (1476, 20, -21),
        (1506, 22, 10),
        (1519, 17, -24),
        (1520, -12, 20),
        (1539, 16, 20),
    ):
        a.q[j][2] += dx
        a.q[j][3] += dy
        a.wheels[j].x += dx
        a.wheels[j].y += dy
    # Both spider lifts land on the leading edge of the moving roof.
    # Increase the support window before the intended press as well.
    a.resize(597, left=X(136.34))
    a.resize(510, left=X(152.747))
    # Last single ledge before the cross-current. Give the cube a
    # whole extra pair of frames on the takeoff edge at 4x speed.
    a.resize(484, right=X(122.715))
    # Remove the second, high invisible bumper at the exit. The low
    # catch net below the water is still there across the full gap.
    a.remove.add(1521)
    # After the pink launch, lift over the pin, then dive under the shell.
    # Take the pin off its old moving foundation and clear the next takeoff.
    for j, beat, y in ((1517, 120.16, 22), (1516, 120.785, 124)):
        wheel = a.wheels[j]
        q = a.q[j]
        q[2] = wheel.x = round(X(beat), 3)
        if j == 1517:
            q[57] = ".".join(g for g in q[57].split(".") if int(g) != wheel.parent)
            wheel.parent = wheel.travel = 0
        wheel.y = y
        q[3] = y + wheel.travel
    # The little post after the black ring coincided with its landing.
    # The wider lantern beyond it still forces the robot to dive.
    a.remove.add(1571)
    a.move_item(952, scale=1.14)
    # An invisible catcher should never be inside a playable lane, even
    # for a frame. Bake the outgoing tide at its actual floor position.
    for j in range(1522, 1534):
        if j == 1527:
            continue
        rail = a.q[j]
        net = a.wheels[j]
        assert net.kind == "boil" and net.parent in (698, 699)
        rail[3] = round(net.y, 3)
        rail[57] = ".".join(t for t in rail[57].split(".") if int(t) != net.parent)
        net.parent = 0
        net.travel = 0
    # Move the small fish and the pendant together onto the run-up.
    # The speed jamb and the fish formerly shared a silhouette. The
    # fish is settled before the earliest grounded approach at this x.
    for j in (1670, 1671):
        axle = a.wheels[j]
        assert axle.kind in ("pin", "axle") and 32887 < axle.x < 32896
        a.q[j][2] = axle.x = 32854.0
    a.move_item(901, scale=1.13)
    a.move_item(902, scale=1.23)
    a.move_item(918, scale=1.14)
    assert shot.height == 63 and abs(X(shot.crossing) - X(fish.crossing) - 24) < 0.001
    a.p.volley[1472] = shot


# The opening sentries now stand singly, with the same active jumps.
# Remove the extra hitboxes as well as their art. Each of the original
# eighteen omitted-input tests must still fail on the same sentry.
OPENING = frozenset((668,671,678,682,683,684,1275,1276,1279,1284,1287,1289))

# Each little cluster looked like one large hazard in motion. Retain
# the one controlling the player's arc. Delete the others and their
# motion tracks, including the three at the first dual exit.
SPACING = frozenset((1306, 1310, 1313, 1334, 1341, 1345, 1348, 1351, 1359, 1360, 1368))
PRUNED = OPENING | SPACING

# Leave air between the fans, gateposts, orb rings and landing edges.
# The last curl sits above the two-sided walkway, clear of its lip.
RELIEF = {
    1277: (3, -4, 13.5), 1282: (-7, 1, 17.5), 1285: (-4, -9, 12),
    1288: (6, 1, 20.5), 1309: (-6, 4, 22), 1331: (-6, 3, 24), 1342: (-6, 10, 11.75),
}


def arrange(p, r, legacy=False, *, spacious=True):
    rest = Rest(p, r)
    for change in CHANGES:
        change(rest)
    if not legacy:
        normal_mode(rest)
        blackwater(rest)
        from . import riptides

        riptides.install(rest)
        if spacious:
            rest.remove.update(PRUNED)
            for k, (dx, dy, radius) in RELIEF.items():
                q, wheel = rest.q[k], rest.wheels[k]
                q[2] = round(q[2] + dx, 3)
                q[3] = round(q[3] + dy, 3)
                q[32] = round(radius / 13.5, 5)
                wheel.x += dx
                wheel.y += dy
                wheel.radius = radius
    rest.close()
    if not legacy:
        from .footing import subdivide

        riptides.finish(p, r)
        subdivide(p)
