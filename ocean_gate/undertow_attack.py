"""A visible attack resolves to the exact collider and its paired wake."""

from math import hypot
from random import Random

from canvas import T
from layout import X
from vectors import bezier, gem

from .strikes import socket


def taper(p, points, widths, colour, z, **options):
    """One native stroke for each link, with a tapered tip at either end."""
    from itertools import pairwise
    from math import atan2, degrees

    n = len(points) - 1

    def width(t):
        f = t * (len(widths) - 1) / n
        j = min(int(f), len(widths) - 2)
        return widths[j] + (widths[j + 1] - widths[j]) * (f - j)

    for j, ((x, y), (u, v)) in enumerate(pairwise(points)):
        a, b = width(j), width(j + 1)
        length = hypot(u - x, v - y)
        if length < 0.09 or max(a, b) < 0.16:
            continue
        if min(a, b) < 0.28 * max(a, b):
            da = degrees(atan2(v - y, u - x))
            p.shape(
                3628,
                (x + u) * 0.5,
                (y + v) * 0.5,
                max(a, b),
                length + 0.1,
                colour,
                z,
                da + (90 if b > a else -90),
                **options,
            )
        else:
            p.line(x, y, u, v, 0.5 * (a + b), colour, z, **options)


FOAM = "fff8df"
JADE = "97fff4"
PEACH = "ffec9b"
RIM = "ff974b"


def light(cast):
    if cast.kind == "rise":
        return "bf77ff", "ffccff", "723aae"
    if cast.kind == "plunge":
        return "ff6825", "ffe2a2", "942523"
    if cast.kind == "fin":
        return "ffb32d", "fff1b3", "b55721"
    return "ff7651", "fff1ce", "ba313d"


def stream(p, cast):
    """A double wavefront on the fins, trailing into the spent water.
    The body, wake and fade all take their transforms from the collider.
    """
    r = cast.radius
    hot, cold, _deep = light(cast)
    bank = 1 if cast.height >= cast.origin[1] else -1
    p.glow(0, 0, 4.8 * r, 4.1 * r, hot, 1, 0.57)
    # One streaming wake. Squid make a pair of jets. Wing beats shed a curl.
    for d in (-1, 1):
        h = r * d
        if cast.kind == "jaw" and d == bank:
            continue
        if cast.kind == "plunge":
            curl = bezier(
                (0.63 * r, 0.31 * h), (1.46 * r, 0.21 * h), (1.9 * r, 0.78 * h), (2.12 * r, 0.52 * h), 4
            )
        elif cast.kind == "fin":
            curl = bezier(
                (-0.27 * r, 0.72 * h), (0.5 * r, 1.21 * h), (1.7 * r, 1.42 * h), (2.37 * r, 0.45 * h), 5
            )
        else:
            curl = bezier(
                (0, 0.72 * h), (0.58 * r, 1.12 * h), (1.74 * r, 0.80 * h), (2.59 * r, 0.11 * h), 4
            )
        taper(p, curl, [0.012 * r, 0.145 * r, 0.012 * r], (hot, 0.93, True), 3)
        taper(p, curl, [0.01 * r, 0.048 * r, 0.008 * r], (cold, 0.99), 4)
        gem(p, 1.62 * r, 0.69 * h, r * 0.31, r * 0.065, cold, 6, -d * 18, hd=True)


def armaments(p):
    """Birth in the fin, with a lane cue already visible downstream."""
    p.armaments = {}
    for idx, cast in p.volley.items():
        g = p.group(f"shoal | cast {idx}")
        p.alpha(86.0, g, 0)
        p.alpha(cast.launch - 0.044, g, 1, 0.061)
        p.armaments[idx] = g


def flare(p, x, y, cast, order):
    """A compact star of breaking foam. Not an orb, collectible or indicator."""
    hot, cold, _ = light(cast)
    p.glow(x, y, 104, 68, hot, order, 0.94)
    p.glow(x, y, 56, 49, cold, order + 1, 0.77)
    for i, (w, h, a) in enumerate(((60, 3, -14), (5, 26, -14), (31, 2.2, 26))):
        gem(p, x, y, w, h, FOAM, order + 2, a, hd=i == 2)


