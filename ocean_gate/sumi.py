"""Ocean carving vocabulary. All five brushes sit on the exact hard contact."""

import itertools
from math import dist

from . import w13_breaker, w13_shell, w13_spear, w13_tsubame


def arc(s, pts, widths, col, z):
    """Interpolate a short pressure stroke through the prescribed knots."""
    knots = [s.at(a) for a in pts]
    last = knots[0]
    for j, (b, c) in enumerate(itertools.pairwise(knots)):
        a = knots[j - 1] if j else b
        d = knots[min(len(knots) - 1, j + 2)]

        def at(t, a=a, b=b, c=c, d=d):
            return tuple(
                0.5
                * (
                    2 * v
                    + (-u + w) * t
                    + (2 * u - 5 * v + 4 * w - h) * t * t
                    + (-u + 3 * v - 3 * w + h) * t * t * t
                )
                for u, v, w, h in zip(a, b, c, d, strict=True)
            )

        # Subdivide the pressure stroke where its *curve* is visible.
        # Straight ribs keep a single hairline all the way to the next knot.
        center = at(0.5)
        half = tuple((l + r) * 0.5 for l, r in zip(b, c, strict=True))
        bend = dist(center, half)
        change = abs(widths[j] - widths[j + 1]) * s.r
        n = 1 if bend < 0.49 and change < 1.03 else 3 if bend > 1.31 else 2
        for u in range(n):
            t = (u + 0.5) / n
            r = s.r * (widths[j] * (1 - t) + widths[j + 1] * t)
            target = at((u + 1) / n)
            s.s.seam(last, target, r, col, z, hd=r < 0.65)
            last = target


def folded(s, colors, crest=False):
    """Two asymmetric concave blades interlock like inlaid tips on a prow."""
    ink, base, wash, gold, foam = colors
    for k in (1, -1):
        t = 1.28 if crest and k < 0 else 1.397
        v = 0.17 if k < 0 else -0.06
        tip = (v * k, k * t)
        a = (-0.925 * k, 0.48 * k)
        b = (0.88 * k, 0.55 * k)
        s.cut(a, b, tip, ink, 0)
        s.cut(tip, (0.99 * k, 0.14 * k), (-0.18 * k, -0.42 * k), base, 1)
        s.cut(tip, (-0.95 * k, 0.25 * k), (0.03 * k, -0.76 * k), base, 1)
        s.cut((-0.97 * k, 0.33 * k), tip, (-0.14 * k, -0.45 * k), wash, 2)
        s.oval(-0.19 * k, 0.06 * k, 0.95, 1.73, base, 3, -18)
        s.cut(tip, (0.74 * k, 0.7 * k), (0.17 * k, -0.44 * k), ink, 3)
        s.cut(tip, (-0.46 * k, 0.84 * k), (0.38 * k, 0.85 * k), gold, 4)
        s.cut(tip, (-0.11 * k, 0.91 * k), (0.29 * k, 0.96 * k), foam, 5)
        s.cut((0.04 * k, 0.99 * k), (-0.12 * k, 0.13 * k), (0.085 * k, 0.38 * k), gold, 6)
        s.oval(0.76 * k, 0.15 * k, 0.071, 0.84, gold, 5, 18)
    s.oval(0, 0, 0.45, 0.46, ink, 7)
    s.cut((-0.154, 0), (0, 0.27), (0.154, 0), foam, 8)
    s.cut((-0.154, 0), (0, -0.27), (0.154, 0), gold, 8)


