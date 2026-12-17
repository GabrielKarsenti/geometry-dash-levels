"""The sea's five movements, each kept on its own plane until the music turns.

There is no double exposure. A layer of ink, sea or fire fills the distance
while the set changes. Foreground lights go out only during hands-off arcs.
"""

import itertools
from contextlib import contextmanager
from dataclasses import dataclass

from canvas import T
from layout import X
from layout_groups import tags


@dataclass(frozen=True)
class Passage:
    beat: float
    name: str
    tag: str
    # Tempo of the incoming cut, in beats, and its color at the join.
    ink: str
    close: float
    hold: float
    open: float
    # Whalesong follows the pad's lift. Shifting only the matte and the
    # painted plates leaves the musical accents and the mask strike fixed.
    lead: float = 0

    @property
    def cut(self):
        return self.beat + self.lead


# Closing the distance and dimming the lane are separate exposures. Each
# foreground envelope starts after release and ends ahead of the next press.
ARCS = {
    16: (14.36, 14.74, 16.34, 16.89),
    80: (78.53, 78.99, 79.94, 80.37),
    96: (95.23, 95.53, 96.10, 96.39),
    160: (159.38, 159.74, 160.34, 160.89),
}


def room(at, name, tag, ink, descent, reveal):
    _, a, b, _ = ARCS[at]
    return Passage(at, name, tag, ink, descent, b - a + 0.066, reveal, (a + b) * 0.5 - at)


SCENES = (
    Passage(0, "The missing sun", "eclipse", "02040a", 0, 0, 0),
    room(16, "The lantern crossing", "ferry", "000000", 1.57, 1.52),
    room(80, "The guardian wakes", "sanctum", "010611", 1.64, 1.26),
    room(96, "Fire on the water", "fire", "000000", 1.23, 1.17),
    # The broken mask is the last light before the return to the bay.
    room(160, "The homeward tide", "sunset", "01030b", 1.07, 1.47),
)


def blackout(p):
    """Remove object art at the trough while the real icon remains lit.

    Only sprite opacity is animated here. In particular no touch, alpha
    trigger, switch, camera, collision group, or HUD becomes a member.
    """
    from render_plan import ORBS, SPEED

    ignore = {n for a, b in p.plates.values() for n in range(a, b)}
    ignore.update(n for _, _, n in p.cover.values())
    p.arcs = {}
    p.foreground = []
    for n, q in enumerate(p.ob):
        native = n < p.start_rows
        if native:
            if q[1] == 3027 or q[1] not in (*ORBS, *SPEED, 35, 3624, 3628):
                continue
        elif 24 not in q or n in ignore:
            continue
        if len(p.arcs) % 7500 == 0:
            p.foreground.append(p.group(f"lamps | plane {len(p.foreground)}"))
        g = p.foreground[-1]
        p.arcs[n] = g
        assert len(tags(q)) < 10
        p.ob[n] = {**q, 57: ".".join(map(str, (*tags(q), g)))}
    for at, (start, a, b, end) in ARCS.items():
        distance = min(
            min(abs(s - end), abs(s + d - start))
            for s, d in p.route.touches
            if s < at + 5 and s > at - 5
        )
        assert distance > 0.05
        assert all(s + d < start or s > end + 0.51 for s, d in p.route.touches), at
        for g in p.foreground:
            ramp(p, g, start, a, 1, 0)
            ramp(p, g, b, end, 0, 1)


# All kicks, boss strikes and clicks remain on their original lanes. These
# waits are strictly for lamps, foreground characters and other local fades.
def ramp(p, group, at, to, a, b):
    d = to - at
    assert d > 0.15
    for t, h, f in ((0, 0.24, 0.118), (0.24, 0.52, 0.882), (0.76, 0.24, 1)):
        p.alpha(at + d * t, group, a + (b - a) * f, d * h - 0.008)


