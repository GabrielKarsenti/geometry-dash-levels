"""Projection of an offline contact sweep onto an original drafting preview."""

from bisect import bisect_right
from collections import defaultdict
from math import atan2, degrees, hypot, isfinite, sin

import numpy as np

from audit_motion import Motion
from clearance import Sweep, groups
from route import X


def prepare(p):
    if hasattr(p, "tween"):
        return
    p.m = m = Motion(p, p.route).run()
    p.sweep = Sweep(m)
    p.pivots = {}
    event = p.events.copy()
    p.contact_log = []
    for start, q in p.sweep.open.values():
        event.append((start, 901, q))
    for q in p.ob:
        if q[1] in (1006, 1007) and q.get(11):
            reading = p.sweep.touch(q)
            p.contact_log.append((q, reading))
            if reading is not None:
                event.append((reading[0], q[1], q))
    p.tween = sorted(event, key=lambda e: e[0])
    pivots = {d[71] for _, i, d in p.tween if i in [1346, 2067]}
    alpha = {d[51] for _, i, d in p.tween if i == 1007}
    xanim = {d[51] for _, i, d in p.tween if i == 901 and (d.get(28) or d.get(58))}
    turn = {d[51]: d[71] for _, i, d in p.tween if i in (1346, 2067)}
    p.stacks = defaultdict(list)
    p.art = []
    p.hit = []
    for q in p.ob:
        gs = groups(q)
        for g in gs:
            if g in pivots:
                p.pivots[g] = q[2], q[3]
        p.art.append((q, gs))
    for q, gs in p.art:
        if q[1] in (146, 144, 742):
            p.hit.append((q, gs))
        dg = tuple(g for g in gs if g in xanim)
        ag = tuple(g for g in gs if g in alpha)
        mx = q[2]
        ext = 34 * q.get(32, 1) * (q.get(128, 1) + q.get(129, 1))
        for g in gs:
            if g in turn:
                cx, cy = p.pivots[turn[g]]
                ext += 2.2 * hypot(q[2] - cx, q[3] - cy)
        p.stacks[dg, ag].append((mx, ext, (q, gs)))
    p.clusters = []
    for (dg, ag), items in p.stacks.items():
        items.sort(key=lambda x: x[0])
        # Bin the very long strips separately from the individual engravings.
        for xl, xh in [(0, 120), (120, 360), (360, 2000), (2000, 9999999)]:
            batch = [(x, pair) for x, r, pair in items if xl <= r < xh]
            if batch:
                xx, oo = zip(*batch)
                p.clusters.append((dg, ag, xh, xx, oo))
    # A horizontal clock, eased switch between the camera bands measured in the earlier drafts.
    ch = [
        (0, 92),
        (5, 92),
        (8, 98),
        (10.18, 106),
        (10.95, 185),
        (12.12, 186),
        (13.4, 114),
        (14.67, 111),
        (16.88, 97),
        (20.77, 97),
        (21.69, 158),
        (23.74, 158),
        (24.93, 108),
        (27.22, 113),
        (28.83, 173),
        (37.3, 173),
        (38.68, 164),
        (39.54, 175),
        (40.4, 192),
        (54.5, 192),
        (55.62, 180),
        (56.54, 97),
        (61.9, 97),
        (63.77, 103),
        (64.77, 165),
        (78.46, 165),
        (79.2, 142),
        (80.25, 91),
        (84, 91),
        (87, 105),
        (95.34, 105),
        (96.28, 192),
        (119.12, 192),
        (120.7, 97),
        (123.9, 97),
        (125.91, 175),
        (127.83, 106),
        (131.55, 106),
        (132.76, 186),
        (143.66, 186),
        (144.98, 105),
        (145.81, 105),
        (146.94, 141),
        (147.86, 127),
        (148.92, 163),
        (155.2, 163),
        (156.4, 102),
        (159, 102),
        (161.22, 110),
        (163.2, 110),
        (166.65, 92),
        (170.4, 92),
    ]
    p.bands = list(zip(*ch))
    # Give the original preview glyph a single continuous turn between each
    # takeoff and landing. Never rotate the collision envelope in the sweep.
    p.spin = np.zeros_like(m.ys)
    for lane in (0, 1):
        dy = np.abs(np.diff(m.ys[lane], prepend=np.nan))
        active = (m.modes[lane] == "cube") & (dy > 0.0001) & (m.warp[lane] == 0)
        moving = (m.modes[lane] == "cube") & ((active | np.roll(active, 1)) & (m.warp[lane] == 0))
        edges = np.flatnonzero(np.diff(np.r_[False, moving, False].astype(int)))
        for lo, hi in edges.reshape((-1, 2)):
            length = hi - lo
            if length < 9:
                continue
            quarter = max(1, round(length / (m.fps * 0.207)))
            phase = np.arange(length) / length
            p.spin[lane, lo:hi] = (
                -90
                * quarter
                * int(m.inv[lane, lo])
                * (phase + 0.15 * (phase - phase * phase) * (2 * phase - 1))
            )

    active = np.where(np.isin(m.modes[0], ["cube", "robot"]), np.clip(m.ys[0] - 92, 0, 145), 0)
    p.height = np.convolve(active, np.ones(112) / 112, mode="same")


