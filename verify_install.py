"""Read-only release check. Compare the encrypted documents against the final pre-write pair."""

import json
from pathlib import Path
from xml.etree import ElementTree as ET

import safe


def check(label):
    record = json.loads(safe.state.read_text())
    assert record["label"] == label
    folder = Path(record["backup"])
    sums = json.loads((folder / "readback.json").read_text())
    for path in safe.saves:
        prev = (folder / path.name).read_bytes()
        assert safe.sha(prev) == sums[path.name]
        safe.valid(prev)
    assert safe.saves[0].read_bytes() == (folder / safe.saves[0].name).read_bytes()
    pre = safe.valid((folder / safe.levels.name).read_bytes())
    now = safe.levels.read_bytes()
    assert safe.sha(now) == record["encrypted"]
    post, current = safe.known(now)
    before, after = safe.loadxml(pre), safe.loadxml(post)
    assert len(before) == len(after) == 47
    assert before[1:] == after[1:]
    assert pre[pre.index(b"<k>k_1</k>") :] == post[post.index(b"<k>k_1</k>") :]
    assert sum(e.get("k2") == safe.NAME for e in after) == 1
    existing = [v for v in before[0].keys() | after[0].keys() if before[0].get(v) != after[0].get(v)]
    assert set(existing) <= {"k4", "k48", "k23"}
    gmd = Path(f"build/{label}.gmd").read_bytes()
    independent = safe.flat(ET.fromstring(gmd))
    for k in ["k2", "k3", "k4", "k23", "k45", "k48", "k72"]:
        assert independent[k] == current[k]
    for k in ["k14", "k15"]:
        assert current.get(k) != "t"
    raw = safe.unpack(current["k4"].encode())
    proof = json.loads(Path(f"checks/{label}-audit.json").read_text())
    assert safe.sha(raw.encode()) == proof["digest"]
    assert int(current["k48"]) == proof["hd"]["objects"] == raw.count(";") - 1
    assert int(current["k45"]) == 844658
    assert int(current["k23"]) == 3
    assert current["k72"] == "t"
    receipt = {
        "slot": 1,
        "name": current["k2"],
        "objects": int(current["k48"]),
        "song": int(current["k45"]),
        "lowDetail": True,
        "published": False,
        "verified": False,
        "unchanged_levels": len(after) - 1,
        "other_level_records_byte_identical": True,
        "manager_unchanged": True,
        "backup": folder.name,
        "backup_pair_decoded": True,
        "changed_entry_fields": sorted(existing),
        "raw_sha256": proof["digest"],
        "gmd_sha256": safe.sha(gmd),
    }
    Path("checks/release-receipt.json").write_text(json.dumps(receipt, indent=2))
    print(receipt)


if __name__ == "__main__":
    check("TideglassFINAL")
