"""Rig drawings on the real moving parent of each creature.

A swim stroke leads with the trunk. Flexible surfaces follow it, sometimes
in opposition. The shell edges, valves, pincers and trailing fingers have
separate keys. All joints pivot about the same centre as the live shape.
Their transform is additive, so scale and bank never tear the fins loose.
"""

from dataclasses import dataclass
from itertools import pairwise
from math import atan2, degrees, radians

import numpy as np

from layout import X
from layout_groups import tags

from .atelier import pivot, simulation
from .clearwater import sweep

# In strokes of a beat. Unit = degrees except for the pulsing bell.
# Three poses before reaching the player and one stroke out of view.
BANK = {
    "sail": (4.5, -6, 6.2, -5),
    "veil": (7, -9, 8.6, -8),
    "bell": (-9, 4, -5, 6),
    "raylet": (7, -7, 6.3, -7),
    "jaw": (4.0, -8.0, 5.0, -7.0),
    "fin": (5.0, -7.0, 6.0, -8.0),
    "plunge": (-6, 7.8, -7, 8),
    "rise": (7, -9, 6, -7),
    "fish": (8.2, -10.5, 7.6, -9),
    "dart": (3, -5, 13, -7),
    "lion": (-7.6, 6.4, -9.5, 12),
    "moray": (7.6, -12.4, 7, -8),
    "ray": (-6.2, 10.5, -5, 8),
    "squid": (-12, 7, -4.3, 9),
    "jelly": (-5, 4, -3, 5),
    "turtle": (5, -7, 3, -5.3),
    "crane": (6, -5, 3.3, -5),
    "octopus": (6, -9, 7, -3),
    "star": (-20, -7, 7, 19),
    "crest": (5.5, -7, -3, 5),
    "conch": (-5.6, 4.1, 1.8, -6),
    "dragon": (7.6, -8.2, 4.9, -6),
}
FIN = {
    "sail": (-13.8, 13.2, -10.2, 14),
    "veil": (12, -15, 13, -12),
    "bell": (11, -9, 9, -10),
    "raylet": (-14, 10, -13, 12),
    "foam": (-8, 11, -9, 7),
    "dragonfire": (-10, 13, -10, 11),
    "fish": (-14, 16, -12.6, 14.5),
    "dart": (-8.5, 16, -14, 10.5),
    "moray": (-14.5, 11, -10, 13.7),
    "lion": (16, -13.4, 12, -8.5),
    "squid": (13, 0.5, -9.2, 8),
    "jelly": (14, -10.6, 8.3, -12),
    "ray": (-13.5, 11.5, -9.5, 13.9),
    "turtle": (-10.2, 14, 6, -11),
    "crane": (10.2, -12, 7.4, -10),
    "octopus": (13, -12.8, 7.4, -10),
    "tentacle": (-4, 7, -4, 6),
    "ribbonfish": (-4, 8, -6, 6),
    "crab": (-9.2, 5.7, -8, 8),
    "claw": (6.5, 7.2, -9.3, 6),
    "anemone": (-8, 0, 7.1, -9),
    "clam": (-5.6, 7, 5.8, -4.8),
}
PROFILES = {
    "bell": (-0.095, 0.025, -0.126, 0.012),
    "whip": (9.6, -13.1, 13.8, -9),
    "jaw": (6.6, -6, 9, -7),
    "fan": (-8, 7.3, -11, 7),
}


@dataclass(frozen=True)
class Stroke:
    axis: int
    start: float
    entry: float
    exit: float
    bank: int
    limbs: dict
    roots: dict
    radius: float
    near: float
    source: int
    name: str


def bind(q, g):
    assert g not in tags(q)
    q[57] = ".".join(map(str, (*tags(q), g)))


def clock(p, i, c):
    m = simulation()[0]
    # Use the actual relative X for drifting hazards. Anticipation is
    # completely paid off before either player can meet any extremity.
    q = p.builtins[i]
    x = next((m.relx[g] for g in tags(m.p.ob[m.p.row_by_slot[i]]) if g in m.relx), m.x)
    side = (3.4 if p.inhabitants[i] in ("sail", "veil", "bell", "raylet") else 1.79) * c.radius + 24.5
    near, far = np.searchsorted(x, [q[2] - side, q[2] + side])
    entry = float(m.b[max(0, near - 1)]) - 0.016
    leave = float(m.b[min(len(x) - 1, far + 1)]) + 0.013
    lead = min(2.36, max(0.8, entry - X.beat(max(1, q[2] - 350))))
    t = max(0.026, entry - lead)
    if i in p.volley:
        cast = p.volley[i]
        t = cast.launch - 0.16
        assert t < entry - 0.113, (i, t, entry)
    return t, entry, leave


def track(p, seq, g, axis, scale):
    for (b, x), (t, v) in pairwise(seq):
        if abs(x - v) < 0.0001:
            continue
        assert t > b + 0.012, (b, t, g)
        duration = t - b - 0.004
        if scale:
            p.scale(b, g, axis, (1 + v) / (1 + x), duration, ease=1)
        else:
            p.rotate(b, g, axis, x - v, duration, ease=1)


