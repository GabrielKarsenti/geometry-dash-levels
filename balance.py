"""Clearance on the first flight. Vary a single hold, then allow one steering correction."""

import csv
from itertools import groupby
from pathlib import Path

import numpy as np

from aero import SHIP, calibrate, fly
from canvas import T
from clearance import Motion, Sweep, groups


def openings(m):
    r = m.r
    res = []
    for b, items in groupby(
        sorted([a for a in r.forms if a.kind == "wing"], key=lambda a: a.b), key=lambda a: a.b
    ):
        pair = sorted(items, key=lambda a: -a.height)
        if len(pair) != 2:
            continue
        (bottom, top) = pair

        def ext(a, direction):
            return (
                max(
                    direction * q[3] + 15 * q.get(129, 1)
                    for q in m.p.ob
                    if q[1] == 146 and a.g in groups(q)
                )
                * direction
            )

        gap = ext(top, -1) - ext(bottom, 1)
        mode = m.modes[0, round(b / m.step)]
        assert gap > 30
        visual = (top.y + top.height) - (bottom.y + bottom.height)
        res.append([b, mode, round(visual, 2), round(gap, 2), round(gap - 30, 2)])
    with Path("checks/arches.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["beat", "mode", "artwork", "surface to surface", "center range at width 30"])
        w.writerows(res)
    print(
        "narrowest by mode",
        [
            (mode, min((v for v in res if v[1] == mode), key=lambda x: x[-1]))
            for mode in sorted({v[1] for v in res})
        ],
    )


def recovery(m):
    fit, _ = calibrate()
    mask = (m.b > 40.8) & (m.b < 46.49)
    t = m.b[mask]
    observed = m.ys[0, mask].copy()
    reference = fly(t, fit)
    out = []
    for k in range(3):
        for error in (-24, -20, -16, -12, 12, 16, 20, 24):
            options = []
            for adjust in range(-40, 41, 4):
                plan = SHIP.copy()
                for idx, ms in [(k, error), (k + 1, adjust)]:
                    b, d = plan[idx]
                    plan[idx] = b, d + ms / 1000 / T
                response = np.maximum(15, observed + fly(t, fit, plan) - reference)
                m.ys[0, mask] = response
                s = Sweep(m)
                opening = min(
                    q[3]
                    for q in s.results
                    if 40.8 < q[0] < 46.49 and q[1].startswith(("wing", "axle", "bell"))
                )
                drift = response[-1] - observed[-1]
                options.append((float(opening), float(drift), adjust))
            base = next(o for o in options if o[-1] == 0)
            best = max(options, key=lambda v: (min(v[0], 8 - abs(v[1])), -abs(v[2])))

            def valid(t):
                return int(t[0] >= 0 and abs(t[1]) <= 8)

            out.append(
                [
                    SHIP[k][0],
                    error,
                    valid(base),
                    round(base[0], 2),
                    round(base[1], 2),
                    best[-1],
                    valid(best),
                    round(best[0], 2),
                    round(best[1], 2),
                ]
            )
    m.ys[0, mask] = observed
    with Path("checks/steering.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "ship beat",
                "release offset ms",
                "fixed pass",
                "fixed margin",
                "fixed end delta",
                "next release offset",
                "adjusted pass",
                "adjusted margin",
                "adjusted end delta",
            ]
        )
        w.writerows(out)
    print("recovery", len(out), sum(q[2] for q in out), sum(q[6] for q in out))
    print(*[v for v in out if abs(v[1]) == 16], sep="\n")


if __name__ == "__main__":
    m = Motion().run()
    openings(m)
    recovery(m)
