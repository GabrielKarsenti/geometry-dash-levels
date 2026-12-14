"""Take only selected stills of the local, unverified level.

Start from a visually matched Ocean gate pause screen. Stop on a reset, a
window change or a bounded Escape, whichever arrives first. No practice,
verification, save I/O, audio capture, mod changes or uploads.
"""

import argparse
import json
import os
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

from canvas import T
from nav import check, snap
from safe import sha

from .revise import read


def active():
    return "GD active true" in subprocess.check_output(["./gdstate"], text=True)


def inspect(label, until, stills, lead, *, return_advance_ms=0):
    assert __debug__ and 2 <= until <= 187.62 and abs(lead) < 0.082
    record = read(f"checks/{label}-installation.json")
    assert record["raw"] == read(f"checks/{label}-art.json")["level_sha256"]
    assert record["title"] == "Ocean gate" and not record["verified_in_game"]
    source = Path(f"checks/{label}Projected-normal.plan")
    assert source.read_bytes() == Path("checks/SunsetW2bProjected-normal.plan").read_bytes()
    commands = source.read_text().splitlines()
    assert commands[:3] == [
        "-0.100000 move 656 326",
        "-0.050000 press 656 326",
        "0.000000 release 656 326",
    ]
    # A diagnostic may move the return half of the ball's second double
    # tap. It can never change a file used by a course or a verification.
    if return_advance_ms:
        assert (
            (label == "SunsetW7" and until < 156 or label.startswith("SunsetW8") and until <= 185.11)
            and 0 < return_advance_ms <= 53
            and lead == 0
        )
        i = commands.index("70.521281 down")
        assert commands[i + 1] == "70.572844 up"
        new_time = 70.521281 - return_advance_ms / 1000
        commands[i : i + 2] = [f"{new_time:.6f} down", f"{new_time + 0.025:.6f} up"]
    end = until * T + 0.033
    entries = commands[:3]
    held = False
    for line in commands[3:]:
        tm, action = line.split()
        if float(tm) + lead > end - 0.073:
            break
        assert action in ("down", "up")
        entries.append(f"{float(tm) + lead:.6f} {action}")
        held = action == "down"
    entries.append(f"{end:.6f} esc")
    # Key-up follows the pause if it interrupted the last dash.
    if held:
        entries.append(f"{end + 0.054:.6f} up")
    assert end < 88.0 and active()
    im = snap()
    ref = f"{label}-paused" if label.startswith("SunsetW8") else "SunsetW3-paused"
    for box in [(251, 54, 561, 85), (297, 147, 498, 163), (363, 285, 455, 373), (621, 292, 680, 349)]:
        assert check(im, ref, box, tol=20), ("Check pause menu", box)
    if return_advance_ms:
        assert check(
            im, ref if label.startswith("SunsetW8") else "SunsetW7-paused", (97, 30, 167, 44), tol=5
        )
    now = datetime.now(UTC)
    folder = Path("checks") / f"{label}-Mac" / now.strftime("%H%M%S")
    folder.mkdir(parents=True)
    req = folder / "input.plan"
    req.write_text("\n".join(entries) + "\n")
    log = {
        "build": label,
        "level": record["raw"],
        "utc": now.isoformat(),
        "planned_seconds": end,
        "shift": lead,
        "diagnostic_return_advance_ms": return_advance_ms,
        "mode": "Normal",
        "plan": sha(req.read_bytes()),
        "review": "visual only",
        "status": "interrupted",
    }

    def save():
        (folder / "inspection.json").write_text(json.dumps(log, indent=2))

    save()
    print("Review", folder, flush=True)
    peak = 0
    index = 0
    pilot = None
    plates = None
    if os.environ.get("OCEAN_NATIVE_STILLS") == "1":
        import sys

        plates = subprocess.Popen([sys.executable, "-m", "ocean_gate.native_plates", str(folder)])
    with (
        (folder / "progress.txt").open("w", buffering=1) as bar,
        (folder / "events.txt").open("w", buffering=1) as pressed,
        subprocess.Popen(
            ["./hud", str(folder), *map(str, stills)],
            stdout=subprocess.PIPE,
            text=True,
            env={**os.environ, "DENSE_HUD": "1"},
        ) as screen,
    ):
        try:
            for line in screen.stdout:
                print(line, end="", file=bar)
                if pilot is None:
                    pilot = subprocess.Popen(["./pilot", str(req), str(folder)], stdout=pressed)
                if pilot.poll() is not None:
                    if " esc" in (folder / "events.txt").read_text():
                        log["status"] = "planned pause"
                    break
                if line.startswith(("RESET", "STATIC")):
                    log["status"] = line.strip()
                    print(line, flush=True)
                    break
                v = int(line.split()[1])
                peak = max(peak, v)
                if peak // 33 > index:
                    print("HUD", peak, flush=True)
                    index = peak // 33
                if peak >= 332:
                    log["status"] = "margin stop"
                    (folder / "stop").touch()
                    pilot.wait(timeout=1.2)
                    if active() and " esc" not in (folder / "events.txt").read_text():
                        subprocess.run(["./control", "esc"], check=True)
                    break
        finally:
            (folder / "stop").touch()
            if pilot is not None:
                pilot.wait(timeout=2)
            if plates and plates.poll() is None:
                plates.terminate()
                plates.wait(timeout=1.2)
            if screen.poll() is None:
                screen.terminate()
    events = (folder / "events.txt").read_text().splitlines()
    log.update(
        peak=peak,
        bar_pct=round(100 * peak / 335, 2),
        downs=sum(e.endswith(" down") for e in events),
        frames=len(list(folder.glob("b*.png"))),
    )
    if events and events[0].startswith("start"):
        clock = float(events[0].split()[1])
        log["last_seen_seconds"] = (
            round(float(line.split()[0]) - clock, 3) if line[0].isdigit() else None
        )
        log["last_inputs"] = events[-5:]
    save()
    print(log["status"], log["bar_pct"], log["downs"], log["frames"], flush=True)
    time.sleep(0.29)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    parser.add_argument("until", type=float)
    parser.add_argument("--shift", type=float, default=0.0)
    parser.add_argument("--stills", type=float, nargs="+", required=True)
    cfg = parser.parse_args()
    inspect(cfg.label, cfg.until, cfg.stills, cfg.shift)
