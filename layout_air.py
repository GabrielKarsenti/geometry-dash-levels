"""Re-time the last flight from four equal taps into a rising and falling tide."""

import numpy as np

from canvas import T

BASE = (132.25, 133.25, 134.25, 135.25)
RISE = (132.25, 133.00, 134.00, 135.25)
# Fit against the recorded UFO heights for each earlier flight.
FIRST = (62.117, 1606.535, 0.0408)
LAST = (40.154, 1631.555, 0.0210)


def flaps(t, beats, fit=LAST):
    start, gravity, offset = fit

    def arc(seconds):
        active = np.minimum(seconds, (420 + 384) / gravity)
        return active * (420 - 0.5 * gravity * active) - 384 * (seconds - active)

    y = np.full_like(t, float(start))
    for j, b in enumerate(beats):
        dt = (t - b - offset) * T
        hi = dt >= 0
        y[hi] = start + arc(dt[hi])
        if j + 1 < len(beats):
            start += arc((beats[j + 1] - b) * T)
    return y


def change(t):
    # Apply only the difference to measured reference positions. The
    # original calibration bias therefore cancels at unchanged beats.
    return flaps(t, RISE) - flaps(t, BASE)


def retime(r):
    remap = dict(zip(BASE, RISE, strict=True))
    r.touches = [(remap.get(b, b), d) for b, d in r.touches]
    # Place a single diamond below each flap, including the short opening flight.
    for b, y in [(10.75, 70), (11.625, 94), (132.25, 20), (133, 54), (134, 85), (135.25, 55)]:
        r.mark(b, y, 45, "jump")
