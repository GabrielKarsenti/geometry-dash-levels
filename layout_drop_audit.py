"""Perturb individual strokes through the four locks, plus both reported transitions."""

import json
import sys
from pathlib import Path

from layout_motion import Motion
from layout_sweep import Sweep


def init():
    global m, nominal
    nominal = Motion().run(record=True)
    m = Motion(nominal.p, nominal.r)


def one(job):
    beat, kind, t = job
    cfg = {"press": {"offsets": {beat: t}}, "hold": {"changes": {beat: t}}, "omit": {"skip": {beat}}}[
        kind
    ]
    s = Sweep(m.run(reference=nominal, **cfg))
    limit = beat + 2.35
    hits = [
        (round(b, 3), name)
        for b, name, idx, d, *_ in s.results
        if beat - 0.24 < b < limit and d < -0.05
    ]
    flat = sorted((round(v[0], 3), str(k)) for k, v in m.bad.items() if v[0] < limit)
    return [beat, kind, t, min(hits, default=None), s.misses[:2], flat[:1]]


def inspect(label):
    init()
    jobs = []
    for b, d in m.r.touches:
        if 46.66 <= b < 63.35 or b in (96, 96.50, 97, 98.125, 98.75, 99.25, 161.5, 162.5):
            jobs.append((b, "omit", 0))
            for delta in (-32, -20, 20, 32):
                jobs.append((b, "press", delta))
                if d > 0.19:
                    jobs.append((b, "hold", delta))
    answer = list(map(one, jobs))
    Path(f"checks/{label}-decisions.json").write_text(json.dumps(answer))
    omissions = [b for b, k, t, hit, miss, err in answer if k == "omit" and not hit and not miss]
    small = [
        (b, k, t, hit or miss or err)
        for b, k, t, hit, miss, err in answer
        if k != "omit" and abs(t) <= 20 and (hit or miss or err)
    ]
    print(len(jobs), "cases. No physical penalty seen after omission", omissions)
    print("Marginal at +-20ms", small)
    loose = [
        b
        for b, k, t, *_ in answer
        if k == "omit" and all(not any(row[3:]) for row in answer if row[0] == b and row[1] == "press")
    ]
    print("Clear at +-32 ms", loose)


if __name__ == "__main__":
    inspect(sys.argv[1])
