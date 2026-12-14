"""Borrowed light in the two locks. The same lamp leaves with the rider.

The note card is above this ink. Darkness only enters after the card has
taught the phrase. The lamp tracks x while its height answers the gate beat
after each decision. In-game teleports can skip vertical lock motion.
"""

from math import atan2, cos, degrees, hypot, pi, sin

from layout import X

from .atelier import mist


def lantern(p, box, late):
    # Flat landings in both versions. Register y after the incoming jump,
    # while the cube is on the original lock sill.
    start = box.start - 0.18
    stop = box.end + 0.66
    pool = p.group(box.name + " | lantern current")
    tide = p.group(box.name + " | lantern height")
    # The oblique shade planes extend much farther left than the lamp.
    # Hide them before they enter the incoming jellyfish and whale scenes.
    p.alpha(start - 16, pool, 0)
    p.alpha(start, pool, 1.0, 0.40 if not late else 0.38)
    p.alpha(box.notes[-1].b + 0.17, pool, 0, 1.06 if not late else 0.91)
    p.move(start, pool, 0, 0, stop - start, lock=True)
    # The source lock retracts from b-.10 to b+.088. Give it the light
    # only once the new opening is clear. A missed choice cannot be rescued
    # by this art, and the skipped notes get no advance brightness cue.
    lane = 0
    for note in box.notes:
        assert note.floor == lane
        if note.switch:
            p.move(
                note.b + 0.094,
                tide,
                0,
                box.lanes[note.to] - box.lanes[lane],
                0.136 if late else 0.161,
                ease=3,
            )
            lane = note.to
    assert lane == 0
    x = X(start) + (32 if late else 23)
    y = box.lanes[0] + 32
    # Twelve soft gradients meet along tangent planes to an ellipse.
    # The inner opening reaches both takeoff and the crest of the double tap.
    # The highest mark remains behind the action cue and the player.
    shade = "04091b" if not late else "100b1e"
    warm = "ffaf59" if late else "2fddd2"
    rx, ry = (53, 31.5) if not late else (56, 31)
    with p.place(x, y, g=[pool, tide], z=-14, layer=29):
        for j in range(12):
            t = pi * (j + 0.5) / 6
            ax, ay = cos(t) / rx, sin(t) / ry
            r = 1 / hypot(ax, ay)
            a = degrees(atan2(ay, ax)) + 90
            # The dark side of each wash starts 3.6 radii away.
            ink = (shade, 0.42 if not late else 0.446)

            def point(n, ax=ax, ay=ay, r=r):
                return ax * r * n, ay * r * n

            mist(p, *point(2.27 * r), 1670, 2.64 * r, ink, 0, a)
            p.rect(*point(3.59 * r + 383), 1670, 766.04, ink, 0, a)
        # This is the tint the sun (or lagoon) leaves on the lacquer,
        # placed underneath input rings in the same chamber.
        p.shape(1888, 0, 0, rx * 5.7, ry * 5.4, (warm, 0.195), 1)
        p.shape(1888, -17, -15, rx * 2.2, ry * 0.8, (warm, 0.27), 1, hd=True)
    # At the opening the individual flame joins the light on the water.
    fire = p.group(box.name + " | reflected flame")
    p.alpha(start - 10, fire, 0)
    p.alpha(box.notes[-1].b + 0.12, fire, 0.80, 0.67)
    p.alpha(box.end + 0.13, fire, 0, 1.51)
    p.move(start, fire, 0, 0, stop - start + 2, lock=True)
    with p.place(X(start) + 98, box.lanes[0] + 19, g=fire, z=-109, layer=19):
        p.shape(1888, 0, 11, 520, 186, (warm, 0.41))
        p.shape(1888, 0, -7, 475, 35, ("ffde95" if late else "94fff7", 0.37), 1)


def wader(p, t, late, scene):
    from .yuunagi import roost

    crane = p.group(scene + " | crane on the shoal")
    p.alpha(t - 13, crane, 0)
    p.alpha(t - 8.63, crane, 0.69, 1.85)
    p.alpha(t - 0.5, crane, 0, 0.83)
    p.move(t - 8.5, crane, 14, 0, 7.5, ease=1)
    with p.place(-153 if not late else 158, -76 if not late else -103, z=82, g=crane, s=0.91):
        roost(p, late)
