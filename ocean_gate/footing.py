"""Keep a single decorative face on each platform and local collision tiles below it.

In live play the 354 unit opening slab ceased supporting a cube well
before the gold edge. Each native 207 now has its centre near its own
edges. Endpoints are calculated cumulatively from the serialized width
so the export has no hairline holes, including on moving decks.
"""

from math import ceil

from canvas import num


def subdivide(stage):
    stage.tiles = {}
    by_id = dict(zip(stage.slots, stage.ob, strict=True))
    key = max(by_id) + 1
    for j in stage.slots:
        q = by_id[j]
        if q[1] != 207 or q.get(128, 1) * 30 <= 112:
            continue
        assert not q.get(6)
        units = round(q[128] * 100000)
        count = ceil(units * 0.0003 / 112)
        w = units * 0.0003
        a = float(num(q[2])) - w * 0.5
        ids = [j, *range(key, key + count - 1)]
        key += count - 1
        for k, ix in enumerate(ids):
            lo = round(units * k / count)
            hi = round(units * (k + 1) / count)
            by_id[ix] = {**q, 2: round(a + (lo + hi) * 0.00015, 5), 128: (hi - lo) / 100000}
        stage.tiles[j] = tuple(ids)
    stage.slots = tuple(by_id)
    stage.row_by_slot = {j: i for i, j in enumerate(stage.slots)}
    stage.ob = list(by_id.values())


def for_paint(stage, slots):
    """Reconstruct a continuous decorative face from the actual saved pieces."""
    result = list(slots)
    for j, pieces in stage.tiles.items():
        q = slots[j]
        assert q[1] == 207 and pieces[0] == j
        lo = end = q[2] - 15 * q[128]
        for k in pieces:
            z = slots[k]
            assert z == {**q, 2: z[2], 128: z[128]}
            assert abs(z[2] - 15 * z[128] - end) < 0.0001 and 0 < z[128] * 30 < 112.001
            end = z[2] + 15 * z[128]
            if k != j:
                result[k] = {1: 0, 2: 0, 3: 0}
        result[j] = {**q, 2: round((lo + end) / 2, 5), 128: round((end - lo) / 30, 5)}
    return result
