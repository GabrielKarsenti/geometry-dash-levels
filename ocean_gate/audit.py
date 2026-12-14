"""Validate a read-back level, including low detail and the original physics projection.

Restore the source behind the artwork, then independently validate the split
doors, the added contact lights and every visual trigger. Run the physical
replay on the exported movements including the ten revised ship leaves.
"""

import argparse
import base64
import gzip
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

from canvas import T, num, row
from layout import X
from layout_checkfile import decode
from layout_groups import tags
from layout_rehearsal import run
from layout_safe import validate
from render_plan import ICONS, ORBS, PORTALS, SPEED
from safe import flat, sha, unpack

from . import shoals
from .atelier import APPROVED, COLLISION, SOURCE, TITLE, contents, create, original, shape_size
from .exposure import STOPS
from .sluices import split_flights, verify_flights

ART = {211, 693, 1011, 1888, 3621, 3622, 3624, 3628}
VISUAL = {901, 1007, 1346, 2067}
LIGHT = {899, 1006}
CACHE_SHA = "2e78ea47ef0a36c6cf441195038474fba61d7ebf8673012e12e0858ca7a03341"


def palette(h):
    before, suffix = h.split(",kA13,", 1)
    colors = {}
    for v in before.removeprefix("kS38,").rstrip("|").split("|"):
        a = v.split("_")
        d = dict(zip(a[::2], a[1::2], strict=True))
        i = int(d["6"])
        assert i not in colors
        colors[i] = d
    return colors, suffix


def aligned(o, parts):
    # At the finish, only the coating is stored 150 units left of the wall.
    shift = 150 if any(v[1] == 901 and v.get(28) == 150 for v in parts) else 0
    x, y = o[2] - shift, o[3]
    w, h = shape_size(o)
    for v in parts:
        if v.get(103) or v.get(36) or abs(v[2] - x) > 0.002 or abs(v[3] - y) > 0.002:
            continue
        u, z = shape_size(v)
        if o[1] == 207 and v[1] == 211 and abs(w - u) < 0.08 and abs(z - h) < 0.002:
            return True
        if (
            o[1] == 216
            and v[1] == 3628
            and abs(w - u) < 0.002
            and abs(z - h) < 0.002
            and (v.get(6, 0) - o.get(6, 0)) % 360 == 0
        ):
            return True
    return False


def project_course(p, header, rows):
    source, approved, old_header, old_lines = original()
    assert approved == APPROVED
    colors, suffix = palette(header)
    old_colors, old_suffix = palette(old_header)
    assert suffix == old_suffix
    for j, v in old_colors.items():
        if j not in {1000, 1001, 1009}:
            assert colors[j] == v
    for (rgb, alpha, blend, _), channel in p.ch.items():
        d = colors[channel]
        assert tuple(int(d[str(i)]) for i in [1, 2, 3]) == tuple(bytes.fromhex(rgb))
        assert d["7"] == num(alpha) and d["5"] == str(blend)
    stripped = []
    for j, o in enumerate(rows[: p.start_rows]):
        v = dict(o)
        assert not v.get(103)
        if v[1] in COLLISION or v[1] in PORTALS:
            hidden = p.veil if v[1] in PORTALS else p.conceal
            if v[1] in PORTALS:
                assert v.pop(96) == 1
            assert v.pop(135) == 1 and tags(v)[-1] == hidden
            gs = tags(v)[:-1]
            if gs:
                v[57] = ".".join(map(str, gs))
            else:
                v.pop(57)
        stripped.append(v)
    assert len(stripped) == len(p.cuts.lookup)
    p.jaw_checks = verify_flights(stripped, p.prior_flights)
    baseline = [p.prior_flights.get(j, q) for j, q in enumerate(stripped)]
    p.physical_delta = shoals.validate(list(map(decode, old_lines)), baseline, p.volley)
    approved_bytes = (old_header + ";" + ";".join(old_lines) + ";").encode()
    assert sha(approved_bytes) == APPROVED and approved_bytes == unpack(source["k4"].encode()).encode()
    return (old_header + ";" + ";".join(map(row, stripped)) + ";").encode()