# These support the single primary view of each room. The art of a location
# follows its own lock even when the player's horizontal speed changes.
DRIFT = {
    "inlet | mountains": 3.05,
    "inlet | archway": 3.05,
    "inlet | islands": 6.84,
    "paint | sun on the spray": 3.05,
    "paint | first catch": 3.05,
    "ferry | river light": 2.2,
    "ferry | river smoke": 8.5,
    "ferry | homeward": -5.65,
    "twin | two carp": 5.75,
    "dive | bell": 9.4,
    "jellies | first bloom": 7.9,
    "daybreak | chamber": 3.25,
    "undertide | chamber": 3.25,
    "palace | gold roof": 4.85,
    "palace | embers": 13.1,
    "pearl | seabed": 6.1,
    "pearl | cetaceans": 15.73,
    "pearl | flotsam": 9.3,
    "return | last swim": -16.0,
    "return | festival": 11.5,
}
# Secondary performers follow the framed action inside the room. All other
# scenic layers run for the whole shot. Their appearance is cut by the master.
PERFORMERS = {
    "manta | swim",
    "sunset | last lanterns",
    "sunset | release",
    "bay | crane",
    "paint | swifts at sea",
    "inlet | shore",
}


def camera(p, name, start, stop, speed):
    key = getattr(p, "showing", None)
    if key is None or name in PERFORMERS or name.startswith("near | "):
        return max(start, 0.012), stop, speed, False
    a, b, _ = p.sets[key]
    # For the opening pieces start together so the sun and arch remain
    # centred from the first renderer frame. Leave the other rooms parked
    # beyond the first field of view until they join the scrolling camera.
    if key in ("ferry", "fire") and name not in ("ferry | homeward", "ferry | river smoke"):
        speed = min(2.45, max(-2.45, speed))
    return (
        max(0.012, a - 1.35),
        max(b + 0.25, 190 if key == "sunset" else b),
        DRIFT.get(name, speed),
        True,
    )


def begin(p):
    p.sets = {}
    p.plates = {}
    p.cover = {}
    p.showing = None
    p.mattes = {}
    p.room_movement = {}
    for i, c in enumerate(SCENES):
        b = SCENES[i + 1].beat if i + 1 < len(SCENES) else 188.36
        g = p.group("location | " + c.tag)
        p.sets[c.tag] = (c.beat, b, g)
        if c.beat:
            p.alpha(0.012, g, 0)
            p.alpha(c.cut, g, 1, min(0.07, c.hold * 0.22))
        if b < 187:
            h = SCENES[i + 1].hold
            # The alpha switch lives behind opaque ink, including two small
            # intervals of guard time for quantization and different tick rates.
            p.alpha(SCENES[i + 1].cut - min(0.096, h * 0.21), g, 0, 0.065)


@contextmanager
def location(p, key):
    assert p.showing is None
    _a, _b, g = p.sets[key]
    p.showing = key
    n = len(p.ob)
    with p.place(g=g):
        yield
    p.plates[key] = (n, len(p.ob))
    p.showing = None


def screen(p):
    from .tidechange import veil

    for c in SCENES[1:]:
        a = c.cut - c.hold * 0.5
        b = c.cut + c.hold * 0.5
        f = c.beat - 4.45
        # Park this ink outside the start camera. One move per passage,
        # with a generous overlap around both sides of the hinge.
        g = p.group("ink | " + c.tag)
        track = p.group("horizon | " + c.tag)
        p.move(f, track, 0, 0, 9.3, lock=True)
        p.alpha(0.016, g, 0)
        ramp(p, g, a - c.close, a, 0, 1)
        ramp(p, g, b, b + c.open, 1, 0)
        with p.place(X(f) + 92, 142, z=-297, g=[track, g], layer=49):
            n = len(p.ob)
            p.rect(0, 0, 1240, 930, c.ink)
            p.cover[c.tag] = (g, track, n)
        with p.place(X(f) + 92, 142, z=-296, g=track, layer=49):
            veil(p, c)
    # Verify every generated sprite belongs to the intended setting, including
    # the inverse masks, animated brushes and distant glints.
    for key, (lo, hi) in p.plates.items():
        group = p.sets[key][2]
        for q in p.ob[lo:hi]:
            if 24 not in q:
                continue
            assert group in tags(q), (key, q)
            z = 100 * (q[24] - 1) + q[25]
            # Reserve the start of B1 for the cover and the guardian. A stable
            # compressed order preserves the painting's relative brush depth.
            if z >= -500:
                assert z < 100, (key, z)
                q[24] = -3
                q[25] = round(-100 + (min(-1, z) + 500) * 0.396)
    p.scenic_spans = tuple(p.plates.values())


