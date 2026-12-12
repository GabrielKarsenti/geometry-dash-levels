"""Measure in-game avatar positions from rehearsal screenshots, including zoomed frames."""

import json
import sys

import numpy as np

from route import X
from screen import Run
from tempo import T
from track import components


def measure(im, approx):
    w, h = im.size
    a = np.asarray(im).astype(np.int16)
    r, g, b = a.transpose(2, 0, 1)
    gold = (r > 211) & (g > 117) & (g < 190) & (b < 116)
    cx = 0.3489 * w
    hs = components(np.where(gold.sum(axis=1) > max(9, w * 0.012))[0])
    bands = []
    for lines in hs:
        if len(lines) < 0.013 * h:
            continue
        marks = np.array(
            [
                np.mean(s)
                for s in components(np.where(gold[lines].sum(axis=0) >= len(lines) * 0.7)[0])
                if 3 <= len(s) <= 13
            ]
        )
        if len(marks) < 2:
            continue
        bands.append((np.mean(lines), marks))
    if not bands:
        return
    scale0 = w * 0.811 / 495
    xs = X(approx)
    tline, peaks = bands[0]
    scale = (bands[-1][0] - tline) / 233 if len(bands) >= 2 else np.nan
    if np.isnan(scale) or abs(scale / scale0 - 1) > 0.17:
        inc = np.median(np.diff(peaks))
        scale = inc / (X(approx + 0.5) - X(approx - 0.5))
        if abs(scale / scale0 - 1) > 0.20:
            scale = scale0
    floor = tline - 9 * scale if tline > h * 0.66 else tline + 224 * scale
    translated = (peaks - cx) / scale
    idx = [round(X.beat(xs + dx)) for dx in translated]
    xm = np.median([X(j) - dx for dx, j in zip(translated, idx)])
    beat = X.beat(xm)
    box = np.zeros_like(r, dtype=bool)
    box[round(0.09 * h) : min(round(floor), h), round(cx - 18 * scale) : round(cx + 18 * scale)] = True
    primary = (r > 165) & (g < 90) & (b < 95)
    secondary = (r > 190) & (g > 169) & (b < 131)
    ys = np.where((primary | secondary) & box)[0]
    yy = (floor - np.mean(ys)) / scale if len(ys) > 25 else -3
    return [beat, yy, len(ys), scale, floor]


def track(name, base=None):
    q = Run(name)
    if base is None:
        base = json.loads((q.dir / "take.json").read_text())["base"]
    output = []
    for t, f in q.saved:
        if t < 0:
            continue
        obs = measure(q.frame(t), base + (t - 0.047) / T)
        if obs:
            beat, y, n, scale, foot = obs
            output.append([t, beat, 1000 * (t - (beat - base) * T), y, n, scale, foot])
    return np.array(output)


if __name__ == "__main__":
    m = track(sys.argv[1])
    np.savetxt("checks/" + sys.argv[1] + ".csv", m, delimiter=",", fmt="%.4f")
    step = float(sys.argv[2]) if len(sys.argv) > 2 else 1
    if len(m) > 0:
        for b in np.arange(int(m[0, 1]), m[-1, 1], step):
            c = m[(m[:, 1] >= b) & (m[:, 1] < b + step)]
            if len(c) == 0:
                continue
            print(
                f"{b:5.1f}",
                len(c),
                round(np.median(c[:, 2])),
                round(np.median(c[:, 6])),
                ",".join(str(round(v)) for v in c[:: max(1, len(c) // 5), 3]),
            )