def pearlbell(s, colors, reed):
    """Tapered lantern with a warm core suspended by a double knot."""
    ink, base, wash, gold, foam = colors
    # Drawn with the tip facing the player. The socket is on the reverse.
    s.cut((0, 1.39), (-0.85, 0.61), (0.87, 0.59), ink, 0)
    for k in (-1, 1):
        s.cut((k * 1.18, -0.72), (0, -0.27), (k * 0.36, -0.94), ink, 0)
        s.cut((k * 1.16, -0.73), (k * 0.72, -0.43), (k * 0.48, -0.87), wash, 2)
        s.cut((k * 1.1, -0.76), (k * 0.84, -0.64), (k * 0.66, -0.79), gold, 3)
    s.oval(0, 0.02, 1.89, 1.91, base, 1)
    s.oval(0, 0.14, 1.67, 1.62, wash, 2)
    s.oval(0, 0.205, 1.59, 1.61, ink, 3)
    if reed:
        for k in (-1, 1):
            s.cut((0.1 * k, 1.06), (0.86 * k, 0.42), (0.6 * k, -0.45), base, 4)
            s.cut((0, 0.98), (0.84 * k, 0.47), (0.23 * k, 0.21), wash, 5)
        s.cut((0, -0.73), (-0.36, 0.23), (0.36, 0.23), gold, 6)
        s.cut((0, -0.71), (-0.21, 0.13), (0.16, 0.19), foam, 7)
    else:
        s.oval(0, 0.04, 1.24, 1.54, base, 4)
        s.oval(0, -0.07, 1.12, 1.19, wash, 5)
        s.oval(0, -0.07, 0.96, 1.25, base, 6)
        s.oval(0, -0.20, 0.5, 0.83, ink, 7)
        s.oval(0, 0.005, 0.35, 0.67, gold, 8)
        s.oval(-0.01, 0.08, 0.23, 0.44, foam, 9)
    s.rect(0, -0.67, 1.68, 0.12, ink, 7)
    s.rect(0, -0.73, 1.6, 0.045, gold, 8)
    s.cut((0, 1.37), (-0.63, 0.71), (0.64, 0.71), ink, 6)
    s.cut((0, 1.37), (-0.47, 0.77), (0.49, 0.77), gold, 7)
    s.cut((0, 1.37), (-0.19, 0.88), (0.34, 0.9), foam, 8)
    s.cut((0, 0.57), (-0.51, 0.82), (0.51, 0.82), gold, 7)
    s.cut((0, 0.68), (-0.49, 0.84), (0.49, 0.84), ink, 8)


def reef(s, colors, reed):
    """Lamellar reef. The larger side turns over in one smooth hollow curl."""
    ink, base, wash, gold, foam = colors
    tip = (0.135, 1.38)
    for k in (-1, 1):
        foot = (0.89 * k, -0.5)
        s.cut(tip, (1.14 * k, 0.01), (-0.43 * k, -0.79), ink, 0)
        s.cut(tip, (1.05 * k, 0.03), (-0.13 * k, -0.59), base, 1)
        s.cut(foot, (1.13 * k, 0.57), (0.36 * k, -0.79), ink, 1)
        s.cut((0.92 * k, -0.26), (1.1 * k, 0.46), (0.41 * k, -0.73), wash, 2)
        s.cut((1.1 * k, 0.46), (0.95 * k, 0.28), (1.02 * k, 0.13), foam, 3)
    s.cut((-0.96, 0.05), tip, (0.63, -0.74), wash, 2)
    s.cut((0.46, 0.97), (-0.48, 0.28), (0.51, -0.64), ink, 3)
    s.oval(0.18, -0.15, 1.31, 1.18, base, 3, 33)
    s.cut(tip, (-0.52, 0.57), (0.62, 0.68), gold, 5)
    s.cut(tip, (-0.26, 0.65), (0.46, 0.89), foam, 6)
    s.cut((-0.61, 0.54), (0.25, 0.66), (-0.12, 0.38), wash, 6)
    if reed:
        s.cut((0.2, 0.81), (0.58, -0.5), (-0.12, -0.89), ink, 7)
        s.cut((0.15, 0.68), (0.27, 0.25), (0.12, -0.55), gold, 8)
    else:
        s.oval(0.13, -0.46, 1.48, 0.41, wash, 5, 19)
        s.oval(0.11, -0.58, 1.55, 0.53, ink, 6, 19)
        s.oval(-0.27, -0.48, 0.82, 0.057, gold, 7, 11)
        s.oval(0.63, -0.43, 0.49, 0.052, wash, 7, 31)


