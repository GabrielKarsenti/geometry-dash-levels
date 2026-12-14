"""Cut long noninteractive runs to islands, and remove unused slabs.

The parent course remains a read-only reference. Each edit is expressed in
the deck's settled frame, then applied to its actual moving collision rows.
The same cut list is applied to the scoring model and to the decorated file.
"""

from collections import defaultdict
from copy import copy
from dataclasses import dataclass
from functools import lru_cache
from math import ceil

import numpy as np

from layout import X
from layout_groups import tags
from layout_motion import Motion
from layout_rehearsal import course
from layout_sweep import Sweep


def joined(ranges, gap=0):
    result = []
    for a, b in sorted(ranges):
        if not result or a > result[-1][1] + gap:
            result.append((a, b))
        else:
            result[-1] = (result[-1][0], max(result[-1][1], b))
    return result


def shifts(p):
    dx, dy = defaultdict(float), defaultdict(float)
    for _, id_, q in p.events:
        if id_ == 901:
            dx[q[51]] += q.get(28, 0)
            dy[q[51]] += q.get(29, 0)
    return dx, dy


def final(q, delta):
    return tuple(
        float(q[axis + 2] + sum(offset[g] for g in tags(q))) for axis, offset in enumerate(delta)
    )


def beds(p, r):
    # Find decorated platforms from geometry and their actual motion groups.
    # Do not include solid locks, split doors, moving gates or wave teeth.
    delta = shifts(p)
    plates = {i: (*final(q, delta), q) for i, q in enumerate(p.ob) if q[1] == 146}
    taken = set()
    assignments = {}
    for j, deck in enumerate(r.blocks):
        depth = deck.depth or (deck.y if deck.up > 0 else 422 - deck.y)
        if depth <= 0.1:
            continue
        indexes = []
        left = deck.l
        for i, (x, y, q) in plates.items():
            if (
                deck.l - 0.001 <= x <= deck.r + 0.001
                and (not deck.g or deck.g in tags(q))
                and abs(y + deck.up * 15 * q[129] - deck.y) < 0.002
                and abs(depth - 30 * q[129]) < 0.002
            ):
                assert i not in taken and abs(x - 15 * q[128] - left) < 0.05
                taken.add(i)
                indexes.append(i)
                left = x + 15 * q[128]
        assert len(indexes) == ceil(deck.w / 246) and abs(left - deck.r) < 0.05
        assignments[j] = indexes
    assert len(taken) == 241
    return assignments, delta


def requires(m, deck, clearance, lead):
    """Support both avatars, including landings and horizontal elevators."""
    x = m.landx.get(deck.g, m.x)
    offset = m.landy.get(deck.g, 0)
    bottom = deck.y - deck.up * (deck.depth or (deck.y if deck.up > 0 else 422 - deck.y))
    start, end = np.searchsorted(x, [deck.l - 65, deck.r + 65])
    visits = []
    for k in range(2):
        y = m.ys[k] - offset
        r = m.rad[k]
        gap = np.maximum(y - r - max(deck.y, bottom), min(deck.y, bottom) - y - r)
        active = (gap[start:end] < clearance) & (r[start:end] > 0)
        for a, b in np.flatnonzero(np.diff(np.r_[False, active, False])).reshape(-1, 2):
            lo, hi = start + a, start + b
            left = float(min(x[lo:hi] - r[lo:hi])) - lead
            right = float(max(x[lo:hi] + r[lo:hi])) + lead
            if left < deck.r and right > deck.l:
                visits.append((left, right))
    return visits


def supported(p, delta):
    for q in p.ob:
        if q[1] == 144:
            x, y = final(q, delta)
            a, b = [q.get(k, q.get(32, 1)) * 15 for k in (128, 129)]
            yield x, y + (-b if not q.get(6) else b), a + 4
        if q[1] == 35:
            x, y = final(q, delta)
            yield x, y, 27


# Short catches proven functional in the paired single-input omission sweep.
# Coordinates are measured on the settled panel, from its left edge.
GUARDS = {
    105: (56, 137),  # catches an early jump into the ceiling before the first memory lock
    26: (146, 218),
    95: (204, 236),
    138: (270, 352),
    139: (172, 250),
    13: (320, 389),
    109: (151, 231),
    163: (217, 278),
    165: (167, 247),
    45: (155, 234),
    168: (213, 242),
    187: (0, 263),  # a released ship touches the near lip before the last climb
    119: (0, 40),
    29: (83, 111),
    97: (0, 44),
    75: (117, 216),
    135: (247, 324),
    140: (294, 351),
    144: (174, 234),
    145: (221, 268),
    152: (161, 214),
    157: (244, 283),
    10: (380, 461),
    15: (218, 262),
    43: (221, 302),
    186: (0, 52),
    12: (54, 156),  # the two crown pieces share the roof's horizontal mover
    41: (184, 266),  # recovery lip up to the missed spider transfer
    124: (166, 237),  # a late descent comes back through the ferry ceiling
    84: (34, 117),  # no early drop to the low wave bypass
    93: (124, 189),
    96: (0, 48),
    132: (123, 160),  # support the late arc from the hot orb
    142: (395, 587),  # cap the upper partner in the second dual
    156: (0, 66),
    177: (0, 53),  # preserve the intended consequence of missing the ship lift
}


