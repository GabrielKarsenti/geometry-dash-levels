"""Verify the approved controls and the two successive artwork revisions."""

import csv
import json
import sys
from pathlib import Path

from safe import sha

from .atelier import APPROVED, TITLE, contents

PREVIOUS = "SunsetW11D"
COAST_BASE = "SunsetW13A"
SHORE_DIGEST = "db7efa02065fc3114a341aae5fdca6d8583f8a4e8c7fc1a1123a51fdc09d4666"
# The only timing deltas are two zero-opacity presets. They run early,
# before the approach, so no edge of the film can enter at wide ratios.
EARLY_HIDE = {
    108919: ("32655.037", "31242.263", "2598"),
    108921: ("32772.769", "31271.695", "2600"),
}
ANCHOR = "6cb8971eead16deb671a0a505fa7534bf3788881d6bc4d3b0f71a8e00e21b741"


def read_info(label, kind):
    return json.loads(Path("checks", f"{label}-{kind}.json").read_text())


def check_shores(base, current, inserted):
    from layout_checkfile import decode
    from layout_groups import tags

    a, b = base[3], current[3]
    assert base[2] == current[2]
    assert base[0].keys() == current[0].keys()
    assert {k for k in base[0] if base[0][k] != current[0][k]} == {"k4", "k48"}
    assert len(b) - len(a) == len(inserted) == 223
    assert min(inserted) > 108921 and max(inserted) < len(b)
    difference = [b[j] for j in sorted(inserted)]
    digest = sha(";".join(difference).encode())
    assert digest == SHORE_DIGEST
    for line in difference:
        q = decode(line)
        assert q[1] in (211, 1011, 693, 3621, 3624) and q[20] in (44, 45, 46, 47)
        gs = tags(q)
        assert 2599 in gs and (2598 in gs or 2600 in gs)
    aligned = [r for i, r in enumerate(b) if i not in inserted]
    for k, (before, after, target) in EARLY_HIDE.items():

        def preset(x, target=target):
            return f"1,1007,2,{x},3,650,20,80,36,1,51,{target},35,0,10,0"

        assert (a[k], aligned[k]) == (preset(before), preset(after))
        aligned[k] = a[k]
    assert aligned == a
    return digest


def verify_shores(label):
    assert __debug__ and label == Path(__file__).resolve().parent.parent.name
    base = contents(Path("build", COAST_BASE + ".gmd"))
    data = contents(Path("build", label + ".gmd"))
    proof = read_info(label, "wide-proof")
    assert proof["previous_raw"] == read_info(COAST_BASE, "installation")["raw"] == base[1]
    assert proof["raw"] == read_info(label, "art")["level_sha256"] == data[1]
    assert proof["checks"] == 5834 * 223 and proof["standard_intersections"] == 0
    assert proof["wide_span"][0] >= 5280 and proof["wide_span"][1] == 5833
    assert proof["preset_gap"] > 0
    assert proof["appended_digest"] == check_shores(base, data, set(proof["indices"]))
    return proof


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
    assert review["modes"]["low"]["objects"] < len(b) < len(a)
    assert review["physics"]["ready"] and review["physics"]["input"]["count"] == 200
    for directory, suffix in [("build", "Projected.clicks"), ("checks", "Projected-normal.plan")]:
        ref = Path(directory, PREVIOUS + suffix).read_bytes()
        assert ref == Path(directory, label + suffix).read_bytes()
    assert review["physics"]["input"]["plan"] == sha(ref)
    windows = read_info(label, "windows")
    assert windows["data"] == sha(Path("checks", label + "-windows.csv").read_bytes())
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
        removed_objects=len(a) - len(b),
        **{"from": PREVIOUS},
    )


if __name__ == "__main__":
    data = verify(sys.argv[1])
    for name in ["continuity", "parity"]:
        Path("checks", sys.argv[1] + "-" + name + ".json").write_text(json.dumps(data, indent=2))
    print("Same inputs and outcomes. Objects removed", data["removed_objects"])