def visible(p, values, left, right):
    for dg, ag, r, xx, oo in p.clusters:
        if any(values[g][2] < 0.003 for g in ag):
            continue
        offset = sum(values[g][0] for g in dg)
        if xx[-1] < left - r - offset or xx[0] > right + r - offset:
            continue
        i = bisect_right(xx, left - r - offset)
        j = bisect_right(xx, right + r - offset)
        yield from oo[i:j]


def camera_y(p, b):
    xs, ys = p.bands
    j = max(0, min(len(xs) - 2, bisect_right(xs, b) - 1))
    f = max(0, min(1, (b - xs[j]) / (xs[j + 1] - xs[j])))
    t = f * f * (3 - 2 * f)
    y = ys[j] + (ys[j + 1] - ys[j]) * t
    respond = p.height[max(0, min(len(p.height) - 1, round(b / p.m.step)))]
    return max(y, min(y + 29, 92 + 0.62 * respond))


SHAPES = {
    "cube": '<rect x="-13" y="-13" width="26" height="26" rx="3"/><path d="M-6 0L0 7L6 0L0 -7Z" fill="#fff5c1"/>',
    "ball": '<circle r="13"/><path d="M-9 0H9M0 -9V9" stroke="#252245" stroke-width="3"/><circle r="5" fill="#fff5c1"/>',
    "robot": '<path d="M-12 -7V9L-7 13H9L13 7V-5L9 -8V-13H2V-8H-3V-13H-11Z"/><path d="M-4 4H10L7 0H-1Z" fill="#fff7cc"/>',
    "spider": '<path d="M-15 -12L-13 -2L-7 0L-12 10L-2 7L4 11L12 6V-3L16 -12H10L5 -6H-4L-8 -12Z"/><circle cx="6" cy="3" r="3" fill="#fff7cc"/>',
    "wave": '<path d="M-11 -8L12 0L-11 8L-6 0Z"/>',
    "ship": '<path d="M-17 -8L-13 2L-16 11L-4 6L3 9L19 0L5 -9L-3 -6Z"/><circle r="3" cx="3" cy="1" fill="#fff7cc"/>',
    "ufo": '<ellipse cy="2" rx="10" ry="10"/><ellipse cy="-3" rx="17" ry="6"/><path d="M-7 -3H7"/>',
    "swing": '<path d="M-12 0L0 15L11 0L0 -15Z"/><circle r="7" fill="#fff7cc"/>',
}


def markers(p, b, left, lower):
    m = p.m
    j = min(len(m.b) - 1, max(0, round(b / m.step)))
    bodies = []
    for k in (0, 1):
        mode = m.modes[k, j]
        if not mode:
            continue
        y = m.ys[k, j] - lower
        x = X(b) - left
        paint, shine = ("ff5746", "ffeb8f") if not k else ("67ebef", "ffffff")
        wave = mode == "wave"
        vs = []
        for idx in range(j, max(-1, j - (160 if wave else 50)), -1):
            if not isfinite(m.ys[k, idx]):
                break
            if idx != j and m.modes[k, idx] != mode and (wave or m.modes[k, idx] == "wave"):
                break
            u = m.x[idx] - left
            v = m.ys[k, idx] - lower
            vs.append((u, v))
        if len(vs) > 1:
            for a in range(0, len(vs) - 1, 9):
                trail = " ".join(f"{u:.2f},{v:.2f}" for u, v in vs[a : a + 10])
                op = (1 - a / len(vs)) * (0.94 if wave else 0.52)
                bodies.append(
                    f'<polyline points="{trail}" fill="none" opacity="{op:.3f}" stroke="#{shine}" stroke-width="{5.4 if wave else 3.1}" stroke-linejoin="round" stroke-linecap="round"/>'
                )
        midx = max(0, j - 2)
        slope = (
            degrees(atan2(m.ys[k, j] - m.ys[k, midx], max(0.1, m.x[j] - m.x[midx])))
            if isfinite(m.ys[k, midx])
            else 0
        )
        turn = (
            slope
            if wave
            else slope * 0.6
            if mode == "ship"
            else 18 * sin(4 * b)
            if mode == "swing"
            else p.spin[k, j]
            if mode == "cube"
            else -b * 155
            if mode == "ball"
            else 0
        )
        s = m.rad[k, j] / (5 if wave else 13.75 if mode == "spider" else 15)
        sy = s * (-1 if m.inv[k, j] < 0 and mode in ("robot", "spider", "cube") else 1)
        shape = SHAPES[mode]
        if mode == "robot":
            foot = 1.5 + 1.2 * sin(b * 24)
            shape = f'<path d="M-12 -6V9L-7 13H9L13 7V-6L9 -8H-11Z"/><path d="M-4 5H10L7 1H-1Z" fill="#fff7cc"/><path d="M-10 -9L{-11 + foot:.2f} -13H{-5 + foot:.2f}V-10Z M3 -9L{5 - foot:.2f} -13H{12 - foot:.2f}V-10Z"/>'
        open_tag = f'<g transform="translate({x:.3f} {y:.3f}) rotate({turn:.2f}) scale({s:.2f} {sy:.2f})" stroke-linejoin="round" fill="#{paint}"'
        bodies.append(open_tag + f' stroke="#140f24" stroke-width="4.8">{shape}</g>')
        bodies.append(open_tag + f' stroke="#fffee3" stroke-width="1.7">{shape}</g>')
    return "".join(bodies)