def paint(s, kind, ink, j, ch, idx):
    from .inkshore import bearings

    deep, base, wash, _ = ink
    cold = ch in ("whale", "koi", "glass", "dive")
    gold = "ffc15d" if not cold else "8ee5f7"
    foam = "edfffa" if cold else "fff1c9"
    colors = deep, base, wash, gold, foam
    s.oval(0, 0, 2.014, 2.014, deep, 0)
    # Select a few solo emblems across a phrase. Neighbours grow from the
    # same water or hang on the same timber so they read as a single set.
    from . import tidefold as draw

    edge = bearings().get(idx)
    if idx == 1289:
        # A single comb shell tucked against the idol. The hazard is
        # already touching the fish so its folds stay within the hit radius.
        s.oval(0, 0, 1.82, 1.82, "0c314a", 1)
        for n in range(-2, 3):
            x = n * 0.37
            y = (0.74, 0.36, 0.16)[abs(n)]
            s.cut((0, -0.68), (x - 0.12, y), (x + 0.105, y + 0.035), "236273", 2)
            s.cut((-0.03, -0.66), (x - 0.06, y), (x + 0.041, y + 0.045), "dea959", 3)
        s.cut((-0.26, -0.59), (0.26, -0.59), (0, -0.93), "fff5ca", 4)
    elif idx == 1272:
        draw.lotus(s, (deep, "2e2841", "bd6738", "ffc866", "fff3bc"), False)
    elif idx == 1366:
        pearlbell(s, (deep, "194544", "438377", "ffcd83", "fff0c4"), False)
    elif idx in (1348, 1351):
        # The two scales sit immediately below a single diving crest.
        # Keep their outer faces cool so that the gold spine reads as one.
        for t in (-1, 1):
            s.cut((-0.77, 0.64 * t), (0.72, 0.61 * t), (0.0, 1.21 * t), deep, 0)
            s.cut((-0.92, 0.12 * t), (0.85, 0.16 * t), (0, 1.22 * t), base, 2)
            s.cut((-0.57, 0.62 * t), (0.35, 0.73 * t), (0, 1.22 * t), wash, 3)
        s.oval(0, 0, 1.9, 0.39, base, 3)
        s.oval(0, 0, 1.56, 0.119, gold, 4)
    elif idx in (1352, 1403):
        draw.lotus(s, (deep, "573047", "bf5e48", "ffa856", "fff7ca"), False)
    elif idx == 1649:
        # A fragment shed by the keeper. Its shape picks up the blue visor
        # at the end of the battle, then repeats on the return to the shrine.
        folded(s, (deep, "14213b", "2f556e", "7ed9e5", "e7fff2"), True)
    elif idx in (1350, 1286, 1281):
        draw.current(s, colors)
    elif idx in draw.clusters():
        draw.shoal(s, colors)
    elif edge == "cord":
        if kind == "fan" and s.r > 17 and ch not in ("opening", "manta"):
            w13_shell.paint(s, colors)
        else:
            pearlbell(s, colors, ch in ("memory", "dive", "glass", "koi"))
    elif edge:
        if kind in ("surf", "curl") and s.r >= 22 and j % 4 in (0, 2):
            w13_breaker.paint(s, colors)
        elif kind == "fan" and s.r > 21:
            w13_shell.paint(s, colors)
        else:
            reef(s, colors, kind in ("surf", "wake"))
    elif kind == "lance" and s.r > 20 and ch in ("glass", "dive", "whale"):
        w13_spear.paint(s, colors)
    elif kind in ("curl", "quill") and ch in ("bay", "ship", "memory") and s.r > 17:
        w13_tsubame.paint(s, colors)
    elif kind == "fan" and s.r > 20:
        w13_shell.paint(s, colors)
    else:
        if ch in ("koi", "whale", "glass") and j % 4 != 0:
            draw.feather(s, colors)
        elif ch in ("opening", "harbor", "furnace", "memory") and (
            (ch != "opening" and j % 3 == 0) or idx in (1272, 1281)
        ):
            draw.lotus(s, colors, ch in ("opening", "furnace"))
        elif ch in ("manta", "glass", "bay", "ship", "dive") or j % 3 == 1:
            draw.current(s, colors)
        else:
            folded(s, colors, kind == "barb")
