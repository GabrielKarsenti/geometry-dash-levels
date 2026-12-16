"""Compare the staged course, timing and save fields with the installed preview."""

import csv
import json
import sys
from pathlib import Path

from safe import sha

from .atelier import APPROVED, TITLE, contents

PREVIOUS = "SunsetW14B"
ANCHOR = "4a00a324ecba4bdf7829e411ff564713b5eb29064c555d310fe54102ef0200e5"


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
    assert review["door_leaves"] == 33 and review["portals"] == 50
    assert review["modes"]["full"]["objects"] == len(b)
    assert review["modes"]["low"]["objects"] < len(b) < 118638
    edits = review["physical_edits"]["transition_edits"]
    cuts = edits["removed_inputs"]
    assert cuts == [16, 27.875, 28.375, 47.5, 48, 64.375, 65, 96, 96.5, 112.5, 127.5, 128]
    assert (
        review["physics"]["fresh_runs"],
        review["physics"]["cleared"],
        review["physics"]["controls_hit"],
    ) == (106, 106, 18)
    assert review["physics"]["ready"] and review["physics"]["input"]["count"] == 188
    assert review["jump_cues"] == 154 and review["orbs"] == 73 and review["speeds"] == 10
    before = Path("build", PREVIOUS + "Projected.clicks").read_bytes().splitlines(keepends=True)
    keep = [i for i, line in enumerate(before) if float(line.split()[0]) not in cuts]
    intended = b"".join(before[i] for i in keep)
    assert len(before) == 200 and len(keep) == 188
    assert intended == Path("build", label + "Projected.clicks").read_bytes()
    old_score = Path("checks", PREVIOUS + "Projected-normal.plan").read_bytes()
    assert sha(old_score) == read_info(PREVIOUS, "art")["physics"]["input"]["plan"]
    score = old_score.splitlines(keepends=True)
    expected = b"".join(
        score[:3] + [score[3 + 2 * i + side] for i in keep for side in (0, 1)] + score[-1:]
    )
    actual = Path("checks", label + "Projected-normal.plan").read_bytes()
    assert expected == actual and len(actual.splitlines()) == 380
    assert review["physics"]["input"]["plan"] == sha(actual)
    fades = read_info(label, "transitions")
    assert fades["plan"] == sha(actual) and fades["file"] == review["file_sha256"]
    assert fades["overlap_count"] == 0 and fades["minimum_grid_margin"] > 0.035
    assert fades["clocks"] == 80 and len(fades["transitions"]) == 12
    assert cuts == [t for c in fades["transitions"] for t in c["removed"]]
    assert (
        sorted({c["beat"] for c in fades["transitions"] if c["removed"]}) == edits["shortened_phrases"]
    )
    tides = read_info(label, "tides")
    assert len(tides["guardian"]["breaks"]) == 3 and tides["guardian"]["real_launches"] == 42
    assert tides["passages"]["overlapping_scenes"] == 0 and tides["passages"]["scenes"] == 13
    windows = read_info(label, "windows")
    assert windows["data"] == sha(Path("checks", label + "-windows.csv").read_bytes())
    assert windows["source"] != windows["candidate"]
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
    assert len(runs[0]) == len(runs[1]) == 124
    replacements = {"48": "47", "96.5": "97"}
    changes = {}
    for left, right in zip(*runs, strict=True):
        if left == right:
            continue
        assert left[0] == right[0] and left[2:4] == right[2:4] == ("0", "True")
        assert left[-2:] == right[-2:] == ("stopped", "True")
        assert left[1].startswith("deliberate miss") and right[1].startswith("deliberate miss")
        changes[left[4]] = right[4]
    assert changes == replacements
    windows_raw = trials(label, "-windows", ["kind", "beat", "offset_ms", "old", "new"])
    assert len(windows_raw) == 1053 == windows["cases"]
    assert all(r[-2] != "clear" or r[-1] == "clear" for r in windows_raw)
    assert sum(k == "skip" and new_cause != "clear" for k, _, _, _, new_cause in windows_raw) == 188
    assert read_info(label, "omissions") == {"tests": 558, "clears": []}
    multi = read_info(label, "combined-input")
    assert multi["cases"] == 568
    assert all(q["old"] != "clear" or q["new"] == "clear" for q in multi["changes"])
    sight = read_info(label, "sightlines")
    assert sight["masks"] == sight["issues"] == 0
    faces = read_info(label, "faces")["info"]
    assert faces["faces"] == 309 and faces["total"] == 263
    assert faces["problems"] == 0 and faces["worst"] < 0.006 and faces["sections"] == 13
    return dict(
        to=label,
        previous_decorated_sha256=prior,
        new_decorated_sha256=token,
        projected_course_sha256=review["revised_projection"],
        same_input_plan=False,
        retained_input_times_exact=True,
        interrupted_fades=0,
        cuts=cuts,
        same_trial_outcomes=True,
        same_timing_results=False,
        no_lost_windows=True,
        samples=864,
        skipped=746,
        all_unrelated_rows_protected=True,
        physical_edits=review["physical_edits"],
        optional_previews=[],
        old_count=len(a),
        new_count=len(b),
        removed_objects=max(0, len(a) - len(b)),
        added_objects=max(0, len(b) - len(a)),
        platform_edges_checked=faces["faces"],
        **{"from": PREVIOUS},
    )


if __name__ == "__main__":
    data = verify(sys.argv[1])
    for name in ["continuity", "parity"]:
        Path("checks", sys.argv[1] + "-" + name + ".json").write_text(json.dumps(data, indent=2))
    print(
        "Twelve cuts, 188 retained inputs with exact timing. Objects",
        data["old_count"],
        "to",
        data["new_count"],
    )
