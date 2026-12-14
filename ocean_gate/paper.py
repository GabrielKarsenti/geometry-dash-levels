"""Use one native facet where the two altitude halves are redundant.

Only interior paint passes here. The sockets, controls, collision contours,
bounding rectangles and the entire course are separate. When a right corner
or symmetric crest fits, choose the largest inscribed GD triangle and keep
the calibrated endpoints. A freehand contour keeps its original split.
"""

from math import atan2, degrees, hypot

import shapely

from vectors import tri as split


def tri(p, a, b, c, color, z=0, *, bleed=0.016, **kw):
    tol = 0.215 / p.s
    best = None
    score = 10
    for x, y, t in ((a, b, c), (b, c, a), (c, a, b)):
        dx, dy = y[0] - x[0], y[1] - x[1]
        w = hypot(dx, dy)
        if w * p.s < 0.11:
            continue
        u, v = dx / w, dy / w
        l = (t[0] - x[0]) * u + (t[1] - x[1]) * v
        h = (t[1] - x[1]) * u - (t[0] - x[0]) * v
        if abs(h) * p.s < 0.12 or l < -0.0001 or l > w + 0.0001:
            continue
        # Eliminate a sliver at a nearly perpendicular corner.
        # Positive 693 has its vertical side on the right in local space.
        dev = min(abs(l), abs(w - l))
        if dev <= tol and dev <= 0.085 * w and dev < score:
            end, base = (x, l) if l > w / 2 else (y, l - w)
            best = (693, (end[0] + t[0]) / 2, (end[1] + t[1]) / 2, base, h, degrees(atan2(v, u)))
            score = dev
        # Stitch symmetric halves into a single isosceles primitive. The
        # midpoint lies on the shorter leg, so lower the crown rather
        # than slide either endpoint past the authored silhouette.
        ratio = 2 * abs(l - w * 0.5) / w
        if ratio > 0.10:
            continue
        alt = h / (1 + ratio)
        dev = hypot(l - w * 0.5, h - alt)
        if dev < score and dev < tol and abs(alt) * p.s > 0.11:
            best = (
                3628,
                (x[0] + y[0] - v * alt) * 0.5,
                (x[1] + y[1] + u * alt) * 0.5,
                w,
                alt,
                degrees(atan2(v, u)),
            )
            score = dev
    if best is None:
        return split(p, a, b, c, color, z, bleed=bleed, **kw)
    kind, x, y, w, h, angle = best
    p.combined = getattr(p, "combined", 0) + 1
    p.shape(kind, x, y, w, h, color, z, angle, **kw)


def trimmed(p, pts, color, z, **kw):
    bleed = kw.pop("bleed", 0.2)
    if len(pts) == 3:
        tri(p, *pts, color, z, bleed=bleed, **kw)
        return
    poly = shapely.Polygon(pts)
    if not poly.is_valid:
        poly = poly.buffer(0)
    for q in shapely.constrained_delaunay_triangles(poly).geoms:
        tri(p, *list(q.exterior.coords)[:3], color, z, bleed=bleed, **kw)
