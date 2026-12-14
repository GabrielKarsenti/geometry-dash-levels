"""Gate an art-only update on exact agreement with the played decorated course.

Compare the serialized gameplay and the projected inputs independently. Check
that detached platforms still paint every baseline landing in both settings.
"""

import argparse
import json
from pathlib import Path

from layout_checkfile import decode
from layout_groups import tags
from safe import sha

from .atelier import contents, shape_size
from .audit import VISUAL, palette
from .porcelain import joined
from .proof import readback


def info(label, key):
    return json.loads(Path(f"checks/{label}-{key}.json").read_text())


def affected(rows, last_group, count):
    # The scale axis has no fixed group number. Resolve the actual anchor.
    answer = []
    for src in rows[count:]:
        if src[1] in VISUAL and src[51] <= last_group:
            act = dict(src)
            if 71 in act:
                (anchor,) = [o for o in rows if act[71] in tags(o)]
                act[71] = (anchor[2], anchor[3])
            answer.append(act)
    return answer


def landings(p):
    edges = []
    for a, b, lo, hi in p.runways:
        # This trace must survive low detail mode, cover the entire runway
        # length, and put its top edge at the actual exit/landing height.
        pieces = [
            o for o in p.ob[lo:hi] if o[1] == 211 and not o.get(103) and o[21] == p.lights["jade"]
        ]
        (lip,) = pieces
        w, h = shape_size(lip)
        x, y = lip[2], lip[3]
        assert not tags(lip)
        assert abs(y + h / 2) < 0.001
        assert abs(a - x + w / 2) < 0.001 and abs(b - x - w / 2) < 0.001
        edges.append((x - w / 2, x + w / 2))
    spans = joined(edges, 0.002)
    for _, left, right in p.contacts:
        assert any(a <= left - 15 and b >= right + 15 for a, b in spans)
    # Spikes that occupy empty water are no longer mounted on
    # counterfeit landings. Each has either a complete warning outline
    # or a measured, out-of-path boundary in both modes.
    for j, name in p.forests.items():
        a, b = p.skin_bindings[j]
        if name == "fall":
            assert a == b and p.guards[j].spare >= 20
        else:
            assert b > a and p.ob[a][1] == 3628 and not p.ob[a].get(103)
    for o in p.builtins:
        if o[1] == 35 and o[3] == 0:
            assert any(a <= o[2] - 15 and b >= o[2] + 15 for a, b in spans)
    return {
        "floor_contacts": len(p.contacts),
        "floating_floor_plates": len(edges),
        "continuous_spans": len(spans),
    }


def compare(label, prior="SunsetD1"):
    assert __debug__
    p = readback(label)
    old, oldhash, h1, source = contents(Path(f"build/{prior}.gmd"))
    new, newhash, h2, target = contents(Path(f"build/{label}.gmd"))
    assert oldhash == info(prior, "installation")["raw"]
    assert newhash == info(label, "art")["level_sha256"]
    assert {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)} == {"k48", "k4"}
    cols1, world1 = palette(h1)
    cols2, world2 = palette(h2)
    assert world1 == world2
    assert all(cols1[c] == cols2[c] for c in range(1, 19))
    raw = p.start_rows
    from .shoals import validate

    old_raw = 2233
    physical = validate(list(map(decode, source[:old_raw])), list(map(decode, target[:raw])), p.volley)
    assert physical == info(label, "art")["physical_edits"]
    orig = list(map(decode, source))
    oldcam = [o for o in orig if o[1] == 1913]
    assert len(oldcam) == 18 and oldcam == [o for o in p.ob if o[1] == 1913]
    old_groups = info(prior, "art")["original_groups"]
    display = affected(orig, old_groups, old_raw)
    gone = {orig[i][51] for i in p.cuts.dropped if 51 in orig[i]}
    for q in display:
        q[51] -= sum(t < q[51] for t in gone)
    assert len(display) == 2 and display == affected(p.ob, p.original_groups, raw)
    previous, current = [info(build, "art")["physics"] for build in (prior, label)]
    assert previous["input"].pop("build") != current["input"].pop("build")
    assert previous["input"]["plan"] == current["input"]["plan"] and current["ready"]
    assert (
        current["checked_surface_panels"] + physical["panels_removed"]
        == previous["checked_surface_panels"]
    )
    for key in ("course", "test"):
        assert previous["input"].pop(key) != current["input"][key]
    for key in previous["input"]:
        assert previous["input"][key] == current["input"][key]
    assert all(
        v == current[k] for k, v in previous.items() if k not in ("input", "checked_surface_panels")
    )
    for name in ("Projected-rehearsal.csv", "Projected-normal.plan"):
        assert Path(f"checks/{prior}{name}").read_bytes() == Path(f"checks/{label}{name}").read_bytes()
    report = {
        "from": prior,
        "to": label,
        "previous_decorated_sha256": oldhash,
        "new_decorated_sha256": newhash,
        "physical_edits": physical,
        "all_unrelated_rows_protected": True,
        "course_rows_sha256": sha((";".join(source[:raw]) + ";").encode()),
        "same_world_settings": True,
        "same_camera_commands": len(oldcam),
        "same_banner_transforms": len(display),
        "same_input_plan": True,
        "same_trial_log": True,
        "projected_course_sha256": current["input"]["course"],
        **landings(p),
    }
    Path(f"checks/{label}-parity.json").write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("--prior", default="SunsetD1")
    args = ap.parse_args()
    compare(args.label, args.prior)
