"""Single insertion only. No game launch, replacement of an entry or network use."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from safe import (
    atomic,
    closed,
    encode,
    flat,
    index,
    levels,
    loadxml,
    saves,
    sha,
    snapshot,
    unpack,
    valid,
)

from .atelier import APPROVED, OUT, TITLE
from .audit import inspect


def records(xml):
    rows = loadxml(xml)
    matches = list(index.finditer(xml))
    assert [int(m[1]) for m in matches] == list(range(len(rows)))
    return rows, matches


def shift(data, step):
    return index.sub(lambda m: b"<k>k_%d</k>" % (int(m[1]) + step), data)


def insert(xml, candidate):
    old, matches = records(xml)
    assert not any(r.get("k2", "").strip().casefold() == TITLE.casefold() for r in old), (
        "Already inserted"
    )
    source = [
        i
        for i, o in enumerate(old)
        if o.get("k2", "").replace(" ", "").casefold() in ("oceangate", "oceangatelayout")
        and sha(unpack(o["k4"].encode()).encode()) == APPROVED
    ]
    assert len(source) == 1, "Recheck saved layout identity before insertion"
    assert sum(o.get("k2") == "Tideglass" for o in old) == 1
    start = matches[0].start()
    result = xml[:start] + b"<k>k_0</k>" + candidate + shift(xml[start:], 1)
    after, pos = records(result)
    assert after[0] == flat(ET.fromstring(candidate)) and after[1:] == old
    assert result[: pos[0].start()] + shift(result[pos[1].start() :], -1) == xml
    return result, old[source[0]]["k2"], len(old)


def install(label, commit=False):
    assert __debug__
    if commit:
        closed()
    check = json.loads(json.dumps(inspect(label)))
    tested = json.loads(Path(f"checks/{label}-art.json").read_text())
    physics = tested.pop("physics")
    assert check == tested and physics["ready"] and physics["cleared"] == 106
    assert (
        physics["input"]["course"] == APPROVED
        and physics["controls_hit"] == physics["deliberate_misses"] == 18
    )
    candidate = Path(f"build/{label}.gmd").read_bytes()
    assert sha(candidate) == check["file_sha256"]
    entry = flat(ET.fromstring(candidate))
    assert entry["k2"] == TITLE and all(k not in entry for k in ("k1", "k3", "k14", "k15"))
    if commit:
        assert (OUT / "Ocean gate.gmd").read_bytes() == candidate
        closed()
        backup = snapshot(label + "_before_Ocean_gate")
        prior = (backup / levels.name).read_bytes()
        manager = (backup / saves[0].name).read_bytes()
        assert manager == saves[0].read_bytes() and prior == levels.read_bytes()
        valid(manager)
    else:
        prior = levels.read_bytes()
    xml = valid(prior)
    new, layout, count = insert(xml, candidate)
    encoded = encode(new)
    assert valid(encoded) == new
    assert loadxml(valid(encoded))[1:] == loadxml(xml)
    try:
        insert(new, candidate)
    except AssertionError as err:
        assert str(err) == "Already inserted"
    else:
        raise RuntimeError("Insertion guard failed")
    print("Staged", TITLE, "above", layout, "retained", count, "old entries", flush=True)
    if not commit:
        return
    closed()
    assert levels.read_bytes() == prior and saves[0].read_bytes() == manager
    atomic(encoded, prior)
    try:
        saved = levels.read_bytes()
        assert saved == encoded
        decoded = valid(saved)
        assert decoded == new
        all_rows, pos = records(decoded)
        assert all_rows[0] == entry and all_rows[1:] == loadxml(xml)
        assert decoded[pos[0].end() : pos[1].start()] == candidate
        assert decoded[: pos[0].start()] + shift(decoded[pos[1].start() :], -1) == xml
        assert sha(unpack(all_rows[0]["k4"].encode()).encode()) == check["level_sha256"]
    except BaseException:
        closed()
        atomic((backup / levels.name).read_bytes(), levels.read_bytes())
        assert levels.read_bytes() == prior
        raise
    assert saves[0].read_bytes() == manager
    receipt = {
        "build": label,
        "title": TITLE,
        "position": 0,
        "source": layout,
        "raw": check["level_sha256"],
        "retained": count,
        "new_count": count + 1,
        "existing_entries_byte_exact": True,
        "game_manager_unchanged": True,
        "save_sha256": sha(saved),
        "previous_sha256": sha(prior),
        "backup": str(backup.resolve()),
        "verified_in_game": False,
        "uploaded": False,
    }
    Path(f"checks/{label}-installation.json").write_text(json.dumps(receipt, indent=2))
    print("Read back", json.dumps(receipt, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    parser.add_argument("--insert", action="store_true")
    args = parser.parse_args()
    install(args.label, args.insert)
