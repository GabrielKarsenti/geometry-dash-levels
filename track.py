"""Optical readings of instrumented in-game rehearsal builds."""

import sys
from itertools import groupby

import numpy as np

from screen import Run
from tempo import T


def components(xs):
    return [np.array([k for i, k in s]) for _, s in groupby(enumerate(xs), lambda t: t[0] - t[1])]


def read(im):
    a = np.array(im).astype(np.int16)
    r, g, b = a.transpose((2, 0, 1))
    h, w = r.shape
    mask = (r > 200) & (g > 131) & (g < 194) & (b < 108)
    m = np.where(mask.sum(axis=1) > max(8, w * 0.012))[0]
    patterns = components(m[m > h * 0.45])
    floor = next((s[0] - 1 for s in reversed(patterns) if len(s) >= 8), None)
    if floor is None:
        return None
    marker = [
        np.mean(s)
        for s in components(np.where(mask[floor + 1 : floor + 12].sum(axis=0) >= 7)[0])
        if 3 <= len(s) <= 12
    ]
    cx = 0.3486 * w
    area = np.zeros_like(r, dtype=bool)
    dx = round(0.036 * w)
    area[round(0.13 * h) : floor, round(cx) - dx : round(cx) + dx] = True
    red = (r > 145) & (g < 100) & (b < 115)
    y, x = np.where(area & (red | ((r > 197) & (g > 175) & (b < 137))))
    return (floor, marker, np.nan if len(x) < 20 else floor - np.mean(y), len(x))


def history(name, bm, zoom=0.78, base=0):
    cap = Run(name)
    l = []
    for t, f in cap.saved:
        if t < 0:
            continue
        im = cap.frame(t)
        found = read(im)
        if not found:
            continue
        floor, marks, y, count = found
        world = t - 0.045 + base * T
        x = bm(world / T)
        sc = im.width * zoom / 495.0
        if len(marks) == 0:
            continue
        est = [
            (round(bm.beat(x + (m - 0.3486 * im.width) / sc)), (m - 0.3486 * im.width) / sc)
            for m in marks
        ]
        xmid = np.median([bm(b) - d for b, d in est])
        ts = bm.beat(xmid)
        delay = t - (ts - base) * T
        l.append([t, ts, 1000 * delay, y / sc if count > 20 else np.nan, count, floor, xmid])
    return np.array(l)


if __name__ == "__main__":
    from tempo import Clock

    bm = Clock([(0, 1), (8, 0), (12, 2), (28, 0), (46, 2)])
    a = history(sys.argv[1], bm)
    np.savetxt("checks/phys.csv", a, fmt="%.4f", delimiter=",")
    for b in range(63):
        c = a[(a[:, 1] >= b) & (a[:, 1] < b + 1)]
        if len(c) == 0:
            continue
        print(
            b,
            len(c),
            round(np.median(c[:, 2])),
            round(np.median(c[:, 5])),
            [int(v) if np.isfinite(v) else None for v in c[::2, 3]],
        )
