"""Replay a clean exported Oceangate from zero. No app, live save, or in-game input."""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

from canvas import T, row
from layout import X, make
from layout_checkfile import EVENTS, decode
from layout_direct import normalize
from layout_groups import compact, diagnostic_rows
from layout_motion import Motion
from layout_plan import make_plan
from layout_safe import validate
from layout_sunset import CATCH, STRIKES, height
from layout_sweep import Sweep, groups
from safe import flat, unpack
from score_cuts import END

# Model the usual distance after the last editor center as well as the
# musical arrangement. The native end boundary is a runtime estimate.
TAIL = 600
RATES = (60, 90, 120, 144, 240)
NEGATIVE = [
    ("fork landing", (14.125,)),
    ("upper partner", (33.25,)),
    ("ship input", (44,)),
    ("drop hold", (48,)),
    ("first O return", (68.875,)),
    ("second split", (76.625,)),
    ("red orb", (96.5,)),
    ("landing jump", (98.75,)),
    ("camp both lanes", (105, 106)),
    ("return flight", (134,)),
    ("second O return", (149.375,)),
    ("outro catch", (161.5,)),
    *((f"exit ship {b}", (b,)) for b, _ in STRIKES),
    ("last held exit", (CATCH,)),
]


def course(label, *, prepare_rows=None, prepare_geometry=None):
    # Every serialized row must match the builder used to attach semantic
    # names to the colliders. Load numbers and group links back from XML.
    p, r = make()
    if prepare_geometry is not None:
        prepare_geometry(p, r)
    if prepare_rows is not None:
        prepare_rows(p.ob)
    clean = flat(ET.fromstring(Path(f"build/{label}.gmd").read_bytes()))
    validate(clean)
    data = unpack(clean["k4"].encode())
    encoded = data.split(";")[1:-1]
    assert encoded == [row(q) for q in compact(p).ob]
    raw = [decode(v) for v in encoded]
    assert not any(q[1] in (1, 31, 660, 1933) for q in raw)
    assert all(X.beat(q[2]) < END for q in raw)
    mapped = diagnostic_rows(p, raw)
    p.ob = normalize(p, mapped)
    p.events = [
        (X.beat(o[2]), o[1], o) for o in p.ob if o[1] in EVENTS and not o.get(11) and not o.get(62)
    ]
    # Use serialized coordinates for every ring, pad, stop and portal.
    index = defaultdict(list)
    for q in p.ob:
        index[q[1], q[2], q[3]].append(q)
    for item in r.items:
        q = index[(item.i, round(item.x, 3), round(item.y, 3))].pop()
        item.x, item.y = q[2], q[3]
        item.d = {k: v for k, v in q.items() if k not in (1, 2, 3)}
    # Verify all collision surfaces used for landings agree with the
    # serialized panels once the entrance moves have settled.
    horizontal = defaultdict(float)
    shifts = defaultdict(float)
    for b, i, d in p.events:
        if i == 901:
            shifts[d[51]] += d.get(29, 0)
            horizontal[d[51]] += d.get(28, 0)
    panels = [{**q, 2: q[2] + sum(horizontal[g] for g in groups(q))} for q in p.ob if q[1] == 146]
    verified = 0
    for deck in r.blocks:
        depth = deck.depth or (deck.y if deck.up > 0 else 422 - deck.y)
        if depth <= 0.1:
            continue
        lo = deck.l
        for q in sorted(panels, key=lambda q: q[2]):
            if q[2] < deck.l - 0.001 or q[2] > deck.r + 0.001:
                continue
            if deck.g and deck.g not in groups(q):
                continue
            y = q[3] + sum(shifts[g] for g in groups(q))
            if abs(y + deck.up * 15 * q[129] - deck.y) > 0.002 or abs(q[129] * 30 - depth) > 0.002:
                continue
            if abs(q[2] - 15 * q[128] - lo) > 0.05:
                continue
            lo = q[2] + 15 * q[128]
            verified += 1
            if abs(lo - deck.r) < 0.05:
                break
        assert abs(lo - deck.r) < 0.05, (deck, lo)
    times = np.loadtxt(Path(f"build/{label}.clicks"))
    assert np.allclose(times, np.array(r.touches), rtol=0, atol=1e-7)
    speed_portals = [q for q in p.ob if q[1] in (200, 201, 202, 203, 1334)]
    assert len(speed_portals) == len(X.changes) - 1
    for (b, s), q in zip(X.changes[1:], speed_portals, strict=True):
        assert (201, 200, 202, 203, 1334)[s] == q[1] and abs(X(b) + 33 - q[2]) < 0.001
    p.speed_portals = speed_portals
    p.verified = verified
    p.finish = max(END, X.beat(max(o[2] for o in raw) + TAIL))
    return p, r


def times(touches, delta, hz=0, phase=0, noise=()):
    def grid(t, step):
        if hz:
            return (round(t * hz + phase) - phase) / hz
        return t + (noise[step] / 1000 if len(noise) else 0)

    onset = {}
    holds = {}
    release = -1
    for j, (b, d) in enumerate(touches):
        off, extra = delta.get(b, (0, 0))
        t = b * T + off / 1000
        a = grid(t, 2 * j)
        z = grid(t + d * T + extra / 1000, 2 * j + 1)
        assert release < a < z, (b, a, z, release)
        release = z
        onset[b] = (a - b * T) * 1000
        holds[b] = (z - a - d * T) * 1000
    return {"offsets": onset, "changes": holds}


