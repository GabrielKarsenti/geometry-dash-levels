"""Inspect the geometry of skip attempts and compare with an ordinary run."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from layout_motion import Motion


def groups(label):
    d = defaultdict(list)
    for b, kind, kw, h in json.loads(Path(f"checks/{label}-detours.json").read_text())["bypass"]:
        kw = {
            k: {float(k1): v1 for k1, v1 in v.items()} if isinstance(v, dict) else [tuple(a) for a in v]
            for k, v in kw.items()
        }
        d[b].append((kw, h))
    return d


def inspect(label):
    m = Motion().run(physical=True, record=True)
    z = Motion(m.p, m.r)
    for b, choices in groups(label).items():
        ix = np.searchsorted(m.b, b + np.arange(1, 9) / 10)
        paths = []
        reasons = defaultdict(int)
        for kw, h in choices:
            z.run(reference=m, skip={b}, physical=True, **kw)
            paths.append(z.ys[0, ix])
            for note in z.bad:
                reasons[note] += 1
        print(
            f"{b}: {len(choices)}",
            [round(v) for v in m.ys[0, ix]],
            "miss",
            [f"{round(min(v))}/{round(max(v))}" for v in np.asarray(paths).T],
            list(reasons)[:3],
        )
        print(
            "   ",
            [
                (round(w.b, 3), round(w.y), round(w.radius))
                for w in m.r.wheels
                if b - 0.15 < w.b < b + 0.76
            ],
        )


if __name__ == "__main__":
    inspect(sys.argv[1])