def motion(p, rig, i, g, joint):
    name = rig.name
    b, u, v = rig.start, rig.entry, rig.exit
    period = u - b
    seed = (rig.source * 23) % 11
    phase = seed * 0.007
    body = joint is None
    is_bell = joint == "bell"
    profile = BANK[name] if body else PROFILES.get(joint, FIN.get(name))
    s = -1 if (rig.source % 3 == 1 and name not in ("star", "crest", "clam", "claw")) else 1
    if isinstance(joint, int):
        # Opposed fins. A small delayed return prevents mechanical mirror motion.
        s *= joint
        if joint < 0:
            phase += 0.053
    if name in {"foam", "dragonfire"}:
        from .breath import FIRE, SURF

        phase = ((SURF + FIRE).index(rig.source) % 4) * 0.048
        s = 1
    if name == "ribbonfish" and joint == "tail":
        s *= 1.54
    if name == "claw":
        # The movable finger closes on the stationary one.
        s = -1 if sweep()[i].serial % 2 else 1
    if is_bell:
        s = 1
    if joint in ("whip", "ribbons", "tail", "coil"):
        phase += 0.091
    if joint == "tail" and g in rig.roots:
        # Let a turn travel into the caudal fin. Its true hinge lets it
        # describe a larger angle without tearing away from the spine.
        s *= 1.52
    if isinstance(joint, int) and name == "fish":
        phase += 0.044
        profile = (10, -12.6, 9.6, -14)
    a1, a2, a3, a4 = (s * f for f in profile)
    near = rig.near * (0.41 if body else 0.54)
    h = np.sign(a3) * min(near if is_bell else degrees(near), abs(a3) * 0.66)
    if is_bell:
        h = -0.06
    # A passing disc already has a correct fixed moving core. Fold a
    # bell inward only. Nothing grows on the edges of the close pass.
    if i in p.volley:
        throw = p.volley[i]
        if body:
            speed = throw.origin[0] - throw.pos(throw.impact)[0]
            a1 = max(-39, min(39, degrees(atan2(throw.origin[1] - throw.height, speed))))
            a2 = -0.21 * a1
        # For a short shot there is time for one strong downbeat.
        seq = [(b, 0), (b + 0.13, a1)]
        if period > 0.398:
            seq.append((b + 0.63 * period, a2))
    elif name == "star":
        seq = [(b, 0), (b + period * 0.38, -18 * s), (b + period * 0.77, -6 * s)]
    elif name in ("conch", "clam", "anemone", "turtle", "crane"):
        seq = [(b, 0), (b + period * (0.24 + phase), a1), (b + period * (0.68 + 0.5 * phase), a2)]
    else:
        if name in ("claw", "crab"):
            seq = [(b, 0), (b + period * 0.34, a1), (b + period * (0.64 + phase), a3)]
        else:
            seq = [
                (b, 0),
                (b + period * (0.14 + 0.56 * phase), a1),
                (b + period * (0.405 + 0.75 * phase), a2),
                (b + period * (0.716 + 0.81 * phase), a3),
            ]
    seq.extend([(u, h), (v, 0 if is_bell else -h), (v + 0.345 + phase, a4)])
    track(p, seq, g, rig.roots.get(g, rig.axis), is_bell)


def animate(p):
    p.swimmers = {}
    for i, c in sweep().items():
        name = p.inhabitants[i]
        if name == "tentacle" and not any(k for _, k in p.anatomy[i]):
            continue
        if name not in BANK and name not in FIN:
            continue
        start, entry, exit = clock(p, i, c)
        if entry < start + 0.25 and i not in p.volley:
            continue
        q = p.builtins[i]
        parent = p.companions(q)
        with p.place(q[2], q[3], g=parent, z=-62, layer=31):
            axis = pivot(p)
        a, b = p.skin_bindings[i]
        bank = p.group() if name in BANK else 0
        if bank:
            for o in p.ob[a:b]:
                bind(o, bank)
        limbs = {}
        for (l, j), (r, _) in pairwise(p.anatomy[i]):
            if j is None or r <= l:
                continue
            assert a <= l < r <= b
            if j not in limbs:
                limbs[j] = p.group()
            for o in p.ob[l:r]:
                bind(o, limbs[j])
        # Allocate an angular budget from the tighter avatar clearance.
        # An independent check below recomputes the moving envelope.
        near = max(
            0,
            min(
                radians(2.7 if name in ("sail", "veil", "bell", "raylet") else 10),
                (0.36 * c.skin_gap - 1.45) / (1.61 * c.radius),
            ),
        )
        # These anchors are part of the trunk. A fin turns around its own
        # socket in local space before the whole animal banks.
        roots = {}
        if i in p.hinges:
            assert bank
            with p.place(q[2], q[3], g=[*parent, bank], z=-62, layer=31):
                for j, (x, y) in p.hinges[i].items():
                    roots[limbs[j]] = pivot(p, x, y)
        rig = Stroke(axis, start, entry, exit, bank, limbs, roots, c.radius, near, p.prior_ids[i], name)
        if bank:
            motion(p, rig, i, bank, None)
        for j, g in limbs.items():
            motion(p, rig, i, g, j)
        if not bank and not limbs:
            raise ValueError((name, i))
        p.swimmers[i] = rig
