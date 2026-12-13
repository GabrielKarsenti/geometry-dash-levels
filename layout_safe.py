"""Add a single independent layout entry and refuse to overwrite unrelated changes."""

import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from layout import TITLE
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

STATE = Path("checks/independent_layout.json")
PRIOR = Path("vault/20261213T035101.204727Z_Layout_before")


def validate(e, expected=TITLE):
    assert e["k2"] == expected and e["k45"] == "844658" and e["k13"] == "t"
    assert e.get("k14") != "t" and e.get("k15") != "t"
    raw = unpack(e["k4"].encode())
    assert raw.startswith("kS38,") and raw.count(";") == int(e["k48"]) + 1 and raw.endswith(";")
    assert "kA13,22.5," in raw
    return sha(raw.encode())


def original(arr):
    orig = loadxml(valid((PRIOR / levels.name).read_bytes()))
    assert len(orig) == 47 and orig[0]["k2"] == "Tideglass" and len(arr) == len(orig)
    for k, (a, b) in enumerate(zip(orig, arr)):
        assert a.get("k2") == b.get("k2") and a.get("k4") == b.get("k4"), ("a prior level changed", k)
    return len(orig)


def previous(xml):
    arr = loadxml(xml)
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    current = old.get("title", "TideGlass Layout")
    match = [i for i, d in enumerate(arr) if d.get("k2") in {current, TITLE}]
    if match and arr[match[0]].get("k2") == TITLE:
        current = TITLE
    if not STATE.exists():
        assert not match
        original(arr)
        return arr, False
    assert match == [0]
    original(arr[1:])
    assert validate(arr[0], current) == old["raw"], "External layout edit. Keep it."
    return arr, True


def strip_desc(xml):
    no_desc, n = re.subn(rb"<k>k3</k>(?:<s>[^<]*</s>|<s\s*/>)", b"", xml)
    assert n <= 1
    return no_desc


def only_desc(entry):
    return {k: v for k, v in entry.items() if k != "k3"}


def install(label):
    assert __debug__ and re.fullmatch("[0-9a-zA-Z_-]+", label)
    source = Path(f"build/{label}.gmd").read_bytes()
    e = flat(ET.fromstring(source))
    digest = validate(e)
    assert (
        sha((Path.home() / "Library/Caches/844658.mp3").read_bytes())
        == "2e78ea47ef0a36c6cf441195038474fba61d7ebf8673012e12e0858ca7a03341"
    )
    closed()
    backup = snapshot(label + "_layout")
    old = (backup / levels.name).read_bytes()
    xml = valid(old)
    arr, updating = previous(xml)
    ids = list(index.finditer(xml))
    assert [int(v[1]) for v in ids] == list(range(len(arr)))
    prefix = xml[: ids[0].start()]
    if updating:
        piece = xml[ids[0].end() : ids[1].start()]
        for k, t in [("k2", "s"), ("k4", "s"), ("k48", "i"), ("k23", "i")]:
            pattern = rb"<k>" + k.encode() + rb"</k><.>[^<]*</.>"
            value = f"<k>{k}</k><{t}>{e[k]}</{t}>".encode()
            if re.search(pattern, piece):
                piece = re.sub(pattern, lambda _, value=value: value, piece, count=1)
            else:
                piece = piece[:-4] + value + b"</d>"
        tail = xml[ids[1].start() :]
        assert e.get("k3") in (None, "")
        piece = strip_desc(piece)
        tail = xml[ids[1].start() :]
        assert tail == xml[ids[1].start() :]
    else:
        piece = source
        tail = index.sub(lambda k: b"<k>k_%d</k>" % (int(k[1]) + 1), xml[ids[0].start() :])
        assert index.sub(lambda k: b"<k>k_%d</k>" % (int(k[1]) - 1), tail) == xml[ids[0].start() :]
    proposed = prefix + b"<k>k_0</k>" + piece + tail
    after = loadxml(proposed)
    assert validate(after[0]) == digest and len(after) == 48
    assert updating and not after[0].get("k3")
    assert after[1:] == arr[1:]
    keep = lambda row: {k: v for k, v in row.items() if k not in {"k2", "k3", "k4", "k48", "k23"}}
    assert keep(after[0]) == keep(arr[0])
    original(after[1:])
    data = encode(proposed)
    assert valid(data) == proposed
    record = {
        "title": TITLE,
        "label": label,
        "backup": str(backup),
        "raw": digest,
        "count": e["k48"],
        "other_levels": 47,
        "save": sha(data),
        "verified": False,
    }
    atomic(data, old)
    try:
        readback = levels.read_bytes()
        assert data == readback and loadxml(valid(readback)) == after
        assert (backup / saves[0].name).read_bytes() == saves[0].read_bytes()
    except BaseException:
        atomic(old, levels.read_bytes())
        assert levels.read_bytes() == old
        raise
    STATE.write_text(json.dumps(record, indent=2))
    with open("checks/layout_builds.jsonl", "a") as f:
        f.write(json.dumps(record) + "\n")
    print(record)


def audit():
    xml = valid(levels.read_bytes())
    arr, exists = previous(xml)
    assert exists and not arr[0].get("k3")
    valid(saves[0].read_bytes())
    print("Both saves readable. 47 prior level names and data identical to backup.")
    print({k: arr[0].get(k) for k in ["k2", "k14", "k15", "k18", "k19", "k45", "k48"]})


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "audit":
        audit()
    elif len(sys.argv) == 3 and sys.argv[1] == "install":
        install(sys.argv[2])
    else:
        raise SystemExit("use audit or install LABEL")
