"""Color proof for the whole painting.

Cues, portal colors, collision foundations and animated lights keep exact addresses.
Select the remainder from the entire film at once, including the ending.
Measure premultiplied appearance against dark water as well as opacity.
"""

from collections import Counter

import numpy as np
from scipy.spatial.distance import cdist
from skimage.color import rgb2lab

from canvas import Canvas

FIRST_SWATCH = 10000


def proof(p):
    # Dynamic paint is already addressed. These temporary values are only
    # used by static drawings and are resolved before the editor file exists.
    swatches = list(p._colors)
    lookup = {value: i for i, value in enumerate(p._colors.values())}
    full = set()
    # Exact coverage inks and bright interactive surfaces are protected.
    # Close colours on interior scales and foam are shared between habitats.
    animals = set()
    contour = {p.ob[start].get(21) for start, end in p.skin_bindings.values() if start < end}
    count = Counter()
    # The extra coastline shares the shore's existing pigment table. Keep
    # those outlying colors from reweighting the standard camera's palette.
    for j, q in enumerate(p.ob[p.start_rows :], p.start_rows):
        if j in p.panoramic_rows:
            continue
        if q.get(21) not in lookup:
            continue
        i = lookup[q[21]]
        count[i] += 1
        if q.get(20) in {28, 30, 31, 38, 48}:
            animals.add(i)
        if q.get(20) in (9,49) or 32 <= q.get(20, 0) <= 37 or not swatches[i][1] or q[21] in contour:
            full.add(i)
    # Treat a luminous transparent stroke and a solid differently even if
    # their apparent color matches on the current backdrop.
    rgb = np.array([list(bytes.fromhex(c)) for c, _, _, _ in swatches], float)
    alpha = np.array([a for c, a, blend, _ in swatches])[:, None]
    additive = np.array([b for c, a, b, _ in swatches])[:, None]
    category = np.column_stack((additive, alpha == 0, alpha == 1))
    observed = rgb * alpha + (1 - alpha) * (1 - additive) * np.array([11, 28, 47])
    lab = rgb2lab(observed / 255.0)
    # Keep sparse strokes near the source color when a high-contrast
    # neighboring section causes the visible background to change.
    coords = np.column_stack((lab, alpha * 72, rgb * 0.076, category * 1000))
    gaps = cdist(coords, coords, metric="sqeuclidean")
    chosen = sorted(full)
    limit = 988 - len(p.ch)
    assert 0 < len(chosen) < limit
    nearest = np.min(gaps[chosen, :], axis=0)
    priority = np.array([1 + min(1.35, np.log1p(count[j]) * 0.21) for j in range(len(rgb))])
    priority[sorted(animals)] *= 1.58
    while len(chosen) < limit and nearest.max() > 0.0001:
        j = int(np.argmax(nearest * priority))
        chosen.append(j)
        nearest = np.minimum(nearest, gaps[j])
    palette = np.array(chosen)
    ids = [Canvas.color(p, *swatches[j][:3]) for j in chosen]
    closest = palette[np.argmin(gaps[:, palette], axis=1)]
    actual = {k: i for k, i in zip(chosen, ids, strict=True)}
    distances = np.linalg.norm(lab - lab[closest], axis=1)
    assert all(closest[i] == i for i in full)
    assert np.array_equal(category, category[closest])
    p.paint_stats = {
        "drawn_pigments": len(swatches),
        "protected_swatch_count": len(full),
        "exact_animals_and_terrain": len(animals.intersection(chosen)),
        "animal_and_terrain_p95": round(float(np.percentile(distances[sorted(animals)], 95)), 3),
        "static_paints": len(ids),
        "channels": len(p.ch),
        "median_lab_error": round(float(np.median(distances)), 3),
        "max_lab_error": round(float(distances.max()), 3),
        "p95_lab_error": round(float(np.percentile(distances, 95)), 3),
        "max_opacity_error": round(float(np.max(np.abs(alpha[closest] - alpha))), 4),
    }
    # Don't reorder the source rows. Resolve temporary indices exactly once.
    replace = {k: actual[closest[j]] for k, j in lookup.items()}
    for q in p.ob[p.start_rows :]:
        if q.get(21) in replace:
            q[21] = replace[q[21]]
    p._colors = {k: replace[i] for k, i in p._colors.items()}
    p.palette_ready = True
