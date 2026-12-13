"""Convert the player's colored pixels on the fixed flight camera to editor units."""

import sys
from pathlib import Path

import numpy as np

from canvas import T
from layout_motion import Motion


def inspect(num, a, b):
    folder = Path("checks/trials") / f"A{num:03d}"
    start = float((folder / "events.txt").read_text().splitlines()[0].split()[1])
    lines = [l for l in (folder / "progress.txt").read_text().splitlines() if l[0].isdigit()]
    t, px, _r, _g, _bl, _ui, _c, _d, y, n, _x = np.loadtxt(lines).T
    at = (t - start - 0.034) / T
    # 813px window with a 526px game area. The interior flight zone
    # runs from 528 to 19 and the lower center of a grounded ship is 508.
    h = (528 - y) / 1.315
    m = Motion().run()
    for dt, beat, height, pop, mm in zip(t - start, at, h, n, px):
        if pop < 22 or beat < a or beat > b:
            continue
        intended = m.at(beat)
        print(
            f"{dt:.3f} {beat:6.2f} {height:6.1f} target {intended:6.1f} Δ{height - intended:+5.1f} n{pop:.0f} bar {mm:.0f}"
        )


if __name__ == "__main__":
    inspect(int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]))
