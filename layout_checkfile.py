"""Read the actual exported course back and test it at both detail settings."""

import json
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from canvas import row
from layout import X, make
from layout_direct import normalize
from layout_groups import compact, diagnostic_rows, targets
from layout_motion import Motion
from layout_safe import validate
from layout_sweep import Sweep, groups
from safe import flat, unpack
from score_cuts import END

EVENTS = {901, 899, 1006, 1007, 1049, 1346, 1913, 2899, 3604}


def decode(s):
    fields = s.split(",")
    assert len(fields) % 2 == 0
    o = {}
    for name, val in zip(fields[::2], fields[1::2]):
        k = int(name)
        assert k not in o
        o[k] = val if k == 57 else float(val) if "." in val else int(val)
    return o


def inspect(label):
    p, r = make()
    baseline = Sweep(Motion().run())
    removed = p.prepared
    xml = flat(ET.fromstring(Path(f"build/{label}.gmd").read_bytes()))
    digest = validate(xml)
    assert not xml.get("k3") and xml.get("k72") == "t"
    raw = unpack(xml["k4"].encode())
    _hdr, *encoded, final = raw.split(";")
    packed = compact(p)
    assert not final and encoded == [row(q) for q in packed.ob]
    rows = [decode(s) for s in encoded]
    assert all(q[1] not in (1, 31, 1933) for q in rows)
    assert not any(q[1] in (660, 673, 693) for q in rows)
    assert all(q.get(10, 1) > 0 for q in rows if q[1] == 901)
    check = flat(ET.fromstring(Path(f"build/{label}Check.gmd").read_bytes()))
    validate(check)
    test = unpack(check["k4"].encode())
    assert test.startswith(raw)
    added = [decode(s) for s in test[len(raw) :].split(";") if s]
    assert len(added) == 17 and all(X.beat(o[2]) > END + 2.99 for o in added)
    diagnostic = diagnostic_rows(p, rows)
    out = {
        "label": label,
        "active_groups": packed.ng,
        "pruned_groups": p.ng - packed.ng,
        "resolved_triggers": len(targets(rows)),
        "raw": digest,
        "prepared_assemblies": removed,
        "objects": len(rows),
        "presses": len(r.touches),
        "timeline_triggers": len(p.events),
    }
    for detail in ("standard", "lower"):
        obs = [q for q in rows if detail == "standard" or not q.get(103)]
        assert all(q[1] in (211, 3621, 3624, 3628, 1346) for q in rows if q.get(103))
        n = Counter(g for q in obs for g in groups(q))
        for q in obs:
            if q[1] in (901, 1007, 1346, 3027, 1049, 1812, 3604):
                assert n[q[51]] > 0, (q[1], q[51])
            if q[1] == 1346:
                assert n[q[71]] == 1
            if q[1] == 3027:
                assert n[q[51]] == 1
            assert q[1] not in (144, 146, 673, 742)
        p.ob = normalize(p, [q for q in diagnostic if detail == "standard" or not q.get(103)])
        p.events = [
            (X.beat(q[2]), q[1], q) for q in p.ob if q[1] in EVENTS and not q.get(11) and not q.get(62)
        ]
        m = Motion(p, r).run()
        s = Sweep(m)
        assert not m.bad and not s.misses and len(s.open) == len(baseline.open), (m.bad, s.misses)
        assert len(s.open) == len(m.critical) + len(r.valves)
        assert all(abs(s.open[g][0] - beat) < 0.015 for g, beat in r.valves.items())
        changes = [
            (k, v[3], s.evidence.get(k, [0, 0, 0, 999])[3])
            for k, v in baseline.evidence.items()
            if k not in s.evidence or abs(s.evidence[k][3] - v[3]) > 0.05
        ]
        assert not changes, changes[:5]
        collisions = [v for v in s.results if v[3] < -0.05]
        assert not collisions, collisions[:5]
        out[detail] = {
            "objects": len(obs),
            "contacts": len(s.open),
            "nearby": len(s.results),
            "collisions": len(collisions),
            "fired": len(m.rings),
            "portals": len(m.portal),
            "memory_switches": len(m.codes_hit),
        }
    Path(f"checks/{label}-readback.json").write_text(json.dumps(out, indent=2))
    print(out)


if __name__ == "__main__":
    inspect(sys.argv[1])
