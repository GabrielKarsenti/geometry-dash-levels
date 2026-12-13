"""Read back the exported GMD. No app calls. Verify both detail settings and the score."""

import base64
import gzip
import hashlib
import json
import math
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from scipy.signal import find_peaks

from audit_motion import MODES, ORBS, SKID, translate
from canvas import OFFSET, SONG, TITLE, T, row
from clearance import Sweep, groups, near
from compose import build
from research import study
from route import SCENES, X
from view_motion import prepare

LOGIC = {899, 901, 1006, 1007, 1346, 2067, 1913, 2899}
SPEED = {201: 311.58, 200: 251.16, 202: 387.42, 203: 468, 1334: 576}
BODY = {146, 742, 144, *MODES, *ORBS, 101, 99, 286, 287, 1829, 3027, *SPEED, 35}


def table(line, sep=","):
    ks = line.split(sep)
    assert len(ks) % 2 == 0 and len(set(ks[::2])) * 2 == len(ks)
    return dict(zip(ks[::2], ks[1::2]))


def fields(line):
    d = {}
    for k, v in table(line).items():
        i = int(k)
        if i == 57:
            assert all(n.isdigit() and 1 <= int(n) <= 9999 for n in v.split("."))
            d[i] = v
        else:
            d[i] = float(v) if "." in v else int(v)
            assert math.isfinite(d[i])
    return d


def decode_file(path):
    xml = ET.fromstring(path.read_bytes())
    assert xml.tag == "d"
    d = {a.text: b.text or b.tag for a, b in zip(xml[::2], xml[1::2])}
    assert all(
        d[k] == v
        for k, v in {"k2": TITLE, "k45": str(SONG), "k13": "t", "k72": "t", "k23": "3"}.items()
    )
    assert all(k not in d for k in ["k14", "k15", "k18", "k19"])
    raw = gzip.decompress(base64.urlsafe_b64decode(d["k4"] + "===")).decode("ascii")
    hdr, *obs, end = raw.split(";")
    assert not end and len(obs) == int(d["k48"])
    header = table(hdr)
    assert float(header["kA13"]) == OFFSET and header["kA4"] == "1" and header["kA2"] == "0"
    assert header["kA9"] == header["kA10"] == header["kA11"] == "0"
    colors = [table(q, "_") for q in header["kS38"].split("|") if q]
    cols = {int(c["6"]) for c in colors}
    assert len(colors) == len(cols)
    assert all(0 <= int(c[k]) <= 255 for c in colors for k in ["1", "2", "3"])
    built = build(None, 0, "release")
    assert list(map(row, built.ob)) == obs
    rows = list(map(fields, obs))
    for q in rows:
        assert q[1] in {*built.shape_id, *LOGIC, *BODY}, q
        assert q[1] != 31 and q[1] != 1
        assert q[2] <= X(168) + 0.001
        if q[1] in BODY or q.get(11):
            assert not q.get(103)
        if q[1] in (144, 146, 742):
            assert 57 in q and built.labels["natural surfaces"] in groups(q) and q.get(135) == 1
        if 21 in q:
            assert q[21] in cols
        assert len(groups(q)) == len(set(groups(q))) <= 10
        if q[1] in (899, 1006):
            assert q[51 if q[1] == 1006 else 23] in cols
        if q[1] in LOGIC:
            assert q[36] == 1 and q[2] > 0
    return built, rows, raw


def bind(p, rows, ld):
    p.ob = obs = [q for q in rows if not ld or not q.get(103)]
    p.events = [(X.beat(q[2]), q[1], q) for q in obs if q[1] in LOGIC and not q.get(11)]
    n = Counter(g for q in obs for g in groups(q))
    for q in obs:
        if q[1] in (901, 1007, 1346, 2067, 3027):
            assert n[q[51]] > 0, (q[1], q[51], ld)
        if q[1] in (1346, 2067):
            assert n[q[71]] == 1, q
        if q[1] == 3027:
            assert n[q[51]] == 1
    assert len([q for q in obs if q[1] in BODY]) == len([q for q in rows if q[1] in BODY])
    if hasattr(p, "tween"):
        delattr(p, "tween")
    prepare(p)
    m, s = p.m, p.sweep
    assert not m.bad and not s.misses and len(s.open) == 22
    assert not any(r[3] < -0.01 for r in s.results)
    assert all(reading is not None for q, reading in p.contact_log)
    assert len(p.contact_log) == 59
    choir = {q[51]: r[1] for q, r in p.contact_log if q[1] == 1006 and q[51] in p.strings}
    assert [choir[q] for q in p.strings] == [0, 1] * 6
    assert len(m.portal) == 44 and len(m.rings) == 34
    # Use the entire symbol on ledges as well as the larger circular envelope.
    for radius, solid in [(12.6, 0.55), (14.85, 0.75), (16, 1)]:
        a = Sweep(m, blade_radius=radius, solid_ratio=solid)
        assert not any(v[3] < -0.01 for v in a.results), sorted(a.results, key=lambda v: v[3])[:3]
    return {
        "objects": len(obs),
        "groups": len(n),
        "pulses_and_lamps": len(p.contact_log),
        "reactive_moves": len(s.open),
        "triggers": len(p.events) + len(p.contact_log) + len(s.open),
    }