def replay(label, restored):
    # The established simulator checks the original layout name and count. Give
    # it the independently reconstructed physical data, with the same click
    # file and the existing guard fixture. Nothing here sends key events.
    alias = label + "Projected"
    base = Path(f"build/{SOURCE}")
    gmd = base.with_suffix(".gmd").read_bytes()
    e = flat(ET.fromstring(gmd))
    k4 = base64.urlsafe_b64encode(gzip.compress(restored, mtime=0, compresslevel=6))
    physical = gmd.replace(e["k4"].encode(), k4, 1)
    assert unpack(flat(ET.fromstring(physical))["k4"].encode()).encode() == restored
    guard = Path(str(base) + "Check.gmd").read_bytes()
    old_guard = flat(ET.fromstring(guard))["k4"].encode()
    old_data = unpack(e["k4"].encode()).encode()
    guard_level = unpack(old_guard).encode()
    assert guard_level.startswith(old_data)
    guard = guard.replace(
        old_guard,
        base64.urlsafe_b64encode(
            gzip.compress(restored + guard_level[len(old_data) :], mtime=0, compresslevel=6)
        ),
        1,
    )

    def recount(data):
        level = flat(ET.fromstring(data))
        n = unpack(level["k4"].encode()).count(";") - 1
        prev = f"<k>k48</k><i>{level['k48']}</i>".encode()
        assert data.count(prev) == 1 and n == int(level["k48"]) - len(shoals.plan().dropped)
        return data.replace(prev, f"<k>k48</k><i>{n}</i>".encode())

    physical, guard = recount(physical), recount(guard)
    for suffix, data in [
        (".gmd", physical),
        ("Check.gmd", guard),
        (".clicks", base.with_suffix(".clicks").read_bytes()),
    ]:
        dst = Path(f"build/{alias}{suffix}")
        if dst.exists():
            assert dst.read_bytes() == data
        else:
            dst.write_bytes(data)
    assert run(alias, full=True, prepare_rows=split_flights, prepare_geometry=shoals.apply)
    record = json.loads(Path(f"checks/{alias}-rehearsal.json").read_text())
    assert record["ready"] and record["cleared"] == record["fresh_runs"] == 106
    assert record["deliberate_misses"] == record["controls_hit"]
    assert record["input"]["course"] == sha(restored)
    return record