def inspect(p):
    """Audit serialized exposures at subframe precision, including LDM."""
    from collections import Counter, defaultdict

    from .homecoming import CUT

    assert tuple(p.plates) == tuple(k.tag for k in SCENES)
    ids = {g for a, b, g in p.sets.values()}
    assert len(ids) == len(SCENES) and len(p.cover) == len(SCENES) - 1
    cmds = defaultdict(list)
    for q in p.ob:
        if q[1] == 1007:
            cmds[q[51]].append((X.beat(q[2]), q[10] / T, q[35]))

    def val(g, b):
        v = 1.0
        for at, d, z in sorted(cmds[g]):
            if at > b:
                break
            if d and b < at + d:
                return v + (z - v) * (b - at) / d
            v = z
        return v

    counts = {}
    log = []
    for key, (a, b, g) in p.sets.items():
        lo, hi = p.plates[key]
        items = [q for q in p.ob[lo:hi] if 24 in q]
        assert items and all(set(tags(q)) & ids == {g} for q in items)
        assert all(q[24] < -1 or (q[24] == -1 and q[25] < -97) for q in items)
        assert val(g, a + 3.8) == 1 and val(g, b - 3.8) == 1
        assert len(cmds[g]) == (0 if a == 0 else 2) + int(b < 187)
        assert all(x + d <= y + 0.003 for (x, d, _), (y, _, _) in itertools.pairwise(sorted(cmds[g])))
        counts[key] = dict(Counter("detail" if q.get(103) else "always" for q in items))
        assert counts[key]["always"] > 60
    samples = 0
    for prev, c in itertools.pairwise(SCENES):
        g, t, n = p.cover[c.tag]
        obj = p.ob[n]
        assert obj[1] == 211 and set(tags(obj)) == {g, t} and obj[24] == -1 and obj[25] == -97
        assert obj[128] * 30 > 1120 and obj[129] * 30 > 800
        assert not obj.get(103)
        assert len(cmds[g]) == 7
        assert val(g, c.beat - 4.30) == 0 and val(g, c.beat + 4.30) < 1e-4
        assert not any(q.get(103) for q in p.ob if q[1] in (1007, 901) and q[51] in (t, g))
        inv = p.sets[prev.tag][2]
        new = p.sets[c.tag][2]
        minimum = 1
        for j in range(-4100, 4101):
            b = c.beat + j * 0.001
            old = val(inv, b)
            incoming = val(new, b)
            assert old * incoming == 0, (c.tag, b, old, incoming)
            if old < 1 and incoming < 1:
                minimum = min(minimum, val(g, b))
                assert val(g, b) > 0.998, (c.tag, b, old, incoming, val(g, b))
            samples += 1
        log.append(
            {
                "beat": c.beat,
                "at_s": round(c.beat * T, 4),
                "matte_s": round(c.cut * T, 4),
                "name": c.name,
                "key": c.tag,
                "color": c.ink,
                "close_s": round(c.close * T, 4),
                "hold_s": round(c.hold * T, 4),
                "reveal_s": round(c.open * T, 4),
                "min_cover": round(minimum, 5),
            }
        )
    assert abs(CUT - p.sets["sunset"][1]) < 0.01
    return {
        "scenes": len(p.plates),
        "overlapping_scenes": 0,
        "inspected": samples,
        "transitions": log,
        "sprites": counts,
    }
