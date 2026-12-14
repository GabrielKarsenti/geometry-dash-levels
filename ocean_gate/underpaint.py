"""Remove covered ink inside a single animal, across both detail modes.

Only an opaque surface with a higher draw order on the *same moving part*
qualifies. The damage contour at the base is always retained. This is run
before keys are assigned so a removed face leaves no empty target.
"""

from collections import defaultdict
from itertools import pairwise

import numpy as np
import shapely


def pare(p, first, markers):
    from .sightlines import silhouette

    if not hasattr(p, "lacquer_map"):
        p.lacquer_map = set()
        p.lacquer_index = 0
        p.buried = 0
    if p.lacquer_index < len(p._colors):
        for (_, alpha, plus, _), i in p._colors.items():
            if alpha == 1 and not plus:
                p.lacquer_map.add(i)
        p.lacquer_index = len(p._colors)
    areas = defaultdict(lambda: defaultdict(list))
    bottom = p.ob[first][25]
    for (j, g), (e, _) in pairwise([(first, None), *markers]):
        for k in range(j, e):
            q = p.ob[k]
            if q[25] > bottom and q[21] in p.lacquer_map:
                areas[g][q[25]].append(k)
    removed = set()
    for layers in areas.values():
        if len(layers) < 2:
            continue
        cover = None
        # A low-detail surface hides the same ink in both modes.
        for z in sorted(layers, reverse=True):
            ix = layers[z]
            geoms = np.array([silhouette(p.ob[i]) for i in ix])
            if cover is not None:
                shapely.prepare(cover)
                inside = shapely.covers(cover, geoms)
                for i, hit in zip(ix, inside, strict=True):
                    if hit:
                        removed.add(i)
            if z > min(layers):
                new = [
                    g
                    for i, g in zip(ix, geoms, strict=True)
                    if not p.ob[i].get(103) and i not in removed
                ]
                if new:
                    if cover is not None:
                        new.append(cover)
                    cover = shapely.union_all(new)
    if removed:
        p.ob[first:] = [q for j, q in enumerate(p.ob[first:], first) if j not in removed]
        markers[:] = [(n - sum(i < n for i in removed), g) for n, g in markers]
        p.buried += len(removed)
