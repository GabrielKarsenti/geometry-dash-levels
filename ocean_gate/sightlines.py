"""Check the reef silhouettes against the route, using decoded group moves.

Cache the exact transformed outlines once per unique flat. This does not
assume that the preview image agrees with the game sprite for every portal.
Transparent bloom, game shaders, the HUD and native particle trails aren't
modeled. Positions of player and action cues are relative to their masks.
"""

import json
from bisect import bisect_left, bisect_right
from collections import defaultdict
from math import cos, isfinite, radians, sin
from pathlib import Path

import shapely as geo
from shapely.affinity import translate

from board import world
from layout import X
from render_plan import ORBS, PORTALS, SPEED
from view_motion import camera_y

from .atelier import shape_size
from .curtains import CUTS

SHAPES = {
    211: ((-1, -1), (1, -1), (1, 1), (-1, 1)),
    693: ((-1, -1), (1, -1), (1, 1)),
    3628: ((-1, -1), (1, -1), (0, 1)),
    3624: ((-1, 0), (0, -1), (1, 0), (0, 1)),
    3621: tuple((cos(radians(n * 10)), sin(radians(n * 10))) for n in range(36)),
}


def silhouette(q):
    """Match the axis convention of the native drawing API."""
    w, h = shape_size(q)
    w *= -0.5 if q.get(4) else 0.5
    h *= -0.5 if q.get(5) else 0.5
    ang = -radians(q.get(6, 0))
    a, b = cos(ang), sin(ang)
    return geo.Polygon(
        [(q[2] + a * w * u - b * h * v, q[3] + b * w * u + a * h * v) for u, v in SHAPES[q[1]]]
    )


def check_tooth(k, o, parts, cut):
    """Read the exported contours in the moving frame of this collider.

    The entire old hit circle must fit inside the opaque, reduced-detail
    foundation. The *outer* surface of every decorative facet must leave
    space for both player bodies and spider transfers.
    """
    import numpy as np
    from shapely.geometry.polygon import orient

    from .clearwater import sweep

    c = sweep()[k]
    assert all(q[1] in SHAPES for q in parts)
    assert all(q[24] == 1 and q[25] < -12 for q in parts)
    x, y = o[2], o[3]
    r = 13.5 * o[32]
    assert abs(r - c.radius) < 0.001
    core = geo.union_all([silhouette(q) for q in parts if not q.get(103) and q[25] == parts[0][25]])
    painted = geo.union_all([silhouette(q) for q in parts])
    # Distance to the nearest interior or exterior boundary gives the
    # inradius about this exact center, with no polygon approximation.
    center = geo.Point(x, y)
    assert core.covers(center) and core.boundary.distance(center) >= r, (
        k,
        r,
        core.boundary.distance(center),
    )
    from .wakes import SWIMMERS

    # The school has six silhouettes. Measure the actual readback rather
    # than comparing a painted fluke to the old static gemstone outline.
    hull = geo.get_coordinates(painted.convex_hull) - [x, y]
    reach = np.linalg.norm(hull, axis=1).max() / r
    assert reach <= (3.25 if cut.design in SWIMMERS else 1.58), (k, reach, cut.design)

    def separation(shape):
        outline = orient(shape.convex_hull, sign=1)
        return c.gap(np.array(outline.exterior.coords[:-1]) - [x, y])

    gap = separation(painted)
    assert gap > 1, (k, gap, cut)
    return gap


def edge_layers(p, rows):
    """Both high drawing planes stay completely clear of the two retired cards."""
    upper = [q for q in rows[p.start_rows : p.cut_index] if q.get(24, 1) > 1]
    assert not p.route.musicboxes and not upper
    assert not any(q.get(20) == 37 for q in rows[p.start_rows : p.cut_index])
    # Only the tiny portal symbols and the restored input cues can sit on
    # the positive half of the player plane. No screen furniture is allowed.
    assert all(
        q.get(20) in {33, 36} for q in rows[p.start_rows :] if q.get(24) == 1 and q.get(25, 0) >= 0
    )
    reef = [q for q in rows[p.start_rows :] if q.get(20) == 40 and not q.get(36)]
    assert not reef, "retired border layer"
    sweeps = [q for q in rows[p.start_rows :] if q.get(20) in (41, 42) and not q.get(36)]
    covers = [q for q in sweeps if (q[24], q.get(25, 0)) >= (1, 0)]
    assert not p.curls and not sweeps and not covers
    supports = [q for q in rows[p.start_rows : p.cut_index] if q.get(20) == 38 and 24 in q]
    assert supports and all((q[24], q.get(25, 0)) < (1, 0) for q in supports)
    return {
        "overlay_masks": len(covers),
        "moving_ink_below_player": len(sweeps),
        "memory_brush_groups": sum(len(parts) for _, height, parts in p.curls.values() if height),
        "flight_brush_groups": sum(len(parts) for _, height, parts in p.curls.values() if not height),
        "memory_card_elements": len(upper),
        "background_reef_objects": len(reef),
        "support_art_below_player": len(supports),
    }


