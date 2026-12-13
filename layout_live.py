import subprocess
import sys
from pathlib import Path

from layout import make
from nav import check, snap
from tempo import plan


def practice():
    im = snap()
    if not all(
        check(im, "TGpractice", reg, tol=24)
        for reg in [
            (169, 55, 645, 86),
            (312, 149, 499, 164),
            (247, 298, 302, 353),
            (620, 300, 688, 345),
        ]
    ):
        raise SystemExit("Game not paused in Tideglass practice. Inspect view.")


def run():
    base, stop, lead = map(float, sys.argv[1:4])
    action = sys.argv[4] if len(sys.argv) > 4 else "retry"
    extra = []
    presses = make(False)[1].touches
    add = {}
    for a in sys.argv[5:]:
        beat, k = a.split(":")
        if k == "tap":
            presses.append((float(beat), 0.112))
        elif k in ["mark", "remove"]:
            extra.append((lead + (float(beat) - base) * 0.46875, k))
        else:
            add[float(beat)] = [float(v) for v in k.split(",")]
    l = []
    for b, d in presses:
        if b < base or b >= stop:
            continue
        c = add.get(b, [0])
        l.append((b + c[0] / 468.75, d + (c[1] / 468.75 if len(c) > 1 else 0)))
    plan("live", l, stop, base, lead, action, extra=extra)
    p = Path("checks/live.plan")
    s = p.read_text()
    p.write_text(s)
    practice()
    subprocess.run(["./live", str(p)], check=True)
    snap(0.24)


if __name__ == "__main__":
    run()
