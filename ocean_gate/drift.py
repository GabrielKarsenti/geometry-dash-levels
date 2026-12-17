"""A raised opening, two memory locks and the sunset flight.

Operate on the actual geometry before painting or group compaction. Numbers
here are stable source ordinals after the W11 deck cuts. Old ordinals remain
useful to identify actors even after the unrelated shutters are cut.
"""

from dataclasses import dataclass, replace
from pathlib import Path

import canvas
from canvas import T
from layout import TITLE, X, make
from layout_groups import compact, tags
from route import Block
from score_cuts import END

from .shoals import apply, final, shifts
from .sluices import split_flights

NATIVE = 2158
LEFT, RIGHT, TOP, DRAFT = -79.5, 274.5, 90.0, 24.0
START_Y = TOP + 15
DROP = (3.25, 5.125, 9.5)
# The upper and lower contacts at a spider orb belong to different planes.
# List the hardware, including the J blocks and jump cues, with its own plane.
RISE = {
    90: (599, 667, 668, 669, 996, 997, 1271, 1272, 1273, 2074, 2145),
    60: (600, 602, 603, *range(670, 675), *range(998, 1001), *range(1274, 1278), 2075, 2146),
    30: (
        601,
        *range(604, 608),
        *range(675, 686),
        *range(1001, 1009),
        *range(1278, 1289),
        2076,
        2147,
        2148,
    ),
}
HEIGHT = {j: y for y, js in RISE.items() for j in js}
# In the score these three orb actions also used to move doors. They now
# operate the three pieces of the guardian's mask, all decoration.
MASK = {1131: 99.75, 1140: 128.48, 1155: 159}
ORIGINAL = {1732: 178.82, 1736: 182.37, 1740: 183.94, 1086: 186.58}


@dataclass(frozen=True)
class Passage:
    beat: float
    low: int
    high: int
    lead: float
    duration: float
    width: int


# The falling half of the phrase reaches the sea twice. Each lower stile
# retreats BELOW the ship's feet at the trough. Clear both possible holds.
EXTRA = (
    Passage(177.49, -10, 134, 1.53, 0.84, 18),
    Passage(179.76, 4, 146, 1.37, 0.78, 18),
    Passage(180.78, -22, 102, 1.38, 0.80, 18),
    Passage(181.55, -12, 156, 1.41, 0.80, 18),
    Passage(183.18, 68, 190, 1.35, 0.77, 18),
    Passage(184.58, 51, 147, 1.35, 0.76, 18),
    Passage(185.79, 66, 164, 1.32, 0.74, 18),
)
ORDER = sorted([*ORIGINAL.values(), *(f.beat for f in EXTRA)])


def elevate(p, r):
    delta = shifts(p)
    plates = {}
    items = {}
    spikes = {}
    for i, rise in HEIGHT.items():
        q = p.ob[i]
        x, _ = final(q, delta)
        if q[1] == 207:
            assert q[21] in (2, 3, 4)
            plates[round(x, 1)] = (rise, q[129] * 30)
        elif q[1] == 216:
            spikes[round(x, 1)] = rise
        elif q[1] == 1707:
            pass
        elif q[1] in (3628, 3624):
            assert q[20] == 3
        else:
            assert q[1] in (84, 3004, 1813, 36, 141, 1330)
            items[(q[1], round(x, 3))] = rise
        q[3] += rise
    assert len(HEIGHT) == sum(map(len, RISE.values()))
    start = []
    for block in r.blocks:
        if block.l < 0 < block.r:
            start.append(block)
        elif round(block.x, 1) in plates:
            rise, depth = plates.pop(round(block.x, 1))
            block.depth = depth
            block.y += rise
    assert len(start) == 1 and start[0].y == 0 and not plates, (start, plates)
    r.blocks.remove(start[0])
    ramp = Block(LEFT, RIGHT, TOP, 1, "float", DRAFT)
    ramp.g = 0
    r.blocks.append(ramp)
    for orb in r.items:
        orb.y += items.pop((orb.i, round(orb.x, 3)), 0)
    assert not items, items
    r.spines = [(x, y + spikes.pop(round(x, 1), 0), up, scale) for x, y, up, scale in r.spines]
    assert not spikes, spikes
    cue_heights = {p.ob[t][2]: HEIGHT[t] for t in (2074, 2075, 2076)}
    r.marks = [(x, y + cue_heights.get(round(x, 3), 0), a, k) for x, y, a, k in r.marks]
    for j, wheel in zip((i for i, o in enumerate(p.ob) if o[1] == 1707), r.wheels, strict=True):
        wheel.y += HEIGHT.get(j, 0)
    p.spawn_y = START_Y
    p.launch_index = len(p.ob)
    p.obj(
        207,
        ramp.x,
        TOP - DRAFT / 2,
        {
            20: 1,
            128: ramp.w / 30,
            129: DRAFT / 30,
            57: str(p.labels["natural surfaces"]),
            64: 1,
            67: 1,
            96: 1,
            24: 1,
            25: -15,
            21: 2,
            22: 2,
        },
    )
    marker = p.group("floating spawn")
    with p.place(layer=3):
        p.dot(0, p.spawn_y, 1.1, ("bdcbb4", 0), -12, g=marker, hd=False)
    p.alpha(0.002, marker, 0)


