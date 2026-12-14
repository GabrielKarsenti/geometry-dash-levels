"""Play plane. Dressing is registered to each serialized object's pre-move transform."""

from layout import X
from render_plan import ORBS, PORTALS, SPEED
from vectors import gem

from . import locks, menagerie, thresholds
from .atelier import GOLD, SUN, blade, shape_size
from .points import fang, hazard, species
from .porcelain import face
from .reefgems import pane as latch
from .regalia import pearl

BASALT = "071223"
ENAMEL = "101e33"
SHADE = "081427"
GILT = "b17243"
FIRE = "ff7453"
RIM = "ffb063"
VINE = "723c45"
JADE = "277176"


def distance(p, b):
    """Let the used portal sink into the fog and bring back the way out
    after the final decision. The active portal always runs at full light."""
    for case in p.route.musicboxes:
        t = case.start
        stop = case.end
        if t - 0.44 < b < t + 0.16:
            g = p.group()
            p.alpha(t + 0.19, g, 0.17, 0.31)
            p.alpha(stop + 0.25, g, 1, 1)
            return [g]
        if stop < b < stop + 0.37:
            g = p.group()
            p.alpha(t - 1.16, g, 0.18, 0.36)
            p.alpha(case.notes[-1].b - 0.03, g, 1, 0.42)
            return [g]
    return []


def traffic(p):
    thresholds.entrances(p)
    # Stop blocks and J blocks retain their normal behavior and have no illustration.
    for idx, o in enumerate(p.builtins):
        i, x, y = o[1], o[2], o[3]
        first = len(p.ob)
        b = X.beat(x)
        if i in ORBS:
            s = o.get(32, 1)
            # Leave late-revealed memory rings on their original reveal group.
            with p.place(
                x, y, g=p.companions(o) + ([p.tide_out] if b >= 184.8 else []), s=s, z=-14, layer=35
            ):
                pearl(p, i, b, o)
                if x in p.keys:
                    locks.key(p, p.keys[x])
        elif i in PORTALS:
            dim = distance(p, b)
            first = len(p.ob)
            with p.place(x, y, z=-13, layer=36, g=p.companions(o) + dim):
                thresholds.aperture(p, idx, i, x, 45 * o.get(129, 1), o.get(128, 1))
        elif i in SPEED:
            hue, cnt = SPEED[i]
            dim = distance(p, b)
            first = len(p.ob)
            with p.place(x, y, z=-18, layer=34, g=dim):
                h = o.get(129, 1) * 16 + 3
                thresholds.slipstream(p, idx, i, b, hue, cnt, h)
        elif i == 35:
            with p.place(x, y, z=-14, layer=34):
                p.rect(0, 0, 35, 5, BASALT, 1)
                p.rect(0, -1, 32, 2, GOLD, 2)
                for u in (-1, 1):
                    gem(p, 17 * u, 3, 3, 8, SUN, 3)
                p.glow(0, 1, 44, 13, "ffcd45", 4, 0.61)
        elif i in (3624, 3628) and o.get(20) == 3:
            # A dark keyline reads over the bright water and the final sky.
            with p.place(x, y, layer=33, z=6):
                if i == 3624:
                    gem(p, 0, 0, 10.8, 14.5, BASALT, 1)
                    gem(p, 0, 0, 4.1, 6.4, "fff6c1", 5, hd=True)
                    p.glow(0, 0, 31, 31, "ffac32", 2, 0.28, hd=True)
                else:
                    blade(p, 0, 0, 13.5, 11.3, BASALT, 1, -o.get(6, 0))

        if len(p.ob) > first:
            p.orb_bindings[idx] = (first, len(p.ob))


