"""Last counterstroke. Physical switch -> broken crest -> light under the waves.

All marks are on the back plane, in the same player-locked coordinates as
the guardian. The spray starts at the central clasp and hangs in the water
as the body sinks. It is absent if the final orb is not fired.
"""

from math import cos, radians, sin
from random import Random

from vectors import bezier, gem

from .atelier import pivot, simulation
from .undertow_attack import taper


def return_light(p):
    from .guardian import BLOWS, HONEY, INDIGO, JADE, PEARL, focus, response

    source = BLOWS[-1].switch
    b = simulation()[2][source]
    assert 158.9 < b < 159.05
    x, y = focus(b + 0.16)
    y += 15
    gate = p.group("release | broken clasp")
    p.alpha(87.08, gate, 0)
    response(p, source, 1007, gate, {35: 1, 10: 0.076})
    p.alpha(160.63, gate, 0, 1.41)
    p.knockout = (source, gate)
    rng = Random(808)
    with p.place(x, y, g=gate, z=-152):
        # Opposing arcs break apart on the last attack. The etched plates
        # shoot through the leading edge; the filaments float behind them.
        for side in (-1, 1):
            q = p.group(f"release | wake {side}")
            p.move(b + 0.11, q, side * 75, -23, 1.26, ease=3)
            p.alpha(b + 0.34, q, 0, 1.16)
            with p.place(g=q):
                for j in range(2):
                    line = bezier(
                        (side * (7 + 2 * j), -6),
                        (side * (26 + 5 * j), 39 - j * 17),
                        (side * (69 + 14 * j), 12 + j * 4),
                        (side * (80 + 19 * j), -34 + 7 * j),
                        11,
                    )
                    taper(p, line, [0.01, 5.5 - 2 * j, 3.4, 0.17], JADE if j == 0 else HONEY, 1)
                    taper(p, line, [0.02, 1.67, 0.31], PEARL, 2)
            for k in range(3):
                g = p.group()
                xx = side * (8 + 7 * k)
                yy = 6 - 5 * k
                axis = pivot(p, xx, yy)
                dx = side * (84 + 22 * k)
                p.move(b + 0.09, g, dx, 14 - 23 * k, 1.26 - 0.07 * k, ease=3)
                p.move(b + 1.37 - 0.07 * k, g, side * 12, -66, 1.25, ease=2)
                p.rotate(b + 0.085, g, axis, side * (99 + 55 * k), 1.84, ease=3)
                p.alpha(b + 0.61 + 0.11 * k, g, 0, 1.14)
                with p.place(xx, yy, g=g):
                    p.shape(3628, 0, 0, 10 + 2 * k, 26 - 2 * k, HONEY, 3, side * 24)
                    p.shape(3628, -0.3 * side, 0, 7 + 2 * k, 21 - 2 * k, INDIGO, 4, side * 24)
                    gem(p, 0, -3, 2.2, 8.8, PEARL, 5, side * 24)
        # A handful of short sparks, suspended for the first quiet bar.
        for k in range(5):
            g = p.group()
            p.move(b + 0.14 + k * 0.02, g, 11 - 6 * k, -32 - 11 * k, 1.97, ease=3)
            p.alpha(160.12 + 0.1 * k, g, 0, 1.26)
            with p.place(g=g):
                for j in range(5):
                    a = radians(-165 + 15 * (j * 5 + k))
                    r = 27 + rng.random() * 59
                    gem(
                        p,
                        cos(a) * r,
                        sin(a) * r * 0.63,
                        1.68,
                        3.2 + 2.7 * rng.random(),
                        PEARL if j % 2 else JADE,
                        1,
                        hd=j > 2,
                    )
        # Sinking crest displaced by the forward edge of a bright upwelling.
        centre = p.group("release | quiet")
        p.alpha(b + 0.56, centre, 0, 1.24)
        with p.place(g=centre):
            p.glow(0, 0, 338, 122, JADE, 0, 0.23)
            p.glow(0, 0, 74, 68, PEARL, 1, 0.62)
            gem(p, 0, 0, 146, 3.2, PEARL, 3)
            gem(p, 0, 0, 4.7, 57, JADE, 4)
    # A small ripple stays behind and fades in front of the first open gate.
    with p.place(*focus(161.09), g=gate, z=-163):
        for side in (-1, 1):
            g = p.group()
            p.alpha(90.1, g, 0)
            p.alpha(160.59, g, 0.85, 0.35)
            p.move(160.63, g, side * 64, 14, 1.32, ease=3)
            p.alpha(161.22, g, 0, 0.91)
            with p.place(g=g):
                line = bezier((side * 7, 0), (side * 61, 6), (side * 69, 36), (side * 97, 19), 10)
                taper(p, line, [0.31, 6.1, 2.0, 0.1], JADE, 1)
                taper(p, line, [0.15, 1.5, 0.3], PEARL, 2)


def proof(p):
    from copy import copy

    from board import world

    from .guardian import DIVE, FLAPS, curve, focus

    source, group = p.knockout
    b = simulation()[2][source]
    stopped = copy(p)
    remove = {id(p.ob[i]) for i, d in p.boss_reactions.items() if d == source}
    stopped.tween = [r for r in p.tween if id(r[2]) not in remove]
    assert world(p, b - 0.01)[1][group][2] == 0
    for t in (b + 0.25, 160, 160.54):
        assert world(p, t)[1][group][2] > 0.98
        assert world(stopped, t)[1][group][2] == 0
    assert world(p, 162.16)[1][group][2] == 0
    assert world(p, 162.07)[1][p.first_return][2] == 0
    assert world(p, 164.55)[1][p.first_return][2] > 0.995
    assert max(sh.launch for sh in p.volley.values()) < b
    assert 159.51 < max(sh.crossing for sh in p.volley.values()) < 160
    assert focus(159.5)[1] - focus(162)[1] > 217
    assert curve(159.5, DIVE)[0] > 2 * curve(162, DIVE)[0]
    assert curve(161.72, FLAPS)[0] < -0.9
    return {
        "final_hit_s": round(b * 0.46875, 4),
        "music_change_s": 75,
        "last_crossing_s": round(max(sh.crossing for sh in p.volley.values()) * 0.46875, 4),
        "spent_crest": True,
        "release_on_omission": False,
    }


def floodgates(p):
    """Speak in the memory chamber only."""
    p.summon = {}
    # The manta casts ink. Its two eyes reappear on the six beats of
    # the cipher. The same cue plays on both lanes to preserve the puzzle.
    key = p.expressions["rise"]
    p.cipher_surge = []
    for i, g in p.sockets.items():
        if g.kind != "code" or not 148 < g.opened < 152:
            continue
        at = g.opened
        p.alpha(at - 0.18, key, 1, 0.124)
        p.alpha(at + 0.036, key, 0, 0.201)
        p.cipher_surge.append((i, at))
    assert len(p.cipher_surge) == 6


def test_calls(p):
    from board import world

    assert not p.summon and len(p.cipher_surge) == 6
    for i, t in p.cipher_surge:
        assert p.sockets[i].kind == "code" and world(p, t)[1][p.expressions["rise"]][2] > 0.99
    return {"gate_strikes": len(p.summon), "cipher_pulses": len(p.cipher_surge)}
