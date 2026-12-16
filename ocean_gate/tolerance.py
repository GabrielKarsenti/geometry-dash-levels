"""Probe the installed and candidate input windows against each other.

Both routes are reconstructed from their own serialized physics projections.
Vary one press at a time. For holds long enough to change in isolation, vary
the release too. Report the first hazard and the earliest difference before
either run stops. Selection of probes is independent of the course edits.
"""

import argparse
import csv
import json
import multiprocessing as mp
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from canvas import T
from layout_motion import Motion
from layout_plan import TRIM
from layout_rehearsal import audit, times
from layout_sweep import Sweep
from safe import sha

RESTS = (
    (15.22, 17.46),
    (27.05, 28.87),
    (47.38, 50.13),
    (62.48, 65.38),
    (94.9, 98.32),
    (111.28, 113.85),
    (127.3, 129.15),
)


def outside(b):
    return ~np.logical_or.reduce([(b >= x) & (b <= y) for x, y in RESTS])


def init(label):
    global routes
    from .drift import diagnostic

    a = diagnostic("SunsetW14B")
    b = diagnostic(label)
    assert [(t, d) for t, d in a[1].touches if t not in b[0].rests] == b[1].touches
    assert len(b[1].touches) == 188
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
    # Both exports now share the elevated starting point.
    pointwise = np.isclose(a.ys, c.ys, atol=0.001, rtol=0, equal_nan=True).all(axis=0)
    pointwise |= ~outside(a.b)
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
    touches = routes[1][1].touches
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
            max_workers=3, mp_context=mp.get_context("spawn"), initializer=init, initargs=(label,)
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
            if (
                row["old"] == "clear"
                and row["new"] != "clear"
                or row["kind"] == "skip"
                and row["new"] == "clear"
            ):
                print(row, flush=True)
    counts = Counter(r["kind"] for r in probes)
    errs = [r for r in probes if r["changed"]]
    report = {
        "from": "SunsetW14B",
        "to": label,
        "cases": len(probes),
        "counts": dict(counts),
        "changes": errs,
        "source": sha(Path("build", "SunsetW14BProjected.gmd").read_bytes()),
        "candidate": sha(Path("build", label + "Projected.gmd").read_bytes()),
        "data": sha(path.read_bytes()),
        "intended_pass": probes[0]["new"] == "clear",
        "samples_succeeded": dict(Counter(r["kind"] for r in probes if r["new"] == "clear")),
    }
    Path("checks", label + "-windows.json").write_text(json.dumps(report, indent=2))
    print(counts, len(errs), "changes", flush=True)
    assert not [q for q in errs if q["old"] == "clear" and q["new"] != "clear"], (
        "lost a playable window"
    )
    assert counts["skip"] == 188 and counts["press"] >= 730
    assert not any(row["kind"] == "skip" and row["new"] == "clear" for row in probes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    run(parser.parse_args().label)
