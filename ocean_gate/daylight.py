"""Light compositing for the game renderer.

GD sorts additive effects before normal ink per draw layer. A large brush
on the same draw layer as a flat sky will be completely lost. Reserve the
additive head of each next layer for light on the preceding plane. No
art is raised in front of the landing edges, the icon or the memory code.
"""

from collections import Counter

from canvas import rgb
from layout_groups import tags


def luminous(color, opacity):
    """Keep the color's light output in RGB. Alpha stays free for group fades."""
    # A transparent additive stroke should provide its intended RGB energy
    # even if the player has monitor color management or quality changes.
    return bytes(round(u * opacity) for u in rgb(color)).hex()


def lift(p):
    channels = {i: (c, a, m, k) for (c, a, m, k), i in p.ch.items()}
    disks = {p.labels[f"{t} | sun"] for t in ("sunset", "inlet")}
    # No scene light can shine over the transition plate, no matter its sort batch.
    horizon = {j for a, b in p.scenic_spans for j in range(a, b)}
    # The entire temple, including the sun in the distant gate, sits on
    # the far layer. Its additive corona can then shine in the next batch
    # and still be occluded by the keeper's opaque body.
    temple = p.plates["sanctum"]
    shifts = Counter()
    for j, obj in enumerate(p.ob[p.start_rows :], p.start_rows):
        if 24 not in obj or 21 not in obj or obj.get(36):
            continue
        if temple[0] <= j < temple[1] and obj[20] not in (23, 40):
            light = channels[obj[21]][2]
            if light:
                obj[24], obj[25] = -3, -99
            else:
                z = (obj[24] - 1) * 100 + obj[25]
                obj[24], obj[25] = -5, min(99, round((z + 700) * 0.495 - 100))
            continue
        if obj[20] == 11 and disks.intersection(tags(obj)) and not channels[obj[21]][2]:
            # Opaque sun and eclipse directly above their corona, before the
            # columns and lanterns. Retain local order for the engraved strips.
            assert obj[24] == -5
            obj[24] = -3
            obj[25] -= 86
            assert -100 <= obj[25] < -62
            continue
        if not channels[obj[21]][2]:
            continue
        if obj.get(20) in (44, 45, 46, 47):
            # Above-player layers are reserved for the passenger-only sequence.
            # Its light belongs above its own sea and mountains too.
            if 3 <= obj[24] < 9:
                obj[24] += 2
            continue
        if obj[20] == 48 and p.boss_axis[1] in tags(obj) and obj[25] < 9:
            # The mask intercepts the light of the heart and the cold light
            # of the wing undersides. Its eyes and breaking flash stay hot.
            continue
        if j in horizon and obj[24] == -3:
            shifts[(-3, -1)] += 1
            obj[24] = -1
            obj[25] = -100
            continue
        if j in horizon and obj[24] == -1:
            continue
        if obj[24] >= 1:
            continue
        assert obj[24] in (-5, -3, -1)
        shifts[(obj[24], obj[24] + 2)] += 1
        obj[24] += 2
        obj[25] = min(-1, obj[25] // 2 - 50)
    p.backlights = {f"{a} to {b}": n for (a, b), n in sorted(shifts.items())}
    assert set(shifts) == {(-5, -3), (-3, -1), (-1, 1)}, shifts
