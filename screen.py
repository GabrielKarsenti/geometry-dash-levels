"""Inspect game-only capture frames on a single clock."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


class Run:
    def __init__(self, name):
        self.dir = Path("runs") / name
        inputs = (self.dir / "input.log").read_text().splitlines()
        self.t0 = float(inputs[0])
        self.keys = inputs[1:]
        frames = [ln.split() for ln in (self.dir / "frames.log").read_text().splitlines()]
        self.t = np.array([float(a) - self.t0 for a, b, c in frames])
        self.saved = [(float(a) - self.t0, c) for a, b, c in frames if c != "-"]

    def nearest(self, t):
        return min(self.saved, key=lambda q: abs(q[0] - t))

    def frame(self, t, width=None):
        im = Image.open(self.dir / self.nearest(t)[1])
        return (
            im
            if width is None
            else im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS)
        )

    def series(self, times, width=420, ncol=3, filename="checks/sheet.jpg"):
        times = list(times)
        w = width
        h = self.frame(times[0], w).height
        out = Image.new("RGB", (w * ncol, h * math.ceil(len(times) / ncol)), (16, 23, 41))
        d = ImageDraw.Draw(out)
        for i, t in enumerate(times):
            x, y = i % ncol * w, i // ncol * h
            out.paste(self.frame(t, w), (x, y))
            d.rectangle((x, y, x + 68, y + 13), fill="#152338")
            d.text((x + 3, y + 1), f"{self.nearest(t)[0]:6.3f}", fill="white")
        out.save(filename, quality=94)

    def stats(self, a, b):
        t = self.t[(self.t >= a) & (self.t <= b)]
        dt = np.diff(t)
        print(
            "range",
            a,
            b,
            "fps",
            round(1 / np.mean(dt), 1),
            "ms",
            np.round(np.percentile(dt * 1000, [50, 90, 99, 100]), 1),
            ">33ms",
            sum(dt > 0.0335),
        )


if __name__ == "__main__":
    q = Run(sys.argv[1])
    print("keys", len(q.keys), q.keys[:3])
    q.stats(q.t[0], q.t[-1])
    q.series([float(x) for x in sys.argv[4:]], int(sys.argv[2]), int(sys.argv[3]))
