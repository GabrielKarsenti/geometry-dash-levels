"""Project editor primitives in the offline camera from read-back numeric properties."""

import argparse
from collections import defaultdict
from math import hypot
from pathlib import Path

from layout import X
from layout_checkfile import decode
from layout_groups import tags
from render_plan import montage, render

from .atelier import FOLDER, contents, create, simulation
from .blocking import empty

# Order matters when a full zoom and a ship entrance happen together.
HEIGHTS = (
    (0, 99),
    (7, 99),
    (9.98, 109),
    (10.76, 186),
    (12.14, 186),
    (13.1, 109),
    (16, 97),
    (17, 111),
    (21.5, 161),
    (23.8, 161),
    (24.7, 107),
    (28, 119),
    (29.5, 164),
    (38.8, 164),
    (40.4, 181),
    (41.32, 188),
    (46.7, 188),
    (47.5, 123),
    (54, 149),
    (56, 132),
    (57.15, 140),
    (59.9, 117),
    (62.7, 113),
    (64.31, 105),
    (64.91, 150),
    (72.755, 150),
    (73.35, 167),
    (78.8, 167),
    (80, 99),
    (83.25, 110),
    (84.5, 128),
    (86.48, 109),
    (89, 112),
    (90.3, 121),
    (92.3, 116),
    (94, 99),
    (95.3, 125),
    (96, 105),
    (99, 105),
    (101, 130),
    (104.25, 166),
    (111.8, 166),
    (113, 110),
    (120, 98),
    (123.4, 102),
    (125, 159),
    (126.25, 149),
    (128.34, 104),
    (131.45, 111),
    (132.38, 188),
    (136, 188),
    (137.6, 123),
    (140.1, 121),
    (142, 131),
    (144, 104),
    (144.48, 106),
    (145.03, 150),
    (152.255, 150),
    (152.9, 167),
    (154.6, 167),
    (155.8, 112),
    (160.4, 103),
    (161.3, 114),
    (163.6, 95),
    (171, 95),
    (172, 113),
    (175.4, 134),
    (176.33, 141),
    (177.13, 185),
    (190, 185),
)


def prepare(p):
    m, _s, events = simulation()
    physical = {p.row_by_slot[k]: t for k, t in events.items() if k in p.row_by_slot}
    # Project the camera stop separately from the player's terminal arc.
    # The offline physics trace remains available unchanged for comparison.
    p.native_sort = True
    p.track_vertical = True
    p.terminal_wall = p.finish_x + 315
    p.tween = []
    p.m = m
    p.course_trace = m
    if "flight | follow y" in p.labels and not hasattr(p, "coda"):
        # Presentation only. Once the last gate has passed GD switches to
        # its completion arc. Estimate its rise from the native W4 stills.
        # A shallow copy isolates this from all input / collision audits.
        from copy import copy

        p.m = copy(m)
        p.m.ys = m.ys.copy()
        for i, beat in enumerate(m.b):
            if X(beat) <= p.end_x:
                continue
            t = min(1.0, (X(beat) - p.end_x) / (p.terminal_wall - p.end_x))
            p.m.ys[0, i] += 4 * t * (1 - t) * 55 - 18 * t**6
    tmp = empty(m)
    p.height = tmp.height
    p.spin = tmp.spin
    p.bands = list(zip(*HEIGHTS))
    from .camera_motion import read
    from .landing import projection

    projection(p, HEIGHTS)
    p.extra_pan = read(p)
    # The numeric groups here are compact. Rebind remaining contacts by row,
    # never by the diagnostic group numbers.
    for j, o in enumerate(p.ob):
        oid = o[1]
        if oid not in (901, 1007, 899, 1006, 1346, 2067, 1913):
            continue
        if j in p.responses:
            p.tween.append((events[p.responses[j]], oid, o))
        elif j in p.wet_leaves:
            p.tween.append((events[p.wet_leaves[j]], oid, o))
        elif j in getattr(p, "boss_reactions", {}):
            p.tween.append((events[p.boss_reactions[j]], oid, o))
        elif j in physical:
            p.tween.append((physical[j], oid, o))
        elif not o.get(11) and not o.get(62):
            p.tween.append((X.beat(o[2]), oid, o))
    p.tween.sort(key=lambda e: e[0])
    movers = {g[51] for t, k, g in p.tween if k == 901 and (g.get(28) or g.get(58))}
    alphas = {g[51] for t, k, g in p.tween if k == 1007}
    pivots = {g[51]: g[71] for t, k, g in p.tween if k in (1346, 2067)}
    ids = set(pivots.values())
    p.pivots = {g: (o[2], o[3]) for o in p.ob for g in tags(o) if g in ids}
    clusters = defaultdict(list)
    for o in p.ob:
        gs = tags(o)
        if p.labels.get("double click") in gs:
            # An on-death trigger only fires for a missed return.
            continue
        dx = tuple(g for g in gs if g in movers)
        ag = tuple(g for g in gs if g in alphas)
        radius = 33 * (o.get(128, 1) + o.get(129, 1)) * o.get(32, 1)
        for g in gs:
            if g in pivots:
                x, y = p.pivots[pivots[g]]
                radius += 2.2 * hypot(x - o[2], y - o[3])
        extent = next(z for z in (130, 355, 960, 3300, 900000) if z >= radius)
        clusters[dx, ag, extent].append((o[2], (o, gs)))
    p.clusters = []
    for (dx, ag, extent), items in clusters.items():
        xx, pairs = zip(*sorted(items, key=lambda z: z[0]))
        p.clusters.append((dx, ag, extent, xx, pairs))
    return p


def readback(label):
    p = create()
    _entry, _raw, _hdr, lines = contents(Path(f"build/{label}.gmd"))
    p.ob = [decode(s) for s in lines]
    return prepare(p)


def still(p, beat, width=1152, ld=False, aspect=1.55, aa=1, **kw):
    return render(p, beat, width, ld=ld, aspect=aspect, aa=aa, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("beats", nargs="+", type=float)
    ap.add_argument("-w", type=int, default=660)
    ap.add_argument("-n", type=int, default=2)
    ap.add_argument("-a", type=float, default=1.55)
    ap.add_argument("-b", default="dev")
    ap.add_argument("--file")
    ap.add_argument("--low", action="store_true")
    ap.add_argument("--aa", type=int, default=1)
    args = ap.parse_args()
    p = readback(args.file) if args.file else prepare(create())
    counts = []
    target = FOLDER / "boards" / (args.b + ".png")
    n = min(len(args.beats), args.n)
    montage(
        p, args.beats, w=args.w, n=n, aspect=args.a, ld=args.low, aa=args.aa, name=target, counts=counts
    )
    print(
        "Objects",
        len(p.ob),
        "Channels",
        len(p.ch),
        "Groups",
        p.ng,
        "High",
        sum(o.get(103, 0) for o in p.ob),
    )
    print(p.segments, counts)


if __name__ == "__main__":
    main()
