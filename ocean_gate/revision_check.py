"""Independent release boundary for the five-scene cut of Ocean gate."""

import json
import sys
from pathlib import Path

from safe import sha

from .atelier import APPROVED, TITLE, contents
from .check_riptides import compare

PREVIOUS = "SunsetW16A"
ANCHOR = "64f2be01311a25b7b6a5cd3247cee8fc11be6c332d1be25cc71c29a2e8b9eba4"


def read_info(label, kind):
    return json.loads(Path("checks", f"{label}-{kind}.json").read_text())


def verify(label):
    assert __debug__ and label == "SunsetW17A"
    old = Path("build", PREVIOUS + ".gmd")
    new = Path("build", label + ".gmd")
    assert sha(old.read_bytes()) == ANCHOR
    before, old_token, _, _ = contents(old)
    target, token, _, lines = contents(new)
    assert target["k2"] == before["k2"] == TITLE
    assert before.keys() == target.keys() and {k for k in before if target[k] != before[k]} == {
        "k4",
        "k48",
    }
    assert all(k not in target for k in ("k1", "k3", "k14", "k15"))
    assert old_token == read_info(PREVIOUS, "installation")["raw"]
    a = read_info(label, "art")
    assert a["file_sha256"] == sha(new.read_bytes()) and a["level_sha256"] == token
    assert a["approved_projection"] == APPROVED and a["approved_rows"] == 2233
    assert a["modes"]["full"]["objects"] == len(lines) > a["modes"]["low"]["objects"]
    assert a["door_leaves"] == 22 and a["flight_approaches"]["ship_passages"] == 11
    assert a["portals"] == a["portal_ripples"] == 53 and a["speed_wakes"] == 10
    assert (
        a["code_orbs"] == 0
        and a["wave_centers"] == 1
        and a["collider_skins"] + a["outer_falls"] == a["physical_surfaces"]
    )
    plan = read_info(label, "transitions")
    assert all(plan[k] == v for k, v in a["flow"].items())
    assert [q["beat"] for q in plan["transitions"]] == [16, 80, 96, 160]
    assert plan["scenes"] == 5 and plan["overlapping_scenes"] == 0
    assert plan["plan"] == sha(Path("checks", label + "Projected-normal.plan").read_bytes())
    _, projected, _, projected_lines = contents(Path("build", label + "Projected.gmd"))
    assert projected == a["revised_projection"] == plan["course"]
    edits = a["physical_edits"]
    assert all(edits[k] == v for k, v in json.loads(json.dumps(compare(projected_lines))).items())
    assert edits["retired_circuit"] == 296 and edits["fish_shift"] == [24, -28]
    assert edits["attack_anchors"] == edits["attempted_attacks"] == 37
    assert edits["wave_throws_removed"] == [1599, 1602, 1609, 1618, 1622]
    assert edits["mirrored_seals"] == 4 and edits["wave_surfaces"] == 30
    assert list(map(len, edits["waves"])) == [7, 8]
    keys, inputs = [
        {
            tuple(map(float, s.split()))
            for s in Path("build", v + "Projected.clicks").read_text().splitlines()
        }
        for v in (PREVIOUS, label)
    ]
    assert keys==inputs and len(inputs) == plan["count"] == 183
    assert Path("build",PREVIOUS+"Projected.clicks").read_bytes()==Path("build",label+"Projected.clicks").read_bytes()
    assert a["grounded_feet"]==98 and a["gates"]==49
    from .intervals import PRUNED, RELIEF
    assert a["breakwater"]["retired_obstacles"] == sorted(PRUNED)
    assert a["breakwater"]["resized_hazards"] == sorted(RELIEF)
    cam = read_info(label,"camera")
    assert cam["raw"] == token and cam["inputs"]==183
    assert all(cam[k]==v for k,v in a["camera_motion"].items())
    assert cam["dual_axis_held"]
    assert edits["tightened_ship_gates"] == 10 and len(edits["ship_trill"]) == 3
    replay = read_info(label + "Projected", "rehearsal")
    assert replay == a["physics"] and replay["input"]["course"] == projected
    assert replay["ready"] and replay["fresh_runs"] == replay["cleared"] == 106
    assert replay["controls_hit"] == replay["deliberate_misses"] == 38
    assert replay["memory_transfers"] == replay["collisions"] == 0
    assert replay["normal_plan_passed"] and not replay["failures"]
    sight = read_info(label, "sightlines")
    assert sight["phrases"] == 5 and sight["issues"] == sight["masks"] == 0
    assert min(v[0] for v in sight["camera_clearance"].values()) >= 10
    assert sight["final_flight"]["grip_units_max"] < 0.1
    boss = read_info(label, "mask")
    assert boss["raw"] == token
    assert len(boss["guardian"]["breaks"]) == 3 and boss["guardian"]["wave_accents"] == 8
    assert boss["guardian"]["real_launches"] == 37
    assert boss["guardian"]["wave_projectiles"] == 0
    return {
        "from": PREVIOUS,
        "to": label,
        "previous_decorated_sha256": old_token,
        "new_decorated_sha256": token,
        "projection": projected,
        "all_unrelated_rows_protected": True,
        "retained_input_times_exact": True,
        "retained_inputs": len(keys & inputs),
        "new_holds": 0,
        "new_jumps": 0,
        "open_changes": a["breakwater"],
        "supports": a["grounded_feet"],
        "camera": a["camera_motion"],
        "physical_edits": edits,
        "offline_runs": replay["cleared"],
        "timing": plan["plan"],
        "cuts": plan["transitions"],
        "normal_mode_trials": a["normal_mode_trials"],
    }


if __name__ == "__main__":
    name = sys.argv[1]
    proof = verify(name)
    Path("checks", name + "-parity.json").write_text(json.dumps(proof, indent=2))
    print(name, proof["new_decorated_sha256"], proof["retained_inputs"])
