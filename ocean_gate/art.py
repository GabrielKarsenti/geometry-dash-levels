"""Cut paper, stone, engraving and depth for the underwater murals."""

import itertools
from contextlib import contextmanager
from math import atan2, degrees, hypot
from random import Random

from layout import X
from vectors import bezier, gem

from .atelier import blade, path, pivot, poly, ring, streak, taper


@contextmanager
def plane(
    p,
    name,
    start,
    stop,
    peak,
    y=0,
    *,
    cx=92,
    speed=16,
    fade=1.25,
    z=-380,
    layer=15,
    scale=1,
    bob=0,
    ld=False,
    moor=None,
):
    """Drift in editor units per beat on a locked stage. Spawn before the frame enters."""
    from .dissolve import REELS, fade_reel

    reel = REELS.get(name)
    if reel:
        start, stop, speed = reel.first, reel.last, reel.drift
    start = max(start, 0.012)
    lock = p.group(name)
    group = [lock]
    if reel:
        fade_reel(p, name, lock, reel)
    elif start > 0.025:
        p.alpha(max(0.007, start - 8), lock, 0)
        p.alpha(start, lock, 1, fade)
    if stop < 190 and not reel:
        p.alpha(stop - fade, lock, 0, fade)
    travel = min(stop, moor) - start if moor is not None else stop - start
    assert travel > 0
    p.move(start, lock, 0, 0, travel, lock=True)
    if speed or bob:
        wind = p.group()
        p.move(start, wind, -speed * travel, bob, travel)
        group.append(wind)
    # Store the dive mural beyond the first frame. Even before the
    # initial alpha trigger executes there is only one mountain range.
    offset = 1250 if name == "inlet | dive" else 0
    if offset:
        gate = p.group("inlet | first dip")
        p.move(1.28, gate, -offset, 0, 0.35)
        group.append(gate)
    with p.place(
        X(start) + cx + speed * (peak - start) + offset, y, z=z, g=group, layer=layer, s=scale, hd=ld
    ):
        before = getattr(p, "depth_span", None)
        p.depth_span = (start, stop)
        try:
            yield lock
        finally:
            p.depth_span = before


class Ink:
    """Draw a lit illustration in 1672 × 941 storyboard space, with y down."""

    def __init__(self, p, x=583, y=470.5):
        self.p, self.x, self.y = p, x, y

    def at(self, x, y):
        return x - self.x, self.y - y

    def fill(self, points, c, z=0, **kw):
        poly(self.p, [self.at(*q) for q in points], c, z, **kw)

    def ink(self, points, w, c, z=0, **kw):
        path(self.p, [self.at(*q) for q in points], w, c, z, **kw)

    def slash(self, x, y, u, v, w, c, z=0, **kw):
        streak(self.p, *self.at(x, y), *self.at(u, v), w, c, z, **kw)

    def round(self, x, y, w, h, c, z=0, a=0, **kw):
        self.p.oval(*self.at(x, y), w, h, c, z, a, **kw)

    def box(self, x, y, w, h, c, z=0, a=0, **kw):
        self.p.rect(*self.at(x, y), w, h, c, z, a, **kw)

    def shine(self, x, y, w, h, c, z=0, alpha=0.35, a=0, **kw):
        self.p.glow(*self.at(x, y), w, h, c, z, alpha, a, **kw)

    def stud(self, x, y, w, h, c, z=0, a=0, **kw):
        gem(self.p, *self.at(x, y), w, h, c, z, a, **kw)

    def thread(self, points, w, c, z=0, n=6, **kw):
        self.ink(bezier(*points, n=n), w, c, z, **kw)

    def pen(self, points, widths, c, z=0, **kw):
        taper(self.p, [self.at(*q) for q in points], widths, c, z, **kw)

    def sweep(self, points, widths, c, z=0, n=6, **kw):
        self.pen(bezier(*points, n=n), widths, c, z, **kw)

    def pin(self, x, y):
        return pivot(self.p, *self.at(x, y))

    def studline(self, pts, w, c, z=0, **kw):
        for a, b in itertools.pairwise(pts):
            self.slash(*a, *b, w, c, z, **kw)


def school(p, x, y, scale, n, col, z=0, seed=7, direction=1, hd=True):
    from .silverside import lanes

    groups = lanes(p, seed, direction, n)
    rng = Random(seed)
    for j in range(n):
        u, v = rng.uniform(-1, 1), rng.uniform(-1, 1)
        d = rng.uniform(0.56, 1.18) * (1 if j else 1.28)
        with p.place(
            x + u * scale * 5.8,
            y + v * (1 - 0.6 * abs(u)) * scale * 1.8,
            s=scale * d,
            z=z,
            hd=hd,
            g=groups[min(len(groups) - 1, int((1 - u * direction) * 0.5 * len(groups)))],
        ):
            p.oval(0, 0, 1, 0.265, col, 0, 8 + v * 12)
            blade(p, -0.53 * direction, -0.07 * direction, 0.38, 0.39, col, 0, -74 * direction)
            if j % 3 == 0:
                blade(p, -0.08, 0.12, 0.21, 0.28, col, 1, 20)


