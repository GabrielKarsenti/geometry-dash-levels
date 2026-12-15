"""Checks unique to the sparse version, using the decoded level file."""

from collections import Counter
from itertools import pairwise

import numpy as np

from board import world
from canvas import T
from layout import X
from layout_groups import tags
from view_motion import camera_y

from .atelier import shape_size
from .clearwater import sweep
from .homecoming import STOP
from .sightlines import SHAPES, silhouette
from .wakes import SOLOS, SWIMMERS


def boundaries(p):
    """Reject any unmarked hazard in a usable lane or spider transfer."""
    hidden = {j for j, (a, b) in p.skin_bindings.items() if a == b}
    assert hidden == p.falls | set(p.guards)
    assert not hidden.intersection(p.volley)
    axis = Counter()
    gaps, vertical = [], []
    for j in sorted(hidden):
        q = p.ob[p.row_by_slot[j]]
        assert p.conceal in tags(q) and q.get(135) == 1 and not q.get(103)
        if j in p.guards:
            assert q[1] == 216 and p.forests[j] == "fall"
            z = p.guards[j]
            axis["lower" if z.below else "upper"] += 1
            assert z.spare >= 20 and (z.y < 0.07 if z.below else z.y >= 210)
            assert abs(q[2] - z.center) < 0.002 and abs(shape_size(q)[0] - z.width) < 0.002
            vertical.append(z.spare)
        else:
            c = sweep()[j]
            assert q[1] == 1707 and p.inhabitants[j] == "fall" and not c.both
            r = q[32] * 13.5
            assert abs(r - c.radius) < 0.001
            axis["lower" if c.above else "upper"] += 1
            x, y, rx, ry = c.body.T
            near = abs(x) <= r + rx
            outside = y if c.above else -y
            if near.any():
                offset = float((outside - ry - r)[near].min())
                assert offset > 7.5, (j, offset)
                vertical.append(offset)
            dist = np.sqrt((abs(x) - rx).clip(min=0) ** 2 + (abs(y) - ry).clip(min=0) ** 2)
            gap = float(dist.min() - r)
            assert gap >= 16 and abs(c.skin_gap - gap) < 0.001
            assert (
                (c.y - r <= 34 or c.kind == "boil")
                if c.above
                else (c.y + r >= 202 or (c.kind == "crown" and c.y > 170))
            )
            gaps.append(gap)
    actors = Counter(v for v in p.inhabitants.values() if v in SWIMMERS)
    # Every foreground animal is a particular phrase of the score. Missing,
    # extra or substituted silhouettes should fail even at the correct count.
    actual = {p.prior_ids[j]: name for j, name in p.inhabitants.items() if name in SWIMMERS}
    assert actual == SOLOS and set(actors) == SWIMMERS
    assert actors == Counter(veil=2, bell=3, raylet=2, sail=1, octopus=1, crane=1)
    assert len(hidden) == 166 and len(p.guards) == 50
    return {
        "total": len(hidden),
        "edges": dict(axis),
        "catch_spikes": len(p.guards),
        "catch_circles": len(p.falls),
        "minimum_distance": round(min(gaps), 3),
        "minimum_vertical": round(min(vertical), 3),
        "animals": dict(actors),
    }


