"""Refresh only the art data and object count of the known local project.

Use the install receipt and a backup from this execution. Never update an
unrecognized, verified or uploaded project, a layout or an unrelated level.
"""

import argparse
import json
import re
from pathlib import Path

from safe import atomic, closed, encode, levels, saves, sha, snapshot, unpack, valid

from .atelier import APPROVED, OUT, TITLE, contents
from .install import records

# The source of the decorated build is still APPROVED. The separate local
# Layout was re-saved in the editor. It is a read-only sibling, never an
# input for this export. Recognize that exact copy as well as the archive.
RESAVED_LAYOUT = "3b62b42c13b3a65c564749bb563fb2ba4985da0cd46fee9ba7f6bd02d60d9c96"


def read(path):
    return json.loads(Path(path).read_text())


def digest(q):
    return sha(unpack(q["k4"].encode()).encode())


def splice(xml, old, item):
    rows, points = records(xml)
    (k,) = [j for j, q in enumerate(rows) if q["k2"] == TITLE]
    q = rows[k]
    assert k < len(rows) - 1 and digest(q) == old, (
        "Ocean gate changed since the previous pass. The save was left alone."
    )
    assert q.get("k13") == "t" and q.get("k14") != "t" and q.get("k15") != "t"
    assert not q.get("k3") and not q.get("k1", "0").strip("0")
    assert all(q[z] == item[z] for z in ("k2", "k13", "k45", "k72"))
    (sibling,) = [
        level for level in rows if level.get("k2", "").lower().replace(" ", "") == "oceangatelayout"
    ]
    assert digest(sibling) in {APPROVED, RESAVED_LAYOUT}
    assert any(level.get("k2") == "Tideglass" for level in rows)
    i, j = points[k].end(), points[k + 1].start()
    chunk = xml[i:j]
    updated = q.copy()
    swaps = []
    for prop, tag in [("k4", "s"), ("k48", "i")]:

        def field(value, prop=prop, tag=tag):
            return f"<k>{prop}</k><{tag}>{value}</{tag}>".encode()

        a, b = field(q[prop]), field(item[prop])
        assert chunk.count(a) == 1
        if a == b:
            continue
        swaps.append((a, b))
        chunk = chunk.replace(a, b, 1)
        updated[prop] = item[prop]
    result = xml[:i] + chunk + xml[j:]
    reverse = result
    for a, b in reversed(swaps):
        latter = chunk.replace(b, a, 1)
        assert chunk != latter
        chunk = latter
    assert xml[:i] + chunk + xml[j:] == xml
    after, _ = records(reverse)
    assert after == rows[:k] + [updated] + rows[k + 1 :]
    return result, k, after


def update(label, previous, write):
    assert __debug__ and all(re.fullmatch(r"Sunset[A-Za-z0-9_-]+", s) for s in (label, previous))
    receipt = read(f"checks/{previous}-installation.json")
    check = read(f"checks/{label}-art.json")
    lines = read(f"checks/{label}-sightlines.json")
    assert lines["issues"] == 0 and check["approved_projection"] == APPROVED
    phys = check["physics"]
    assert phys["ready"] and phys["cleared"] == phys["fresh_runs"] == 106
    assert phys["controls_hit"] == phys["deliberate_misses"] == 18
    assert phys["input"]["course"] == check["revised_projection"]
    path = Path(f"build/{label}.gmd")
    assert sha(path.read_bytes()) == check["file_sha256"]
    item, token, _, _ = contents(path)
    assert token == check["level_sha256"] and item["k2"] == TITLE and token != receipt["raw"]
    assert (
        check["portals"] == 52
        and check["physical_surfaces"] + check["physical_edits"]["panels_removed"] == 1044
        and check["collider_skins"] + check["outer_falls"] == check["physical_surfaces"]
        and check["outer_falls"] == 164
    )
    if write:
        # Two art builds can have a common gameplay ancestor. Compare
        # with the exact installed revision as well as that ancestor.
        from .continuity import PREVIOUS, verify

        assert previous == PREVIOUS
        parity = verify(label)
        assert parity == read(f"checks/{label}-continuity.json")
        assert parity["from"] == previous and parity["to"] == label
        assert parity["previous_decorated_sha256"] == receipt["raw"]
        assert parity["new_decorated_sha256"] == token
        assert parity["all_unrelated_rows_protected"] and check["approved_rows"] == 2233
        assert parity["physical_edits"] == check["physical_edits"]
        assert (
            check["physical_edits"]["all_other_changes"] == 0
            and check["physical_edits"]["retimed_hazards"] == 42
        )
        assert parity["same_input_plan"] and parity["same_trial_log"]
        assert check["portal_ripples"] == 52 and check["speed_wakes"] == 10
        closed()
        assert path.read_bytes() == (OUT / "Ocean gate.gmd").read_bytes()
    closed()
    backup = snapshot(label + ("_before_update" if write else "_dry_run"))
    prior = (backup / levels.name).read_bytes()
    manager = (backup / saves[0].name).read_bytes()
    xml = valid(prior)
    allowed = receipt["raw"]
    if write:
        (target,) = [q for q in records(xml)[0] if q["k2"] == TITLE]
        raw = digest(target)
        if raw == token:
            raise SystemExit("This build of Ocean gate is already installed. No changes were made.")
        for alt in parity["optional_previews"]:
            if raw == alt["raw"]:
                assert alt["name"] in {"SunsetW10F", "SunsetW11B"} and alt["identical_physics"]
                previous = alt["name"]
                allowed = alt["raw"]
                break
        changed = [key for key in ("k4", "k48") if target[key] != item[key]]
    new, k, rows = splice(xml, allowed, item)
    encoded = encode(new)
    assert valid(encoded) == new and digest(rows[k]) == token
    print("Checked", len(rows), "levels, target position", k, "backup", backup, flush=True)
    if not write:
        return
    closed()
    assert prior == levels.read_bytes() and manager == saves[0].read_bytes()
    atomic(encoded, prior)
    try:
        result = levels.read_bytes()
        assert result == encoded and valid(result) == new
        back, _ = records(valid(result))
        assert back == rows and digest(back[k]) == token
        assert saves[0].read_bytes() == manager
    except BaseException:
        closed()
        atomic((backup / levels.name).read_bytes(), levels.read_bytes())
        assert levels.read_bytes() == prior and valid(prior) == xml
        raise
    data = {
        "build": label,
        "previous": previous,
        "title": TITLE,
        "position": k,
        "raw": token,
        "retained": len(rows) - 1,
        "new_count": len(rows),
        "changed_fields": changed,
        "other_entries_byte_exact": True,
        "game_manager_unchanged": True,
        "save_sha256": sha(result),
        "previous_sha256": sha(prior),
        "backup": str(backup.resolve()),
        "verified_in_game": False,
        "uploaded": False,
    }
    Path(f"checks/{label}-installation.json").write_text(json.dumps(data, indent=2))
    print("Installed and checked the updated local project", data)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("previous")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    update(args.label, args.previous, args.write)