def last_flight(p):
    """Compare the actual ship center to the moving manta's clasp.
    Read the pivots, alpha fades and hill transform from serialized triggers.
    This is an offline projection. The engine controls the final camera pan.
    """
    from math import hypot

    from canvas import T
    from layout_groups import tags

    mount, swim, slope, origin, fingers, lo, hi = p.carry
    binds = {mount, swim, slope}
    fin_roots = [(fin, root) for fin, root in fingers]
    for label in ("ribbon tail", "near wing", "far wing"):
        fin = p.labels["flight | " + label]
        roots = {q[71] for q in p.ob if q[1] == 1346 and q[51] == fin}
        assert len(roots) == 1
        fin_roots.append((fin, roots.pop()))
    still_parts = [q for q in p.ob[lo:hi] if not q.get(36)]
    # Draw order is lexicographic. The tail spray lives one entire layer
    # behind the rider. Within-layer order restarts at -100 on each layer.
    assert all(
        binds.issubset(tags(q)) and -100 <= q[25] < 100 and (q[24], q[25]) < (1, 0) for q in still_parts
    )
    for fin, root in fin_roots:
        (anchor,) = [q for q in still_parts if root in tags(q)]
        assert not anchor.get(103) and fin not in tags(anchor)
        assert any(fin in tags(q) and not q.get(103) for q in still_parts)
    # The actual two pivots, not a proxy image, specify the center.
    x1, y1 = p.pivots[fingers[0][1]]
    x2, y2 = p.pivots[fingers[1][1]]
    center = ((x1 + x2) * 0.5, (y1 + y2) * 0.5 + 23)
    assert abs(x2 - x1 - 18) < 0.001 and hypot(center[0] - origin[0], center[1] - origin[1]) < 0.001
    sun = next(
        q
        for q in p.ob
        if q[1] == 3621
        and not q.get(103)
        and p.labels["sunset | sun"] in tags(q)
        and shape_size(q)[0] > 110
    )
    terminal = p.finish_x
    assert all(q[2] <= terminal for q in p.ob if q.get(36))
    assert not any(binds.intersection(tags(o)) for o in p.ob[: p.start_rows])

    def position(xy, groups, gs):
        return tuple(xy[j] + sum(gs[g][j] for g in groups) for j in (0, 1))

    def angles(rots):
        return [sum(t for r, t, _ in rots.get(fin, ()) if r == root) for fin, root in fingers]

    _, g0, r0, _ = world(p, 185.05)
    assert all(abs(abs(t) - 59) < 0.001 for t in angles(r0))
    start = position(center, binds, g0)
    assert start[0] + 80 < X(185.05) and start[1] + 45 < p.m.at(185.05)
    peak = 0
    crosses = []
    straight = []
    # Both tips have folded in. The new wall is more than eighteen beats
    # away, so the side shot tracks the actual straight dash.
    for k in range(211):
        beat = 186.49 + k / 120
        _, gs, rots, _ = world(p, beat)
        x, y = position(center, binds, gs)
        px, py = X(beat), p.m.at(beat)
        peak = max(peak, hypot(x - px, y - py))
        assert gs[mount][2] > 0.99 and max(map(abs, angles(rots))) < 0.001
        sx, sy = position((sun[2], sun[3]), tags(sun), gs)
        if beat >= 187.39:
            assert gs[p.tide_out][2] == 0 and gs[p.gate_out][2] == 0
        # Compare the original dash trajectory and the decoded art.
        baseline = p.course_trace.at(beat)
        if px <= terminal:
            assert py == baseline
        straight.append(hypot(px - sx, baseline - sy))
        if hypot(px - sx, py - sy) < shape_size(sun)[0] / 2:
            assert all(gs[g][2] > 0.98 for g in tags(sun))
            crosses.append((hypot(px - sx, py - sy), beat))
    dist, beat = min(crosses)
    assert min(straight) < shape_size(sun)[0] / 2
    assert 187.94 < beat < 188.06 and dist < 3 and peak < 0.5 and len(crosses) > 60, (
        beat,
        dist,
        peak,
        len(crosses),
    )
    return {
        "samples": 211,
        "motion_pivots": len(fin_roots),
        "grip_units_max": round(peak, 4),
        "sun_center_units_min": round(dist, 4),
        "crossing_beat": round(beat, 4),
        "crossing_sec": round(T * beat, 3),
        "estimated_on_sun_sec": round(len(crosses) * T / 120, 3),
        "straight_min_units": round(min(straight), 4),
        "camera": "Straight dash to the chase shot. Offline projection only.",
    }


