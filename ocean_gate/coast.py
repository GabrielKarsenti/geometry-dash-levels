"""Independent water and bridge parallax tracks, with repeating native moving scenery."""

from contextlib import contextmanager
from random import Random

from vectors import arc, bezier, gem, mirrored

from .atelier import mist, path, poly, streak
from .manta import stroke
from .motifs import GILT, HONEY, INK, braid, tassel


def runner(p, name, period, windows, seed, z, layer, draw, *, hd=False):
    """One section of scenery. Drift only during the parts where it is seen.

    Let the moving water fall out of view during a dive. Transport the one
    dry strip, while dark, via bounded steps. Each new entrance is local to
    a phrase, with margins for the widest native camera and frame stepping.
    """
    from math import ceil

    from layout import X

    g = p.group(name + " | shore")
    drift = p.group(name + " | drift")
    bob = p.group(name + " | breathe") if draw is swells else None
    start = windows[0][0]
    p.tracks = getattr(p, "tracks", {})
    p.tracks[name] = (g, drift, windows)
    if start > 0.04:
        p.alpha(0.012, g, 0)
    last = None
    # At zoom .678, x spans about -255 through +476. Overscan both sides.
    run = period - 798
    assert run > 55
    # The ends of these strips are never seen. Use a fixed world velocity
    # for each depth even when a later phrase is considerably shorter.
    drift_rate = {
        "tapestry | distant": 4.3,
        "tapestry | seabed": 10.4,
        "water | overglass": 7.6,
        "neritic | glass garden": 14.3,
    }.get(name)
    backtrack = 0
    for a, b, amount in windows:
        fade = min(1.63, (b - a) * 0.21)
        if last is not None:
            distance = X(a) - X(last) + backtrack
            count = ceil(distance / 3200)
            assert a - last > 2.4
            for j in range(count):
                pos = last + 0.55 + (a - last - 1.12) * j / count
                p.move(pos, drift, distance / count, 0, 0.074)
        if a > 0.04:
            p.alpha(a, g, amount, fade)
        if b < 190:
            p.alpha(b - fade, g, 0, fade)
        p.move(a, g, 0, 0, b - a, lock=True)
        backtrack = min(run, drift_rate * (b - a)) if drift_rate else run
        p.move(a, drift, -backtrack, 0, b - a)
        if draw is swells:
            n = max(1, round((b - a) / 3.5))
            step = (b - a) / n
            for j in range(n):
                p.move(a + j * step, bob, 0, 3.42, 0.465 * step, ease=1)
                p.move(a + j * step + 0.49 * step, bob, 0, -3.42, 0.466 * step, ease=1)
        last = b
    offset = (run - min(run, drift_rate * max(b - a for a, b, _ in windows))) / 2 if drift_rate else 0
    groups = [g, drift, bob] if bob else [g, drift]
    # The glass garden starts at x=175 and its vertical edge can be seen
    # before the first opacity key. Park it with the cliff until both are
    # hidden, then let its existing current take over at beat 4.04.
    if name == "neritic | glass garden":
        assert start > 1.64
        groups.append(p.labels["inlet | first dip"])
        offset -= 1250
    with p.place(X(start) - 281 - offset, 0, g=groups, z=z, layer=layer, hd=hd):
        draw(p, period, seed)
    return g