def interlocks(p):
    from interlock import audit

    return audit(p)


def portals(p):
    m = p.m
    ordered = sorted([q for q in m.p.ob if q[1] in {*MODES, 99, 101, 286, 287}], key=lambda o: o[2])
    changes = []
    all_portals = []
    for j, (at, l, a, y) in enumerate(m.portal):
        q = ordered[j]
        assert q[1] == a.i and abs(a.x - q[2]) <= 0.001
        i = q[1]
        width = (20.5 if i in {286, 287} else 15.5 if i in {99, 101} else 17) * q.get(128, 1)
        height = (45.5 if i in {286, 287} else 45 if i in {99, 101} else 43) * q.get(129, 1)
        buffer = height - abs(q[3] - y)
        rev = round(at / m.step) - 1
        prev = m.modes[l, rev]
        assert buffer + m.rad[l, rev] >= 0, (at, buffer)
        if i in MODES and MODES[i] != prev:
            changes.append([round(float(at), 4), l + 1, prev, MODES[i]])
        track = near(m, q[2], width + 15)
        other = 1 - l
        if len(m.ys[other, track]) and np.isfinite(m.ys[other, track]).any() and i not in (286, 287):
            assert np.nanmin(np.abs(m.ys[other, track] - q[3]) - height - m.rad[other, track]) > 0, q
        all_portals.append([round(float(at), 4), l + 1, i, round(float(buffer + m.rad[l, rev]), 2)])
    assert len(changes) >= 24
    speeds = []
    for (b, v), o in zip(
        X.changes[1:], sorted([q for q in p.ob if q[1] in SPEED], key=lambda q: q[2]), strict=True
    ):
        assert o[1] == [201, 200, 202, 203, 1334][v] and o[13] == 1
        assert abs(o[2] - 33 - X(b)) < 0.001
        margin = (
            (22 if o[1] == 200 else 28) * o[129] + m.rad[0, round(b / m.step)] - abs(m.at(b) - o[3])
        )
        assert margin > 0
        speeds.append([b, o[1], round(float(margin), 1)])
    plugs = []
    for o in (q for q in p.ob if q[1] == 1829):
        i = near(m, o[2], 23)
        margin = o.get(129, 1) * 15 + 15 - np.min(abs(m.ys[0, i] - o[3]))
        assert margin > 0
        plugs.append([round(X.beat(o[2]), 3), round(float(margin), 1)])
    return {"portals": all_portals, "changes": changes, "speeds": speeds, "dash_end": plugs}


def locks(p):
    m = p.m
    # Reconstruct the choices from the three sets of solid walls, their live triggers,
    # and the target grouped under each physical teleporter.
    paths = []
    for box in m.r.musicboxes:
        lanes = np.array(box.lanes)
        edges = []
        sensors = []
        for k in box.notes:
            warp, exit = m.lifts[k.b]
            source = int(np.argmin(abs(lanes + 20 - warp[3])))
            dest = int(np.argmin(abs(lanes + 17 - exit[3])))
            assert source != dest and abs(exit[2] - warp[2]) < 0.001
            gates = [q for q in m.p.ob if q[1] == 146 and abs(q[2] - k.wall) < 0.001]
            assert len(gates) == 3
            gates.sort(key=lambda q: q[3])
            for h, v in zip(gates, lanes, strict=True):
                assert abs(h[3] - v - 35.5) < 0.001 and h[129] * 30 > 69.5
            ids = [groups(g)[1] for g in gates]
            act = [q for q in m.critical if q[51] in ids]
            assert len(act) == 1
            act = act[0]
            out = ids.index(act[51])
            assert abs(act[3] - lanes[out] - 16) < 0.001
            assert m.sides and abs(warp[3] - lanes[source] - 20) < 0.001
            # Vertical release margin at the very first possible wall encounter.
            reach = X.beat(k.wall - 7.5 - 15)
            at, cmd = p.sweep.open[act[51]]
            margin = float(translate(cmd, at, reach)) + 0.65 - 32
            assert margin > 0, (k.b, margin)
            edges.append((source, dest, out))
            sensors.append([round(k.b, 3), out, round((reach - at) * T * 1000, 1), round(margin, 1)])
        valid = []
        for code in product((0, 1), repeat=len(edges)):
            pos = 0
            for bit, (initial, dest, out) in zip(code, edges):
                if pos != initial:
                    break
                if bit:
                    pos = dest
                if pos != out:
                    break
            else:
                if pos == 0:
                    valid.append("".join("O" if b else "x" for b in code))
        assert valid == [box.phrase], valid
        paths.append(
            {"name": box.name, "passing": len(valid), "tested": 2 ** len(edges), "gate_slack": sensors}
        )
    count = 0
    for d in p.route.doors:
        track = near(m, X(d.front), 24)
        contact = p.sweep.contacts[d.group]
        lane = contact[2]
        assert abs(np.min(np.abs(m.ys[lane, track] - d.base)) - SKID) < 0.01
        assert (d.x - 14 - 5 - contact[4]) > 0
        count += 1
    assert count == 6
    (a,) = [a for a in p.route.blocks if a.kind == "ferry"]
    band = m.b >= 164.34
    pos = m.relx[a.g][band]
    assert np.all(m.ys[0, band] == 75)
    assert np.min(pos - a.l - 15) > 0 and np.min(a.r - pos - 15) > 0
    return {
        "doors": count,
        "chambers": paths,
        "ferry_min": round(float(min(np.min(pos - a.l - 15), np.min(a.r - pos - 15))), 2),
    }