def foreground(p, extent):
    a, b = extent
    members = p.ob[a:b]
    assert all(o[1] in set(SHAPES) | {1888} and o.get(20) == 40 for o in members)
    assert all(o[24] < 1 for o in members)
    return geo.union_all([silhouette(v) for v in members if v[1] != 1888])


def landmarks(p):
    pts = []
    for o in p.builtins:
        i = o[1]
        half_height = 0
        if i in PORTALS:
            # Check the full enamel opening including the rising gold caps.
            # A rounded vertical envelope is conservative even at full extension.
            rad = max(12.5, 18.95 * o.get(128, 1) + 1.8)
            half_height = max(0, 45 * o.get(129, 1) + 13 - 0.45 * rad)
        elif i in ORBS and i != 3027:
            rad = 21 * o.get(32, 1)
        elif i in SPEED:
            rad = 22
            half_height = max(0, 16 * o.get(129, 1) + 7 - 0.48 * rad)
        elif i in (3628, 3624) and o.get(20) == 3:
            rad = 8
        else:
            continue
        pts.append((o[2], o[3], rad, i, half_height))
    return sorted(pts)


def current_review(p, label, step, strict):
    """Check both traces, transitions, safe camera margins and trigger coverage."""
    import numpy as np

    from board import ease
    from canvas import T

    from .dissolve import ARCS, SCENES
    from .riptides import SEALS

    edges = edge_layers(p, p.ob)
    assert not p.shots and not p.route.musicboxes
    assert len(SEALS) == 4 and len(p.gallery) == 22
    zooms = [(at, q) for at, k, q in p.tween if k == 1913]
    m = p.m
    invalid = []
    margin = {}
    sample_count = 0
    for beat in np.arange(0.01, p.hide_at, 1 / step):
        sample_count += 1
        zoom = 0.8
        for at, q in zooms:
            if beat < at:
                break
            prog = ease((beat - at) * T / q[10] if q[10] else 1, q.get(30, 0))
            zoom += prog * (q[371] - zoom)
        j = min(len(m.b) - 1, round(beat / m.step))
        cy = camera_y(p, beat)
        for lane in (0, 1):
            if not isfinite(y := m.ys[lane, j]):
                continue
            r = max(m.rad[lane, j], 12)
            for aspect in (1.55, 16 / 9):
                half = 495 / zoom / aspect * 0.5
                room = half - abs(y - cy) - r
                key = f"player{lane + 1}_aspect{aspect:.3f}"
                margin[key] = min(
                    margin.get(key, (999, 0.0)), (round(float(room), 3), round(float(beat), 3))
                )
                if room < 0:
                    invalid.append((key, round(beat, 3), float(room)))
    for beat, (a, b, c, d) in ARCS.items():
        for t, value in ((a - 0.01, 1), ((b + c) / 2, 0), (d + 0.01, 1)):
            _, gs, _, _ = world(p, t)
            assert all(abs(gs[k][2] - value) < 0.01 for k in p.foreground), (beat, t)
        assert all(st + hold < a or st > d for st, hold in p.route.touches)
    report = {
        "sample_count": sample_count,
        "masks": edges["overlay_masks"],
        "camera_clearance": margin,
        "final_flight": last_flight(p),
        "background_sea_fans": len(p.shots),
        "phrases": len(SCENES),
        "plate_changes": [i.beat for i in SCENES[1:]],
        "dark_rests": len(ARCS),
        "issues": len(invalid),
        "examples": invalid[:6],
        "edges": edges,
    }
    print(report, flush=True)
    if strict:
        assert not invalid, margin
    if label:
        Path(f"checks/{label}-sightlines.json").write_text(json.dumps(report, indent=2))
    return report


