"""Build a short human review from per-attempt observations and measured inputs."""

import csv
import json
from pathlib import Path

RUNS = Path("checks/trials")
T = 60 / 128


def record(n, pct, area, reason, what):
    folder = RUNS / f"A{int(n):03d}"
    if not (folder / "result.json").exists():
        meta = json.loads((folder / "setup.json").read_text())
        assert not (folder / "events.txt").read_text().strip()
        return [folder.name, meta["build"].replace("Check", ""), pct, area, "", "", reason, what]
    meta = json.loads((folder / "result.json").read_text())
    stem = meta["build"]
    data = (folder / "progress.txt").read_text().splitlines()
    shown = [l.split() for l in data if l and l[0].isdigit()]
    active = [row for row in shown if float(row[0]) > meta["start"] + 0.65]
    peak = max(int(row[1]) for row in active)
    near_peak = [float(row[0]) - meta["start"] for row in active if int(row[1]) == peak]
    if int(n) == 10:
        near_peak = [i for i in near_peak if i > 20]
    first_seen = near_peak[0]
    inputs = [
        float(e.split()[0])
        for e in (folder / "events.txt").read_text().splitlines()
        if e.endswith(" down")
    ]
    stop = first_seen + 0.16
    if meta["outcome"] == "planned stop":
        stop = meta["lead"] + meta["target"] * T
    if int(n) == 5:
        stop = 19.40
    # The bar advances in discrete pixels. Only include taps near the last bar movement.
    near = [v for v in inputs if v < stop][-3:]
    return [
        folder.name,
        stem.replace("Check", ""),
        pct,
        area,
        f"{first_seen:.2f}",
        " / ".join(f"{v:.3f}" for v in near),
        reason,
        what,
    ]


def export(dest):
    data = list(csv.reader((RUNS / "observations.tsv").open(), delimiter="\t"))
    rows = [record(*v) for v in data]
    assert [int(r[0][1:]) for r in rows] == list(range(1, len(rows) + 1))
    with dest.open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "Normal run from 0%",
                "Layout build",
                "Progress on test HUD (%)",
                "Section",
                "Peak first seen (s)",
                "Nearby press times from restart (s)",
                "Observed result or likely cause",
                "Follow-up",
            ]
        )
        out.writerows(rows)
    print(len(rows), rows[-1])


if __name__ == "__main__":
    export(RUNS / "runs.csv")
