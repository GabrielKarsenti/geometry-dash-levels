"""Find separately colored icons near the camera anchor. Rehearsal frames only."""

import json
import sys

import numpy as np

from screen import Run
from tempo import T


def icons(img, zoom=0.775):
    a = np.asarray(img).astype(np.int16)
    h, w, _ = a.shape
    scale = w * zoom / 495
    r, g, b = a.transpose((2, 0, 1))
    x = round(w * 0.3485)
    m = np.zeros_like(r, dtype=bool)
    m[round(h * 0.11) : round(h * 0.98), x - 4 : x + round(scale * 12)] = True
    yy = []
    for mask in [(r > 152) & (g < 90) & (b < 100), (r > 190) & (g > 174) & (b < 110)]:
        y = np.where(mask & m)[0]
        yy.append(round((h * 0.973 - y.mean()) / scale) if len(y) > 3 else -1)
    return yy


def collect(label):
    q = Run(label)
    base = json.loads((q.dir / "take.json").read_text())["base"]
    return [[base + (t - 0.05) / T, *icons(q.frame(t))] for t, f in q.saved if t >= 0]


if __name__ == "__main__":
    a = collect(sys.argv[1])
    rows = [f"{t:.2f} {r:>3}/{y:>3}" for t, r, y in a if t >= float(sys.argv[2])]
    print("\n".join("   ".join(rows[i : i + 5]) for i in range(0, len(rows), 5)))
