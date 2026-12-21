"""Validate a read-back level, including low detail and the original physics projection.

Restore the source behind the artwork, then independently validate the split
doors, the added contact lights and every visual trigger. Run the physical
replay against the same export as the eleven sunset passages.
"""

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from canvas import T, num, row
from layout import X
from layout_checkfile import decode
from layout_groups import tags
from layout_safe import validate
from render_plan import ICONS, ORBS, PORTALS, SPEED
from safe import sha, unpack

from .atelier import APPROVED, COLLISION, TITLE, contents, create, original, shape_size
from .exposure import STOPS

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
    _, approved, old_header, _ = original()
    assert approved == APPROVED
    colors, suffix = palette(header)
    old_colors, old_suffix = palette(old_header)
    assert suffix == old_suffix + f",kA36,{p.labels['floating spawn']}"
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
        if j in p.arcs:
            assert tags(v)[-1] == p.arcs[j] and p.arcs[j] in p.foreground
            if len(tags(v)) == 1:
                v.pop(57)
            else:
                v[57] = ".".join(map(str, tags(v)[:-1]))
        portal = v[1] in PORTALS or v[1] in SPEED or v[1] == 747
        if v[1] in COLLISION or portal:
            hidden = p.veil if portal else p.conceal
            if portal:
                assert v.pop(96) == 1
            assert v.pop(135) == 1 and tags(v)[-1] == hidden
            gs = tags(v)[:-1]
            if gs:
                v[57] = ".".join(map(str, gs))
            else:
                v.pop(57)
        stripped.append(v)
    from . import surgecheck
    from .atelier import FOLDER

    name = FOLDER.parent.name + "Projected"
    projection, _, actual_header, actual_lines = contents(Path("build", name + ".gmd"))
    assert actual_header.split(",kA13,")[-1] == suffix
    assert list(map(row, stripped)) == actual_lines
    from .check_riptides import measure

    from .waterline_check import verify_edits

    p.edits = verify_edits(actual_lines)
    p.physical_delta = measure(p, rows, actual_lines)
    p.jaw_checks = surgecheck.locks(p, rows)
    return unpack(projection["k4"].encode()).encode()


def replay(label, restored):
    alias = label + "Projected"
    record = json.loads(Path(f"checks/{alias}-rehearsal.json").read_text())
    assert record["ready"] and record["cleared"] == record["fresh_runs"] == 106
    assert record["deliberate_misses"] == record["controls_hit"]
    assert record["input"]["course"] == sha(restored)
    return record