def inspect(label, simulate=False):
    assert __debug__ and re.fullmatch(r"Sunset[A-Za-z0-9_-]+", label)
    path = Path(f"build/{label}.gmd")
    entry, digest, hdr, lines = contents(path)
    assert validate(entry, TITLE) == digest and entry.get("k72") == "t"
    assert all(k not in entry for k in ("k3", "k14", "k15", "k1"))
    assert sha((Path.home() / "Library/Caches/844658.mp3").read_bytes()) == CACHE_SHA
    p = create()
    assert lines == [row(o) for o in p.ob]
    rows = [decode(s) for s in lines]
    restored = project_course(p, hdr, rows)
    before, after = rows[: p.start_rows], rows[p.start_rows :]
    assert max(o[2] for o in rows) == p.finish_x
    assert max(o[2] for o in rows[: p.cut_index]) == max(o[2] for o in before) == p.end_x
    from . import dissolve, refraction, watercheck
    from .aftercheck import verify_cut

    coda = verify_cut(p, rows)
    assert all(math.isfinite(v) for o in rows for k, v in o.items() if k != 57)
    assert not any(o[1] in (31, 1933) for o in rows)
    assert {o[1] for o in after} == ART | VISUAL | LIGHT | {1913, 1916, 33, 1612, 3600, 2904, 2905}
    # Only the second scroll can receive two additional display transforms.
    # Check every member, including the approved O and X strokes, is decorative.
    banner = p.labels["Daybreak memory"]
    assert all(o[1] in ART and o.get(20) == 37 for o in rows if banner in tags(o))
    assert Counter(o[1] for o in after if o[1] in VISUAL and o[51] == banner) == {901: 1, 2067: 1}
    assert [o[371] for o in after if o[1] == 1913] == [0.678, 0.82]
    anchors = {o[51] for o in before if o[1] in (901, 1007)}
    channels, pulses = set(), []
    movers = defaultdict(list)
    wires = {s.channel for s in p.sockets.values()}
    spawners = {o[51] for o in before if o[1] == 3604}
    assert len(wires) == 99
    assert {o[51] for o in after if o[1] == 1006 and o[51] in wires} == wires
    assert sum(o[1] == 1006 and o[51] in wires for o in after) == len(wires)
    sockets = {(s.move, s.channel) for s in p.sockets.values()}
    for index, o in enumerate(after, p.start_rows):
        v = o[1]
        assert len(tags(o)) == len(set(tags(o))) <= 10 and all(0 < g <= p.ng for g in tags(o))
        if v in ART:
            assert set(o) <= {1, 2, 3, 4, 5, 6, 20, 21, 24, 25, 57, 64, 67, 96, 103, 121, 128, 129}
            assert o[128] > 0 and o[129] > 0 and 1 <= o[21] <= len(p.ch)
            assert not any(g <= p.original_groups and g not in anchors for g in tags(o))
            assert p.conceal not in tags(o) and p.veil not in tags(o)
            channels.add(o[21])
        else:
            assert o[36] and o[2] >= 1
            if index in p.boss_reactions:
                from .duelcheck import catch

                catch(p, rows, index)
            elif index in p.responses or index in p.wet_leaves:
                m = p.responses.get(index, p.wet_leaves.get(index))
                source = before[m]
                assert source[1] == 901
                if index in p.responses:
                    assert v == 1006 and (m, o[51]) in sockets
                else:
                    well = next(key for key, val in p.sockets.items() if val.move == m)
                    assert p.sockets[well].kind in ("key", "touch")
                    assert v == 1007 and o[51] == p.seats[well].paint
                    assert o[35] == 0.875 and abs(o[10] - source[10] * 1.34) < 0.0002
                    assert set(o) <= {1, 2, 3, 10, 11, 20, 35, 36, 51, 57, 62, 128, 129}
                    assert all(o[51] not in tags(q) for q in before)
                assert o[2] == source[2] and not o.get(52)
                if source.get(62):
                    assert o[62] == 1 and o[57] == source[57] and not o.get(11)
                    assert len(tags(o)) == 1 and tags(o)[0] in spawners
                else:
                    assert o[11] == source[11] == 1 and not o.get(62) and not tags(o)
                    for k in (3, 128, 129):
                        assert o[k] == source[k]
            else:
                assert not o.get(11) and not o.get(62)
            if v in (2904, 2905):
                assert index < p.cut_index
                continue
            if v in (33, 1612, 3600):
                assert index >= p.cut_index
                continue
            if v == 1916:
                assert index < p.cut_index and o[28] == 0 and o[155] == 1 and not tags(o)
                assert set(o) == {1, 2, 3, 10, 20, 28, 29, 30, 36, 85, 155}
            elif v == 1913:
                assert set(o) <= {1, 2, 3, 10, 20, 30, 36, 85, 371}
            elif v in VISUAL:
                assert p.original_groups < o[51] <= p.ng or o[51] == banner
                if 71 in o:
                    assert p.original_groups < o[71] <= p.ng
                movers[o[51]].append(o)
            else:
                key = o[51] if v == 1006 else o[23]
                assert 18 < key <= len(p.ch)
                if v == 1006:
                    assert not o.get(52)
                    if o[51] not in wires:
                        pulses.append(X.beat(o[2]))
    assert all(o[51 if o[1] == 1006 else 23] in channels for o in after if o[1] in LIGHT)
    assert (
        all(o[1] == 1007 and o[35] == 0 and o[2] == 1 for o in movers[p.conceal])
        and len(movers[p.conceal]) == 1
    )
    assert set(p.skin_bindings) == {k for k, q in enumerate(before) if q[1] in COLLISION}
    assert set(p.orb_bindings) == {
        k for k, q in enumerate(before) if q[1] in ICONS or q.get(20) == 3 and q[1] in (3624, 3628)
    }
    from .sightlines import check_tooth, edge_layers

    edge_stats = edge_layers(p, rows)
    point_gaps = defaultdict(list)
    assert set(p.temper) == {k for k, v in enumerate(before) if v[1] == 1707}
    for k, (lo, hi) in (p.skin_bindings | p.orb_bindings).items():
        o = before[k]
        needed = set(p.companions(o))
        parts = rows[lo:hi]
        if k in p.guards or k in p.falls:
            assert lo == hi and o[1] == (216 if k in p.guards else 1707)
            assert o[135] == 1 and p.conceal in tags(o)
            continue
        assert any(q[1] in ART and not q.get(103) for q in parts)
        assert all(needed.issubset(tags(q)) for q in parts if q[1] in ART)
        if o[1] == 1707:
            cut = p.temper[k]
            point_gaps[cut.design].append(check_tooth(k, o, parts, cut))
        elif o[1] in COLLISION:
            assert aligned(o, parts), (k, o)
    assert len(movers[p.veil]) == 1
    veil = movers[p.veil][0]
    assert veil[1] == 1007 and veil[2] == 1 and veil[35] == 0
    assert set(p.thresholds) == {k for k, o in enumerate(before) if o[1] in PORTALS}
    assert len(p.thresholds) == 52
    assert len(p.narrow) == 1
    for k, (lo, hi, at, i) in p.thresholds.items():
        q = before[k]
        assert i == q[1] and tags(q) == (p.veil,)
        assert p.orb_bindings[k] == (lo, hi)
        assert abs(at - p.entries[i, q[2]]) < 0.0001
        # Both detail modes retain the original centers and heights.
        # The four-speed setting narrows only the gilded illustration.
        tight = i == 12 and any(q1[1] == 1334 and 0 < q1[2] - q[2] < 45 for q1 in before)
        assert tight == (k in p.narrow)
        f = 0.66 if tight else 1
        parts = [
            o
            for o in rows[lo:hi]
            if o[1] == 3621 and not o.get(103) and abs(o[2] - q[2]) < 0.001 and abs(o[3] - q[3]) < 0.001
        ]
        for dw, dh in [(0, 0), (4.65, 6)]:
            assert any(
                abs(shape_size(o)[0] - (37.90 * q.get(128, 1) - dw) * f) < 0.002
                and abs(shape_size(o)[1] - (90 * q.get(129, 1) - dh)) < 0.002
                for o in parts
            ), (k, q)
        tm, approach, halo, wake, axis, life = p.ripples[k]
        assert tm == at and 0.3 < life <= 0.94
        assert Counter(r[1] for r in rows[lo:hi] if r.get(36)) == {901: 5, 1007: 9, 2067: 1}
        for g in (approach, halo, wake):
            effects = [o for o in movers[g] if o[1] == 1007]
            assert len(effects) == 3 and effects[0][35] == effects[-1][35] == 0
            assert effects[1][35] >= 0.90
            assert effects[0][2] < effects[1][2] < q[2] and effects[2][2] > effects[1][2]
            assert any(g in tags(r) and not r.get(103) for r in rows[lo:hi])
        (pulse,) = [r for r in movers[halo] if r[1] == 2067]
        assert pulse[71] == axis and pulse[150] == pulse[151] == 1.58
        (origin,) = [r for r in rows[lo:hi] if axis in tags(r)]
        assert origin[2] == q[2] and origin[3] == q[3]
        (drift,) = [r for r in movers[wake] if r[1] == 901]
        assert drift[28] < 0 and abs(X.beat(drift[2]) - (tm + 0.006)) < 0.0001
    assert set(p.speed_wakes) == {j for j, o in enumerate(before) if o[1] in SPEED}
    for lo, hi, at, g, upper, lower in p.speed_wakes.values():
        assert Counter(r[1] for r in rows[lo:hi] if r.get(36)) == {901: 2, 1007: 3}
        assert [a[35] for a in movers[g]] == [0, 0.78, 0]
        assert all(len(movers[v]) == 1 and movers[v][0][28] < 0 for v in (upper, lower))
        assert movers[upper][0][29] == -movers[lower][0][29]
    details = {}
    for setting, low in (("full", False), ("low", True)):
        active = [q for q in rows if not (low and q.get(103))]
        members = Counter(g for q in active for g in tags(q))
        for q in active:
            if q[1] in VISUAL:
                assert members[q[51]] > 0
            if 71 in q:
                assert members[q[71]] == 1
        assert all(members[g] > 0 for g in range(1, p.original_groups + 1))
        assert members[p.conceal] == len(p.skin_bindings)
        assert members[p.veil] == len(p.thresholds)
        details[setting] = {
            "objects": len(active),
            "groups": len(members),
            "movement_axes": len({q[71] for q in active if 71 in q}),
        }
    report = {
        "name": TITLE,
        "build": label,
        "file_sha256": sha(path.read_bytes()),
        "level_sha256": digest,
        "approved_projection": APPROVED,
        "revised_projection": sha(restored),
        "flight_approaches": p.jaw_checks,
        "gate_types": dict(p.gate_types),
        "door_leaves": len(p.sockets),
        "contact_lights": len(p.responses),
        "approved_rows": 2233,
        "course_rows": p.start_rows,
        "physical_edits": p.physical_delta,
        "platform_coverage": p.cuts.brief,
        "original_groups": p.original_groups,
        "gate_x": p.end_x,
        "last_x": p.finish_x,
        "ending": coda,
        "flow": dissolve.inspect(p),
        "pressure_waves": refraction.inspect(p, rows),
        "abutments": watercheck.seats(p, rows),
        "inhabitants": dict(Counter(p.inhabitants.values())),
        "reef_designs": dict(Counter(p.forests.values())),
        "song_id": entry["k45"],
        "cache_sha256": CACHE_SHA,
        "song_offset": 22.5,
        "bpm": 60 / T,
        "physical_surfaces": len(p.skin_bindings),
        "collider_skins": sum(lo < hi for lo, hi in p.skin_bindings.values()),
        "outer_falls": len(p.falls) + len(p.guards),
        "interactive_fittings": len(p.orb_bindings),
        "coral": len(p.temper),
        "sun_flowers": 0,
        "pointed_hazards": {
            name: {"count": len(gaps), "minimum_clearance": round(min(gaps), 4)}
            for name, gaps in point_gaps.items()
        },
        "open_edges": edge_stats,
        "eighth_note_accents": dict(Counter(k for _, k, _ in p.accents)),
        "jump_cues": sum(o[1] in (3624, 3628) and o.get(20) == 3 for o in before),
        "orbs": sum(o[1] in ORBS and o[1] != 3027 for o in before),
        "code_orbs": sum(o[1] == 3027 for o in before),
        "portals": sum(o[1] in PORTALS for o in before),
        "portal_ripples": len(p.ripples),
        "slimmer_cube_portals": len(p.narrow),
        "speed_wakes": len(p.speed_wakes),
        "portal_emblems": dict(Counter(o[1] for o in before if o[1] in PORTALS)),
        "speeds": sum(o[1] in SPEED for o in before),
        "modes": details,
        "color_channels": len(p.ch),
        "lighting_stops": len(STOPS),
        "appended_visual_triggers": dict(
            Counter(o[1] for o in after if o[1] in VISUAL | LIGHT | {1913, 1916})
        ),
        "max_pulse_roundtrip_ms": max(abs(round(t * 2) / 2 - t) for t in pulses) * T * 1000,
        "game_opened_for_test": False,
    }
    print(json.dumps(report, indent=1), flush=True)
    if simulate:
        report["physics"] = replay(label, restored)
    dest = Path(f"checks/{label}-art.json")
    if simulate or not dest.exists():
        dest.write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("--replay", action="store_true")
    flags = ap.parse_args()
    inspect(flags.label, flags.replay)
