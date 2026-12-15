"""Play plane. Dressing is registered to each serialized object's pre-move transform."""

from layout import X
from render_plan import ORBS, PORTALS, SPEED
from vectors import gem

from . import locks, pylons, thresholds, wakes
from .atelier import GOLD, SUN, blade, shape_size
from .porcelain import face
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
    from .clearwater import sweep
    from .inkshore import foot
    from .toriiwork import stays

    wakes.setup(p)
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
        if idx == p.launch_index:
            from .landing import launch

            with p.place(x, y + h * 0.5, z=-70, layer=30, g=gs):
                launch(p, w)
            p.skin_bindings[idx] = (first, len(p.ob))
            continue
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
                    pylons.panel(p, w, h, u, b, idx, gate)
            else:
                u = -1 if c == 3 or (c == 4 and h > 128) else 1
                final_y = y + sum(moves.get(g, 0) for g in gs)
                floating = final_y > h / 2 + 2 and final_y + h / 2 < 375
                with p.place(x, y, g=gs, z=-79, layer=30):
                    pylons.foot(p, idx, b, w, h, u, floating)
                    face(p, w, h, u, b, idx, floating)
        elif i == 216:
            with p.place(x, y, g=gs, z=-25, layer=31):
                wakes.spike(p, w, h, o.get(6, 0) == 180, idx, b)
        elif i == 1707:
            wheel = next(wheels)
            assert abs(wheel.x - X(b)) < 0.004
            if idx in p.volley:
                from .undertow_attack import stream

                gs.append(p.armaments[idx])
                with p.place(x, y, g=gs, z=-83, layer=31):
                    stream(p, p.volley[idx])
            first = len(p.ob)
            with p.place(x, y, g=gs):
                stays(p, idx, sweep()[idx])
                foot(p, idx)
                pylons.gallery(p, idx)
            first = len(p.ob)
            fg = wakes.roles()[idx] in wakes.SWIMMERS or idx in p.volley
            # A gate slides into the socket behind the stationary weight.
            # Keep the entire lit face in front if the two silhouettes meet.
            post = sweep()[idx].beat >= 176.02
            with p.place(x, y, g=gs, z=-32 if post else -37 if fg else -54, layer=31):
                wakes.draw(p, idx)
            j += 1
        p.skin_bindings[idx] = (first, len(p.ob))
    assert j == len(p.route.wheels)