def keep(m, deck, feet, index):
    # The memory corridors and the two different ship catch heights
    # are functional. Keep the recovery runs on the way into the dash.
    if deck.kind in ("gallery", "lockbase"):
        return [(deck.l, deck.r)]
    ranges = requires(m, deck, 1.25, 10.5)
    if index in GUARDS:
        a, b = GUARDS[index]
        ranges.append((deck.l + a, deck.l + b))
    for x, y, pad in feet:
        if abs(y - deck.y) < 0.36 and deck.l - 1 <= x <= deck.r + 1:
            ranges.append((x - pad, x + pad))
    if index == 142:
        ranges.append((deck.l + 964, deck.l + 1025))
    results = []
    for x, y in joined(ranges, 22):
        l = max(deck.l, x)
        r = min(deck.r, y)
        if r - l < 1:
            continue
        if l - deck.l < 8:
            l = deck.l
        if deck.r - r < 8:
            r = deck.r
        if r - l < 39:
            mid = min(deck.r - 19.5, max(deck.l + 19.5, (l + r) / 2))
            l, r = max(deck.l, mid - 19.5), min(deck.r, mid + 19.5)
        results.append((l, r))
    return joined(results, 19)


@dataclass
class Cuts:
    panels: dict
    decks: dict
    dropped: set
    lookup: dict
    brief: dict

    def old(self):
        return {i: j for j, i in self.lookup.items()}


@lru_cache(maxsize=1)
def plan():
    from .atelier import SOURCE

    original, route = course(SOURCE)
    m = Motion(original, route).run()
    assert not m.bad and not Sweep(m).impacts
    assignments, delta = beds(original, route)
    feet = list(supported(original, delta))
    dropped = set()
    panels = {}
    decks = {}
    log = []
    before = after = 0
    for j, indices in assignments.items():
        deck = route.blocks[j]
        rests = keep(m, deck, feet, j)
        # Group the closest spans until every island has a physical plate.
        while sum(ceil((r - l) / 269.9) for l, r in rests) > len(indices):
            k = min(range(len(rests) - 1), key=lambda i: rests[i + 1][0] - rests[i][1])
            rests[k : k + 2] = [(rests[k][0], rests[k + 1][1])]
        before += deck.w
        after += sum(r - l for l, r in rests)
        if rests == [(deck.l, deck.r)]:
            continue
        # Reuse the original parent, scale in X only. Never enlarge the
        # union of solids, add an extra moving group or cross a deck edge.
        pieces = []
        for l, r in rests:
            assert deck.l <= l < r <= deck.r
            # A single plate up to nine blocks avoids a second seam on the recovery shelf.
            n = ceil((r - l) / 269.9)
            for k in range(n):
                pieces.append((l + (k + 0.5) * (r - l) / n, ((r - l) / n + 0.04) / 30))
        assert len(pieces) <= len(indices), (j, rests, indices)
        for i, (x, scale) in zip(indices, pieces, strict=False):
            q = original.ob[i]
            panels[i] = (round(x - sum(delta[0][g] for g in tags(q)), 3), round(scale, 5))
        dropped.update(indices[len(pieces) :])
        decks[j] = rests
        log.append(
            {
                "deck": j,
                "b": round(X.beat(deck.l), 3),
                "kind": deck.kind,
                "old": round(deck.w, 3),
                "new": round(sum(r - l for l, r in rests), 3),
                "spans": [[round(l, 3), round(r, 3)] for l, r in rests],
                "panels": len(indices),
                "left": len(pieces),
            }
        )
    dead = {g for i in dropped for g in tags(original.ob[i])} - {
        g for i, q in enumerate(original.ob) if i not in dropped for g in tags(q)
    }
    unused = {i for i, q in enumerate(original.ob) if q.get(51) in dead}
    assert all(
        original.ob[i][1] == 901 and not original.ob[i].get(11) and not original.ob[i].get(62)
        for i in unused
    )
    n = len(dropped)
    dropped.update(unused)
    lookup = {j: i for i, j in enumerate(j for j in range(len(original.ob)) if j not in dropped)}
    brief = {
        "deck_count": len(assignments),
        "surface_panels": 241,
        "cut_decks": sum(bool(r) for r in decks.values()),
        "removed_decks": sum(not r for r in decks.values()),
        "panels_removed": n,
        "movers_removed": len(unused),
        "length_before": round(before, 3),
        "length_after": round(after, 3),
        "blocks_cut": round((before - after) / 30, 2),
        "protected_catches": sorted(GUARDS),
        "edits": log,
    }
    return Cuts(panels, decks, dropped, lookup, brief)