def bubbles(p, x, y, r, seed, n, z=0, dx=0, height=110, c="70f2ea"):
    rand = Random(seed)
    for j in range(n):
        t = rand.random()
        d = rand.uniform(0.3, 1) * r
        a = x + rand.gauss(0, r * 1.5) + t * dx
        b = y + t * height
        if j % 4 or d < 1.6:
            p.dot(a, b, d * 0.59, (c, 0.39), z, hd=True)
        else:
            ring(p, a, b, d, (c, 0.29), z, hd=True)
            p.dot(a - d * 0.17, b + d * 0.24, d * 0.24, ("cbffff", 0.76), z + 1, hd=True)


def strand(p, pts, color, edge, z=0, wide=2, hd=True):
    path(p, pts, wide, color, z, hd=hd)
    for j in range(0, len(pts) - 1, 2):
        streak(p, *pts[j], *pts[j + 1], wide * 0.53, edge, z + 1, hd=hd)


def chain(p, x, y, u, v, sag, s, z=0, c="030b19", edge="506778", hd=False):
    d = hypot(u - x, v - y)
    n = max(3, int(d / (s * 8.6)))
    for j in range(n):
        t = (j + 0.5) / n
        xx = x + (u - x) * t
        yy = y + (v - y) * t - 4 * sag * t * (1 - t)
        a = degrees(atan2(v - y - 4 * sag * (1 - 2 * t), u - x))
        ww = 1.42 * hypot(u - x, v - y - 4 * sag * (1 - 2 * t)) / n
        if j % 2:
            p.rect(xx, yy, ww, 3 * s, c, z + 1, a, hd=hd)
        else:
            p.shape(3622, xx, yy, ww, 6.75 * s, c, z, a, hd=hd)
        if j % 3 != 2:
            gem(p, xx, yy + (1.6 if j % 2 else 2.7) * s, ww * 0.6, 0.8 * s, edge, z + 2, a, hd=True)


def coral(p, x, y, h, base, tip, z=0, seed=8, n=7, sg=1, hd=False):
    """A lopsided branch of antler coral. Side shoots diverge before curving upward."""
    rng = Random(seed)
    with p.place(x, y, s=h / 40, z=z, hd=hd):
        trunk = [(0, 0), (sg * -0.5, 9), (sg * 3, 18), (sg * 2, 26), (sg * 6, 34), (sg * 5, 40)]
        for j, (a, b) in enumerate(itertools.pairwise(trunk)):
            w = 4.5 - 0.68 * j
            p.line(*a, *b, w, base, 0)
            p.dot(*b, w, base, 0)
        for j in range(n):
            k = j % 4 + 1
            a = trunk[k]
            side = sg * (-1 if (j < 4) else 1)
            b = (a[0] + side * rng.uniform(5, 10), a[1] + rng.uniform(1, 6))
            c = (b[0] + side * rng.uniform(0.2, 4), b[1] + rng.uniform(4, 10))
            w = 2.75 - 0.30 * k
            p.line(*a, *b, w, base, 0)
            p.line(*b, *c, w * 0.80, base, 0)
            p.dot(*c, w, tip if j % 3 else base, 1)
            if j % 2:
                e = c[0] + side * 3.7, c[1] + 2.6
                p.line(*b, *e, w * 0.6, tip, 1, hd=True)
                p.dot(*e, w * 0.8, tip, 1, hd=True)
        p.dot(*trunk[-1], 2.5, tip, 1)


def kelp(p, x, y, h, shade, edge, z=0, seed=8, n=5, dir=1, hd=True):
    rng = Random(seed)
    for j in range(n):
        a = rng.uniform(-0.42, 0.42) * h
        b = rng.uniform(0.42, 1) * h
        w = rng.uniform(0.06, 0.15) * h
        xx = x + rng.uniform(-0.11, 0.11) * h
        u, v = xx + a * 0.44, y + dir * b * 0.57
        gem(p, u, v, w, b, shade, z, -dir * degrees(atan2(a, b)), hd=hd)
        if j % 2 == 0:
            streak(p, xx, y, u + a * 0.39, v + dir * b * 0.4, w * 0.16, edge, z + 1, hd=hd)
