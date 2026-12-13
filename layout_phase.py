"""Run simulated controller and model error experiments, without any live input."""

import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from canvas import T
from layout_motion import Motion
from layout_sweep import Sweep


def quantized(m, rate, phase):
    def delta(b):
        t = b * T * rate
        return (round(t + phase) - phase - t) * (1000 / rate)

    dx = {}
    dt = {}
    for b, d in m.r.touches:
        dx[b] = delta(b)
        dt[b] = delta(b + d) - dx[b]
    return {"offsets": dx, "changes": dt}


def case(m, **kw):
    m.run(**kw)
    s = Sweep(m)
    problems = (
        [(float(v[0]), str(k)) for k, v in m.bad.items()]
        + [(0, n) for n in s.misses]
        + [(q[0], q[1]) for q in s.results if q[3] < -0.05]
    )
    first = min(problems) if problems else ("", "")
    worst = min(q[3] for q in s.results if not q[1].startswith(("sliding block", "floor")))
    return [int(not problems), *first, round(worst, 2)]


def run(item):
    rate, mode = item
    m = Motion(fps=rate if mode == "steps" else 240)
    if mode == "grid":
        return [[mode, rate, j / 16, *case(m, **quantized(m, rate, j / 16))] for j in range(16)]
    if mode == "skid":
        return [
            [mode, rate, ms, *case(m, skid=rate, early=-0.003 + ms / 1000 / T)]
            for ms in [-12, -8, 0, 8, 12]
        ]
    if mode == "gestures":
        import random

        results = []
        for j in range(40):
            r = random.Random(9245 + j)
            dx = {}
            dt = {}
            for b, d in m.r.touches:
                dx[b] = r.uniform(-rate, rate)
                dt[b] = r.uniform(-rate, rate) - dx[b]
            results.append([mode, rate, j, *case(m, offsets=dx, changes=dt)])
        return results
    assert mode == "steps"
    return [[mode, rate, 0, *case(m)]]


def report(label):
    path = Path("checks") / (label + ".csv")
    if not path.exists():
        tasks = [
            (rate, mode)
            for mode, rates in [
                ("grid", [60, 75, 90, 120, 144, 165, 240]),
                ("skid", [3, 5, 7, 8.65, 10, 12, 15]),
                ("steps", [60, 90, 120, 144, 165, 180, 200, 240, 288, 300, 360, 480, 960]),
                ("gestures", [4, 6, 8, 10, 12, 14, 16, 20]),
            ]
            for rate in rates
        ]
        with path.open("w") as f, ProcessPoolExecutor(max_workers=5) as pool:
            out = csv.writer(f)
            out.writerow(["test", "value", "index", "clear", "beat", "issue", "minimum"])
            for rows in pool.map(run, tasks):
                out.writerows(rows)
                f.flush()
    rows = list(csv.DictReader(path.open()))
    for topic in ["grid", "skid", "steps", "gestures"]:
        for v in sorted({r["value"] for r in rows if r["test"] == topic}, key=float):
            subset = [r for r in rows if r["test"] == topic and r["value"] == v]
            bad = [r for r in subset if r["clear"] == "0"]
            if topic == "steps" and not bad:
                continue
            print(topic, v, len(subset) - len(bad), "/", len(subset), [r["issue"] for r in bad][:3])


if __name__ == "__main__":
    import sys

    report(sys.argv[1])
