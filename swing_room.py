"""Sensitivity matrix for the unrecorded swing passage. All cases are hypothetical."""

import csv
from itertools import product
from pathlib import Path

import numpy as np

from audit_motion import Motion
from canvas import T
from clearance import groups, translate


def channel(m):
    start = next(b for b, l, o, y in m.portal if o.i == 1933)
    end = next(b for b, l, o, y in m.portal if o.i == 660 and b > 136)
    taps = [b for b, d in m.r.touches if 136 < b < 140]
    sel = (m.b >= start) & (m.b < end)
    t, x = m.b[sel], m.x[sel]
    low, high = np.full(len(t), -600.0), np.full(len(t), 600.0)
    roofs = {o.g for o in m.r.forms if o.height < 0}
    for q in m.p.ob:
        if q[1] != 146:
            continue
        sel = np.where(abs(x - q[2]) <= q.get(128, 1) * 15 + 15)[0]
        if not len(sel):
            continue
        cy = q[3]
        for gid in groups(q):
            for at, d in m.moving.get(gid, ()):
                cy = cy + translate(d, at, t[sel])
        if roofs.intersection(groups(q)):
            high[sel] = np.minimum(high[sel], cy - q.get(129, 1) * 15 - 15)
        else:
            low[sel] = np.maximum(low[sel], cy + q.get(129, 1) * 15 + 15)
    high[-1] = min(55, high[-1])
    return t, low, high, taps


def sweep(bands, scenarios, offsets):
    t, low, high, taps = bands
    n, k = len(scenarios), len(offsets)
    count = n * k
    y, v, a = np.repeat(np.array(scenarios, dtype=float), k, axis=0).T
    countdown = np.rint(
        (np.tile(np.array(taps)[None, :] + np.array(offsets), (n, 1)) - 0.003) / ((1.0 / 240) / T)
    ).astype(int) - round(t[0] * 240 * T)
    inv = np.ones(count)
    fail = np.full(count, 800.0)
    for j in range(len(t)):
        if 0 < t[j] - 136.09 < 3.0:
            events = (countdown == j).any(axis=1)
            inv[events] *= -1
            v[events] *= 0.8
        v = np.clip(v - inv * a / 240, -480, 480)
        y += v / 240
        v[y < 15] = 0
        y = np.maximum(y, 15)
        fail = np.minimum(fail, np.minimum(y - low[j], high[j] - y))
    return fail.reshape(n, k)


def main():
    m = Motion().run()
    bands = channel(m)
    print("nominal", sweep(bands, [(130.5, -64, 1030)], [(0, 0, 0, 0)]))
    scenarios = list(
        product([115, 130, 145], [-280, -210, -140, -70, 0, 70], [780, 970, 1030, 1240, 1440, 1600])
    )
    offsets = list(
        product(np.arange(-9, 10, 1) / 32, np.arange(-2, 3) / 16, [0.0], np.arange(-2, 3) / 16)
    )
    best = []
    for j in range(0, len(scenarios), 6):
        seg = scenarios[j : j + 6]
        matrix = sweep(bands, seg, offsets)
        for s, row in zip(seg, matrix):
            z = row.argmax()
            n = int((row >= 4).sum())
            best.append(
                [*s, round(row[offsets.index((0, 0, 0, 0))], 1), n, round(row[z], 1), *offsets[z]]
            )
    file = Path("checks/swing.csv")
    with file.open("w") as f:
        w = csv.writer(f)
        w.writerow(
            ["y", "initial_v", "accel", "nominal", "combinations", "best_margin", "1", "2", "3", "4"]
        )
        w.writerows(best)
    print(
        "alternate successes",
        sum(r[4] > 0 for r in best),
        len(best),
        "default",
        sum(r[3] >= 0 for r in best),
    )
    print("weakest", *[row[:6] for row in sorted(best, key=lambda a: a[5])[:6]])
    print("smallest number", min(r[4] for r in best))


if __name__ == "__main__":
    main()