def draw_charge(p):
    """Build pressure under one horn. The light travels with the head,
    through every roll and scale, until the juvenile breaks free."""
    for idx, cast in p.volley.items():
        t = cast.launch
        x, y = cast.socket
        hot, cold, _ = light(cast)
        g = p.group(f"trial | gathered tide {idx}")
        p.draw_charges[idx] = g
        p.alpha(87.6, g, 0)
        p.alpha(t - 0.71, g, 0.47, 0.33)
        p.alpha(t - 0.35, g, 0.91, 0.27)
        p.alpha(t + 0.012, g, 0, 0.193)
        with p.place(x, y, g=g):
            p.glow(0, 0, 91, 67, hot, 1, 0.62)
            p.glow(0, 0, 41, 29, cold, 3, 0.67)
            for side in (-1, 1):
                # Reverse curves that draw inward from the wing.
                pts = bezier(
                    (35 * side, 19 * side), (18 * side, -9 * side), (4 * side, 15 * side), (0, 0), 6
                )
                taper(p, pts, [0.03, 1.75, 0.4], (cold, 0.86), 6)
            gem(p, 0, 0, 19.8, 2.6, FOAM, 7, 11)
        # Eyelight provides a small shared tell even if a platform crosses
        # the winding-up horn.
        with p.place(g=g, z=8):
            for sign in (-1, 1):
                p.glow(sign * 32, 4, 42, 19, hot, 0, 0.74)
                gem(p, sign * 32, 4, 15, 2.19, cold, 3, -sign * 8)


def address(p, a):
    """Two short and widening foam lines bracket just the threatened lane."""
    at = a.launch
    arrival = a.impact
    count = 5
    shade = p.group(f"trial | lane {a.index}")
    hot, cold, _deep = light(a)
    p.alpha(88.1, shade, 0)
    tell = min(at - 0.29, a.crossing - 1.045)
    p.alpha(tell, shade, 0.49, 0.17)
    p.alpha(at + 0.005, shade, 0, 0.127)
    x, y = a.pos(arrival)
    # The bracket floats to the east of the rider. Its tips stop at the
    # leading edge of the approaching hazard. Open water remains unpainted.
    r = a.radius
    with p.place(x, y, g=shade, z=-17):
        for side in (-1, 1):
            left = (-r * 0.84, side * r * 0.73)
            q = bezier(
                left, (0, side * r * 1.06), (r * 1.28, side * r * 0.93), (r * 2.52, side * r * 1.48), 6
            )
            taper(p, q, [0.25, 2.83, 2.31, 0.13], (hot, 0.89, True), 0)
            taper(p, q, [0.19, 1.37, 0.03], (cold, 0.82), 1, hd=True)
        p.glow(0, 0, 113, 31, hot, 2, 0.49)
    # Soft direction of flow, always underneath actual landable surfaces.
    path = [a.pos(at + (arrival - at) * k / count) for k in range(count + 1)]
    with p.place(g=shade, z=-9):
        taper(p, path, [0.13, 4.11, 1.86], (hot, 0.63, True), 0)
        taper(p, path, [0.05, 1.28, 0.15], (cold, 0.58), 2, hd=True)
    return tell, shade


def breakfree(p, a):
    """The splash begins at the mouth. A rip of water recoils back to
    the right as the real hazard shoots to the left."""
    x, y = a.origin
    g = p.group("trial | breach " + str(a.index))
    t = a.launch
    hot, cold, _ = light(a)
    p.alpha(87.5, g, 0)
    p.alpha(t - 0.076, g, 1, 0.086)
    p.alpha(t + 0.033, g, 0, 0.344)
    p.move(t, g, 16, 3 if a.kind != "rise" else -8, 0.41, ease=3)
    with p.place(x, y, g=g):
        flare(p, 0, 0, a, 4)
        for side in (-1, 1):
            q = bezier((-8, side * 8), (9, side * 36), (31, side * 24), (43, side * 45), 6)
            taper(p, q, [3.3, 6.4, 1.2, 0.03], (hot, 0.85, True), 1)
            taper(p, q, [0.1, 2.3, 0.05], (cold, 0.99), 2)
    return g