def timing(p):
    m = p.m
    z = np.load("study/energy844658.npz")
    t = z["t"]
    f = z["env"]
    peaks = t[find_peaks(f, distance=18, prominence=f.std() * 0.5)[0]]
    assert abs(float(z["T"]) - T) < 0.00001
    phase = float(z["phase"])
    offsets = np.arange(-0.25, 0.255, 0.005)
    sections = []
    pulses = np.unique([round(b, 3) for b, i, q in p.events if i == 1006])
    song = {"phase_ms": round(phase * 1000, 1)}
    for label, grid in [
        ("pulse", pulses),
        ("press", np.array(sorted(m.taps))),
        ("orb", np.array(sorted(m.ring))),
    ]:
        times = OFFSET + T * grid
        diff = np.array([np.min(abs(peaks - x - offsets[:, None]), axis=1) for x in times])
        song[label] = {
            "n": len(grid),
            "mean_onset_ms": round(float(diff[:, 50].mean() * 1000), 1),
            "control_ms": round(float(diff.mean() * 1000), 1),
            "median_ms": round(float(np.median(diff[:, 50]) * 1000), 1),
            "within_80": int((diff[:, 50] <= 0.080).sum()),
        }
    # Bound drift from the placement of the speed marker. The eye of the gate is
    # 33 u after the downbeat. Test its center, the designed switch and a wider contact.
    clock = []
    for dx in [0, 22, 33, 41]:
        intervals = []
        old = 251.16
        pos = 0
        total = 0
        for k, ((b, _), q) in enumerate(
            zip(X.changes[1:], sorted([q for q in p.ob if q[1] in SPEED], key=lambda o: o[2]))
        ):
            gate = q[2] - dx
            total += (gate - pos) / old
            old = SPEED[q[1]]
            intervals.append(round(1000 * (total + (X(b) - gate) / old - b * T), 1))
            pos = gate
        final = total + (X(168) - pos) / old
        clock.append([dx, round(final, 5), intervals])
    song["marker_scenarios"] = clock
    bounds = [a for a, n in SCENES] + [168]
    for i, ((a, name), e) in enumerate(zip(SCENES, bounds[1:])):
        taps = [(b, d) for b, d in m.r.touches if a <= b < e]
        onsets = [min(abs(peaks - (OFFSET + b * T))) for b, d in taps]
        pu = [b for b in pulses if a - 0.0001 <= b < e - 0.0001]
        accents = [b for b in pu if abs(round(b * 4) - b * 4) < 0.08]
        assert len(accents) >= 2
        modes = {u for u in m.modes[:, (m.b >= a) & (m.b < e)].ravel() if u}
        sections.append(
            {
                "name": name,
                "start": a * T,
                "end": e * T,
                "presses": len(taps),
                "holds": sum(1 for b, d in taps if d != 0.146),
                "modes": sorted(modes),
                "accent_positions": len(accents),
                "onset_ms": round(float(np.mean(onsets) * 1e3), 1),
                "presses_on_16th": sum(1 for b, d in taps if abs(b * 4 - round(b * 4)) < 0.001),
            }
        )
    song["sections"] = sections
    return song


def report(label):
    p, obs, raw = decode_file(Path("build") / (label + ".gmd"))
    result = {"digest": hashlib.sha256(raw.encode()).hexdigest(), "catalog": study(raw)}
    for ld in [False, True]:
        key = "ld" if ld else "hd"
        result[key] = bind(p, obs, ld)
        print(key, result[key])
        modes = portals(p)
        gates = locks(p)
        gates["paired"] = interlocks(p)
        if not ld:
            result["route"] = modes
            result["locks"] = gates
            result["music"] = timing(p)
            trace = p.m.ys.copy()
        else:
            assert np.allclose(trace, p.m.ys, equal_nan=True)
            assert result["locks"] == gates and result["route"] == modes
    print(
        "mode changes",
        len(modes["changes"]),
        "tightest portal",
        min(modes["portals"], key=lambda q: q[3]),
    )
    print(result["locks"])
    print({k: v for k, v in result["music"].items() if k != "sections"})
    Path("checks/" + label + "-audit.json").write_text(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    report(sys.argv[1])
