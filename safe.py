"""Local transactional installer for this project's sole game entry."""

import base64
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from sources.last_read import decode, encode, gd, levels, unpack

root = Path(__file__).resolve().parent
os.chdir(root)
base = Path(Path("vault/first.txt").read_text().strip())
state = Path("checks/current.json")
NAME = "Tideglass"
MUSIC = "844658"
index = re.compile(rb"<k>k_(\d+)</k>")
saves = [gd / "CCGameManager.dat", levels]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def closed():
    res = subprocess.run(["pgrep", "-ix", "Geometry Dash"], check=False, capture_output=True)
    if res.returncode != 1:
        raise RuntimeError("Save locked while game is running")


def valid(data):
    xml = decode(data)
    assert encode(xml) == data and ET.fromstring(xml).tag == "plist"
    return xml


def flat(node):
    assert len(node) % 2 == 0
    return {k.text: (v.tag if v.tag in ("t", "f") else v.text) for k, v in zip(node[::2], node[1::2])}


def loadxml(xml):
    outer = ET.fromstring(xml)[0]
    assert outer[0].text == "LLM_01"
    arr = outer[1]
    assert arr[0].text == "_isArr"
    entries = [flat(q) for q in arr[3::2]]
    assert [e.text for e in arr[2::2]] == [f"k_{i}" for i in range(len(entries))]
    return entries


def known(data):
    xml = valid(data)
    arr = loadxml(xml)
    original = loadxml(decode((base / levels.name).read_bytes()))
    assert len(original) == 46 and all(e.get("k2") != NAME for e in original)
    position = [i for i, e in enumerate(arr) if e.get("k2") == NAME]
    assert position == [0] or (not position and not state.exists())
    other = arr[1:] if position else arr
    assert len(other) == len(original)
    for i, (a, b) in enumerate(zip(other, original)):
        assert a.get("k2") == b.get("k2") and a.get("k4") == b.get("k4"), ("External level change", i)
    old = None
    if position:
        old = arr[0]
        assert old.get("k14") != "t" and old.get("k15") != "t"
        assert old["k45"] == MUSIC and old["k13"] == "t"
        digest = sha(unpack(old["k4"].encode()).encode())
        if state.exists():
            assert digest == json.loads(state.read_text())["raw"], (
                "Unrecognized revision. Inspect.",
                digest,
            )
    return xml, old


def snapshot(label):
    path = Path("vault") / (datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ_") + label)
    path.mkdir(mode=0o700)
    sums = {}
    for s in saves:
        dest = path / s.name
        try:
            subprocess.run(["/bin/cp", "-cp", str(s), str(dest)], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            shutil.copy2(s, dest)
        data = dest.read_bytes()
        assert data == s.read_bytes()
        valid(data)
        sums[s.name] = sha(data)
    (path / "readback.json").write_text(json.dumps(sums, indent=2))
    return path


def atomic(data, expected):
    with tempfile.NamedTemporaryFile(dir=levels.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    p = Path(f.name)
    try:
        shutil.copymode(levels, p)
        assert p.read_bytes() == data and levels.read_bytes() == expected
        closed()
        os.replace(p, levels)
    finally:
        p.unlink(missing_ok=True)


def install(label):
    assert __debug__ and re.fullmatch(r"[a-zA-Z0-9_-]+", label)
    candidate = Path(f"build/{label}.gmd").read_bytes()
    entry = flat(ET.fromstring(candidate))
    assert entry["k2"] == NAME and entry["k45"] == MUSIC and entry["k13"] == "t"
    assert "k14" not in entry and "k15" not in entry
    raw = unpack(entry["k4"].encode())
    assert raw.startswith("kS38,") and raw.count(";") == int(entry["k48"]) + 1
    assert (
        sha((Path.home() / "Library/Caches/844658.mp3").read_bytes())
        == "2e78ea47ef0a36c6cf441195038474fba61d7ebf8673012e12e0858ca7a03341"
    )
    assert gzip.decompress(base64.urlsafe_b64decode(entry["k4"] + "===")).decode() == raw
    closed()
    data = levels.read_bytes()
    xml, old = known(data)
    idx = list(index.finditer(xml))
    assert [int(m[1]) for m in idx] == list(range(46 + bool(old)))
    prefix = xml[: idx[0].start()]
    if old:
        # Keep game-generated IDs, editor state and play statistics intact.
        assert old["k3"] == entry["k3"] and old.get("k72") == entry.get("k72")
        chunk = xml[idx[0].end() : idx[1].start()]
        for key, tag in [("k4", "s"), ("k48", "i"), ("k23", "i")]:
            v = f"<k>{key}</k><{tag}>{entry[key]}</{tag}>".encode()
            sep = rb"<k>" + key.encode() + rb"</k><.>[^<]*</.>"
            if re.search(sep, chunk):
                chunk = re.sub(sep, lambda _, v=v: v, chunk, count=1)
            else:
                chunk = chunk[:-4] + v + b"</d>"
        tail = xml[idx[1].start() :]
    else:
        chunk = candidate
        tail = index.sub(lambda q: b"<k>k_%d</k>" % (int(q[1]) + 1), xml[idx[0].start() :])
        assert index.sub(lambda q: b"<k>k_%d</k>" % (int(q[1]) - 1), tail) == xml[idx[0].start() :]
    new = prefix + b"<k>k_0</k>" + chunk + tail
    result = loadxml(new)
    assert len(result) == 47 and result[1:] == loadxml(xml)[int(bool(old)) :]
    assert result[0]["k4"] == entry["k4"]
    enc = encode(new)
    assert valid(enc) == new
    backup = snapshot(label)
    assert (backup / levels.name).read_bytes() == data
    record = {
        "label": label,
        "raw": sha(raw.encode()),
        "backup": str(backup),
        "count": int(entry["k48"]),
        "encrypted": sha(enc),
        "other_entries": len(result[1:]),
        "verified": False,
    }
    atomic(enc, data)
    try:
        check = levels.read_bytes()
        assert check == enc and valid(check) == new and loadxml(decode(check)) == result
    except BaseException:
        atomic((backup / levels.name).read_bytes(), levels.read_bytes())
        assert levels.read_bytes() == data
        raise
    state.write_text(json.dumps(record, indent=2))
    with open("checks/installs.jsonl", "a") as f:
        f.write(json.dumps(record) + "\n")
    print("Verified", record)


def audit():
    xml, old = known(levels.read_bytes())
    valid(saves[0].read_bytes())
    print("46 original entries, k2 and k4 unchanged. Both plists round-trip.", len(xml))
    if old:
        print(
            {
                k: old.get(k)
                for k in ["k2", "k14", "k15", "k18", "k19", "k23", "k45", "k48", "k72", "k73"]
            },
            sha(unpack(old["k4"].encode()).encode())[:24],
        )


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "audit":
        audit()
    elif len(sys.argv) == 3 and sys.argv[1] == "install":
        install(sys.argv[2])
    else:
        raise SystemExit("safe.py audit or safe.py install LABEL")
