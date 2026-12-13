"""Find useful physical edges, with clear space on both sides of intended presses.
Each candidate must affect a simulated alternate run including both players.
"""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from layout_motion import Motion
from route import X


def history(m, beat, mode, t):
    if mode == "skip":
        m.run(skip={beat})
    elif mode == "press":
        m.run(offsets={beat: t})
    elif mode == "hold":
        m.run(changes={beat: t})
    else:
        m.run()
    return (m.ys.copy(), m.rad.copy(), m.warp.copy())


def distance(m, a, s, xx, yy):
    ys, rr, z = a
    ys, rr, z = ys[:, s], rr[:, s], z[:, s]
    result = np.full(xx.shape, 600.0)
    for j in [0, 1]:
        if not np.isfinite(ys[j]).any():
            continue
        x = m.x[s]
        dx = np.abs(xx[:, None] - x[None])
        dx1 = np.maximum(0, dx - rr[j, None])
        dy1 = np.maximum(0, np.abs(yy[:, None] - ys[j, None]) - rr[j, None])
        r = dx1 * dx1 + dy1 * dy1
        for k in np.flatnonzero(z[j] == 1):
            if not k:
                continue
            lo, hi = sorted(ys[j, k - 1 : k + 1])
            r[:, k] = np.minimum(
                r[:, k],
                np.maximum(0, dx[:, k] - 5) ** 2 + np.maximum(np.maximum(lo - yy, yy - hi), 0) ** 2,
            )
        result = np.minimum(result, np.sqrt(np.nanmin(r, axis=1)))
    return result


def init():
    global m, nominal
    m = Motion()
    nominal = history(m, None, "original", 0)


def fit(data):
    beat, options = data
    rr = m.r
    x0 = X(beat)
    t = np.arange(x0 - 20, x0 + 158, 4)
    xx, yy = np.meshgrid(t, np.arange(10, 323, 5))
    xx, yy = xx.ravel(), yy.ravel()
    ok = np.ones(len(xx), bool)
    # Keep enough empty screen around interactables.
    for z in rr.items:
        if abs(z.x - x0) > 265:
            continue
        if z.i in [12, 13, 47, 111, 745, 660, 1331, 286, 287, 1933, 101, 99]:
            ok &= (abs(xx - z.x) > 46) | (abs(yy - z.y) > 90)
        else:
            ok &= np.hypot(xx - z.x, yy - z.y) > 51
    for z in rr.wheels:
        if abs(z.x - x0) < 240:
            ok &= np.hypot(xx - z.x, yy - z.y) > z.radius + 25
    for z in rr.blocks:
        if z.l - x0 > 230 or z.r - x0 < -80:
            continue
        bot, top = sorted([z.y, z.y - z.up * (z.depth or (z.y if z.up == 1 else 450 - z.y))])
        ok &= ~((xx > z.l - 9) & (xx < z.r + 9) & (yy > bot - 9) & (yy < top + 9))
    for box in rr.musicboxes:
        ok &= ~((xx > X(box.start) - 30) & (xx < X(box.end) + 24))
    xx, yy = xx[ok], yy[ok]
    if len(xx) == 0:
        return beat, []
    s = np.s_[np.searchsorted(m.x, x0 - 92) : np.searchsorted(m.x, x0 + 236)]
    dn = distance(m, nominal, s, xx, yy)
    h = (dn >= 20) & (dn < 95)
    xx, yy, dn = xx[h], yy[h], dn[h]
    if len(xx) == 0:
        return beat, []
    available = dn - 9.5
    for t in [-28, 28]:
        a = history(m, beat, "press", t)
        available = np.minimum(available, distance(m, a, s, xx, yy) - 3.1)
    allowed = np.minimum(25, np.floor(available))
    ok = allowed >= 11
    xx, yy, dn, allowed = [v[ok] for v in [xx, yy, dn, allowed]]
    if len(xx) == 0:
        return beat, []
    benefit = np.zeros_like(xx)
    why = []
    for t in [0, -60, 60]:
        if t not in options:
            continue
        failure = history(m, beat, "skip" if t == 0 else "press", t)
        diff = allowed - distance(m, failure, s, xx, yy)
        pts = np.where(diff > 2, 12 + np.minimum(diff, 10), 0)
        benefit += (3 if t == 0 else 1) * pts
        why.append((t, diff))
    priority = benefit - abs(allowed - 18) * 0.24 - abs(xx - x0 - 47) * 0.014
    candidates = []
    for i in np.argsort(-priority)[:160]:
        if priority[i] <= 8:
            break
        if all(np.hypot(xx[i] - k[1], yy[i] - k[2]) > 27 for k in candidates):
            candidates.append(
                [
                    round(float(priority[i]), 2),
                    float(xx[i]),
                    round(float(yy[i]), 3),
                    int(allowed[i]),
                    [t for t, d in why if d[i] > 2],
                ]
            )
        if len(candidates) > 4:
            break
    return beat, candidates


def main():
    m = Motion().run()
    data = {}
    for row in csv.DictReader(Path("checks/tg3.csv").read_text().splitlines()):
        b = float(row["beat"])
        if not int(row["passes"]):
            continue
        if row["test"] == "omit":
            data.setdefault(b, []).append(0)
        if row["test"] == "press" and abs(int(row["variation"])) == 60:
            data.setdefault(b, []).append(int(row["variation"]))
    jobs = [
        (beat, alts)
        for beat, alts in data.items()
        if (0 in alts or len(alts) == 2)
        and beat in m.taps
        and not (68.1 <= beat < 72.7 or 148.2 <= beat < 152.5 or 95.9 < beat < 112 or 80.9 < beat < 82)
    ]
    print(len(jobs), flush=True)
    out = []
    with ProcessPoolExecutor(max_workers=4, initializer=init) as pool:
        for b, candidates in pool.map(fit, jobs):
            if candidates:
                out.append((b, candidates))
                print(b, round(X.beat(candidates[0][1]), 3), candidates[0][2:], flush=True)
    Path("checks/new_gates.json").write_text(json.dumps(out))


if __name__ == "__main__":
    main()
