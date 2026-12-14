"""Paired offline playbacks of the installed and reduced courses. No live game inputs."""

import json
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from layout_motion import Motion
from layout_plan import TRIM
from layout_rehearsal import audit, course, times
from layout_sweep import Sweep

from .shoals import apply
from .sluices import split_flights


def init(label):
    global pair
    old = course("SunsetW8DProjected", prepare_rows=split_flights)
    new = course(label + "Projected", prepare_rows=split_flights, prepare_geometry=apply)
    pair = old, new


def run(b):
    states = []
    for p, r in pair:
        m = Motion(p, r, finish=p.finish)
        m.run(**times(r.touches, TRIM), physical=True, skip=set() if b is None else {b})
        s = Sweep(m)
        hits = audit(m, s)
        hazard = min(s.impacts, default=None)
        states.append((m, hits, hazard))
    (base, ha, ca), (next_, hb, cb) = states
    y = np.isclose(base.ys, next_.ys, rtol=0, atol=0.001, equal_nan=True).all(axis=0)

    def first(hits, impact):
        if impact:
            return [round(float(impact[0]), 5), impact[1], int(impact[2]) + 1]
        if hits:
            return [round(float(hits[0][0]), 5), str(hits[0][1]), 0]
        return None

    return {
        "omit": b,
        "old": first(ha, ca),
        "new": first(hb, cb),
        "path_change": None if y.all() else round(float(base.b[np.flatnonzero(~y)[0]]), 4),
    }


if __name__ == "__main__":
    import sys

    name = sys.argv[1]
    init(name)
    inputs = [None, *[t[0] for t in pair[0][1].touches]]
    print(run(None), flush=True)
    with ProcessPoolExecutor(
        max_workers=4, mp_context=mp.get_context("spawn"), initializer=init, initargs=(name,)
    ) as pool:
        results = list(pool.map(run, inputs, chunksize=3))
    Path("checks", name + "-skip-sweep.json").write_text(json.dumps(results, indent=1))
    print("checks", len(results), "new escapes", sum(bool(x["old"] and not x["new"]) for x in results))
    differences = [x for x in results if x["old"] != x["new"]]
    print("first outcomes changed", len(differences), differences[:10])
    assert len(results) == 201 and not differences
    assert results[0]["path_change"] is None and results[0]["new"] is None
    assert all(
        r["path_change"] is None or (r["old"] and r["path_change"] >= r["old"][0] - 0.001)
        for r in results
    )
