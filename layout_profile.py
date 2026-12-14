"""Compare local object density and active tweens, without measuring process internals."""

import json
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

from layout import T, X, make
from layout_checkfile import decode
from layout_sweep import groups
from safe import flat, unpack
from score_cuts import END
from tempo import Clock


def profile(label, low=False):
    d = json.loads(Path(f"build/{label}.json").read_text())
    file = Path(f"build/{label}.gmd")
    raw = unpack(flat(ET.fromstring(file.read_bytes()))["k4"].encode())
    obs = [decode(line) for line in raw.split(";")[1:-1]]
    if low:
        obs = [q for q in obs if not q.get(103)]
    count = Counter(g for q in obs for g in groups(q))
    positions = np.sort([q[2] for q in obs])
    previous = label in {f"OG{n:02}" for n in range(1, 15)}
    clock = (
        Clock(
            [
                (0, 1),
                (16, 0),
                (40, 2),
                (48, 4),
                (63, 0),
                (80, 1),
                (96, 4),
                (120, 3),
                (128, 2),
                (144, 3),
                (160, 1),
            ]
        )
        if previous
        else X
    )
    times = np.arange(0, 184 if previous else END, 1 / (30 * T))
    xx = np.asarray([clock(float(b)) for b in times])
    # Editor centers in a fixed 660-unit frame. Camera movements and
    # wide objects change exact draw counts during a real run.
    band = np.searchsorted(positions, xx + 440) - np.searchsorted(positions, xx - 220)
    moves = np.zeros(len(times))
    jumps = 0
    for q in obs:
        if q[1] in (901, 1346) and not q.get(11) and not q.get(62):
            if q.get(10) == 0:
                jumps += 1
                continue
            start = clock.beat(q[2])
            a, b = np.searchsorted(times, [start, start + q[10] / T])
            moves[a:b] += count[q[51]]
    live = np.asarray([q[2] for q in obs if q[1] in (146, 144, 673, 742, 207, 216, 1707)])
    return {
        "objects": len(obs),
        "timeline": d["triggers"]
        - sum(
            q[1] == 1346 and q.get(103) == 1 for q in [decode(m) for m in raw.split(";")[1:-1]] if low
        ),
        "zero_time_moves": jumps,
        "median_window": int(np.median(band)),
        "peak_window": int(band.max()),
        "peak_drop_window": int(band[(times > 48) & (times < 63)].max()),
        "median_moving": int(np.median(moves)),
        "peak_moving": int(max(moves)),
        "drop_colliders": int(((live > clock(46.7)) & (live < clock(63.25))).sum()),
    }


def measure(label):
    make(False)
    out = {
        name: profile(name) for name in dict.fromkeys(["OG01", "OG02", "OG04", "OG14", "OG15", label])
    }
    out[label + "-low"] = profile(label, True)
    Path(f"checks/{label}-load.json").write_text(json.dumps(out, indent=2))
    for name, stat in out.items():
        print(name, stat)


if __name__ == "__main__":
    measure(sys.argv[1])
