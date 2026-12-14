"""Pier, moving leaf and keeper. Only the leaf belongs to a collision group.

All collars are fixed in world space. A full-height door travels into a dark
well from its closed heel to its actual reset position. A split door keeps
its heel engaged at all times. Neither illustration spans the opening.
"""

import itertools
from dataclasses import dataclass

from layout import X
from vectors import bezier, gem

from .anchorage import cradle
from .atelier import mist, shape_size, streak, taper
from .quays import pier

INK = "041223"
GOLD = "df9852"
LACQUER = "8e322a"
CHALK = "ffde95"


@dataclass(frozen=True)
class Seat:
    root: float
    keeper: float
    nose: float
    paint: int | None
    frame: tuple[int, int]


def react(p, gate):
    """Dim only a withdrawn leaf, using the real activation, including misses.

    A physical door that fails to open always stays completely opaque. A
    successful one keeps a quiet submerged outline and a lit end cap.
    """
    m = p.builtins[gate.move]
    group = p.group(f"well | wet leaf {gate.row}")
    props = {20: 79, 36: 1, 51: group, 35: 0.225, 10: m[10] * 1.34}
    if m.get(62):
        props.update({62: 1, 57: m[57]})
    else:
        assert m.get(11)
        props.update({11: 1, 128: m[128], 129: m[129]})
    p.wet_leaves[len(p.ob)] = gate.move
    p.obj(1007, m[2], m[3] if m.get(11) else 828, props)
    return group


def spill(p, w, u, b, kind, c, extra):
    """An interrupted reflection and a taper of stones support the socket."""
    warm = 12.5 < b < 27 or 112 < b < 128 or 145 < b < 159 or b > 168
    water = "f0a368" if warm else "44c8cd"
    shore = "3a182e" if warm else "062033"
    shadow = "10152a" if warm else "051527"
    # In the high roof keys the tongue can retract past the old stud.
    # Back even the longest of those leaves; its actual end is never free.
    if extra > 14:
        p.rect(0, -u * 0.5 * extra, w + 2.84, extra + 0.27, shadow, 0)
        for side in (-1, 1):
            x = (w * 0.5 + 1.04) * side
            p.rect(x, -u * extra * 0.5, 1.31, extra, shore, 2)
            p.line(x, -u * extra * 0.19, x, -u * extra * 0.97, 0.94, "905047", 3)
            p.line(x, -u * extra * 0.72, side * (w * 0.5 + 6), -u * (extra - 2), 2.1, INK, 4)
            p.line(x, -u * (extra - 4), 0, -u * (extra + 4), 1.41, GOLD, 4)
    v = max(24, extra)
    h = 52 if kind == "touch" else 74
    mist(p, 0, -u * (v + h * 0.26), w * 1.33, h * u, (shadow, 0.72), 1)
    p.shape(1888, 0, -u * (v + 11), w * 4.4, h * 2.03, (water, 0.14), 1, hd=True)
    for side in (-1, 1):
        distant = 1.1 if side < 0 else 0.9
        length = h * (0.73 if kind == "touch" else 1)
        x = side * w * 0.51
        p.line(x, -u * 12, x * 0.65, -u * (v + length * 0.65 * distant), 2, shore, 1)
        for i in range(3):
            drift = (i**1.52) * side * 0.73
            drift_y = -u * (v + 12 + i * (6 - 1.25 * side))
            gem(
                p,
                x + drift,
                drift_y,
                (18 - i * 4) * distant,
                1.49 - 0.19 * i,
                (water, 0.49 - i * 0.11),
                2,
                hd=i > 0,
            )
        # Subtle tensioned straps terminate on the body of the post.
        if kind != "touch":
            p.line(x, -u * (v + 16), 2.04 * x, -u * (v * 0.67), 1.42, "7e4834", 2)
            p.line(2.04 * x, -u * (v * 0.67), x * 2.73, -u * 12, 1.5, shore, 2)
    p.shape(1888, 0, -u * 6, w * 3.7, 26, c, 3, hd=True)