def apply(p, r):
    cuts = plan()
    assert len(p.ob) == len(cuts.lookup) + len(cuts.dropped) == 2233
    for i, (x, scale) in cuts.panels.items():
        q = p.ob[i]
        assert q[1] in (207, 146)
        q[2] = x
        q[128] = scale
    gone = {p.ob[i][51] for i in cuts.dropped if 51 in p.ob[i]}
    p.ob = [o for i, o in enumerate(p.ob) if i not in cuts.dropped]
    from .strikes import arm

    p.volley = arm(p.ob)
    # Diagnostic rows retain references to these dictionaries. In the
    # builder the event list is rebuilt later from the serialized export.
    p.events = [(X.beat(q[2]) if 2 in q else t, i, q) for t, i, q in p.events if q.get(51) not in gone]
    survivors = {g for q in p.ob for g in tags(q)}
    assert all(o[51] in survivors for o in p.ob if 51 in o)
    next_blocks = []
    for j, deck in enumerate(r.blocks):
        for a, b in cuts.decks.get(j, [(deck.l, deck.r)]):
            item = copy(deck)
            item.l, item.r = a, b
            next_blocks.append(item)
    r.blocks = next_blocks
    return cuts


def validate(rows_before, rows_after, casts):
    """Compare either decoded export independently, modulo retired group numbers."""
    from canvas import row
    from layout_groups import targets

    cuts = plan()
    assert len(rows_before) == 2233 and len(rows_after) == len(cuts.lookup)
    gone = {rows_before[j][51] for j in cuts.dropped if rows_before[j][1] == 901}
    assert len(gone) == cuts.brief["movers_removed"]
    for j in cuts.dropped:
        q = rows_before[j]
        if q[1] == 901:
            assert not q.get(11) and not q.get(62) and q[2] > 1
            assert all(i in cuts.dropped for i, o in enumerate(rows_before) if q[51] in tags(o))
        else:
            assert q[1] == 207 and q[21] in (2, 3, 4)

    def compacted(g):
        assert g not in gone
        return g - sum(h < g for h in gone)

    motions = {v.actor: v for v in casts.values()}
    seen = set()
    transformed = []
    identical = 0
    for src, dst in cuts.lookup.items():
        orig = rows_before[src]
        q = rows_after[dst]
        copy_old = dict(orig)
        if 57 in orig:
            copy_old[57] = ".".join(str(compacted(g)) for g in tags(orig))
        if 51 in orig:
            copy_old[51] = compacted(orig[51])
        if src in cuts.panels:
            assert orig[1] == 207 and orig[21] in (2, 3, 4)
            copy_old[2], copy_old[128] = cuts.panels[src]
        elif dst in casts:
            v = casts[dst]
            assert orig[1] == 1707 and q[32] == orig[32] and q[2] == orig[2]
            assert (
                abs(q[3] - v.origin[1]) < 0.002
                and abs(q[3] + rows_after[v.actor][29] - v.height) < 0.002
            )
            copy_old[3] = q[3]
        elif dst in motions:
            v = motions[dst]
            assert orig[1] == 901 and q[28] == 0 and not q.get(11) and not q.get(62)
            assert abs(orig[29] + rows_before[cuts.old()[v.index]][3] - v.height) < 0.003
            assert (
                abs(q[2] - X(v.launch)) < 0.002
                and abs(q[10] - (v.impact - v.launch) * 0.46875) < 0.00002
            )
            assert q[30] == v.ease and q[51] in tags(rows_after[v.index])
            assert [i for i, o in enumerate(rows_after) if q[51] in tags(o)] == [v.index]
            assert X(v.crossing) - X(v.impact) >= v.radius + 15 + 23
            for k in (2, 10, 29, 30):
                copy_old[k] = q[k]
        else:
            identical += 1
        assert row(copy_old) == row(q), (src, dst, copy_old, q)
        seen.add(src)
        transformed.append(copy_old)
    assert seen | cuts.dropped == set(range(2233)) and not (seen & cuts.dropped)
    assert len(casts) == len(motions) >= 13
    assert targets(rows_after) == targets(transformed)
    return {
        "source_rows": 2233,
        "course_rows": len(rows_after),
        "unchanged_except_group_numbering": identical,
        "retained_geometry": len(rows_after) - len(cuts.panels) - 2 * len(casts),
        "retimed_hazards": len(casts),
        "panels_reshaped": len(cuts.panels),
        "panels_removed": cuts.brief["panels_removed"],
        "retired_movers": len(gone),
        "all_other_changes": 0,
    }
