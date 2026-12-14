"""Read numerical logs and the visible FPS counter from the selected game stills."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from layout import T, X, make


def meter(path):
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGB").crop((54, 44, 89, 56)))
    lo = np.min(a, axis=-1)
    hi = np.max(a, axis=-1)
    return (lo > 55) & (hi < 151)


def stats(n):
    folder = Path(f"checks/trials/A{int(n):03d}")
    setup = json.loads((folder / "result.json").read_text())
    start = setup["start"]
    events = [
        k.split()
        for k in (folder / "events.txt").read_text().splitlines()
        if k.endswith((" down", " up"))
    ]
    delays = np.array([(float(a) - float(b)) * 1000 for a, b, _ in events])
    samples = []
    for line in (folder / "progress.txt").read_text().splitlines():
        if not line[0].isdigit():
            continue
        time, px, *_ = line.split()
        elapsed = float(time) - start
        if 3 <= int(px) < setup["peak"] - 1 and elapsed >= 0.68:
            b = (elapsed - setup["lead"]) / T
            actual = 100 * int(px) / 335
            predicted = 100 * (X(b) / (X(187) + 600) - 1.93 / 335)
            samples.append(actual - predicted)
    # Different background colors can obscure individual digits. Do not
    # assign an FPS value unless inspecting the still by hand.
    refs = [
        meter(Path("checks/trials") / src)
        for src in ("A023/b32.88.png", "A021/b48.32.png", "A021/b58.61.png")
    ]
    shots = sorted(folder.glob("b*.png"), key=lambda f: float(f.stem[1:]))
    checks = []
    for f in shots:
        if float(f.stem[1:]) > setup["beat_approx"] + 0.3:
            continue
        a = meter(f)
        checks.append((f.stem, min(int((ref != a).sum()) for ref in refs)))
    v = [name for name, dist in checks if dist >= 52]
    data = {
        "run": folder.name,
        "tested": setup["build"],
        "dispatch_count": len(delays),
        "last_beat": setup["beat_approx"],
        "late_ms_95th": round(float(np.percentile(delays, 95)), 2) if len(delays) else None,
        "maximum_late_ms": round(float(max(delays)), 2) if len(delays) else None,
        "progress_error_percentage_points_95th": round(float(np.percentile(np.abs(samples), 95)), 3)
        if samples
        else None,
        "selected_stills": len(checks),
        "visually_similar_to_120": len(checks) - len(v),
        "other_or_obscured": v,
    }
    print(data)
    (folder / "measurements.json").write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    make(False)
    for num in sys.argv[1:]:
        stats(num)
