"""Compare the staged course, timing and save fields with the installed preview."""

import csv
import json
import sys
from pathlib import Path

from safe import sha

from .atelier import APPROVED, TITLE, contents

PREVIOUS = "SunsetW14A"
ANCHOR = "b6c4e139a3cb9be9c7895cfc7e3d6a0fb5bb3b95c2b648917c41846d5f12d5f9"


def read_info(label, kind):
    return json.loads(Path("checks", f"{label}-{kind}.json").read_text())


def trials(label, name, keys):
    with Path("checks", label + name + ".csv").open(newline="") as stream:
        return [tuple(q[k] for k in keys) for q in csv.DictReader(stream)]


def verify(label):
    assert __debug__ and label == Path(__file__).resolve().parent.parent.name
    receipt = read_info(PREVIOUS, "installation")
    files = [Path("build", name + ".gmd") for name in [PREVIOUS, label]]
    assert sha(files[0].read_bytes()) == ANCHOR
    old, prior, _, a = contents(files[0])
    new, token, _, b = contents(files[1])
    assert old["k2"] == new["k2"] == TITLE
    assert old.keys() == new.keys() and {k for k in old if old[k] != new[k]} == {"k4", "k48"}
    assert prior == receipt["raw"]
    review = read_info(label, "art")
    assert sha(files[1].read_bytes()) == review["file_sha256"]
    assert review["level_sha256"] == token and review["approved_projection"] == APPROVED
    assert review["physical_edits"]["all_other_changes"] == 0
    assert review["flight_approaches"]["ship_passages"] == 11
    assert review["door_leaves"] == 33 and review["portals"] == 52
    assert review["modes"]["full"]["objects"] == len(b)
    assert review["modes"]["low"]["objects"] < len(b) < 118638
    assert review["physics"]["ready"] and review["physics"]["input"]["count"] == 200
    for directory, suffix in [("build", "Projected.clicks"), ("checks", "Projected-normal.plan")]:
        ref = Path(directory, PREVIOUS + suffix).read_bytes()
        assert ref == Path(directory, label + suffix).read_bytes()
    assert review["physics"]["input"]["plan"] == sha(ref)
    windows = read_info(label, "windows")
    assert windows["data"] == sha(Path("checks", label + "-windows.csv").read_bytes())
    assert windows["changes"] == []
    assert windows["source"] == windows["candidate"]
    for key, name in [("source", PREVIOUS), ("candidate", label)]:
        file = Path("build", name + "Projected.gmd")
        assert windows[key] == sha(file.read_bytes())
        if name == label:
            assert (
                contents(file)[1]
                == review["revised_projection"]
                == review["physics"]["input"]["course"]
            )
    scenarios = ["attempt", "test", "start", "restart_from_zero", "omitted", "result", "expected"]
    runs = [trials(n, "Projected-rehearsal", scenarios) for n in [PREVIOUS, label]]
    assert len(runs[0]) == 124 and runs[0] == runs[1]
    windows_raw = trials(label, "-windows", ["kind", "beat", "offset_ms", "old", "new"])
    assert len(windows_raw) == 1121 == windows["cases"]
    assert all((r[-2] == "clear") == (r[-1] == "clear") for r in windows_raw)
    assert sum(k == "skip" and new_cause != "clear" for k, _, _, _, new_cause in windows_raw) == 200
    assert read_info(label, "omissions") == {"tests": 594, "clears": []}
    sight = read_info(label, "sightlines")
    assert sight["masks"] == sight["issues"] == 0
    faces = read_info(label, "faces")["info"]
    assert faces["faces"]==307 and faces["total"]==266
    assert faces["problems"]==0 and faces["worst"]<.006 and faces["sections"]==13
    return dict(
        to=label,
        previous_decorated_sha256=prior,
        new_decorated_sha256=token,
        projected_course_sha256=review["revised_projection"],
        same_input_plan=True,
        same_trial_outcomes=True,
        same_timing_results=True,
        samples=920,
        skipped=794,
        all_unrelated_rows_protected=True,
        physical_edits=review["physical_edits"],
        optional_previews=[],
        old_count=len(a),
        new_count=len(b),
        removed_objects=max(0,len(a) - len(b)),
        added_objects=max(0,len(b)-len(a)),
        platform_edges_checked=faces["faces"],
        **{"from": PREVIOUS},
    )


if __name__ == "__main__":
    data = verify(sys.argv[1])
    for name in ["continuity", "parity"]:
        Path("checks", sys.argv[1] + "-" + name + ".json").write_text(json.dumps(data, indent=2))
    print("Same inputs and outcomes. Objects", data["old_count"], "to", data["new_count"])
