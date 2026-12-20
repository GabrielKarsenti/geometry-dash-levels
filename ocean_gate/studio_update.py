"""Mac-only update for the single current working copy, with a backup.

The command never closes or starts an application, changes settings, verifies
or transmits a level. Simulation uses only archived bytes, never the live save.
"""

import argparse
from pathlib import Path

from safe import closed, levels, sha

from . import revise
from .revision_check import PREVIOUS, read_info, verify


def already_installed(payload, expected):
    rows, _ = revise.records(revise.valid(payload))
    matches = [q for q in rows if q.get("k2") == revise.TITLE]
    return len(matches) == 1 and revise.digest(matches[0]) == expected


def run(name, directory, apply=False):
    if not __debug__:
        raise SystemExit("This operation requires verification enabled.")
    directory = directory.resolve(strict=True)
    path = directory / "Ocean gate.gmd"
    if sha(path.read_bytes()) != read_info(name, "art")["file_sha256"]:
        raise SystemExit("The exported copy has changed. The game save was left alone.")
    if not apply:
        receipt = verify(name)
        assert receipt["retained_input_times_exact"] and receipt["offline_runs"] == 106
        assert receipt["new_holds"] == 18 and receipt["new_jumps"] == 2
        assert receipt["retained_inputs"] == 161 and len(receipt["cuts"]) == 4
        print(
            "Checked both waves, the dive, the final ship and all 161 retained timings. The game save was left alone."
        )
        return
    try:
        closed()
    except RuntimeError as exc:
        raise SystemExit(
            "Quit Geometry Dash normally, then run this update again. Nothing was written."
        ) from exc
    expected = Path.home() / "Library/Application Support/GeometryDash/CCLocalLevels.dat"
    if levels != expected or expected.is_symlink():
        raise SystemExit("Unexpected save location. Nothing was written.")
    revise.OUT = directory
    try:
        if already_installed(levels.read_bytes(), read_info(name, "art")["level_sha256"]):
            print("This version of Ocean gate is already installed. Nothing was written.")
            return
        revise.update(name, PREVIOUS, True)
    except (AssertionError, ValueError, KeyError) as exc:
        raise SystemExit(
            "The level or save did not match the verified copy. Keep your current level and check the backup before trying again."
        ) from exc
    proof = read_info(name, "installation")
    print("Ocean gate was updated. Save backup:", proof["backup"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label", choices=["SunsetW16A"])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    run(args.label, args.folder, args.apply)
