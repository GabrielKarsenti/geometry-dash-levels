"""Local sensitivity of the observed corridors to independent thrust and tap edits."""

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from aero import calibrate
from canvas import T
from layout_air import FIRST, LAST, RISE, flaps
from layout_air_response import SHIP, thrust
from layout_motion import Motion
from layout_sweep import Sweep


def run(label):
    m = Motion().run()
    original = m.ys[0].copy()
    experiments = []
    _, err = calibrate()
    print("ship fit RMS", round(np.mean(err**2) ** 0.5, 2))
    for lo, hi, taps, fit in [
        (10.26, 12.10, [10.75, 11.625], FIRST),
        (40.81, 46.66, [b for b, d in SHIP], None),
        (131.58, 135.94, list(RISE), LAST),
    ]:
        name = "ship" if not fit else "early" if lo < 20 else "return"
        take = (m.b >= lo) & (m.b <= hi)
        coords = m.b[take]
        base = thrust(coords, SHIP) if not fit else flaps(coords, taps, fit)
        m.changed = (m.x[take][0], m.x[take][-1])
        for k, t in enumerate(taps):
            for kind in ["onset"] if fit else ["onset", "hold", "shift"]:
                both = []
                times = [0] + [
                    d * s for d in (4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 64) for s in (-1, 1)
                ]
                if kind == "onset":
                    times.append(None)
                for delta in times:
                    dt = delta / (1000 * T) if delta is not None else None
                    if fit:
                        mod = taps.copy()
                        if dt is None:
                            mod.pop(k)
                        else:
                            mod[k] += dt
                        test = flaps(coords, mod, fit)
                    else:
                        keys = list(SHIP)
                        b, d = keys[k]
                        if dt is None:
                            keys.pop(k)
                        elif kind == "shift":
                            keys[k] = b + dt, d
                        elif kind == "hold":
                            keys[k] = b, d + dt
                        else:
                            keys[k] = b + dt, d - dt
                        test = thrust(coords, keys)
                    m.ys[0, :] = original
                    m.ys[0, take] = np.clip(
                        original[take] + test - base, m.rad[0, take], 387 - m.rad[0, take]
                    )
                    s = Sweep(m)
                    # Evaluate only this flight, before any unmodeled recovery.
                    contacts = [
                        (round(b, 3), n, round(h, 1))
                        for b, n, idx, h, *_ in s.results
                        if lo <= b <= hi and h < -0.05
                    ]
                    lost = [
                        s.name[q[51]]
                        for q in m.critical
                        if q[51] not in s.open and m.x[take][0] < q[2] < m.x[take][-1]
                    ]
                    ok = not (contacts or lost)
                    experiments.append(
                        {
                            "flight": name,
                            "tap": t,
                            "kind": kind,
                            "delta_ms": delta,
                            "passes": ok,
                            "obstacle": contacts[:1],
                            "unopened": lost,
                        }
                    )
                    if delta == 0:
                        assert ok
                    elif delta is not None and not ok:
                        both.append((delta, contacts[:1] or lost))
                print(
                    name,
                    t,
                    kind,
                    [next((s for s in both if s[0] * slope > 0), None) for slope in [-1, 1]],
                )
    q = [row for row in experiments if row["delta_ms"] is None]
    print("omissions", Counter((row["flight"], row["passes"]) for row in q))
    Path(f"checks/{label}-air.json").write_text(json.dumps(experiments))


if __name__ == "__main__":
    run(sys.argv[1])
