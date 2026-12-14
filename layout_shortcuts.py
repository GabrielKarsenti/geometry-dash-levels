"""Check the inverted and returning zigzags even if the moving wave locks are all open."""

import json
import sys
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

from layout import make
from layout_checkfile import decode
from layout_direct import normalize
from layout_motion import Motion
from layout_sweep import Sweep, groups
from safe import flat, unpack


def barriers(label):
    p, r = make()
    rows = unpack(flat(ET.fromstring(Path(f"build/{label}.gmd").read_bytes()))["k4"].encode()).split(
        ";"
    )
    objects = [decode(raw) for raw in rows[1:-1]]
    # Check that the rectangles cover both edges. Include the cross section
    # one unit inside the native slopes where the two faces meet.
    cuts = []
    for f in sorted(r.forms, key=lambda f: f.b):
        if not (54 < f.b < 63.2 and f.kind == "fin"):
            continue
        rect = [
            q for q in objects if q[1] == 146 and f.g in groups(q) and abs(q[2] - f.x) < q[128] * 15
        ]
        assert rect
        slopes = [
            q
            for q in objects
            if q[1] == 673 and f.g in groups(q) and abs(q[2] - f.x) < q[128] * 15 + 0.01
        ]
        assert len(slopes) == 2 and sum(q.get(4, 0) for q in slopes) == 1
        q = slopes[0]
        assert bool(q[5]) == (f.height < 0)
        tip = q[3] + (1 if f.height > 0 else -1) * (q[129] * 15 - q[129] / q[128])
        segments = sorted((q[3] - 15 * q[129], q[3] + 15 * q[129]) for q in rect)
        upper = segments[0][1]
        for start, end in segments[1:]:
            assert start < upper + 0.01, segments
            upper = max(upper, end)
        if f.height > 0:
            assert segments[0][0] < 0.01
            cuts.append((f.b, "above", round(max(tip, upper), 2)))
        else:
            assert upper > 440
            cuts.append((f.b, "below", round(min(tip, segments[0][0]), 2)))
    edges = {b: (s, y) for b, s, y in cuts}
    for a, c, d in [
        (54.50, 55.25, 56.23),
        (56.23, 56.75, 57.338),
        (58.625, 59.0, 59.44),
        (59.44, 59.875, 60.29),
        (61.625, 62.25, 62.997),
    ]:
        s, y = edges[c]
        assert s != edges[a][0] and edges[a][0] == edges[d][0]
        assert (
            min(edges[a][1], edges[d][1]) > y + 18
            if s == "below"
            else max(edges[a][1], edges[d][1]) < y - 18
        )
    p.ob = normalize(p, objects)
    m = Motion(p, r)
    result = []
    # Test all combinations, not just skipping a single press. Ignore
    # expected input and orb errors. The run must actually hit geometry.
    beats = (54.5, 56.25, 58.625, 59.5, 60.375, 61.625)
    for on in product([True, False], repeat=len(beats)):
        skip = {b for b, hit in zip(beats, on) if not hit}
        s = Sweep(m.run(skip=skip))
        collision = [
            (round(b, 3), name)
            for b, name, k, d, *_ in s.results
            if 53.9 < b < 63.3 and d < -0.05 and name.startswith("fin")
        ]
        assert bool(collision) == bool(skip), (skip, collision)
        result.append([sorted(skip), collision[:1]])
    out = {"bank_limits": cuts, "omissions_and_first_hit": result}
    Path(f"checks/{label}-wave-check.json").write_text(json.dumps(out, indent=1))
    print(
        len(cuts),
        "banks",
        len(result) - 1,
        "skipped input combinations hit the walls, clean line passes",
    )


if __name__ == "__main__":
    barriers(sys.argv[1])
