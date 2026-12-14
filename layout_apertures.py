"""Search openings where shifted inputs can safely pass a long way off rhythm."""

import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from layout_fit import fit, init
from layout_motion import Motion
from route import X


def find():
    m = Motion().run()
    alt = defaultdict(list)
    with Path("checks/ocean01.csv").open() as f:
        for row in csv.DictReader(f):
            b = float(row["beat"])
            if (
                row["test"] == "press"
                and row["passes"] == "1"
                and b in m.taps
                and (b < 68 or 72.6 < b < 148.3 or 152.6 < b < 159.2 or 165 <= b < 180)
                and m.taps[b][0][1] in ("cube", "spider", "ball", "robot")
                and abs(int(row["variation"])) == 60
            ):
                alt[b].append(int(row["variation"]))
    out = {}
    with ProcessPoolExecutor(max_workers=3, initializer=init) as pool:
        for b, choices in pool.map(fit, alt.items(), chunksize=2):
            if not choices:
                continue
            out[b] = [[round(X.beat(q[1]), 4), *q[2:]] for q in choices]
            print(b, out[b][0], flush=True)
    Path("checks/og04-apertures.json").write_text(json.dumps(out))


if __name__ == "__main__":
    find()
