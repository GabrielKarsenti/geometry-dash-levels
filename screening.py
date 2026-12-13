"""Non-interactive lens and visibility checks over two passes of the complete score."""

import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np

from compose import build
from render_plan import render
from route import SCENES
from view_motion import prepare


def part(t):
    import os

    os.nice(4)

    p = build(None, 0, "release")
    prepare(p)
    j, a, e, n, label = t
    path = Path("checks") / label
    path.mkdir(exist_ok=True)
    rows = []
    for ld in (False, True):
        prev = None
        for idx in range(int(n * a), int(n * e)):
            b = idx / n
            counts = []
            im = render(p, b, 352, ld=ld, counts=counts)
            np.asarray(im)
            arr = np.asarray(im.convert("L"), dtype=np.float32)
            row = [
                round(b, 4),
                j,
                int(ld),
                *counts[0][1:],
                round(float(arr.mean()), 2),
                round(float(arr.std()), 2),
                round(float(abs(arr - prev).mean()), 2) if prev is not None else 0,
            ]
            if idx % (n // 2) == 0:
                im.save(path / f"s{j}_{idx:04d}_{'l' if ld else 'h'}.jpg", quality=95)
            prev = arr
            gray = arr[round(0.12 * len(arr)) : round(0.93 * len(arr))]
            row.extend(
                [
                    round(float((gray >= 245).mean()) * 100, 2),
                    round(float((gray <= 15).mean()) * 100, 2),
                ]
            )
            if not ld:
                for l in (0, 1):
                    q = round(b / p.m.step)
                    h0 = p.m.ys[l, q]
                    if not math.isfinite(h0):
                        continue
                    from board import world
                    from view_motion import camera_y

                    _, _, _, z = world(p, b)
                    vh = 495 / 1.6 / z
                    row.append(round(vh / 2 - abs(h0 - camera_y(p, b)), 1))
            rows.append(row[:12])
    print("Act", j + 1, len(rows), flush=True)
    return rows


def start(label, n):
    path = Path("checks") / (label + ".csv")
    scenes = [*SCENES, (168, "end")]
    batches = [(j, scenes[j][0], scenes[j + 1][0], n, label) for j in range(8)]
    with path.open("w") as out, ProcessPoolExecutor(max_workers=4) as pool:
        f = csv.writer(out)
        f.writerow(
            [
                "beat",
                "scene",
                "ld",
                "on_screen",
                "highlights",
                "mean",
                "contrast",
                "delta",
                "very_bright",
                "very_dark",
                "P1 edge",
                "P2 edge",
            ]
        )
        for rows in pool.map(part, batches):
            f.writerows([r + [""] * (12 - len(r)) for r in rows])
            out.flush()
    stats(label)


def stats(label):
    data = np.genfromtxt(Path("checks") / (label + ".csv"), delimiter=",", skip_header=1)
    for j, (_, s) in enumerate(SCENES):
        h = data[(data[:, 1] == j) & (data[:, 2] == 0)]
        l = data[(data[:, 1] == j) & (data[:, 2] == 1)]
        print(
            s,
            len(h),
            "onscreen",
            int(h[:, 3].max()),
            int(l[:, 3].max()),
            "glow",
            int(h[:, 4].max()),
            "mean",
            np.rint(np.percentile(h[:, 5], [5, 95])).astype(int).tolist(),
            "contrast",
            round(h[:, 6].min(), 1),
            "peak bright",
            h[:, 8].max(),
            "edge",
            np.nanmin(h[:, 10:]),
        )
    hd = data[data[:, 2] == 0]
    print("fastest five", [(float(q[0]), float(q[7])) for q in sorted(hd, key=lambda s: -s[7])[:5]])
    print("clipping", len(hd[(hd[:, 10] < -0.5) | (hd[:, 11] < -0.5)]))


if __name__ == "__main__":
    ts = perf_counter()
    label = sys.argv[1]
    if len(sys.argv) > 2:
        start(label, int(sys.argv[2]))
    else:
        stats(label)
    print(round(perf_counter() - ts, 2), "seconds")