def review(p, label=None, step=24, strict=True):
    if not p.shots:
        return current_review(p, label, step, strict)
    silhouettes = {s.extent: foreground(p, s.extent) for s in p.shots}
    assert len(silhouettes) == 6
    pts = landmarks(p)
    xs = [q[0] for q in pts]
    samples = defaultdict(list)
    stats = {}
    mistakes = []
    for s in p.shots:
        for t in range(round(step * s.start), 1 + round(step * s.end)):
            samples[t / step].append(s)
        for b in (s.start, s.peak, s.release, s.end):
            samples[b].append(s)
    clear = {
        "player": (999, 0),
        "indicator": (999, 0),
        "portal": (999, 0),
        "orb": (999, 0),
        "speed": (999, 0),
    }
    covers = []

    def keep(tag, d, beat, detail):
        if d < clear[tag][0]:
            clear[tag] = (float(d), float(beat))
        if d < (7 if tag == "player" else 1):
            mistakes.append((tag, round(d, 2), round(beat, 3), detail))

    for beat, parts in sorted(samples.items()):
        _, gs, _, zoom = world(p, beat)
        x = X(beat)
        surfaces = []
        k = round(beat / p.m.step)
        cy = camera_y(p, beat)
        vw = 495 / zoom
        inbounds = pts[bisect_left(xs, x - 22) : bisect_right(xs, x + 231)]
        for s in parts:
            g = gs[s.g]
            delta = gs[s.glide]
            if g[2] < 0.012 or beat < s.start - 0.001 or beat > s.end + 0.001:
                continue
            assert not (64.19 < beat < 72.42 or 144.1 < beat < 152.2)
            xx, yy = g[0] + delta[0], g[1] + delta[1]
            surface = silhouettes[s.extent]
            for lane, y in enumerate(p.m.ys[:, k]):
                if isfinite(y):
                    rad = p.m.rad[lane, k]
                    assert 0 < rad < 30
                    keep(
                        "player",
                        surface.distance(geo.Point(x - xx, y - yy)) - max(15, rad),
                        beat,
                        (lane, s.kind),
                    )
            for px, y, r, num, h in inbounds:
                name = (
                    "portal"
                    if num in PORTALS
                    else "orb"
                    if num in ORBS and num != 3027
                    else "speed"
                    if num in SPEED
                    else "indicator"
                )
                ax, ay = px - xx, y - yy
                shape = geo.LineString([(ax, ay - h), (ax, ay + h)]) if h else geo.Point(ax, ay)
                keep(name, surface.distance(shape) - r, beat, (num, s.kind))
            if abs(beat - s.peak) < 0.001:
                key = f"{s.peak:.3f} {s.kind}"
                stats[key] = (
                    round(xx - x + p.ob[s.extent[0]][2], 1),
                    round(yy + p.ob[s.extent[0]][3], 1),
                )
            if g[2] > 0.39 and any(abs(a - beat) < 0.137 for a, *_ in CUTS):
                surfaces.append(translate(surface, xx - x, yy))
        if surfaces:
            mask = geo.union_all(surfaces)
            for aspect in (1.55, 16 / 9):
                window = geo.box(-vw * 0.349, cy - vw / aspect / 2, vw * 0.651, cy + vw / aspect / 2)
                amt = mask.intersection(window).area / window.area
                covers.append((beat, aspect, amt))
    peaks = []
    for a, release, _, __, style, edges, reach in CUTS:
        top = max((r for b, ar, r in covers if ar == 1.55 and abs(b - a) < 0.137), default=0)
        peaks.append((a, style, edges, round(top * 100, 2)))
    report = {
        "sample_count": len(samples),
        "masks": edge_layers(p, p.ob)["overlay_masks"],
        "final_flight": last_flight(p),
        "background_sea_fans": len(p.shots),
        "phrases": len(peaks),
        "sea_fan_coverage_pct": peaks,
        "min_clearance_units": {k: (round(float(d), 3), round(t, 3)) for k, (d, t) in clear.items()},
        "issues": len(mistakes),
        "examples": mistakes[:10],
    }
    print(report)
    if strict:
        assert len(stats) == len(p.shots)
        assert all(a > 0 for *_, a in peaks)
        assert not mistakes, mistakes[:4]
    if label:
        Path(f"checks/{label}-sightlines.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    import sys

    from .proof import readback

    review(readback(sys.argv[1]), sys.argv[1])
