"""Prepare one bounded Normal Mode retry. This file only builds and checks timestamps."""

import hashlib
import json
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree as ET

from canvas import T
from layout_air_response import SHIP
from layout_safe import validate
from safe import flat
from score_cuts import END
from tempo import plan

LEAD = 0.033
STOP = END + 0.36
# Milliseconds measured relative to the musical arrangement. Mini-ship
# compensation already lives in the route, shared with the flight model.
TRIM = {
    5.75: (8, 0),
    11.625: (-9, 0),
    31: (-12, 0),
    41: (-3, 3.75),
    42.6: (0.5, -1.25),
    44: (0.75, -2.5),
    SHIP[-1][0]: (-0.25, 0.25),
    92: (0, -22),
    92.5: (-28, -34),
}


def schedule(touches, *, stop=STOP, adjustments=None, skip=()):
    adjustments = TRIM if adjustments is None else adjustments
    valid = {b for b, _ in touches}
    assert len(valid) == len(touches) and set(adjustments) <= valid
    assert set(skip) <= valid and 0 < stop <= END + 0.55
    times = []
    for b, d in touches:
        if b in skip or b >= stop:
            continue
        delay, hold = adjustments.get(b, (0, 0))
        times.append((b + delay / (1000 * T), d + hold / (1000 * T)))
    assert times and all(d * T >= 0.025 for _, d in times)
    assert all((next_b - b - d) * T >= 0.020 for (b, d), (next_b, _) in pairwise(times))
    assert sum(times[-1]) < stop
    return times


def digest(label):
    return validate(flat(ET.fromstring(Path(f"build/{label}.gmd").read_bytes())))


def make_plan(label, touches):
    name = label + "-normal"
    plan(name, schedule(touches), STOP, 0, LEAD, "retry")
    raw = Path(f"checks/{name}.plan").read_bytes()
    lines = [line.split() for line in raw.decode().splitlines()]
    assert [v[1] for v in lines] == ["move", "press", "release"] + ["down", "up"] * len(touches) + [
        "esc"
    ]
    assert all(float(a[0]) < float(b[0]) for a, b in pairwise(lines))
    assert abs(float(lines[-1][0]) - LEAD - STOP * T) < 1e-6
    delta = {}
    for index, (b, d) in enumerate(touches):
        down, up = [float(line[0]) for line in lines[3 + index * 2 : 5 + index * 2]]
        delta[b] = (round(1000 * (down - LEAD - b * T), 4), round(1000 * (up - down - d * T), 4))
        assert all(abs(x - y) < 0.002 for x, y in zip(delta[b], TRIM.get(b, (0, 0)), strict=True))
    header = {
        "build": label + "Check",
        "course": digest(label),
        "test": digest(label + "Check"),
        "plan": hashlib.sha256(raw).hexdigest(),
        "count": len(touches),
        "start": 0,
        "stop_before_guard": STOP,
        "lead_seconds": LEAD,
    }
    return header, delta


def ready(data, touches):
    # Called only at the next explicitly requested live session, before the UI.
    check = data["label"]
    assert check.endswith("Check")
    label = check.removesuffix("Check")
    report = json.loads(Path(f"checks/{label}-rehearsal.json").read_text())
    assert report["ready"] and report["input"]["test"] == data["raw"]
    current, _ = make_plan(label, touches)
    assert current == report["input"], "The route, input plan or test build changed since rehearsal."
