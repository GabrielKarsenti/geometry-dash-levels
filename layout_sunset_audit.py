"""Offline check of the final flight from serialized layout and song data."""

import json
import sys
from itertools import product
from pathlib import Path

import numpy as np

from canvas import T
from layout_motion import Motion
from layout_rehearsal import course
from layout_skip_check import sweep as small_core
from layout_sunset import CATCH, ENTRY, EXIT, HOLD, PHYSICS, STRIKES, height
from layout_sweep import Sweep
from route import X


def run(label):
    p, r = course(label)
    m = Motion(p, r, finish=p.finish).run(physical=True, record=True)
    z = Motion(p, r, finish=p.finish)
    keys = [b for b, _ in STRIKES] + [CATCH]
    assert r.touches[-len(keys) :] == [*STRIKES, (CATCH, HOLD)]
    assert not m.bad and not Sweep(m).impacts
    assert m.modes[0, -1] == "ship" and abs(m.ys[0, -1] - height(m.x[-1])) < 1
    assert max(m.ys[0, m.b >= ENTRY]) < 285
    assert abs(X.beat(max(q[2] for q in p.ob)) - EXIT) < 0.001
    assert not any(q[1] == 1829 and q[2] > X(CATCH) for q in p.ob)
    assert (CATCH + HOLD) > p.finish

    def simulate(small=False, **kw):
        z.run(reference=m, physical=True, **kw)
        hit = small_core(z) if small else Sweep(z)
        if hit.impacts:
            b, who, *_ = min(hit.impacts)
            return [round(b, 3), who]
        if z.bad or hit.misses:
            return ["unreached", str(z.bad or hit.misses)]
        return None

    omitted = {k: simulate(skip={k}, small=True) for k in keys}
    assert all(o and type(o[0]) is float and k - 0.05 <= o[0] <= k + 2 for k, o in omitted.items()), (
        omitted
    )
    print("Physical contacts after missed inputs", omitted, flush=True)

    # Test both edges separately. A shift slides press and release together.
    windows = {}
    for b in keys:
        samples = (
            [("press", 1, 0)] if b == CATCH else [("shift", 1, 0), ("press", 1, -1), ("release", 0, 1)]
        )
        windows[b] = {}
        for what, f, g in samples:
            result = {}
            for sign, direction in [(-1, "early"), (1, "late")]:
                for ms in range(2, 102, 2):
                    hit = simulate(offsets={b: sign * f * ms}, changes={b: sign * g * ms})
                    if hit:
                        result[direction] = {"first_failure_ms": ms, "at": hit}
                        break
                else:
                    result[direction] = None
            windows[b][what] = result
        print("Edge checks", b, windows[b], flush=True)
    short = {
        str(d): simulate(changes={CATCH: (d - HOLD * T) * 1000})
        for d in (0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85)
    }
    assert all(short[str(d)] for d in (0.05, 0.15, 0.25, 0.35)), short
    # Changes to the input-driven ship model, isolated from the first flight.
    parameters = []
    for up, down in product([0.95, 0.97, 1, 1.03, 1.05], repeat=2):
        physics = (up * PHYSICS[0], down * PHYSICS[1], *PHYSICS[2:])
        hit = simulate(offsets={177: 0, CATCH: 0}, ship_physics=physics)
        parameters.append([up, down, hit])
    print("Thrust and gravity, stopped", [v for v in parameters if v[-1]], flush=True)

    song = np.load("study/energy844658.npz")
    beat = (song["t"] - 22.5) / T
    accents = []
    for k in keys:
        mask = abs(beat - k) < 0.1
        delta = round(float((beat[mask][song["env"][mask].argmax()] - k) * T * 1000), 2)
        assert abs(delta) < 18
        accents.append([k, k * T, delta])
    print("Music peak offsets in ms", accents)
    report = {
        "song_id": 844658,
        "build": label,
        "approach_s": ENTRY * T,
        "final_click_s": CATCH * T,
        "exit_s": EXIT * T,
        "flight_to_estimated_finish_s": (p.finish - EXIT) * T,
        "windows": windows,
        "omitted": omitted,
        "release": short,
        "parameter_variants": parameters,
        "music": [{"beat": k, "time_s": t, "accent_offset_ms": d} for k, t, d in accents],
    }
    Path(f"checks/{label}-sunset.json").write_text(json.dumps(report, indent=2))
    for b, trials in windows.items():
        for edges in trials.values():
            assert all(not value or value["first_failure_ms"] > 16 for value in edges.values()), (
                b,
                edges,
            )
    assert all(20 < edge["first_failure_ms"] < 48 for edge in windows[CATCH]["press"].values())


if __name__ == "__main__":
    run(sys.argv[1])
