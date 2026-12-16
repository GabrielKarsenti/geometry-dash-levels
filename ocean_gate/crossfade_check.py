"""Compare the authored scene fades to the input clock, after exporting the editor file."""

import json
import sys
from pathlib import Path

import numpy as np

from canvas import T
from layout import X
from layout_plan import LEAD, TRIM
from layout_rehearsal import Motion, times
from safe import sha

from .dissolve import SCENES
from .drift import diagnostic
from .proof import readback
from .tolerance import outside


def inspect(label):
    p = readback(label)
    plan = Path("checks", label + "Projected-normal.plan").read_bytes()
    strokes = plan.decode().splitlines()[3:-1]
    assert len(strokes) == 376
    intervals = []
    for i in range(0, len(strokes), 2):
        start, down = strokes[i].split()
        stop, up = strokes[i + 1].split()
        assert (down, up) == ("down", "up")
        intervals.append((float(start) - LEAD, float(stop) - LEAD))
    motions = []
    for name in ["SunsetW14B", label]:
        stage, r = diagnostic(name)
        motions.append(
            Motion(stage, r, finish=stage.finish).run(**times(r.touches, TRIM), physical=True)
        )
    a, b = motions
    valid = outside(a.b)
    assert np.array_equal(a.x, b.x) and np.array_equal(a.b, b.b)
    for v in ["ys", "rad", "inv", "warp"]:
        old, new = (getattr(m, v)[:, valid] for m in (a, b))
        assert np.allclose(old, new, rtol=0, atol=0.001, equal_nan=True), v
    assert np.all(a.modes[:, valid] == b.modes[:, valid])
    assert len(b.r.touches) == len(intervals)
    cues = []
    for c in SCENES[1:]:
        g = p.cover[c.tag][0]
        events = sorted((X.beat(q[2]) * T, q[10], q[35]) for q in p.ob if q[1] == 1007 and q[51] == g)
        assert len(events) == 7
        t = events[1][0]
        u = events[-1][0] + events[-1][1]
        assert events[-1][2] == 0 and events[3][2] == 1
        prev = max(off for on, off in intervals if on < t)
        following = min(on for on, off in intervals if off > t)
        dark_start = events[3][0] + events[3][1]
        dark_end = events[4][0]
        assert prev + 0.042 < t < dark_start < dark_end < u < following - 0.07, (
            c,
            prev,
            t,
            u,
            following,
        )
        assert all(off < t or on > u for on, off in intervals)
        grid_min = 99
        for hz in (60, 90, 120, 144, 240):
            for phi in np.arange(16) / 16:

                def snap(s, hz=hz, phi=phi):
                    return (round(s * hz + phi) - phi) / hz

                assert snap(prev) < t and snap(following) > u
                grid_min = min(grid_min, t - snap(prev), snap(following) - u)
        dropped = [on for on in b.p.rests if abs(c.beat - on) < 1.31]
        cues.append(
            {
                "name": c.name,
                "beat": c.beat,
                "time": c.beat * T,
                "fade": round(t, 5),
                "dark": round(dark_start, 5),
                "reveal": round(dark_end, 5),
                "open": round(u, 5),
                "release": round(prev, 5),
                "press": round(following, 5),
                "free": round(following - prev, 5),
                "removed": dropped,
                "grid_min": round(grid_min, 5),
            }
        )
    assert (
        len(cues) == 12
        and sum(len(x["removed"]) for x in cues) == 12
        and sum(bool(x["removed"]) for x in cues) == 7
    )
    assert len(p.volley) == 42 and len(b.rings) == 73 and len(b.codes_hit) == 7
    result = {
        "file": sha(Path("build", label + ".gmd").read_bytes()),
        "plan": sha(plan),
        "transitions": cues,
        "matching_samples": int(valid.sum()),
        "clocks": 80,
        "overlap_count": 0,
        "minimum_free": min(q["free"] for q in cues),
        "minimum_grid_margin": min(q["grid_min"] for q in cues),
    }
    Path("checks", label + "-transitions.json").write_text(json.dumps(result, indent=2))
    print(result["matching_samples"], [(c["beat"], c["free"], c["grid_min"]) for c in cues])


if __name__ == "__main__":
    inspect(sys.argv[1])