def spray(p, a):
    """The crest is drawn in time along the actual trajectory. Each
    segment arrives with its ray. No independent projectile, no fake hit."""
    t = a.launch
    h = a.impact
    dt = h - t
    hot, cold, deep = light(a)
    rng = Random(a.index + 856)
    groups = []
    dive = a.height < a.origin[1]
    for i in range(3):
        g = p.group()
        groups.append(g)
        b = t + i * dt / 3
        p.alpha(86.2, g, 0)
        p.alpha(b - 0.01, g, 0.98, dt / 3)
        p.alpha(b + dt / 3 + 0.033, g, 0, 0.31)
        p.move(b + dt / 3, g, 14, 9 if dive else -9, 0.31, ease=3)
        with p.place(g=g, z=6):
            pts = [a.pos(b + dt * j / 9) for j in range(4)]
            # Lacquer shadow with a cool rim and a hot streak down the spine.
            v = 1 if a.kind == "plunge" else 0.84
            taper(p, pts, [9 * v, 12 * v], (deep, 0.68), 1)
            taper(p, pts, [5 * v, 9 * v], (hot, 0.84, True), 2)
            taper(p, pts, [1.1, 3.41], (cold, 0.91), 3)
            if i != 1:
                dx, dy = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
                s = hypot(dx, dy)
                m = 1 if dive else -1
                if a.kind in {"rise", "fin"}:
                    m *= 1 - i
                border = [
                    (x - m * dy * u / s, y + m * dx * u / s)
                    for (x, y), u in zip(pts, (8, 10, 11, 10), strict=True)
                ]
                taper(p, border, [0.09, 2.88, 0.6], (cold, 0.89), 4, hd=True)
                x, y = border[2]
                gem(p, x, y + m * rng.uniform(2, 8), 5.7, 1.6, FOAM, 6, 16 * m, hd=True)
    # Follow the same world-space X as the projectile after it settles.
    strike = p.group("trial | pressure break " + str(a.index))
    p.alpha(87.1, strike, 0)
    p.alpha(h - 0.077, strike, 0.9, 0.071)
    p.alpha(h + 0.061, strike, 0, 0.29)
    p.move(h - 0.08, strike, X(h - 0.08) - X(a.crossing + 0.19), 0, a.crossing + 0.27 - h)
    x, y = a.pos(h - 0.08)
    r = a.radius
    with p.place(x, a.height, g=strike, z=17):
        p.glow(0, 0, r * 5.65, r * 4.19, hot, 1, 0.67)
        for side in (-1, 1):
            top = side * r
            q = bezier(
                (-r, top * 0.17),
                (-r * 0.76, top * 1.3),
                (r * 1.25, top * 0.78),
                (r * 2.28, top * 1.72),
                8,
            )
            taper(p, q, [1.35, 7.34, 1.03, 0.05], (hot, 0.97, True), 3)
            taper(p, q, [0.09, 2.53, 0.17], cold, 4)
            gem(p, r * 1.47, top * 1.38, r * 0.63, 2.1, cold, 7, 16 * side, hd=True)
    return strike, groups


def sequence(p):
    p.draw_charges = {}
    for idx, a in p.volley.items():
        b, shade = address(p, a)
        flash = breakfree(p, a)
        g, r = spray(p, a)
        p.attacks[idx] = (b, shade, flash, g, r)


def inspect(p):
    """Read the real attack mover and all attached art back from the export."""
    from math import dist

    from board import world
    from layout_groups import tags

    from .guardian import VOLLEYS

    checks = []
    warnings = []
    births = []
    settled = []
    for j in VOLLEYS:
        cast = p.volley[j]
        q = p.ob[j]
        trigger = p.ob[cast.actor]
        tell, shade, flash, after, traces = p.attacks[j]
        assert q[1] == 1707 and trigger[1] == 901 and trigger[51] in tags(q)
        assert not trigger[28] and not (trigger.get(11) or trigger.get(62))
        assert abs(cast.launch - X.beat(trigger[2])) < 0.00002
        assert abs(cast.impact - X.beat(trigger[2]) - trigger[10] / T) < 0.00002
        lo, hi = p.skin_bindings[j]
        art = p.ob[lo:hi]
        assert all({p.armaments[j], trigger[51]} <= set(tags(ink)) for ink in art)
        assert p.inhabitants[j] in {"ray", "lion", "squid", "dart", "moray"}

        def at(t, q=q):
            vis = world(p, t)[1]
            return vis, (
                q[2] - X(t) + sum(vis[g][0] for g in tags(q)),
                q[3] + sum(vis[g][1] for g in tags(q)),
            )

        before, pt = at(cast.launch - 0.11)
        assert before[p.armaments[j]][2] == 0 and before[shade][2] > 0.42
        assert before[p.draw_charges[j]][2] > 0.80
        begin, pos = at(cast.launch)
        assert pos[0] > 98 and begin[flash][2] > 0.81
        births.append(dist(pos, socket(cast.launch, cast.socket)))
        assert births[-1] < 0.52
        for k in range(1, 13):
            t = cast.launch + (cast.impact - cast.launch) * k / 12
            gs, pt = at(t)
            assert gs[p.armaments[j]][2] > 0.86
            checks.append(dist(pt, cast.pos(t)))
        assert gs[after][2] > 0.74 and gs[traces[-1]][2] > 0.75
        assert abs(pt[1] - cast.height) < 0.002
        settled.append(pt[0] - cast.radius - 15)
        assert settled[-1] > 23
        _, cross = at(cast.crossing)
        assert dist(cross, (0, cast.height)) < 0.003
        warnings.append((cast.crossing - tell) * T)
    assert min(warnings) > 0.48 and max(checks) < 0.02
    return {
        "real_launches": len(births),
        "origin_error_max": round(max(births), 4),
        "trajectory_checks": len(checks),
        "endpoint_error_units": round(max(checks), 5),
        "prior_warning_sec_min": round(min(warnings), 3),
        "settled_before_body_units": round(min(settled), 2),
    }
