"""Keep editor groups only for objects that a trigger or portal addresses."""

from collections import defaultdict
from copy import copy


def tags(q):
    return tuple(map(int, str(q[57]).split("."))) if 57 in q else ()


def targets(obs):
    members = defaultdict(list)
    for idx, q in enumerate(obs):
        for group in tags(q):
            members[group].append(idx)
    by_trigger = {}
    for idx, q in enumerate(obs):
        if 51 in q:
            assert q[1] in (901, 1007, 1049, 1812, 3027, 3604) and q[51] in members
            by_trigger[idx] = tuple(members[q[51]])
        assert 71 not in q
    return by_trigger


def compact(p):
    """A copy for serialization. Preserve trigger ordering, masks, targets and transforms."""
    q = copy(p)
    active = sorted({o[51] for o in p.ob if 51 in o})
    mapping = {g: j + 1 for j, g in enumerate(active)}
    q.ng = len(mapping)
    q.labels = {name: mapping[g] for name, g in p.labels.items() if g in mapping}

    def prune(o):
        out = o.copy()
        used = [str(mapping[g]) for g in tags(o) if g in mapping]
        if used:
            out[57] = ".".join(used)
        else:
            out.pop(57, None)
        if 51 in o:
            out[51] = mapping[o[51]]
        return out

    q.events = [(b, i, prune(d)) for b, i, d in p.events]
    q.ob = [prune(o) for o in p.ob]
    assert targets(q.ob) == targets(p.ob)
    assert {n for o in q.ob for n in tags(o)} == set(range(1, q.ng + 1))
    return q


def diagnostic_rows(p, rows):
    """Restore diagnostic labels for geometric sweeps only after comparing every active member."""
    assert len(rows) == len(p.ob) and targets(rows) == targets(p.ob)
    out = []
    for before, after in zip(p.ob, rows, strict=True):
        assert before[1] == after[1]
        o = after.copy()
        for k in (51, 57):
            if k in before:
                o[k] = before[k]
            else:
                assert k not in o
        out.append(o)
    return out