def framing(p):
    """Check before entry triggers fire, and the curtain call under different HUDs."""
    ground = [o for o in p.ob if o[1] == 2899 and o[2] <= 1]
    assert len(ground) == 1 and ground[0][161] == ground[0][532] == 1
    keys = [q for q in p.ob if q[1] == 1916]
    assert not keys
    from .drift import DRAFT, LEFT, RIGHT, START_Y, TOP

    launch = p.ob[p.row_by_slot[p.launch_index]]
    assert launch[1] == 207 and launch[3] == TOP - DRAFT / 2
    assert abs(launch[128] * 30 - (RIGHT - LEFT)) < 0.001
    assert abs(launch[129] * 30 - DRAFT) < 0.001
    assert launch[2] == (RIGHT + LEFT) / 2 and p.m.ys[0, 0] == START_Y
    # Before the fade and move triggers can initialise, the cliff must be
    # parked beyond the opening, including its slanted corners and highlights.
    cliff = p.labels["inlet | dive"]
    offset = p.labels["inlet | first dip"]
    shapes = [q for q in p.ob if q[1] in SHAPES and cliff in tags(q)]
    assert shapes and all(offset in tags(q) for q in shapes)
    first = min(silhouette(q).bounds[0] for q in shapes)
    assert first > (1 - 0.349) * 495 / 0.8
    for b in (0.012, 0.52, 1.27, 1.5, 1.635):
        assert world(p, b)[1][cliff][2] == 0
    garden = p.labels["neritic | glass garden | shore"]
    reef = [q for q in p.ob if q[1] in SHAPES and garden in tags(q)]
    assert reef and all(offset in tags(q) for q in reef)
    nearest = min(silhouette(q).bounds[0] for q in reef)
    assert nearest > (1 - 0.349) * 495 / 0.678
    for beat in (0.013, 1.26, 1.46, 1.64, 3.99):
        location = world(p, beat)[1]
        assert location[garden][2] == 0
    assert abs(location[offset][0] + 1250) < 0.002
    for name, end in (
        ("water | intensity", 0.47),
        ("water | crest", 0),
        ("inlet | last reflected warmth", 0.06),
        ("light | backlight", 0.27),
    ):
        layer = p.labels[name]
        assert world(p, 0)[1][layer][2] == 1
        assert end < world(p, 0.47)[1][layer][2] < 1
        assert abs(world(p, 1.0)[1][layer][2] - end) < 0.002
    a, b = p.skin_bindings[p.launch_index]
    assert 0 < min(silhouette(q).bounds[1] for q in p.ob[a:b] if q[1] in SHAPES)
    assert all(lo > RIGHT for lo, *_ in p.runways)
    key = p.labels["voyage | title"]
    letters = p.credit_letters
    assert len(letters) == 9
    parts = {g: [] for g in letters}
    for q in p.ob:
        for g in set(tags(q)) & parts.keys():
            assert key in tags(q) and not q.get(103) and q[1] in SHAPES
            parts[g].append(q)
    bounds = []
    onset = []
    for i, g in enumerate(letters):
        assert p.labels[f"voyage | letter {i} {'OCEANGATE'[i]}"] == g
        (t,) = [X.beat(q[2]) for q in p.ob if q[1] == 1007 and q[51] == g and q[35] == 1]
        onset.append(t)
        boxes = [silhouette(q).bounds for q in parts[g]]
        bounds.append(
            [
                min(box[0] for box in boxes),
                min(box[1] for box in boxes),
                max(box[2] for box in boxes),
                max(box[3] for box in boxes),
            ]
        )
    assert all(v - u > 0.27 for u, v in pairwise(onset))
    spaces = [v[0] - u[2] for u, v in pairwise(bounds)]
    assert min(spaces) > 0 and max(spaces) == spaces[4]
    # All strokes should be on camera at every entrance and during the hold.
    # Reserve the upper tenth for the progress bar, plus a side buffer.
    clear = float("inf")
    aspects = (4 / 3, 1.55, 16 / 9, 2.0, 2.1)
    for beat in [198.25, *onset, 202.65, 204.1, 205.8, STOP - 0.01]:
        _, gs, _, z = world(p, beat)
        vw = 495 / z
        left = min(X(beat) - vw * 0.349, p.terminal_wall - vw)
        center = camera_y(p, beat)
        for g, box in zip(letters, bounds, strict=True):
            groups = tags(parts[g][0])
            alpha = np.prod([gs[group][2] for group in groups])
            if beat < 199:
                assert alpha == 0
            if beat >= 202.65:
                assert alpha > 0.999 and abs(gs[g][1]) < 0.002, (beat, g, alpha, gs[g])
            if alpha < 0.01:
                continue
            x = sum(gs[z][0] for z in groups)
            y = sum(gs[z][1] for z in groups)
            assert 0.08 * vw < box[0] + x - left < box[2] + x - left < 0.92 * vw
            for aspect in aspects:
                vh = vw / aspect
                clear = min(clear, (center + 0.5 * vh - box[3] - y) / vh)
                assert box[1] + y > center - vh * 0.45
    assert clear > 0.10, clear
    return {
        "inscription": "OCEAN GATE",
        "start_s": round(onset[0] * T, 3),
        "hold_s": round((STOP - 202.65) * T, 3),
        "top_space_percent": round(clear * 100, 2),
        "aspects": aspects,
        "cliff_left_before_triggers": round(first, 2),
        "reef_left_before_triggers": round(nearest, 2),
        "floating_platform": [LEFT, RIGHT, TOP],
        "spawn_y": START_Y,
        "camera_y_change": 0,
    }
