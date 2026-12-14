"""Body and transfer clearance in the moving frame of each hazard.

Artwork may project away from the route into open water. The full extent of
each collision still has to be covered in both detail modes. Coordinates below
include moving parents, both lanes and the core used for spider transfers.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from layout_groups import tags
from layout_motion import translate

from .atelier import simulation


@dataclass(frozen=True)
class Corridor:
    body: np.ndarray
    radius: float
    above: bool
    skin_gap: float
    both: bool
    x: float
    y: float
    beat: float
    kind: str
    serial: int

    def gap(self, points):
        """Smallest separating-axis distance to a convex, CCW skin."""
        v = np.asarray(points, dtype=float)
        xx, yy, ww, hh = self.body.T
        delta = np.roll(v, -1, axis=0) - v
        length = np.linalg.norm(delta, axis=1)
        normal = (delta[:, ::-1] * [1, -1]) / length[:, None]
        edge = np.sum(v * normal, axis=1)
        # Include the body axes as well as every face of the skin.
        z = np.maximum.reduce(
            [
                xx - ww - v[:, 0].max(),
                v[:, 0].min() - xx - ww,
                yy - hh - v[:, 1].max(),
                v[:, 1].min() - yy - hh,
            ]
        )
        for row, d in zip(normal, edge, strict=True):
            z = np.maximum(z, xx * row[0] + yy * row[1] - ww * abs(row[0]) - hh * abs(row[1]) - d)
        return float(z.min())


@lru_cache(maxsize=1)
def sweep():
    m, sw, _ = simulation()
    wheels = iter(m.r.wheels)
    result = {}
    for k, q in enumerate(m.p.ob):
        if q[1] != 742:
            continue
        obj = next(wheels)
        radius = 13.5 * q[32]
        x = q[2]
        side = 2.2 * radius + 37
        track = next((m.relx[g] for g in tags(q) if g in m.relx), m.x)
        s = slice(*np.searchsorted(track, (x - side, x + side)))
        xx = track[s] - x
        y = np.full_like(xx, q[3])
        for g in tags(q):
            for t, d in m.moving.get(g, ()):
                y += translate(d, t, m.b[s])
            assert g not in sw.open
        paths = []
        for lane in range(2):
            yy = m.ys[lane, s] - y
            rr = m.rad[lane, s]
            ok = np.isfinite(yy) & (rr > 0)
            if not ok.any():
                continue
            paths.append(np.column_stack((xx[ok], yy[ok], rr[ok], rr[ok])))
            for j in np.flatnonzero(ok & (m.warp[lane, s] == 1)):
                prev = m.ys[lane, s.start + j - 1] - y[j]
                if np.isfinite(prev):
                    paths.append(np.asarray([[xx[j], (prev + yy[j]) / 2, 4.5, abs(yy[j] - prev) / 2]]))
        body = np.concatenate(paths, axis=0)
        dx, dy, rx, ry = body.T
        gap = np.hypot(np.maximum(0, abs(dx) - rx), np.maximum(0, abs(dy) - ry)) - radius
        near = int(np.argmin(gap))
        above = dy[near] >= 0
        close = gap < 20
        both = bool(np.any(close & (dy < 0)) and np.any(close & (dy > 0)))
        result[k] = Corridor(
            body,
            radius,
            bool(above),
            float(gap[near]),
            both,
            obj.x,
            obj.y,
            obj.b,
            obj.kind,
            len(result),
        )
    assert len(result) == 413
    return result


@dataclass(frozen=True)
class Cut:
    design: str
    angle: float
    width: float
    top: float
    foot: float
    high: float
    low: float
    gap: float


def hull(profile, angle, radius):
    """Two tangent peaks and an optional vertical shoulder. Flat at height one.

    A face from (0,t) to (a,c) touches the unit circle where
    c=t-a*sqrt(t*t-1). The common diagonal case reduces to one kite.
    """
    from math import cos, radians, sin, sqrt

    a, t, u = profile
    hi = max(0, t - a * sqrt(t * t - 1))
    lo = max(0, u - a * sqrt(u * u - 1))
    verts = [(-a, -lo)]
    if u > 1:
        verts.append((0, -u))
    verts.append((a, -lo))
    if hi + lo > 0.0001:
        verts.append((a, hi))
    if t > 1:
        verts.append((0, t))
    if hi + lo > 0.0001:
        verts.append((-a, hi))
    sn, cs = sin(radians(angle)), cos(radians(angle))
    size = radius + 0.12
    return (
        [(size * (cs * x - sn * y), size * (sn * x + cs * y)) for x, y in verts],
        (a * size, t * size, u * size, hi * size, lo * size),
    )


def planted(c):
    """Use a single cutting edge for a hazard anchored to a face.
    The authored blocks are already in their gameplay positions here.
    """
    route = simulation()[0].r
    if c.both:
        return False
    side = 1 if c.above else -1
    for bl in route.blocks:
        if bl.up != side or not (bl.l - 0.4 * c.radius <= c.x <= bl.r + 0.4 * c.radius):
            continue
        if -0.42 * c.radius <= (c.y - bl.y) * side <= 1.22 * c.radius:
            return True
    for x, y, up, t in route.spines:
        if up == side and np.hypot(x - c.x, y + up * t * 15 - c.y) < 13 * t + c.radius:
            return True
    return False


def styles(c, near):
    j = c.serial
    # Form follows function. Use one family for an entire musical phrase.
    # The paired dives have long arrow tips and the codes have quiet maroon fins.
    b = c.beat
    up = 0 if c.above else 180
    rooted = (
        c.kind in ("boil", "crown", "barnacle")
        or c.y < 31
        or planted(c)
        or 144 < c.beat < 148
        and c.y > 265
    )
    if c.y < 31:
        up = 0
    if c.y > 255:
        up = 180
    if rooted:
        family = "ridge" if near or c.y < 15 or c.kind == "boil" else "tooth"
        wanted = [(1.007, 1.34, 1), (1.008, 1.21, 1.16), (1.006, 1.108, 1.108)]
        slopes = [0, -6, 6]
    elif c.both or c.kind == "needle" or (64 < b < 81) or (144 < b < 155):
        family = "double"
        wanted = [(1.069, 1.47, 1.47), (1.042, 1.34, 1.34), (1.028, 1.24, 1.24)]
        slopes = [0, 90, 8, -8] if c.both else [0, 8, -8, 90]
    elif (28 < b < 40) or (128 < b < 144) or (104 < b < 112):
        family = "current" if c.radius >= 18 else "sliver"
        if family == "current":
            wanted = [(1.065, 1.80, 1.147), (1.048, 1.54, 1.118), (1.029, 1.36, 1.09)]
            slopes = [90, 82, 98, 0]
        else:
            wanted = [(1.054, 1.58, 1.26), (1.027, 1.34, 1.16)]
            slopes = [0, 90]
    elif c.kind == "pin" or c.kind == "ratchet" or c.radius < 15:
        family = "sliver"
        wanted = [(1.073, 1.72, 1.23), (1.039, 1.51, 1.18), (1.018, 1.36, 1.16)]
        k = 1 if int(b // 4) % 2 else -1
        slopes = [7 * k, 0, -7 * k, 90]
    elif b < 16 or 48 < b < 64 or 112 < b < 128 or 160 < b < 176:
        family = "fin"
        wanted = [(1.035, 1.68, 1.045), (1.022, 1.43, 1.033), (1.012, 1.21, 1.07)]
        slopes = [-13, 9, 0] if j % 4 < 2 else [9, -13, 0]
    else:
        family = "tooth"
        wanted = [(1.07, 1.43, 1), (1.05, 1.29, 1), (1.01, 1.20, 1)]
        slopes = [0, 9, -9]
    # The two closing teeth run tangent to the 12-degree held dash.
    if b > 185:
        family = "tooth"
        slopes = [12, 0]
        wanted = [(1.006, 1.165, 1), (1.003, 1.10, 1.108)]
    # Cap the amount taken from the perceived gap. Never change the hitbox.
    target = min(6.0, c.skin_gap * 0.67)
    for profile in wanted + [(1.003, 1.126, 1.126), (1.002, 1.055, 1.055)]:
        for angle in slopes:
            tip = angle + up
            verts, dims = hull(profile, tip, c.radius)
            margin = c.gap(verts)
            if margin >= target:
                return Cut(family, tip, *dims, margin)
    for tip in range(up, up + 90, 4):
        verts, dims = hull((1.0, 1.1547, 1.1547), tip, c.radius)
        margin = c.gap(verts)
        if margin > min(1.8, c.skin_gap * 0.48):
            return Cut(family, tip, *dims, margin)
    raise ValueError(c.serial, c.beat, c.skin_gap)


@lru_cache(maxsize=1)
def shapes():
    data = sweep()
    result = {}
    for k, c in data.items():
        near = any(
            a is not c and abs(a.y - c.y) < 9 and abs(a.x - c.x) < 1.16 * (a.radius + c.radius)
            for a in data.values()
        )
        result[k] = styles(c, near)
    return result
