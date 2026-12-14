"""Swept contact tests for the level geometry, including live door positions."""

import sys
from collections import defaultdict

import numpy as np

from layout_motion import Motion, translate
from layout_valves import EVENT
from route import X


def near(m, x, w):
    return slice(*np.searchsorted(m.x, (x - w, x + w)))


def groups(o):
    return tuple(map(int, str(o[57]).split("."))) if 57 in o else ()


class Sweep:
    def __init__(
        self, m=None, *, verbose=False, blade_radius=13.5, solid_ratio=0.55, spike=(0.26, 0.55)
    ):
        self.spike = spike
        self.blade_radius = blade_radius
        self.solid_ratio = solid_ratio
        self.m = m or Motion().run()
        self.verbose = verbose
        self.open = {}
        self.all = []
        self.misses = []
        self.impacts = []
        self.channels = defaultdict(list)
        self.name = {v: k for k, v in self.m.p.labels.items()}
        self.evidence = {}
        self.kinds = {}
        self.contacts = {}
        self.cues = {}
        self.links()
        self.results = []
        self.check()

    def touch(self, q):
        m = self.m
        x, y = q[2], q[3]
        s = near(m, x, 60)
        dx = np.abs(m.x[s] - x) - q.get(128, 1) * 15
        dy = np.abs(m.ys[:, s] - y) - q.get(129, 1) * 15
        test = (dx <= m.rad[:, s]) & (dy <= m.rad[:, s])
        active = np.flatnonzero(test.any(axis=0))
        if not len(active):
            return None
        j = active[0]
        lane = int(np.argmax(test[:, j]))
        return float(m.b[s][j]), lane, float(m.ys[lane, s][j]), float(m.x[s][j])

    def links(self):
        m = self.m
        for q in m.critical:
            g = q[51]
            reading = self.touch(q)
            if reading is None:
                self.misses.append(self.name[g])
                continue
            b, lane, y, x = reading
            self.open[g] = (b, q)
            self.contacts[g] = (self.name[g], round(b, 4), lane, round(y, 2), x)
        by_event = defaultdict(list)
        for b, oid in m.fired.values():
            by_event[EVENT[oid]].append(b)
        for q, armed, event in m.valves:
            at = min((t for t in by_event[event] if t >= armed), default=None)
            group = q[51]
            if at is None:
                self.misses.append(self.name[group])
                continue
            self.open[group] = (at, q)
            self.contacts[group] = (self.name[group], round(at, 4), 0, round(m.at(at), 2), X(at))
        for b, k, portal, yy in m.portal:
            near(m, portal.x, 19)
            self.cues[round(X.beat(portal.x), 3)] = (
                portal.i,
                abs(portal.y - yy),
                portal.d.get(129, 1) * 45,
            )
        for w in m.r.wheels:
            self.kinds[w.g] = w
        for f in m.r.forms:
            self.kinds[f.g] = f

    def check(self):
        m = self.m
        for q in m.p.ob:
            i = q[1]
            if i not in (146, 144, 742, 673):
                continue
            x, y = q[2], q[3]
            if m.changed is not None and not m.changed[0] - 420 <= x <= m.changed[1] + 420:
                continue
            tags = groups(q)
            g = tags[1] if len(tags) > 1 else 0
            obj = self.kinds.get(g)
            label = self.name.get(g, "floor")
            if hasattr(obj, "kind"):
                label = (
                    obj.kind
                    + ":"
                    + str(round(obj.b, 3))
                    + (
                        "/lo"
                        if obj.kind == "wing" and obj.height > 0
                        else "/hi"
                        if obj.kind == "wing"
                        else ""
                    )
                )
            if i == 144:
                final_x = x + sum(m.track_end.get(u, 0) for u in tags)
                label = "coral:" + str(round(X.beat(final_x), 3))
            w = 15 * q.get(128, 1) * q.get(32, 1)
            h = 15 * q.get(129, 1) * q.get(32, 1)
            if i == 742:
                w = h = q.get(32, 1) * self.blade_radius
            if i == 144:
                # Conservative core around the middle of a standard triangular hazard.
                w, h = w * self.spike[0], h * self.spike[1]
            track = next((m.relx[t] for t in tags if t in m.relx), m.x)
            s = slice(*np.searchsorted(track, (x - w - 39, x + w + 39)))
            if not len(track[s]):
                continue
            B = m.b[s]
            Xs = track[s]
            dy = y
            for group in tags:
                for b0, d in m.moving.get(group, ()):
                    dy = dy + translate(d, b0, B)
                if group in self.open:
                    b0, d = self.open[group]
                    dy = dy + translate(d, b0, B)
            for idx in range(2):
                if idx and not np.any(m.rad[idx, s]):
                    continue
                ys = m.ys[idx, s]
                rr = m.rad[idx, s]
                if i == 742:
                    dx = np.maximum(0, np.abs(Xs - x) - rr)
                    u = np.maximum(0, np.abs(ys - dy) - rr)
                    margin = np.hypot(dx, u) - w
                elif i == 673:
                    # Separating axes for an axis-aligned wave box and a
                    # right triangle. X/Y flips mirror the two sloped faces.
                    xx = (Xs - x) * (-1 if q.get(4) else 1)
                    yy = (ys - dy) * (-1 if q.get(5) else 1)
                    face = (yy * w - xx * h) / (w + h)
                    margin = np.maximum.reduce([abs(xx) - w, abs(yy) - h, face]) - rr
                elif i == 144:
                    margin = np.maximum(abs(Xs - x) - w, abs(ys - dy) - h) - rr
                else:
                    if hasattr(obj, "kind") or label.startswith(
                        ("iris", "latch", "Undertide", "Daybreak", "valve", "tideway")
                    ):
                        radius = rr
                    else:
                        # A normal platform catches feet at 15u. Against its side,
                        # require a protected body inside the ordinary axis-aligned box.
                        radius = rr * self.solid_ratio
                    margin = np.maximum(abs(Xs - x) - w, abs(ys - dy) - h) - radius
                margin = np.nan_to_num(margin, nan=99999)
                if i in (144, 742):
                    # Spider movement checks the narrower core along its vertical ray.
                    idj = np.flatnonzero(m.warp[idx, s] == 1)
                    for j in idj:
                        py = dy if np.isscalar(dy) else dy[j]
                        y0 = ys[j - 1] if j else m.ys[idx, s.start - 1]
                        if min(y0, ys[j]) <= py <= max(y0, ys[j]):
                            margin[j] = min(margin[j], abs(Xs[j] - x) - w - 4.5)
                j = int(np.argmin(margin))
                minimum = float(margin[j])
                if minimum < -0.05:
                    first = int(np.argmax(margin < -0.05))
                    self.impacts.append((float(B[first]), label, idx, float(margin[first])))
                if minimum > 54:
                    continue
                py = dy if np.isscalar(dy) else dy[j]
                rec = (
                    float(B[j]),
                    label,
                    idx,
                    minimum,
                    float(ys[j]),
                    float(py),
                    float(Xs[j] - x),
                    w,
                    h,
                )
                self.all.append(rec)
                key = (label, idx)
                if key not in self.evidence or self.evidence[key][3] > minimum:
                    self.evidence[key] = rec
        self.results = sorted(self.evidence.values())

    def summary(self, threshold=4):
        print(
            "live contacts",
            len(self.open),
            "missed",
            self.misses,
            "collisions",
            sum(q[3] < -0.1 for q in self.results),
        )
        for b, label, k, delta, y, oy, dx, w, h in self.results:
            if delta < threshold:
                print(
                    f"{b:7.3f} {k} {label:20} m={delta:5.1f} y{y:.0f} o{oy:.0f} x{dx:.0f} r{w:.0f} h{h:.0f}"
                )


if __name__ == "__main__":
    m = Motion().run()
    Sweep(m).summary(float(sys.argv[1]) if len(sys.argv) > 1 else 2.5)