def audit(m, s):
    issues = [(rec[0], str(reason)) for reason, rec in m.bad.items()]
    for b, k, o, y in m.portal:
        if abs(y - o.y) > 45 * o.d.get(129, 1) + 6:
            issues.append((b, f"missed portal {o.i} lane {k + 1}"))
        if o.i not in (286, 287) and abs(m.at(b, 1 - k) - o.y) <= 45 * o.d.get(129, 1) + 15:
            issues.append((b, f"other lane can touch portal {o.i}"))
    for (b, v), q in zip(X.changes[1:], m.p.speed_portals, strict=True):
        if abs(m.at(b) - q[3]) > 45 * q.get(129, 1) + 9:
            issues.append((b, f"missed speed {v}"))
    for q in m.critical:
        if q[51] not in s.open:
            issues.append((X.beat(q[2]), s.name[q[51]] + " missed"))
    for g, beat in m.r.valves.items():
        if g not in s.open:
            issues.append((beat, f"unopened valve after orb {beat}"))
    for b, name, k, _ in s.impacts:
        issues.append((b, f"{name} lane {k + 1}"))
    if (
        not np.isfinite(m.ys[0]).all()
        or m.modes[0, -1] != "ship"
        or abs(m.ys[0, -1] - height(m.x[-1])) > 8
        or m.rad[1, -1]
    ):
        issues.append((m.b[-1], "missed ship exit or partner still active"))
    return sorted(issues)


def run(label, full=True, *, prepare_rows=None, prepare_geometry=None):
    p, r = course(label, prepare_rows=prepare_rows, prepare_geometry=prepare_geometry)
    header, adjust = make_plan(label, r.touches)
    # No checkpoints, cached states, respawns or damage bypass. A failed
    # attempt is scored at the FIRST contact, even if the integrator used
    # later samples to examine the whole input sequence.
    attempts = []

    def attempt(test, delta=None, skip=(), **kwargs):
        m = Motion(p, r, finish=p.finish)
        m.run(**times(r.touches, delta or {}, **kwargs), physical=True, skip=set(skip))
        s = Sweep(m)
        issues = audit(m, s)
        hit = min(s.impacts, default=None)
        beat, reason = issues[0] if issues else (p.finish, "")
        if hit is not None:
            # Sensor centers describe the cause. The first actual contact sets the run end.
            beat = hit[0]
        expected = bool(skip)
        outcome = "clear" if not issues else "stopped"
        ok = (hit is not None and hit[0] >= min(skip) - 0.05) if expected else not issues
        if not issues:
            assert len(m.rings) == len(m.ring) == len(m.fired) == 77 and len(m.portal) == 52
            assert len(s.open) == len(m.critical) + len(r.valves)
            assert len(m.taps) == len(r.touches) == 200 and len(m.codes_hit) == 7
        attempts.append(
            {
                "attempt": len(attempts) + 1,
                "test": test,
                "start": 0,
                "restart_from_zero": True,
                "omitted": " ".join(str(b) for b in skip),
                "result": outcome,
                "expected": ok,
                "end_beat": round(float(beat), 4),
                "end_seconds": round(float(beat) * T, 4),
                "first_problem": reason,
                "first_hazard": hit[1] if hit else "",
                "hazard_beat": round(hit[0], 4) if hit else "",
                "hazard_lane": hit[2] + 1 if hit else "",
            }
        )
        return m, s

    for name, skip in NEGATIVE:
        attempt("deliberate miss / " + name, adjust, skip)
    print("Omission checks", Counter(v["expected"] for v in attempts), flush=True)
    attempt("clean musical chart")
    if full:
        for hz in RATES:
            for j in range(16):
                attempt(f"input {hz} Hz phase {j}/16", adjust, hz=hz, phase=j / 16)
            print(hz, Counter(v["result"] for v in attempts[-16:]), flush=True)
        rng = np.random.default_rng(12448)
        for j in range(24):
            attempt(
                f"input jitter 4 ms / {j + 1}", adjust, noise=rng.uniform(-4, 4, len(r.touches) * 2)
            )
    m, s = attempt("Normal Mode input plan", adjust)
    tests = [q for q in attempts if not q["omitted"]]
    failure = [q for q in attempts if not q["expected"]]
    report = {
        "input": header,
        "ready": full and not failure,
        "offline": True,
        "physics_hz": m.fps,
        "course_seconds": END * T,
        "projected_finish_seconds": round(p.finish * T, 4),
        "last_input_beat": r.touches[-1][0],
        "checked_surface_panels": p.verified,
        "ship_model": "Measured early flight and an input-driven final ship with fitted thrust. Offline only.",
        "portals": len(m.portal),
        "speed_changes": len(p.speed_portals),
        "orbs": len(m.rings),
        "memory_transfers": len(m.codes_hit),
        "contact_moves": len(m.critical),
        "orb_driven_shutters": len(r.valves),
        "collisions": len(s.impacts),
        "held_dash_stops": len(m.stops),
        "total_dashes": sum(o.i in (1704, 1751) for o in r.items),
        "fresh_runs": len(tests),
        "cleared": sum(v["result"] == "clear" for v in tests),
        "deliberate_misses": len(NEGATIVE),
        "controls_hit": sum(v["expected"] for v in attempts if v["omitted"]),
        "normal_plan_passed": attempts[-1]["expected"],
        "failures": failure,
    }
    stem = Path("checks") / (label + ("-rehearsal" if full else "-quick"))
    stem.with_suffix(".json").write_text(json.dumps(report, indent=2))
    with stem.with_suffix(".csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(attempts[0]))
        w.writeheader()
        w.writerows(attempts)
    print(
        "Full clears",
        report["cleared"],
        "/",
        len(tests),
        "Normal plan",
        attempts[-1]["result"],
        "Failures",
        len(failure),
    )
    for v in failure[:5]:
        print(v["test"], v["end_beat"], v["first_problem"], v["first_hazard"])
    return not failure


if __name__ == "__main__":
    if not run(sys.argv[1], "quick" not in sys.argv):
        raise SystemExit(1)
