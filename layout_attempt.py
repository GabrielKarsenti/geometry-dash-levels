"""Control only Normal Mode. Keep one input log per attempt and stills at the stopping point."""

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from layout import X, make
from layout_plan import STOP, TRIM, ready, schedule
from layout_safe import STATE
from score_cuts import END
from tempo import plan

trials = Path("checks/trials")
trials.mkdir(parents=True, exist_ok=True)


def active():
    return "GD active true" in subprocess.check_output(["./gdstate"], text=True)


def trial(lead=0.033, stop=STOP, updates=None):
    data = json.loads(STATE.read_text())
    assert data["label"].endswith("Check") and stop <= END + 0.55
    _, r = make(False)
    ready(data, r.touches)
    adj = {**TRIM, **(updates or {})}
    skip = {float(k) for k in os.environ.get("TRIAL_SKIP", "").split()}
    assert skip.issubset({68.875, 70.375, 71.375})
    presses = schedule(r.touches, stop=stop, adjustments=adj, skip=skip)
    plan("trial", presses, stop, 0, lead, "retry")
    assert active(), "Geometry Dash inactive"
    from PIL import Image

    from layout_music import set_music
    from layout_normal import normal
    from nav import check

    normal()
    with Image.open("view.png") as pause:
        assert check(pause.convert("RGB"), "OGnormal", (42, 171, 75, 203), 9), (
            "Check collision option before trial"
        )
    set_music(True)
    folder = trials / f"{len(list(trials.glob('A*'))) + 1:03d}"
    folder = folder.with_name("A" + folder.name)
    folder.mkdir()
    shutil.copy2("checks/trial.plan", folder / "input.plan")
    meta = {
        "name": folder.name,
        "date": dt.datetime.now(dt.UTC).isoformat(),
        "build": data["label"],
        "digest": data["raw"],
        "lead": lead,
        "target": stop,
        "changes": adj,
        "deliberate_omissions": sorted(skip),
    }
    (folder / "setup.json").write_text(json.dumps(meta, indent=2))
    print("Starting", folder.name, meta["build"], lead, flush=True)
    pilot = None
    status = "interrupted"
    peak = 0
    with (
        (folder / "progress.txt").open("w", buffering=1) as progress,
        (folder / "events.txt").open("w", buffering=1) as events,
        subprocess.Popen(
            ["./hud", str(folder), *os.environ.get("CHECK_BEATS", "").split()],
            stdout=subprocess.PIPE,
            text=True,
        ) as hud,
    ):
        try:
            lastprint = -1
            for line in hud.stdout:
                print(line, end="", file=progress)
                if pilot is None:
                    pilot = subprocess.Popen(
                        ["./pilot", str(folder / "input.plan"), str(folder)], stdout=events
                    )
                if pilot.poll() is not None:
                    if " esc" in (folder / "events.txt").read_text():
                        status = "planned stop"
                    break
                if line.startswith(("RESET", "STATIC")):
                    status = line.split()[0]
                    if (
                        status == "RESET"
                        and peak > 310
                        and " esc" in (folder / "events.txt").read_text()
                    ):
                        status = "planned stop"
                    print(line, flush=True)
                    break
                _tm, bar, *_ = line.split()
                b = int(bar)
                peak = max(peak, b)
                if peak // 33 > lastprint:
                    lastprint = peak // 33
                    print("HUD", peak, "pixels", flush=True)
        finally:
            (folder / "stop").touch()
            if pilot is not None:
                pilot.wait(timeout=2)
            if hud.poll() is None:
                hud.terminate()
    events = (folder / "events.txt").read_text().splitlines()
    if not events or not events[0].startswith("start"):
        print(events)
        return None
    t0 = float(events[0].split()[1])
    stamped = [e.split() for e in events if e[0].isdigit() and len(e.split()) >= 3]
    downs = [e for e in stamped if e[2] == "down"]
    est = X.beat((peak + 1.93) / 335 * (X(END + 3) + 600))
    meta.update(
        outcome=status,
        peak=peak,
        hud_pct=round(peak / 335 * 100, 2),
        beat_approx=round(est, 3),
        downs=len(downs),
        nearby_beats=[b for b, d in r.touches if est - 2.7 < b < est + 0.55],
        start=t0,
    )
    print(
        folder.name,
        meta["outcome"],
        meta["hud_pct"],
        "beat",
        meta["beat_approx"],
        "near",
        meta["nearby_beats"],
        "last input",
        downs[-1:] or "none",
        flush=True,
    )
    (folder / "result.json").write_text(json.dumps(meta, indent=2))
    with (trials / "log.jsonl").open("a") as f:
        print(json.dumps(meta), file=f)
    if status in ("RESET", "STATIC") and active():
        time.sleep(0.13)
        if active():
            subprocess.run(["./control", "esc"], check=True)
    if active():
        time.sleep(0.35)
        set_music(False)
        shutil.copy2("view.png", folder / "end.png")
    return meta


if __name__ == "__main__":
    adj = {}
    for spec in sys.argv[3:]:
        b, vals = spec.split(":")
        adj[float(b)] = tuple(float(v) for v in vals.split(","))
    trial(
        float(sys.argv[1]) if len(sys.argv) > 1 else 0.033,
        float(sys.argv[2]) if len(sys.argv) > 2 else STOP,
        adj,
    )