def cast(p):
    from .undertow_attack import armaments

    armaments(p)
    moves = {o[51]: o.get(29, 0) for o in p.builtins if o[1] == 901}
    drift = {o[51]: o.get(28, 0) for o in p.builtins if o[1] == 901}
    wheels = iter(p.route.wheels)
    p.anatomy = {}
    p.temper = {}
    j = 0
    for idx, o in enumerate(p.builtins):
        i = o[1]
        if i not in (207, 216, 1707):
            continue
        x, y = o[2], o[3]
        w, h = shape_size(o)
        gs = p.companions(o)
        first = len(p.ob)
        b = X.beat(x + sum(drift.get(g, 0) for g in gs))
        if b > 184.55:
            gs.append(p.gate_out if b > 186.5 else p.tide_out)
        if i == 207:
            c = o[21]
            if x + w * 0.5 > p.end_x:
                # Store the last door's engraving slightly upstream to keep
                # the native finish identical. It follows the same moving jaw.
                inset = p.group(f"horizon | arch trim {idx}")
                p.move(176.1, inset, 150, 0, 0.75)
                gs.append(inset)
                x -= 150
            if c in (7, 9, 10, 11):
                # Face the retracting end of a door. Only the actual moving
                # barrier is clad, not its opening.
                gate = p.sockets.get(idx)
                u = gate.u if gate else -1
                if gate and p.seats[idx].paint:
                    gs.append(p.seats[idx].paint)
                with p.place(x, y, g=gs, z=-42 if c == 11 else -79, layer=32):
                    if c == 11 and h > 90:
                        p.rect(0, 0, w, h, "101a2c", 0)
                        for off in (-43.5, 43.5):
                            with p.place(y=off):
                                latch(p, w, h - 87, -1, True, False, b)
                    elif gate and gate.kind in ("flight", "split"):
                        # Only the polished front emerges from the fixed casing.
                        # The heel is always beyond its mouth in both poses.
                        # Keep the back section as an exact, lightly tinted glass
                        # footprint with a reflected seam at each physical edge.
                        length = min(h, (y - p.seats[idx].keeper) * u + h / 2 + 8.5)
                        assert 25 < length <= h
                        p.rect(0, 0, w, h, ("174158", 0.078))
                        back = h - length
                        if back > 0.3:
                            for side in (-1, 1):
                                p.rect(
                                    side * (w * 0.5 - 0.37),
                                    -u * length * 0.5,
                                    0.69,
                                    back,
                                    ("5793a5", 0.18),
                                    1,
                                )
                        with p.place(y=u * back * 0.5):
                            latch(p, w, length, u, False, c in (9, 10), b)
                            locks.caplight(p, gate, w, length)
                        p.trimmed = getattr(p, "trimmed", {})
                        p.trimmed[idx] = length
                    else:
                        latch(p, w, h, u, c == 11, c in (9, 10), b)
                        if gate and c != 11:
                            locks.caplight(p, gate, w, h)
            else:
                u = -1 if c == 3 or (c == 4 and h > 128) else 1
                final_y = y + sum(moves.get(g, 0) for g in gs)
                floating = final_y > h / 2 + 2 and final_y + h / 2 < 375
                with p.place(x, y, g=gs, z=-79, layer=30):
                    face(p, w, h, u, b, idx, floating)
        elif i == 216:
            with p.place(x, y, g=gs, z=-87, layer=31, hd=True):
                if 26 < b < 65 or 81 < b < 146 or b > 151:
                    p.shape(1888, 0, 0, w * 2.43, h * 2.44, ("030e28", 0.72), -12)
                coat = menagerie.barb(species(b, o.get(6, 0) == 180), b)
                p.glow(0, 0, w * 1.91, h * 1.71, menagerie.SEA[coat], 0, 0.34)
            first = len(p.ob)
            with p.place(x, y, g=gs, z=-20, layer=31):
                fang(p, w, h, o.get(6, 0) == 180, idx, b)
        elif i == 1707:
            wheel = next(wheels)
            assert abs(wheel.x - X(b)) < 0.004
            if idx in p.volley:
                gs.append(p.armaments[idx])
            with p.place(x, y, g=gs, z=-87, layer=31, hd=True):
                if 26 < b < 65 or 81 < b < 146 or b > 151:
                    # Negative fill beneath the ruby, like the shadow under a brass setting.
                    p.shape(
                        1888,
                        0,
                        0,
                        w * 2.69,
                        h * 2.72,
                        ("030e28", 0.85 if 111.5 < b < 128 or b > 158 else 0.64),
                        -12,
                    )
                p.glow(0, 0, w * 1.82, h * 1.9, menagerie.cast()[idx].glow, 0, 0.34)
            if idx in p.volley:
                from .undertow_attack import stream

                with p.place(x, y, g=gs, z=-83, layer=31):
                    stream(p, p.volley[idx])
            first = len(p.ob)
            # Raised heads own the foreground when pincers overlap the face.
            rank = {"crab": 0, "ray": 1, "moray": 1, "claw": 3, "spine": 3}.get(
                menagerie.cast()[idx].name, 2
            )
            with p.place(x, y, g=gs, z=-49 + (3 - rank) * 8, layer=31):
                hazard(p, idx)
            j += 1
        p.skin_bindings[idx] = (first, len(p.ob))
    assert j == len(p.route.wheels)