def pilings(p, length, seed):
    n = 8
    w = length / n
    for j in range(n):
        x = (j + 0.5) * w
        with p.place(x, 0):
            for i in (-1, 1):
                u = w * 0.5 * i
                if i < 0:
                    p.rect(u, -53, 13.4, 104, "191425", 0)
                    p.rect(u, -53, 11.5, 102, p.lights["lacquer"], 1)
                    p.rect(u - 3, -42, 1.5, 79, "b4482e", 2, hd=True)
                    p.rect(u, -12, 17, 5.2, "522c2b", 4, hd=True)
                    p.rect(u, -11, 17, 1.3, "b77c49", 5, hd=True)
                if j % 2 == 0:
                    p.line(u, -25, u * 0.62, -10, 3.3, "4c232d", 1, hd=True)
                else:
                    p.line(u, -24, u * 0.77, -11, 5, "452330", 1, hd=True)
            if j % 2:
                p.rect(0, -8, w + 0.4, 10, INK, 2)
                p.rect(0, -8, w + 0.12, 7, "652634", 3)
                p.rect(0, -8, w - 0.83, 5.6, p.lights["lacquer"], 4)
                gem(p, 0, -8, w * 0.74, 2.1, "b53a28", 5, hd=True)
                p.rect(0, -13, w * 0.98, 1.11, "9c693a", 6, hd=True)
                gem(p, 0, -10, 22, 4.01, "f1a356", 6, hd=True)
                p.rect(0, -10.7, 5.82, 5.82, "422330", 7, 45, hd=True)
            else:
                for i in (-1, 1):
                    braid(p, 0, -4, w * 0.5 * i, -4, 11, 2.11, 4, gold="cd8643", steps=5, hd=True)
                    p.rect(0.47 * w * i, -4, 7.8, 6.6, "603128", 6, hd=True)
                p.rect(0, -5, 10, 4.7, "b37436", 8, hd=True)
                p.dot(0, -6, 3, HONEY, 9, hd=True)
                tassel(p, 0, -6, 0.98, 9, hd=True)
    p.rect(length * 0.5, -3.1, length + 0.2, 5.9, "163542", 0)
    p.rect(length * 0.5, -2.65, length + 0.2, 2.21, "37888c", 12, hd=True)
    mist(p, length * 0.5, -72, length + 0.2, 114, ("07182d", 0.88), 13)


def curl(p, x, y, s, z, rng, hd=False):
    """A woodblock breaker with a rolling lip, beard and flecks of sea spray."""
    with p.place(x, y, s=s, z=z, hd=hd), mirrored(p, horizontal=bool(rng.randint(0, 1))):
        shadow = "173459"
        rim = "ffda9e"
        foam = "ffdeb5"
        # The body of the wave, scalloped by spray.
        back = stroke(
            (-45, -6),
            (-21, -3),
            (-22, 21),
            (-2, 21),
            (9, 21),
            (17, 17),
            (19, 8),
            (15, 13),
            (7, 16),
            (5, 11),
            (-5, 7),
            (-2, 1),
            (23, -9),
            n=4,
        )
        poly(p, back, shadow, 0)
        crest = stroke(
            (-34, -4),
            (-21, 8),
            (-16, 26),
            (5, 22),
            (12, 21),
            (20, 16),
            (18, 9),
            (14, 15),
            (9, 13),
            (5, 10),
            (9, 15),
            (0, 15),
            (-2, 13),
            (-12, 7),
            (-8, -1),
            (2, -8),
            n=4,
        )
        poly(p, crest, foam, 1)
        for u, v, a, b, k in [
            (14, 15, 7, 5, 11),
            (7, 13, 5, 6, -29),
            (0, 14, 4, 7, 32),
            (-3, 14, 9, 4, -7),
            (16, 9, 4, 3, -10),
            (-12, 9, 10, 4, 23),
            (-2, 15, 4, 4, 8),
        ]:
            p.oval(u, v, a, b, foam, 2, k, hd=True)
        for j in range(3):
            pts = bezier((-39 - j * 3, -7), (-26 - j * 3, 3), (-20, 15 - j * 2), (-12, 17 - j * 2), 4)
            path(p, pts, 0.95, ("325975" if j != 1 else foam), 2, hd=True)
        # Hook in the hollow center.
        arc(p, 0.5, 6, 7, 38, 215, 1.7, rim, 3, n=6, hd=True)
        p.oval(5.9, 8.9, 2.9, 4.1, rim, 3, 37, hd=True)
        for j in range(8):
            u = rng.uniform(-21, 27)
            v = rng.uniform(16, 26) - 0.031 * u * u
            d = rng.uniform(0.67, 2.25)
            p.oval(u, v, d * 1.2, d, foam, 3, -u * 1.67, hd=True)
        for j in (0, 2):
            a = bezier((-17 - j, 3), (-12 - j, 15), (-3 - j, 21), (7 - j, 19), 5)
            path(p, a, 0.54, "dca278", 4, hd=True)
        p.oval(14.5, 9, 3.1, 3.1, foam, 4, hd=True)