def collar(p, w, u, b, kind, ch):
    """Dark front lip in front of the moving wood, behind every input."""
    red = kind == "split" or b > 173
    rim = "ecac5e" if red else "ffca83"
    body = LACQUER if red else "134a50"
    x = w * 0.5
    h = 10.5 if kind == "touch" else 14.9
    # No part projects into the opening.
    p.rect(0, -u * (h * 0.5 + 0.42), w + 6.94, h, INK)
    p.rect(0, -u * h * 0.49, w + 6, h * 0.73, body, 1)
    p.rect(0, -u * 1.98, w + 8.36, 1.14, rim, 2)
    p.rect(0, -u * (h - 0.5), w + 5.76, 1.52, GOLD, 2)
    p.rect(0, -u * (h * 0.5 + 0.37), w * 0.913, h * 0.53, INK, 3)
    p.rect(0, -u * h * 0.5, w * 0.826, 1.64, ch, 4)
    for sign in (-1, 1):
        p.rect(sign * (x + 0.74), -u * (0.5 * h + 0.27), 2.11, h - 0.56, GOLD, 5)
        p.rect(sign * (x + 0.8), -u * h * 0.5, 0.88, h * 0.4, CHALK, 6, hd=True)
        p.line(sign * (x - 2), -u * (h + 1.7), sign * 1.51, -u * (h + 5.64), 1.46, INK, 3)
        p.line(sign * x, -u * (h + 1), sign * 1.51, -u * (h + 5.4), 0.71, rim, 4, hd=True)
    if kind in ("flight", "split"):
        # Short roof corners echo the swept tangents of the giant torii.
        for sign in (-1, 1):
            wing = bezier(
                (0, -u * 6),
                (sign * x, -u * 7),
                (sign * (x + 10.3), -u * 6),
                (sign * (x + 14), -u * 1.87),
                5,
            )
            taper(p, wing, [6.2, 5.8, 5.4, 4.9, 3.81, 0.5], INK, 5)
            for a, v in itertools.pairwise(wing):
                p.line(*a, *v, 1.3, LACQUER if red else "227976", 6)
            streak(p, *wing[2], *wing[-1], 1.1, rim, 7, hd=True)


def mortise(p, w, h, u, code, c):
    """Set into the narrow rail. Identical until the memory choice is spent."""
    for s in (-1, 1):
        for v in (-1, 1):
            x = v * (w * 0.5 + 1.3)
            y = s * (h * 0.5 + 2.52)
            p.line(x, y, x + v * 4.74, y + s * 3.4, 1.63, "945a33", 1)
            p.rect(x, y, 2.48, 5.12, INK, 2)
            p.rect(x, y, 1.16, 3.18, "c5884c", 3)
        p.rect(0, s * (h * 0.5 + 2.21), w + 1.67, 3.8, INK, 1)
        p.rect(0, s * (h * 0.5 + 2.16), w + 1, 0.97, "a3734a", 2)
        if code:
            p.rect(0, s * (h * 0.5 + 2.16), w * 0.58, 1.13, c, 3)


def mount(p, j, gate, shift):
    assert abs(p.ox + shift - p.builtins[j][2]) < 0.05
    obj = p.builtins[j]
    w, h = shape_size(obj)
    u = gate.u
    x, y = obj[2], obj[3]
    beat = X.beat(x)
    root = y - u * h * 0.5
    e = p.builtins[gate.move]
    travel = abs(e[29])
    end = y + u * h * 0.5 + e[29]
    c = gate.channel
    wet = None
    if gate.kind in ("key", "touch"):
        wet = react(p, gate)
    # Split joints retain at least a block of brass on the other side
    # even after fully opening; the open tips never slip past the ferrule.
    half = gate.kind in ("flight", "split")
    stud = end - u * min(53.1, 0.73 * (h - travel)) if half else root
    first = len(p.ob)
    if gate.kind == "code":
        with p.place(0, y, z=38):
            mortise(p, w, h, u, True, c)
    else:
        with p.place(0, stud):
            # Deepest backing below all physical silhouettes. The near lip
            # sits above the shaft at z=-79..-52, below the player plane.
            extra = max(0, -u * (end - root))
            pier(p, j, gate, x, stud, w, beat, shift, extra)
            spill(p, w, u, beat, gate.kind, c, extra)
            with p.place(z=8):
                cradle(p, w, u, travel, beat, gate.kind, c)
            # The jacket cannot overlap a pearl in the playable opening.
            with p.place(z=85):
                collar(p, w, u, beat, gate.kind, c)
    p.seats[j] = Seat(root, stud, end, wet, (first, len(p.ob)))
