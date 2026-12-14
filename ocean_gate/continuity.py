"""Compare a finished export with the playable W9D branch.

The shared W8D projection is a reference for outside-the-edit comparisons.
The tolerance audit compares W9D and this release directly. The W10F
course is also compared byte for byte with the new projection.
No live saves are accessed here, even for the installer simulation.
"""

import argparse
import csv
import json
from pathlib import Path

from safe import encode, levels, sha, valid

from .atelier import APPROVED, TITLE, contents
from .revise import digest, read, records, splice

PREVIOUS = "SunsetW9D"
PARENT = "SunsetW8D"


def read_info(label, kind):
    return read(Path("checks", f"{label}-{kind}.json"))


def verify(label):
    assert __debug__
    old = read_info(PREVIOUS, "installation")
    common = read_info(PARENT, "installation")
    start = read_info(PREVIOUS, "parity")
    end = read_info(label, "parity")
    rows = []
    art = []
    for build, proof in [(PREVIOUS, start), (label, end)]:
        path = Path("build", build + ".gmd")
        entry, token, _, lines = contents(path)
        review = read_info(build, "art")
        assert sha(path.read_bytes()) == review["file_sha256"]
        assert proof["from"] == PARENT and proof["to"] == build
        assert proof["previous_decorated_sha256"] == common["raw"]
        assert proof["new_decorated_sha256"] == token == review["level_sha256"]
        assert review["approved_projection"] == APPROVED
        assert proof["projected_course_sha256"] == review["revised_projection"]
        assert proof["physical_edits"] == review["physical_edits"]
        assert proof["physical_edits"]["all_other_changes"] == 0
        assert proof["all_unrelated_rows_protected"] and proof["same_world_settings"]
        assert proof["same_camera_commands"] == 18 and proof["same_banner_transforms"] == 2
        assert proof["same_input_plan"] and proof["same_trial_log"]
        assert review["portals"] == review["portal_ripples"] == 52 and review["orbs"] == 77
        assert review["physics"]["ready"] and review["physics"]["memory_transfers"] == 7
        assert entry["k2"] == TITLE and int(entry["k48"]) == len(lines)
        assert all(z not in entry for z in ("k1", "k3", "k14", "k15"))
        rows.append(entry)
        art.append(review)
    assert start["new_decorated_sha256"] == old["raw"]
    assert {k for k in rows[0].keys() | rows[1].keys() if rows[0].get(k) != rows[1].get(k)} == {
        "k4",
        "k48",
    }
    for suffix in ("Projected-rehearsal.csv", "Projected-normal.plan"):
        assert (
            Path("checks", PREVIOUS + suffix).read_bytes()
            == Path("checks", label + suffix).read_bytes()
        )
    gates = read_info(label, "tides")
    attacks = gates["guardian"]
    assert (
        attacks["real_launches"]
        == attacks["body_lunges"]
        == end["physical_edits"]["retimed_hazards"]
        == 42
    )
    assert attacks["endpoint_error_units"] == 0 and not attacks["over_player"]
    assert attacks["release"]["spent_crest"] and not attacks["release"]["release_on_omission"]
    assert all(q["activation"] == "orb" and q["on_omission"] == "intact" for q in attacks["breaks"])
    assert gates["swimmers"]["close_clearance"] > 1 and gates["swimmers"]["rigs"] == 16 + 42
    assert gates["falls"]["total"] == 164
    assert gates["framing"]["inscription"] == "OCEAN GATE"
    assert int(rows[1]["k48"]) < int(rows[0]["k48"]) * 0.55
    assert min(gates["music"]["attacks_per_bar"]) >= 1
    assert gates["music"]["end_s"] == attacks["release"]["music_change_s"] == 75
    screening = read_info(label, "sightlines")
    assert not screening["masks"] and not screening["issues"]
    probe = read_info(label, "windows")
    assert probe["from"] == PREVIOUS and probe["to"] == label and not probe["changes"]
    assert probe["source"] == sha(Path("build", PREVIOUS + "Projected.gmd").read_bytes())
    assert probe["candidate"] == sha(Path("build", label + "Projected.gmd").read_bytes())
    path = Path("checks", label + "-windows.csv")
    assert probe["data"] == sha(path.read_bytes())
    with path.open(newline="") as f:
        tests = list(csv.DictReader(f))
    assert len(tests) == probe["cases"] == 1121 and all(t["changed"] == "False" for t in tests)
    assert all(
        (r["old"], r["old_beat"], r["old_lane"]) == (r["new"], r["new_beat"], r["new_lane"])
        for r in tests
    )
    assert probe["intended_pass"] and probe["counts"]["skip"] == 200
    # Exercise the real replacement on bytes derived from the verified
    # pre-W9 backup. Recover the exact installed bytes and compare the SHA.
    source = Path(old["backup"]) / levels.name
    assert sha(source.read_bytes()) == old["previous_sha256"]
    current, k, original = splice(valid(source.read_bytes()), common["raw"], rows[0])
    assert sha(encode(current)) == old["save_sha256"]
    result, j, after = splice(current, old["raw"], rows[1])
    assert j == k and valid(encode(result)) == result and len(after) == len(original)
    assert digest(after[k]) == end["new_decorated_sha256"]
    assert records(result)[0] == after
    assert {
        q for q in original[k].keys() | after[k].keys() if original[k].get(q) != after[k].get(q)
    } == {"k4", "k48"}
    # Optional releases may have been installed since the previous save.
    # Rehearse each exact upgrade on archived bytes, including identical counts.
    previews = []
    for preview in ("SunsetW10F", "SunsetW11B"):
        preview_file = Path("build", preview + ".gmd")
        prior_item, prior_raw, _, _ = contents(preview_file)
        preview_art = read_info(preview, "art")
        assert prior_raw == preview_art["level_sha256"]
        assert sha(preview_file.read_bytes()) == preview_art["file_sha256"]
        for ext in ("Projected.gmd", "Projected.clicks"):
            assert Path("build", preview + ext).read_bytes() == Path("build", label + ext).read_bytes()
        alt = splice(current, old["raw"], prior_item)[0]
        assert splice(alt, prior_raw, rows[1])[0] == result
        previews.append({"name": preview, "raw": prior_raw, "identical_physics": True})
    old_cov, new_cov = [a["platform_coverage"] for a in art]
    summary = {
        **end,
        "from": PREVIOUS,
        "previous_decorated_sha256": old["raw"],
        "parent": PARENT,
        "optional_previews": previews,
        "projected_comparisons": probe["cases"],
        "timing_side_effects": 0,
        "probes_sha256": probe["data"],
        "offline_restore": {
            "retained": len(after) - 1,
            "other_entries_byte_exact": True,
            "write_to_live": False,
            "candidate_save": sha(encode(result)),
        },
        "removed_objects": int(rows[0]["k48"]) - int(rows[1]["k48"]),
        "extra_decks_removed": new_cov["removed_decks"] - old_cov["removed_decks"],
        "extra_blocks_removed": round((old_cov["length_after"] - new_cov["length_after"]) / 30, 2),
    }
    assert summary["removed_objects"] > 30000 and summary["extra_blocks_removed"] > 150
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    name = parser.parse_args().label
    value = verify(name)
    Path("checks", name + "-continuity.json").write_text(json.dumps(value, indent=2))
    print(json.dumps(value))
