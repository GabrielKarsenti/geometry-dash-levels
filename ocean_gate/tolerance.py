"""Probe the installed and candidate input windows against each other.

Both routes are reconstructed from their own serialized physics projections.
Vary one press at a time. For holds long enough to change in isolation, vary
the release too. Report the first hazard and the earliest difference before
either run stops. Selection of probes is independent of the course edits.
"""

import argparse
import csv
import importlib
import json
import multiprocessing as mp
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

from canvas import T
from layout_motion import Motion
from layout_plan import TRIM
from layout_rehearsal import audit, course, times
from layout_sweep import Sweep
from safe import sha

from .shoals import apply
from .sluices import split_flights


def init(label):
    global routes
    parent = Path("checks/Ocean-revision/Preview-W9D/ocean_gate").resolve()
    spec = spec_from_file_location(
        "harbor", parent / "__init__.py", submodule_search_locations=[str(parent)]
    )
    previous = module_from_spec(spec)
    sys.modules["harbor"] = previous
    spec.loader.exec_module(previous)
    previous_cuts = importlib.import_module("harbor.shoals")
    previous_flights = importlib.import_module("harbor.sluices")
    a = course(
        "SunsetW9DProjected",
        prepare_rows=previous_flights.split_flights,
        prepare_geometry=previous_cuts.apply,
    )
    b = course(label + "Projected", prepare_rows=split_flights, prepare_geometry=apply)
    assert a[1].touches == b[1].touches
    routes = a, b


def vary(spec):
    kind, b, dt = spec
    delta = dict(TRIM)
    start, dur = delta.get(b, (0, 0))
    if kind == "press":
        start += dt
    elif kind == "release":
        dur += dt
    delta[b] = (start, dur)
    skip = {b} if kind == "skip" else set()
    shots = []
    for p, r in routes:
        m = Motion(p, r, finish=p.finish).run(**times(r.touches, delta), physical=True, skip=skip)
        s = Sweep(m)
        hits = audit(m, s)
        fail = min(s.impacts, default=None)
        if fail is not None:
            result = (round(float(fail[0]), 5), str(fail[1]), int(fail[2]) + 1)
        elif hits:
            result = (round(float(hits[0][0]), 5), str(hits[0][1]), 0)
        else:
            result = (None, "clear", 0)
        shots.append((m, result))
    (a, old), (c, new) = shots
    pointwise = np.isclose(a.ys, c.ys, atol=0.001, rtol=0, equal_nan=True).all(axis=0)
    change = round(float(a.b[np.flatnonzero(~pointwise)[0]]), 5) if not pointwise.all() else None
    early = change is not None and (old[0] is None or change < old[0] - 0.001)
    return {
        "kind": kind,
        "beat": b,
        "time_s": round(b * T, 4),
        "offset_ms": dt,
        "old_beat": old[0],
        "old": old[1],
        "old_lane": old[2],
        "new_beat": new[0],
        "new": new[1],
        "new_lane": new[2],
        "path_difference": change,
        "changed": old != new or early,
    }


def cases():
    touches = routes[0][1].touches
    yield ("plan", 0, 0)
    for b, _ in touches:
        yield ("skip", b, 0)
    for kind in ["press", "release"]:
        for b, d in touches:
            if kind == "release" and d * T < 0.11:
                continue
            for dt in (-24, -12, 12, 24):
                check = dict(TRIM)
                start, dur = check.get(b, (0, 0))
                check[b] = (start + dt, dur) if kind == "press" else (start, dur + dt)
                try:
                    times(touches, check)
                except AssertionError:
                    continue
                yield (kind, b, dt)


def run(label):
    assert __debug__
    init(label)
    todo = list(cases())
    print("Probes", len(todo), flush=True)
    path = Path("checks", label + "-windows.csv")
    probes = []
    with (
        ProcessPoolExecutor(
            max_workers=2, mp_context=mp.get_context("spawn"), initializer=init, initargs=(label,)
        ) as pool,
        path.open("w", newline="") as f,
    ):
        for row in pool.map(vary, todo, chunksize=4):
            if not probes:
                writer = csv.DictWriter(f, list(row))
                writer.writeheader()
            probes.append(row)
            writer.writerow(row)
            if len(probes) % 100 == 0:
                f.flush()
            if row["changed"]:
                print(row, flush=True)
    counts = Counter(r["kind"] for r in probes)
    errs = [r for r in probes if r["changed"]]
    report = {
        "from": "SunsetW9D",
        "to": label,
        "cases": len(probes),
        "counts": dict(counts),
        "changes": errs,
        "source": sha(Path("build", "SunsetW9DProjected.gmd").read_bytes()),
        "candidate": sha(Path("build", label + "Projected.gmd").read_bytes()),
        "data": sha(path.read_bytes()),
        "intended_pass": probes[0]["new"] == "clear",
        "samples_succeeded": dict(Counter(r["kind"] for r in probes if r["new"] == "clear")),
    }
    Path("checks", label + "-windows.json").write_text(json.dumps(report, indent=2))
    print(counts, len(errs), "changes", flush=True)
    assert not errs and counts["skip"] == 200 and counts["press"] >= 750


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    run(parser.parse_args().label)
