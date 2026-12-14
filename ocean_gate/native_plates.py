"""Take individual, full-size stills of the local artwork in Geometry Dash.

Read only the Geometry Dash window. No input, streaming or recording.
The existing inspection script runs the level and writes the event epoch.
Exits on a focus change, a closed window, a missing start or a reset.
"""

import argparse
import json
import re
import subprocess
import time
from pathlib import Path

from canvas import T

# Beats after the guided start. Keep the holds and releases spread
# across the score. The fixed correction covers the scene reload at restart.
STILLS = {
    "Prologue": 1.54,
    "Ferry": 19.39,
    "Carp": 33.82,
    "Bell": 46.16,
    "Breakers": 51.15,
    "Jellies": 59.26,
    "Puzzle": 65.78,
    "Moon pool": 69.53,
    "Sentinels": 74.42,
    "Guardian": 90.30,
    "Rupture": 97.05,
    "Dragon": 105.4,
    "Shrine": 118.15,
    "Whales": 132.32,
    "Return code": 145.14,
    "Dawn": 149.63,
    "Lanterns": 164.43,
    "Horizon": 178.90,
    "Dash": 184.78,
}


def game_window():
    out = subprocess.check_output(["./gdstate"], text=True)
    if "GD active true" not in out:
        raise RuntimeError("Game lost focus")
    wins = [int(r.split()[3]) for r in out.splitlines() if "GD window" in r and "1626.0, 1083.0" in r]
    if len(wins) != 1:
        raise RuntimeError("Missing game window")
    return wins[0]


def plates(folder, final=False):
    shots = (
        {"Clasp": 0.673, "Ascent": 0.918, "Crossing": 1.055, "Turn": 1.172}
        if final
        else {name: (beat * T + 0.048) for name, beat in STILLS.items()}
    )
    wid = game_window()
    start = time.monotonic()
    while True:
        if time.monotonic() - start > 8:
            raise RuntimeError("No start time")
        try:
            source = (folder / "events.txt").read_text().splitlines()
        except FileNotFoundError:
            source = []
        if source and source[0].startswith("start "):
            epoch = float(source[0].split()[1])
            if abs(time.monotonic() - epoch) > 1.1:
                raise RuntimeError("Old session")
            break
        time.sleep(0.006)
    dest = folder / "plates"
    dest.mkdir(exist_ok=False)
    jobs = []
    try:
        for name, offset in shots.items():
            dt = epoch + offset - time.monotonic() - 0.104
            if dt < -0.074:
                continue
            if dt > 0:
                time.sleep(dt)
            if (folder / "stop").exists() or game_window() != wid:
                break
            log = folder / "progress.txt"
            if log.exists() and re.search(r"RESET|STATIC", log.read_text()):
                break
            path = dest / (name + ".png")
            delay = epoch + offset - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            actual = time.monotonic() - epoch
            queue = subprocess.Popen(["screencapture", "-x", "-o", "-l", str(wid), str(path)])
            jobs.append((name, offset, actual, queue))
    finally:
        result = {}
        for name, offset, actual, queue in jobs:
            path = dest / (name + ".png")
            delay = epoch + offset - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            result[name] = {
                "planned": offset,
                "initiated": round(actual, 4),
                "ok": queue.wait(timeout=4) == 0 and path.is_file(),
            }
        (dest / "stills.json").write_text(json.dumps(result, indent=2))
        print("Geometry Dash stills", len(result), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--final", action="store_true")
    args = cli.parse_args()
    plates(args.folder, args.final)