def live_runs(label, digest):
    """Check actual test evidence. A planned stop is never verification."""
    trials = Path(__file__).resolve().parents[2] / "Breakwater" / "Trials"
    reference = trials.parents[1] / "Undercurrent" / "Trials"
    runs = []
    for record in sorted(trials.glob("t*/result.json")):
        meta = json.loads(record.read_text())
        if meta.get("raw") != digest or meta.get("source") != label:
            continue
        folder = record.parent
        inputs = (folder / "events.txt").read_text()
        assert (folder / "before.png").is_file()
        assert inputs.count(" down\n") == meta["presses"]
        completed = False
        score = folder / "score.png"
        if score.is_file() and meta["status"] == "outro reached":
            # The HUD stops polling after the final input. Confirm the
            # completion banner against a reviewed screenshot on this Mac.
            import numpy as np
            from PIL import Image

            def banner(path):
                with Image.open(path) as im:
                    assert im.width == 813 and 540 <= im.height <= 542
                    return np.asarray(im.convert("RGB").crop((161, 121, 657, 167))).astype(float)

            completed = bool((abs(banner(score) - banner(reference / "t067" / "score.png"))).mean() < 18)

            # If the ending resumes after a pause, the large completion
            # banner can be captured before the summary panel opens.
            # Require the banner shape AND a full HUD bar in the same frame.
            if not completed and (folder / "end.png").is_file():

                def lettering(im, box):
                    rgb = np.asarray(im.convert("RGB").crop(box), dtype=float)
                    red, green, blue = rgb.transpose(2, 0, 1)
                    mark = (green > 130) & (green - blue > 75) & (green > red * 0.95)
                    y = np.flatnonzero(mark.sum(1) > 10)
                    x = np.flatnonzero(mark.sum(0) > 6)
                    if not x.size or not y.size:
                        return np.zeros((45, 500), bool)
                    tight = mark[y[0] : y[-1] + 1, x[0] : x[-1] + 1]
                    glyphs = Image.fromarray(tight.astype("uint8") * 255)
                    return np.asarray(glyphs.resize((500, 45))) > 128

                with Image.open(reference / "t067" / "score.png") as ref:
                    gold = lettering(ref, (161, 116, 657, 181))
                with Image.open(folder / "end.png") as end:
                    assert end.width == 813 and 540 <= end.height <= 542
                    final = lettering(end, (55, 181, 760, 260))
                    rv, gv, bv = np.asarray(
                        end.convert("RGB").crop((240, 17, 573, 50)), dtype=float
                    ).transpose(2, 0, 1)
                    filled = bool(np.all(((rv > 190) & (gv < 61) & (bv < 62)).sum(axis=0) >= 2))
                overlap = (gold & final).sum() / max(1, (gold | final).sum())
                if filled and overlap >= 0.85:
                    completed = True
                    score = folder / "end.png"
        through = (
            meta["base"] == 0
            and meta["stop"] == 190.36
            and meta["peak"] >= 290
            and meta["presses"] == 183
            and inputs.count(" up\n") == 183
            and (
                meta["status"] == "planned stop"
                and " esc" in inputs
                or completed
                and "Inputs 369 of 369" in inputs
                and " esc" not in inputs
            )
            and "reset detected" not in inputs
        )
        runs.append(
            {
                "trial": folder.name,
                "status": meta["status"],
                "presses": meta["presses"],
                "peak": meta["peak"],
                "through_last_input": through,
                "completed_from_zero": through and completed,
                "finish_path": score.name if completed else None,
                "finish_frame": sha(score.read_bytes()) if completed else None,
                "events_sha256": sha(inputs.encode()),
                "plan_sha256": sha((folder / "input.plan").read_bytes()),
            }
        )
    return runs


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
    before = [{1: 0, 2: 0, 3: 0} for _ in p.builtins]
    for i, k in enumerate(p.slots):
        before[k] = rows[i] if i not in p.arcs else p.builtins[k]
    from .footing import for_paint

    before = for_paint(p, before)
    after = rows[p.start_rows :]
    assert max(o[2] for o in rows) == p.finish_x
    assert max(o[2] for o in rows[: p.cut_index]) == max(o[2] for o in before) == p.end_x
    from . import dissolve, refraction
    from .aftercheck import verify_cut

    coda = verify_cut(p, rows)
    assert all(math.isfinite(v) for o in rows for k, v in o.items() if k != 57)
    assert not any(o[1] in (31, 1933) for o in rows)
    assert {o[1] for o in after} == ART | VISUAL | LIGHT | {3604, 33, 1612, 3600, 2904, 2905, 1913, 1916}
    assert not p.route.musicboxes and not any("memory" in k.lower() for k in p.labels)
    from . import camera_motion, waterline_check

    camera = camera_motion.check(p, rows)
    anchors = {o[51] for o in before if o[1] in (901, 1007)}
    channels, pulses = set(), []
    movers = defaultdict(list)
    wires = {s.channel for s in p.sockets.values()}
    spawners = {o[51] for o in before if o[1] == 3604}
    assert len(wires) == 11 and Counter(s.channel for s in p.sockets.values()) == {k: 2 for k in wires}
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
            if v == 3604:
                assert (
                    o[51] in p.mask_switches.values()
                    and o[430] == 39
                    and p.original_groups < o[51] <= p.ng
                )
                continue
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
            if v == 1913:
                assert set(o) <= {1, 2, 3, 10, 20, 30, 36, 85, 371}
            elif v == 1916:
                assert set(o) == {1, 2, 3, 10, 20, 28, 29, 30, 36, 64, 67, 85}
            elif v in VISUAL:
                assert p.original_groups < o[51] <= p.ng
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
        k
        for k, q in enumerate(before)
        if q[1] != 3027 and q[1] in ICONS or q.get(20) == 3 and q[1] in (3624, 3628)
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
        elif k in p.landing_edges:
            assert waterline_check.edges(p,k,o,parts)
        elif o[1] in COLLISION:
            from .surgecheck import edge

            assert edge(p, k, o, parts) if k in p.gallery else aligned(o, parts), (k, o)
    assert len(movers[p.veil]) == 1
    veil = movers[p.veil][0]
    assert veil[1] == 1007 and veil[2] == 1 and veil[35] == 0
    assert set(p.thresholds) == {k for k, o in enumerate(before) if o[1] in PORTALS}
    assert len(p.thresholds) == 53
    from .torii import FAMILIES

    assert set(p.gate_of) == set(p.seals) == set(p.thresholds) | set(p.speed_wakes)
    assert len(p.gate_of) == 63 and len(p.doorways) == 49
    assert {g[0] for g in p.doorways.values() if len(g[0]) > 1} == set(FAMILIES)
    for lead, (keys, cx, w, base, roof, start, end) in p.doorways.items():
        assert keys[0] == lead and 96 < roof - base < 305
        if lead == 2205:
            assert (w, base, roof) == (27, 93, 207)
            (pair,) = (v for v in before if v[1] == 747)
            assert pair[96] == pair[135] == 1 and tags(pair) == (p.veil,)
            assert cx - w < pair[2] < cx and base < pair[3] < pair[3] + pair[54] < roof
        else:
            assert w > 29
        assert all(p.gate_of[j] == lead for j in keys)
        posts = [v for v in p.roots if v.slot == lead]
        assert len(posts) == 2 and all(v.kind == "strut" for v in posts)
        waterline_check.pilings(p,rows,lead,posts)
        assert all(abs(v.x - x) < 0.001 for v, x in zip(posts, (cx - w, cx + w), strict=True))
        prior = None
        for j in keys:
            q = before[j]
            assert q[96] == q[135] == 1 and p.veil in tags(q)
            contact = q[2] - 12.5 if j == 2205 else q[2]
            assert base < q[3] < roof and abs(contact - cx) < w - 20
            lo, hi, x, y = p.seals[j]
            assert start <= lo < hi <= end and abs(x - contact) < 11
            assert prior is None or x - prior >= 38
            prior = x
            assert all(
                211 == r[1] and not r.get(103) and abs(r[2] - x) < 0.002 for r in rows[hi - 2 : hi]
            )
            assert abs(rows[hi - 1][3] - y - 11.14) < 0.003 and abs(rows[hi - 2][3] - y + 11.28) < 0.003
            assert not any(
                r[1] == 3621
                and max(shape_size(r)) > 65
                and abs(r[2] - q[2]) < 1.15
                and abs(r[3] - q[3]) < 1.15
                for r in rows[start:end]
            )
            assert p.orb_bindings[j] == (start, end)
    for k, (lo, hi, at, i) in p.thresholds.items():
        q = before[k]
        assert i == q[1] and tags(q) == (p.veil,)
        assert p.orb_bindings[k] == (lo, hi)
        assert abs(at - p.entries[i, q[2]]) < 0.0001
        lo, hi = p.gate_effect[k]
        tm, approach, halo, wake, axis, life = p.ripples[k]
        assert tm == at and 0.3 < life <= 0.94
        assert Counter(r[1] for r in rows[lo:hi] if r.get(36)) == {901: 1, 1007: 9, 2067: 1}
        twin = i in (286, 287) and 148 < tm < 152
        peaks = (0.67, 0.48, 0.43) if twin else (0.91, 0.74, 0.62)
        if twin:
            assert abs(life - 0.41) < 0.001
            assert abs(tm - (148.524 if i == 286 else 151.476)) < 0.025
        for g, peak in zip((approach, halo, wake), peaks, strict=True):
            effects = [o for o in movers[g] if o[1] == 1007]
            assert len(effects) == 3 and effects[0][35] == effects[-1][35] == 0
            assert abs(effects[1][35] - peak) < 0.001
            assert effects[0][2] < effects[1][2] < q[2] and effects[2][2] > effects[1][2]
            assert any(g in tags(r) and not r.get(103) for r in rows[lo:hi])
        (pulse,) = [r for r in movers[halo] if r[1] == 2067]
        assert pulse[71] == axis and pulse[150] == pulse[151] == 1.35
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
        assert members[p.conceal] == len(p.skin_bindings) + sum(len(v) - 1 for v in p.tiles.values())
        assert members[p.veil] == len(p.gate_of) + 1
        details[setting] = {
            "objects": len(active),
            "groups": len(members),
            "movement_axes": len({q[71] for q in active if 71 in q}),
        }
    runs = live_runs(label, digest)
    report = {
        "name": TITLE,
        "build": label,
        "file_sha256": sha(path.read_bytes()),
        "level_sha256": digest,
        "approved_projection": APPROVED,
        "revised_projection": sha(restored),
        "flight_approaches": p.jaw_checks,
        "gate_types": dict(p.gate_types),
        "grounded_feet":len(p.sills),
        "rim_designs":dict(Counter(q[2] for q in p.landing_edges.values())),
        "breakwater":p.edits,
        "camera_motion":camera,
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
        "abutments": p.jaw_checks,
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
        "code_orbs": sum(o[1] == 3027 and bool(o.get(11)) for o in before),
        "linked_teleports": sum(o[1] == 747 and bool(o.get(54)) for o in before),
        "wave_centers": sum(o[1] == 747 and o[3] + o[54] == 146 for o in before),
        "wave_camera": [(round(X.beat(o[2]), 3), o[29]) for o in before if o[1] == 1916],
        "portals": sum(o[1] in PORTALS for o in before),
        "portal_ripples": len(p.ripples),
        "gates": len(p.doorways),
        "shared_gates": len(FAMILIES),
        "speed_wakes": len(p.speed_wakes),
        "portal_emblems": dict(Counter(o[1] for o in before if o[1] in PORTALS)),
        "speeds": sum(o[1] in SPEED for o in before),
        "modes": details,
        "color_channels": len(p.ch),
        "lighting_stops": len(STOPS),
        "appended_visual_triggers": dict(
            Counter(o[1] for o in after if o[1] in VISUAL | LIGHT | {1913, 1916, 3604})
        ),
        "max_pulse_roundtrip_ms": max(abs(round(t * 2) / 2 - t) for t in pulses) * T * 1000,
        "game_opened_for_test": bool(runs),
        "normal_mode_trials": runs,
    }
    print(json.dumps(report, indent=1), flush=True)
    if simulate:
        report["physics"] = replay(label, restored)
    dest = Path(f"checks/{label}-art.json")
    if simulate or not dest.exists() or json.loads(dest.read_text()).get("level_sha256") != digest:
        dest.write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("--replay", action="store_true")
    flags = ap.parse_args()
    inspect(flags.label, flags.replay)
