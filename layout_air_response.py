"""Input-dependent flight adjustments against the previously measured reference path.
Only uses local data. Never sends keys, starts the game, or reads a live window.
"""

from functools import lru_cache
from itertools import pairwise

import numpy as np

from canvas import T
from layout_air import FIRST, LAST, RISE, flaps

# Use the same four inputs as the successful mini-flight in A020, A021,
# A023 and A029. Do not apply these corrections twice in the pilot.
SHIP = ((41, 0.76), (42.6, 0.60), (44, 0.48 + 0.021 / T), (45.4 - 0.022 / T, 0.69 - 0.061 / T))
SEGMENTS = (
    (10.2, 12.38, (10.75, 11.625), FIRST),
    (39.57, 46.86, tuple(b for b, d in SHIP), None),
    (131.55, 136.18, RISE, LAST),
)
FLYING = frozenset(b for a, z, keys, _ in SEGMENTS for b in keys)


@lru_cache(maxsize=1)
def params():
    from aero import calibrate

    result, err = calibrate()
    assert np.isfinite(result).all() and np.sqrt(np.mean(err**2)) < 6.0
    return result


def thrust(t, keys):
    from aero import kinematics

    p = params()
    phase, extra = p[-2:]
    strokes = []
    for b, d in keys:
        strokes.extend([(b + phase, True), (b + d + phase + extra, False)])
    # Carry the fall until the player is through the exit portal. The
    # calibration data originally ended slightly before this handoff.
    strokes.append((max(t[-1] + 0.1, strokes[-1][0] + 0.1 if strokes else 0), False))
    y = np.full_like(t, 15.0)
    h, v = 15.0, 0.0
    for (a, press), (b, _) in pairwise(strokes):
        which = (t >= a) & (t < b)
        dt = np.r_[t[which] - a, b - a] * T
        z, vel = kinematics(h, v, dt, press, p)
        y[which] = np.maximum(15, z[:-1])
        h, v = float(z[-1]), float(vel[-1])
        if h < 15:
            h, v = 15, 0
    return y


def flight_track(m, offsets, changes, skip, early):
    """Respond to measured edge shifts, including a completely missed thrust."""
    phase = early + 0.003
    skip = set(skip or ())
    if not phase and FLYING.isdisjoint(set(offsets) | set(changes) | skip):
        return m._vertical, m._velocity
    original = dict(m.r.touches)
    vertical = m._vertical.copy()
    for a, z, keys, fit in SEGMENTS:
        alt = [
            (b + phase + offsets.get(b, 0) / (1000 * T), original[b] + changes.get(b, 0) / (1000 * T))
            for b in keys
            if b not in skip
        ]
        base = [(b, original[b]) for b in keys]
        if alt == base:
            continue
        region = (m.b >= a) & (m.b < z)
        t = m.b[region]
        if fit:
            diff = flaps(t, [at for at, d in alt], fit) - flaps(t, keys, fit)
        else:
            diff = thrust(t, alt) - thrust(t, base)
        # Preserve the calibrated centerline when the input delta is zero.
        vertical[region] = np.clip(vertical[region] + diff, 15, 372)
    return vertical, np.gradient(vertical) * m.fps
