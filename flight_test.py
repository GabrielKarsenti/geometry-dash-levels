"""Refit post-portal flight against old, optically read test passes with the clock visible.
This suite never starts or interacts with the game.
"""

from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from audit_motion import Motion
from canvas import T
from clearance import Sweep


def measure(name, a, b):
    d = np.loadtxt(Path("checks") / (name + ".csv"), delimiter=",")
    _t, x, lag, y, n, _sc, _f = d.T
    mid = np.median(lag)
    fil = (x >= a) & (x <= b) & (abs(lag - mid) < 14) & (n > 200)
    return np.array([x[fil], y[fil]]).T


def flight(height, at, up=420, grav=1835):
    t = np.minimum(at * T, (up + 384) / grav)
    return height + t * (up - grav * t * 0.5) - np.maximum(0, at * T - t) * 384


def flap(x, beats, y0, grav, off, v=420):
    y = np.full(len(x), y0, dtype=float)
    for j, b in enumerate(beats):
        k = x > b + off
        y[k] = flight(y0, x[k] - b - off, v, grav)
        if j < len(beats) - 1:
            y0 = flight(y0, beats[j + 1] - b, v, grav)
    return y


def ship_curve(q, at):

    # Approximate piecewise thrust and terminal speeds. Integrate the downstroke separately.
    up, down, off, extra, scale = q
    xs = np.linspace(40.68, 46.56, 1750)
    y = np.zeros_like(xs)
    v = 0
    pos = 15.0
    dt = T * (xs[1] - xs[0])
    down_keys = np.zeros(len(xs), bool)
    for beat, d in [(41, 0.76), (42.6, 0.60), (44, 0.48), (45.4, 0.69)]:
        down_keys |= (xs >= beat + off) & (xs < beat + d + off + extra)
    for j, key in enumerate(down_keys):
        accel = up if key else -down
        if key and v < 0 or not key and v > 0:
            accel *= scale
        v = min(480, max(-384, v + dt * accel))
        pos += v * dt
        if pos < 15:
            pos = 15.0
            v = 0
        y[j] = pos
    return np.interp(at, xs, y)


def fit():
    z = measure("duet01", 40.85, 46.45)
    opt = least_squares(
        lambda q: ship_curve(q, z[:, 0]) - z[:, 1],
        [1320, 1350, 0.014, 0.004, 1.29],
        diff_step=[0.001, 0.001, 0.22, 0.9, 0.001],
        bounds=([850, 820, -0.05, -0.02, 0.7], [1850, 1850, 0.06, 0.03, 2]),
        loss="soft_l1",
        f_scale=4,
    )
    print("ship", opt.x, "rms", np.mean(opt.fun**2) ** 0.5)
    for rec in [
        ("brass01", 10.72, 12.12, [10.75, 11.625], 75),
        ("duet01", 47.26, 50.35, [47.25, 48.46, 49.62], 192),
        ("layout05", 132.24, 136.11, [132.25, 133.25, 134.25, 135.25], 40),
    ]:
        name, lo, hi, beats, y0 = rec
        z = measure(name, lo, hi)
        opt = least_squares(
            lambda q, z=z, beats=beats: flap(z[:, 0], beats, *q) - z[:, 1],
            [y0, 1850, 0.01],
            bounds=([y0 - 10, 1200, -0.039], [y0 + 10, 2300, 0.04]),
            loss="soft_l1",
            f_scale=4,
        )
        print(name, opt.x, "rms", np.mean(opt.fun**2) ** 0.5)
        print("error", np.round(opt.fun, 1))


def compare():
    m = Motion().run()
    for name, a, b in [("brass01", 10.3, 12.12), ("duet01", 40.7, 50.344), ("layout05", 132.2, 136.08)]:
        z = measure(name, a, b)
        x, y = z.T
        d = np.interp(x, m.b, m.ys[0]) - y
        print(name, "n", len(d), "errs", np.round(np.percentile(abs(d), [50, 90, 100]), 2))
        print("outliers", np.round(z[abs(d) > 9], 1))
        y0 = m.ys[0].copy()
        good = abs(d) < 13.0
        for label, bb, yy in [("smooth", m.b, y0), ("measured", x[good], y[good])]:
            bins = (m.b >= max(a, bb[0])) & (m.b <= min(b, bb[-1]))
            for t in [-24, -16, 0, 16, 24]:
                m.ys[0, bins] = np.interp(m.b[bins] - t / (1000 * T), bb, yy)
                s = Sweep(m)
                seq = [
                    v for v in s.results if a < v[0] < b and v[1].startswith(("wing", "axle", "bell"))
                ]
                close = min(seq, key=lambda v: v[3])
                print(label, t, len(seq), close[1], round(close[3], 1), sum(v[3] < -0.1 for v in seq))
            m.ys[0, :] = y0


if __name__ == "__main__":
    fit()
    compare()
