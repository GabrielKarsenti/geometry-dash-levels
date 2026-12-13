"""Local deterministic sensitivity experiments. Only alters the model's input clock."""

import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from audit_motion import Motion
from canvas import T
from clearance import Sweep

M = None


def init():
    global M
    M = Motion()


def check(k):
    b, mode, t = k
    if mode == "press":
        kwargs = {"offsets": {b: t}}
    elif mode == "hold":
        kwargs = {"changes": {b: t}}
    elif mode == "omit":
        kwargs = {"skip": {b}}
    elif mode == "gravity":
        kwargs = {"gravity": t}
    elif mode == "phase":
        kwargs = {"early": -0.003 + t / (1000 * T)}
    elif mode == "wrong":
        kwargs = {"added": [(b, 0.13)]}
    else:
        raise ValueError(k)
    m = M.run(**kwargs)
    a = Sweep(m)
    reasons = [(v[0], str(why)) for why, v in m.bad.items()]
    reasons.extend((round(at, 4), name) for at, name, idx, v, *_ in a.results if v < -0.05)
    for name in a.misses:
        reasons.append((b, name + " closed"))
    result = min(reasons, default=("", ""))
    return [b, mode, t, int(not reasons), *result]


def run(path, small=False):

    m = Motion().run()
    tests = []
    # Ship and UFO sweeps are sampled, not integrated. Inspect changes in the corridor separately.
    for b, d in m.r.touches:
        if m.taps[b][0][1] in ("ship", "ufo"):
            continue
        for kind in ["press", "hold"]:
            if kind == "hold" and d == 0.146:
                continue
            steps = [-16, 16] if small else [-60, -45, -32, -24, -16, -8, 8, 16, 24, 32, 45, 60]
            for t in steps:
                tests.append((b, kind, t))
        tests.append((b, "omit", 0))
    for b, (box, k) in m.codes.items():
        if not k.switch:
            tests.append((b, "wrong", 0))
    for t in (3000, 3050, 3100, 3150, 3200, 3250, 3300, 3350):
        tests.append((0, "gravity", t))
    for t in (-30, -24, -18, -12, -6, 0, 6, 12, 18, 24, 30):
        tests.append((0, "phase", t))
    print(f"{len(tests)} cases", flush=True)
    with Path(path).open("w") as out, ProcessPoolExecutor(max_workers=3, initializer=init) as pool:
        f = csv.writer(out)
        f.writerow(["beat", "test", "variation", "passes", "first_issue", "reason"])
        for j, rec in enumerate(pool.map(check, tests, chunksize=9)):
            f.writerow(rec)
            if j % 64 == 0:
                out.flush()


def read(path):
    with Path(path).open() as src:
        rows = list(csv.DictReader(src))
    for kind in ["press", "hold"]:
        q = [v for v in rows if v["test"] == kind]
        bs = sorted({float(v["beat"]) for v in q})
        print(kind, len(bs))
        for b in bs:
            z = [v for v in q if float(v["beat"]) == b and v["passes"] == "0"]
            w = min(z, key=lambda v: abs(int(v["variation"])), default=None)
            if w and abs(int(w["variation"])) <= 16:
                print(b, w["variation"], w["first_issue"], w["reason"])
    print(
        "optional or potentially skippable",
        [float(v["beat"]) for v in rows if v["test"] == "omit" and int(v["passes"])],
    )
    for q in rows:
        if q["test"] in ("phase", "gravity", "wrong") and (
            q["test"] == "wrong" or not int(q["passes"])
        ):
            print(q["test"], q["beat"], q["variation"], q["passes"], q["reason"])


if __name__ == "__main__":
    file = "checks/" + sys.argv[1] + ".csv"
    if not Path(file).exists():
        run(file, "small" in sys.argv)
    read(file)