def flight(p):
    p.gallery = {j + d: beat for j, beat in ORIGINAL.items() for d in (0, 2)}
    p.more_doors = {}
    for arc in EXTRA:
        mid = (arc.low + arc.high) / 2
        stroke = (arc.high - arc.low) / 2
        assert stroke.is_integer()
        for side in (-1, 1):
            group = p.group(f"tideway {arc.beat} {side}")
            k = len(p.ob)
            p.gallery[k] = arc.beat
            p.more_doors[k] = (arc, side)
            # Match the editor's actual solid shape, layer and non-glow flags.
            height = mid + 66 if side < 0 else 430 - mid
            row = p.ob[1732 if side < 0 else 1734].copy()
            row.update(
                {
                    2: round(X(arc.beat), 3),
                    3: mid + side * height / 2,
                    128: arc.width / 30,
                    129: height / 30,
                    57: f"{p.labels['natural surfaces']}.{group}",
                }
            )
            p.ob.append(row)
            p.move(arc.beat - arc.lead, group, 0, side * stroke, arc.duration, ease=1)
            assert abs(p.ob[-1][10] - T * arc.duration) < 1e-6


def resolve(p, r):
    """Protect the same clicks with ordinary geometry in the open sections."""
    wheels = {
        j: q for j, q in zip((i for i, o in enumerate(p.ob) if o[1] == 1707), r.wheels, strict=True)
    }
    # Allow the full early spider transfer even when the upper plate is higher.
    wheels[1276].radius = 16
    p.ob[1276][32] = round(16 / 13.5, 4)
    # At the ship exit, make the same crest catch a missed spider drop.
    assert wheels[1369].y == 126
    wheels[1369].y -= 20
    p.ob[1369][3] -= 20
    # Let the last real attack from the manta cross the missed black orb arc.
    cast = p.volley[1648]
    assert cast.height == 146
    p.ob[cast.actor][29] -= 28
    p.volley[1648] = replace(cast, height=118)
    wheels[1648].y = 118
    # The downward tip occupies the missed path only. It sits beyond the
    # spider transfer, above the landing and before the next takeoff.
    tip = p.ob[672].copy()
    x = round(X(14.125) + 24, 3)
    tip.update({2: x, 3: 88, 32: 0.72, 57: str(p.labels["natural surfaces"])})
    p.lip_index = len(p.ob)
    p.ob.append(tip)
    r.spines.append((x, 88, -1, 0.72))
    # One ordinary tooth between the two lanes' swaps stops both players
    # riding their respective floors through the entire paired phrase.
    x = round(X(106.35), 3)
    p.ob.append({**tip, 2: x, 3: 13.5, 6: 0, 32: 0.9})
    r.spines.append((x, 13.5, 1, 0.9))

    # One spike on the leading edge of the raised platform. A path
    # omitting the consecutive yellow and black orbs lands directly here.
    block = p.ob[605]
    assert block[21] == 2 and abs(block[129] - 3) < 0.01
    x = round(block[2] - 15 * block[128] + 10.6, 3)
    p.ob.append({**tip, 2: x, 3: block[3] + 45 + 9.9, 6: 0, 32: 0.66, 57: block[57]})
    r.spines.append((x, 129.9, 1, 0.66))

    # The last black orb leads straight into the ship. Carry that event
    # through the portal to the *first real ship gate* instead of using an
    # extra door at the foot of the ball drop. The upper half opens on time.
    p.first_flight = next(j for j, (arc, s) in p.more_doors.items() if arc.beat == ORDER[0] and s == -1)
    assert p.ob[1163][1] == 3604 and p.ob[1163][430] == 39 and p.ob[1164][57] == p.ob[1163][51]
    q = p.ob[p.first_flight + 1]
    assert q[1] == 901 and q[29] == -72
    group = p.group("setting sun | last black")
    p.ob.append({**p.ob[1163], 51: group})
    q.update({2: round(X(175), 3), 10: T * 1.85, 30: 2, 57: group, 62: 1})
    p.spill = q[51]


