"""Check the opaque foreground against the route, using decoded group moves.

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


def foreground(p, extent):
    a, b = extent
    members = p.ob[a:b]
    assert all(o[1] in set(SHAPES) | {1888} and o.get(20) == 40 for o in members)
    assert all(o[24] >= 3 for o in members)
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
        elif i in ORBS:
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


def review(p, label=None, step=24, strict=True):
    silhouettes = {s.extent: foreground(p, s.extent) for s in p.shots}
    assert len(silhouettes) == 6
    pts = landmarks(p)
    xs = [q[0] for q in pts]
    samples = defaultdict(list)
    stats = {}
    mistakes = []
    guide = p.labels["inlet | inscription"]
    for s in p.shots:
        for t in range(round(step * s.start), 1 + round(step * s.end)):
            samples[t / step].append(s)
        for b in (s.start, s.peak, s.release, s.end):
            samples[b].append(s)
    title_bounds = []
    for v in p.ob:
        if (
            v.get(20) == 27
            and v[1] in SHAPES
            and guide in map(int, str(v.get(57, "")).split("."))
            and v[1] != 3621
        ):
            title_bounds.append(silhouette(v))
    title = geo.union_all(title_bounds)
    assert title_bounds
    clear = {
        "player": (999, 0),
        "indicator": (999, 0),
        "portal": (999, 0),
        "orb": (999, 0),
        "speed": (999, 0),
        "title": (999, 0),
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
                    if num in ORBS
                    else "speed"
                    if num in SPEED
                    else "indicator"
                )
                ax, ay = px - xx, y - yy
                shape = geo.LineString([(ax, ay - h), (ax, ay + h)]) if h else geo.Point(ax, ay)
                keep(name, surface.distance(shape) - r, beat, (num, s.kind))
            if beat < 2.19 and gs[guide][2] > 0.07:
                keep(
                    "title",
                    surface.distance(
                        translate(title, gs[guide][0] + gs[guide + 1][0] - xx, gs[guide][1] - yy)
                    ),
                    beat,
                    s.kind,
                )
            if abs(beat - s.peak) < 0.001:
                key = f"{s.peak:.3f} {s.kind}"
                stats[key] = (
                    round(xx - x + p.ob[s.extent[0]][2], 1),
                    round(yy + p.ob[s.extent[0]][3], 1),
                )
            if g[2] > 0.9 and any(abs(a - beat) < 0.137 for a, *_ in CUTS):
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
        "masks": len(p.shots),
        "phrases": len(peaks),
        "front_coverage_pct": peaks,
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
