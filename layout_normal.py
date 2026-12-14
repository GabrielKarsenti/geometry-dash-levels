import subprocess
import sys
from pathlib import Path

from layout import make
from nav import check, snap
from score_cuts import END
from tempo import plan


def normal():
    from layout_ui import is_screen, wait

    im = wait("paused")
    if is_screen(im, "practice") or not check(im, "OGpause", (324, 147, 490, 165), 24):
        raise SystemExit("Normal Mode required.")


def run():
    base, stop, lead = map(float, sys.argv[1:4])
    action = sys.argv[4] if len(sys.argv) > 4 else "retry"
    import json

    d = json.loads(Path("checks/independent_layout.json").read_text())
    assert stop <= (END + 0.55 if d["label"].endswith("Check") else 162.75)
    assert (base == 0 and action == "retry") or (base > 0 and action == "start")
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
    normal()
    subprocess.run(["./live", str(p)], check=True)
    snap(0.24)


if __name__ == "__main__":
    run()