def strip_locks(p, r):
    moves = {q[51]: i for i, q in enumerate(p.ob) if q[1] == 901}
    listeners = {q[51]: i for i, q in enumerate(p.ob) if q[1] == 3604}
    p.retired = set()
    p.old_doors = []
    p.mask_events = {}
    for j, q in enumerate(p.ob):
        if q[1] != 207 or q[21] not in (7, 9, 10, 11):
            continue
        if q[21] == 11:
            assert any(a.start < X.beat(q[2]) < a.end for a in r.musicboxes)
            continue
        if j in p.gallery:
            assert 176.42 < X.beat(q[2]) <= 186.581
            continue
        (handle,) = (g for g in tags(q) if g in moves)
        k = moves[handle]
        move = p.ob[k]
        p.retired.update((j, k))
        p.old_doors.append(j)
        if move.get(62):
            event = listeners[int(move[57])]
            if k in MASK:
                assert abs(X.beat(move[2]) - MASK[k]) < 0.001
                p.mask_events[k] = p.ob[event].copy()
            p.retired.add(event)
    assert len(p.old_doors) == 90 and len(p.retired) == 205
    assert p.mask_events.keys() == MASK.keys()
    p.slots = tuple(i for i in range(len(p.ob)) if i not in p.retired)
    p.row_by_slot = {s: i for i, s in enumerate(p.slots)}
    p.ob = [p.ob[s] for s in p.slots]
    p.events = [(X.beat(o[2]), o[1], o) for o in p.ob if o.get(36) and not o.get(11) and not o.get(62)]
    used = {g for q in p.ob for g in tags(q)}
    assert all(q[51] in used for q in p.ob if 51 in q)
    r.valves = {p.spill: 175}
    r.bolts = [b for b in r.bolts if b.group in used]
    r.open_water = {g for g in r.open_water if g in used}
    r.tide_gates = {g for g in r.tide_gates if g in used}


def before_rests(p, r):
    p.cuts = apply(p, r)
    assert len(p.ob) == NATIVE
    p.prior_flights = split_flights(p.ob)
    elevate(p, r)
    flight(p)
    resolve(p, r)
    strip_locks(p, r)


def stillwater(p, r):
    from .intervals import arrange

    before_rests(p, r)
    arrange(p, r, legacy=True)


def rebuild(p, r):
    from .intervals import arrange

    before_rests(p, r)
    arrange(p, r)


def export_plan(label):
    import gzip
    from xml.etree import ElementTree as ET

    from layout_safe import strip_desc
    from safe import flat, unpack

    from .atelier import SOURCE, contents, original

    stage, route = make()
    rebuild(stage, route)
    model = compact(stage)
    title, desc = canvas.TITLE, canvas.DESC
    name = label + "Projected"
    try:
        canvas.TITLE, canvas.DESC = TITLE, ""
        model.export(name, beats=END)
    finally:
        canvas.TITLE, canvas.DESC = title, desc
    path = Path("build", name + ".gmd")
    path.write_bytes(strip_desc(path.read_bytes()))
    base = Path("build", SOURCE + ".clicks").read_text().splitlines(keepends=True)
    assert len(base) == 200
    lines = [line for line in base if float(line.split()[0]) not in stage.rests]
    from .riptides import PHRASES

    lines = sorted(lines + [f"{t} {d}\n" for t, d in PHRASES], key=lambda s: float(s.split()[0]))
    assert len(lines) == len(route.touches)
    Path("build", name + ".clicks").write_text("".join(lines))
    # Build *only* the local check fixture used by layout_plan to validate
    # the source. It retains its original guard beyond the last input.
    raw = unpack(original()[0]["k4"].encode())
    test = flat(ET.parse(Path("build", SOURCE + "Check.gmd")).getroot())
    checked = unpack(test["k4"].encode())
    assert checked.startswith(raw) and len(checked) > len(raw)
    entry = contents(path)[0]
    joined = unpack(entry["k4"].encode()) + checked[len(raw) :]
    testfile = path.with_name(name + "Check.gmd")
    before = f"<k>k48</k><i>{entry['k48']}</i>".encode()
    after = f"<k>k48</k><i>{joined.count(';') - 1}</i>".encode()
    new = canvas.encode(gzip.compress(joined.encode(), mtime=0)).encode()
    testfile.write_bytes(path.read_bytes().replace(entry["k4"].encode(), new).replace(before, after))
    assert unpack(contents(testfile)[0]["k4"].encode()) == joined
    return name


def diagnostic(label):
    """Read back the marker used to start the physical simulation."""
    from layout_checkfile import decode
    from layout_rehearsal import course

    from .atelier import contents

    name = label + "Projected"
    p, r = course(
        name,
        prepare_geometry={"SunsetW14B": before_rests, "SunsetW15A": stillwater}.get(label, rebuild),
    )
    _, _, header, data = contents(Path("build", name + ".gmd"))
    parts = header.split(",")
    key = int(parts[parts.index("kA36") + 1])
    (point,) = (decode(o) for o in data if key in tags(decode(o)))
    assert point[1] == 3621 and point[2] == 0 and point[3] == p.spawn_y and not point.get(103)
    p.spawn_y = point[3]
    return p, r
