"""Fit and perturb analytic flight curves on earlier optical samples. No game access."""

import math
from itertools import pairwise

import numpy as np
from scipy.optimize import least_squares

from audit_motion import Motion
from canvas import T
from clearance import Sweep
from flight_test import measure

SHIP = [(41, 0.76), (42.6, 0.60), (44, 0.48), (45.4, 0.69)]
FLOCK = [
    ("brass01", 10.63, 12.107, [10.75, 11.625], 75),
    ("duet01", 47.25, 50.34, [47.25, 48.46, 49.62], 192),
    ("layout05", 132.24, 136.08, [132.25, 133.25, 134.25, 135.25], 40),
]


def kinematics(y, v, t, key, p):
    up, down, stop, hasten, drag, _, _ = p
    acc = up if key else down
    sign = 1 if key else -1
    cap = 480 if key else 384
    out = y + np.zeros_like(t)
    v = v * sign
    brake_velocity = None
    if v < 0:
        brake = acc * (hasten if key else stop)
        lag = np.minimum(t, -v / brake)
        out += sign * lag * (v + 0.5 * brake * lag)
        t = t - lag
        brake_velocity = v + brake * lag
        v = 0.0
    # Constant thrust with optional linear drag. Clamp velocity at each terminal speed.
    asym = acc / drag
    if asym > cap and v < cap:
        tail = np.minimum(t, -math.log((asym - cap) / (asym - v)) / drag)
    else:
        tail = t
    out += sign * (asym * tail + (v - asym) * (1 - np.exp(-drag * tail)) / drag + cap * (t - tail))
    last = asym + (v - asym) * np.exp(-drag * tail)
    if brake_velocity is not None:
        last = np.where(t == 0, brake_velocity, last)
    return out, sign * last


def fly(at, p, inputs=SHIP):
    phase, hold = p[-2:]
    y, v = 15.0, 0.0
    strokes = [
        (b + phase, True) if key else (b + phase + d + hold, False)
        for b, d in inputs
        for key in (True, False)
    ] + [(46.6, False)]
    ys = np.full(len(at), 15.0)
    for (a, k), (b, _) in pairwise(strokes):
        idx = (at >= a) & (at < b)
        t = np.r_[at[idx] - a, b - a] * T
        vals, speeds = kinematics(y, v, t, k, p)
        ys[idx] = np.maximum(15, vals[:-1])
        y = vals[-1]
        v = speeds[-1]
        if y < 15:
            y, v = 15, 0
    return ys


def calibrate():
    x, y = measure("duet01", 40.8, 46.39).T
    result = least_squares(
        lambda p: fly(x, p) - y,
        [1450, 1200, 1.35, 1.3, 1.0, 0.02, 0.005],
        bounds=([850, 700, 0.7, 0.7, 0.00001, -0.04, -0.037], [2800, 2700, 3, 3, 6, 0.06, 0.037]),
        max_nfev=600,
        loss="soft_l1",
        f_scale=4,
    )
    return result.x, result.fun


def ufo(dt, g=1625):
    lag = np.minimum(dt * T, (420 + 384) / g)
    return lag * (420 - 0.5 * g * lag) - 384 * (dt * T - lag)


def jumps(at, beats, y0, g, phase):
    path = np.full_like(at, y0, dtype=np.float64)
    for j, b in enumerate(beats):
        dy = at - b - phase
        path[dy >= 0] = y0 + ufo(dy[dy >= 0], g)
        if j < len(beats) - 1:
            y0 += ufo(beats[j + 1] - b, g)
    return path


def fit_jumps(section):
    src, a, e, beats, y0 = section
    x, y = measure(src, a, e).T
    fit = least_squares(
        lambda p: jumps(x, beats, *p) - y,
        [y0, 1650, 0.0],
        bounds=([y0 - 14, 1400, -0.042], [y0 + 14, 1850, 0.042]),
        loss="soft_l1",
        f_scale=3,
    )
    return fit.x, fit.fun


def fit_all():
    p, e = calibrate()
    print("Ship", p, "rms", np.sqrt(np.mean(e**2)), np.round(e, 1))
    for sec in FLOCK:
        p, e = fit_jumps(sec)
        print(sec[0], p, "rms", np.sqrt(np.mean(e**2)), np.round(e, 1))


def width_experiment():
    import csv
    from collections import defaultdict
    from pathlib import Path

    m = Motion().run()
    boxes = defaultdict(list)
    out = []
    nominal = m.ys[0].copy()
    for j, section in enumerate([None, *FLOCK]):
        if section:
            name, a, e, beats, _y0 = section
            params, _ = fit_jumps(section)
        else:
            a, e, beats = 40.8, 46.49, [b for b, d in SHIP]
            params, _ = calibrate()
            name = "ship"
        sel = (m.b > a) & (m.b < e)
        xs = m.b[sel]
        baseline = fly(xs, params) if not j else jumps(xs, beats, *params)
        trials = [("calibrated", -1, 0), ("observations", -1, 0)]
        for k, b in enumerate(beats):
            for kind in ["flap"] if j else ["press", "release", "shift"]:
                trials.extend(
                    (kind, k, ms)
                    for ms in [s * d for d in [4, 8, 12, 16, 24, 32, 45, 60] for s in [-1, 1]]
                )
        for kind, k, ms in trials:
            m.ys[0, :] = nominal
            if kind == "calibrated":
                m.ys[0, sel] = baseline
            elif kind == "observations":
                x0, y0 = measure(name if j else "duet01", a, e).T
                valid = sel & (m.b >= x0[0]) & (m.b <= x0[-1])
                m.ys[0, valid] = np.interp(m.b[valid], x0, y0)
            else:
                ds = ms / (1000 * T)
                if j:
                    taps = beats.copy()
                    taps[k] += ds
                    perturbed = jumps(xs, taps, *params)
                else:
                    events = SHIP.copy()
                    b, d = events[k]
                    if kind == "release":
                        events[k] = b, d + ds
                    elif kind == "press":
                        events[k] = b + ds, d - ds
                    else:
                        events[k] = b + ds, d
                    perturbed = fly(xs, params, events)
                m.ys[0, sel] = np.maximum(15, nominal[sel] + perturbed - baseline)
            s = Sweep(m)
            seq = [v for v in s.results if a < v[0] < e and v[1].startswith(("wing", "axle", "bell"))]
            worst = min(seq, key=lambda v: v[3])
            result = worst[3] >= -0.05
            if not result:
                boxes[(name, beats[k], kind, math.copysign(1, ms))].append((ms, worst[1]))
            out.append(
                [name, beats[k] if ms else "-", kind, ms, int(result), round(worst[3], 2), worst[1]]
            )
            if not ms:
                print(*out[-1], flush=True)
        for b in beats:
            for kind in ["flap"] if j else ["press", "release", "shift"]:
                res = [next(iter(boxes[(name, b, kind, s)]), None) for s in [-1, 1]]
                print(b, kind, *res)
    with Path("checks/flyfinal.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["area", "beat", "input", "offset", "clear", "minimum", "nearest"])
        writer.writerows(out)


if __name__ == "__main__":
    width_experiment()