def swells(p, length, seed):
    rng = Random(seed)
    # A rolling cord travels across the full width. Hide the join at a trough.
    p.rect(length * 0.5, -101.5, length + 1.45, 101, "07182d", -1)
    p.rect(length * 0.5, -84, length + 1.45, 66, p.lights["ink"], 0)
    n = 7
    w = length / n
    for j in range(n):
        x = (j + 0.5) * w
        base = -47.2
        h = rng.uniform(9, 16)
        with p.place(x, base):
            slope = stroke(
                (-w * 0.5, -5),
                (-0.33 * w, -5),
                (-w * 0.298, h),
                (0, h),
                (0.225 * w, h),
                (0.3 * w, -5),
                (w * 0.5, -5),
                n=5,
            )
            poly(p, slope, "133654", 2)
            path(p, slope, 0.77, "497998", 3, hd=True)
            for k in (1,):
                line = [(a, b - k * 3.4) for a, b in slope]
                path(p, line, 1.1, "1b5575" if k == 1 else "0c2548", 3, hd=True)
            streak(p, -0.28 * w, h - 3, 0.18 * w, h, 1.31, "699dba", 4, hd=True)
        if j in (1, 2, 4, 5):
            curl(p, x + w * 0.34, base - 2, rng.uniform(1, 1.4), 6, rng, hd=j != 1)
    # A separate near layer conceals the ends of the spray plates.
    p.rect(length / 2, -100, length + 1.5, 79.5, "08172b", 11)
    n = 6
    w = length / n
    for j in range(n):
        x = (j + 0.5) * w
        base = -61
        height = rng.uniform(12, 21)
        with p.place(x, base):
            slope = stroke(
                (-w * 0.5, 0),
                (-w * 0.27, 0),
                (-w * 0.15, height),
                (0, height),
                (0.24 * w, height),
                (0.29 * w, 0),
                (w * 0.5, 0),
                n=5,
            )
            poly(p, slope, "0c2945", 12)
            path(p, slope, 0.77, GILT, 13, hd=True)
            path(p, [(a, b - 2.82) for a, b in slope], 1.1, "3b6891", 14, hd=True)
            path(p, [(a, b - 4.69) for a, b in slope], 1.26, "246080", 15, hd=True)
            path(p, [(a, b - 9) for a, b in slope], 2.2, "102e4d", 16, hd=True)
            streak(p, -0.21 * w, height - 5, 0.15 * w, height - 3, 1.07, "88b1bf", 17, hd=True)
    mist(p, length / 2, -119, length + 0.21, 141, "040d21", 18)


def scenery(p):
    with plane_flat(p):
        p.rect(0, -175, 1148, 350, "0c2440", 0)
        mist(p, 0, -9, 1117, -96, ("050e23", 0.69), 1)
        p.rect(0, -14.4, 1148, 1.35, "233f59", 1, hd=True)
        p.rect(0, -29, 1148, 8, p.lights["ink"], 1)
        p.rect(0, -31.4, 1148, 0.86, ("8093b7", 0.53), 2, hd=True)
        p.rect(0, -1.8, 1148, 3.6, p.lights["jade"], 2)
        p.rect(0, -4.84, 1148, 0.74, p.lights["cold"], 3, hd=True)
        p.rect(0, -0.53, 1148, 1.06, p.lights["crest"], 3)
        p.glow(0, -1.1, 928, 12, "47efe0", 4, 0.42, hd=True)
    # Only the shore holds the dry rope bridges. The red quarter has
    # pilings too, without surface foam. The deep passages are underwater.
    water = ((0.015, 12, 1), (16, 28, 1), (81.4, 96.3, 1), (158.6, 176.4, 1))
    land = ((0.015, 28.3, 1), (80.5, 96.29, 1), (111.3, 127.9, 0.79), (158.9, 176.95, 1))
    runner(p, "harbor | trestle", 990, land, 94, -87, 28, pilings)
    runner(p, "harbor | breakers", 1060, water, 63, -20, 29, swells)


@contextmanager
def plane_flat(p):
    g = p.group("harbor | tide line")
    p.move(0.013, g, 0, 0, 192, lock=True)
    with p.place(92, 0, z=-92, g=g, layer=28):
        yield
