"""Kirizuma: a shallow arched footbridge fragment hung under a real landing.

The deck recalls the torii kasagi (flared ends), the inset key between deck
and arch recalls the gakuzuka plaque, and the openwork spandrel leaves small
bays of negative space. A broken reflection column sits in the arch opening.

Painting only. Local origin is the landing centre, y=0 is the collision line.
Every primitive stays inside x in [-w/2, w/2] and depth 0..min(26, 0.23w),
with y = -s * depth. z stays within 0..17.

Object budget (upper bound, each triangle of a polygon costs 2 shapes):
    one arch  (w <= 153): 61
    two arches (w > 153): 70
"""

import itertools
from random import Random

from vectors import bezier

from .atelier import mist, poly


def _mix(a, b, t):
    a = a.lstrip("#")
    b = b.lstrip("#")
    out = ""
    for i in (0, 2, 4):
        u = int(a[i : i + 2], 16)
        v = int(b[i : i + 2], 16)
        out += f"{max(0, min(255, round(u * (1 - t) + v * t))):02x}"
    return out


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def bridge(p, w, s, b, field, lit, gold):
    s = 1 if s >= 0 else -1
    rng = Random(round(b * 96) * 131 + round(w) * 7 + (3 if s < 0 else 0))

    H = w * 0.5
    D = min(26.0, w * 0.23)  # max depth
    m = 0.5  # side margin
    t = _clamp(0.19 * D, 3.0, 4.4)  # deck thickness
    f = 1.1 * t  # kasagi flare
    ew = _clamp(0.07 * w, 4.0, 9.0)  # end bay (curved strut)
    kh = _clamp(0.2 * D, 3.2, 5.5)  # key height
    rw = _clamp(0.12 * D, 2.2, 3.2)  # arch ring width
    df = D - rw * 0.5 - 0.35  # arch foot (centreline depth)
    X0 = H - m - f - ew  # outer arch feet
    expo = 1.62 + 0.3 * rng.random()
    twin = w > 153

    ink = _mix(field, "02050b", 0.58)
    face = _mix(field, lit, 0.1)
    ring = _mix(_mix(field, gold, 0.3), lit, 0.12)
    post = _mix(field, lit, 0.22)
    key = _mix(gold, lit, 0.12)
    sink = _mix(field, "02050b", 0.35)
    glint = _mix(lit, gold, 0.22)

    def Y(d):
        return -s * d

    # Deck: a kasagi beam whose ends flare outward over the bays.
    top = 0.08
    Xt = H - m
    Xb = Xt - f

    def edge(d):
        return Xt - f * d / t

    poly(p, [(-Xt, Y(top)), (Xt, Y(top)), (Xb, Y(t)), (-Xb, Y(t))], ink, 2, bleed=0.02)
    da, dc = 0.85, t - 0.85
    ea, ec = edge(da) - 1.1, edge(dc) - 1.1
    poly(p, [(-ea, Y(da)), (ea, Y(da)), (ec, Y(dc)), (-ec, Y(dc))], face, 4, bleed=0.02)

    # Curved end struts flow from under the flared deck into the arch feet.
    xs = Xb - 1.0
    for u in (-1, 1):
        pts = bezier(
            (u * xs, t - 0.3),
            (u * xs, t + 0.55 * (df - t)),
            (u * (X0 + 0.45 * (xs - X0)), df),
            (u * X0, df),
            3,
        )
        for (x0, d0), (x1, d1) in itertools.pairwise(pts):
            p.line(x0, Y(d0), x1, Y(d1), 1.9, ink, 2)
        for i in (1,) if twin else (0, 1):
            (x0, d0), (x1, d1) = pts[i], pts[i + 1]
            p.line(x0, Y(d0), x1, Y(d1), 0.8, post, 5, hd=True)

    def arch(cx, xa, n, kwt, posts, nref, kh_, inked):
        dcen = t + kh_ + rw * 0.5
        rise = df - dcen

        def dep(x):
            return dcen + rise * min(1.0, abs(x - cx) / xa) ** expo

        # Ring: ink band, lacquer face, then a broken lit intrados.
        pts = []
        for i in range(n + 1):
            x = cx - xa + 2 * xa * i / n
            pts.append((x, dep(x)))
        for (x0, d0), (x1, d1) in itertools.pairwise(pts):
            p.line(x0, Y(d0), x1, Y(d1), rw, ink, 2)
            p.line(x0, Y(d0), x1, Y(d1), rw * 0.42, ring, 5)
        lo = rw * 0.28
        for i in range(1, n - 1):
            (x0, d0), (x1, d1) = pts[i], pts[i + 1]
            ax, ad = x0 + (x1 - x0) * 0.08, d0 + (d1 - d0) * 0.08
            bx, bd = x0 + (x1 - x0) * 0.92, d0 + (d1 - d0) * 0.92
            p.line(ax, Y(ad + lo), bx, Y(bd + lo), 0.6, lit, 7, hd=True)

        # Openwork spandrel posts; bays between them stay open.
        xpost = []
        for q in posts:
            xpost.append(q * xa)
            for u in (-1, 1):
                x = cx + u * q * xa
                d_bot = dep(x) - rw * 0.5 + 0.25
                p.line(x, Y(t - 0.2), x, Y(d_bot), 1.5, ink, 2)
                p.line(x, Y(t + 0.1), x, Y(d_bot - 0.15), 0.6, post, 5, hd=True)

        # Short lit lips under the deck, one per open bay (never one long line).
        bays = [(kwt + 0.8, xpost[0] - 1.55)]
        if len(xpost) > 1:
            bays.append((xpost[0] + 1.55, xpost[1] - 1.55))
        for u in (-1, 1):
            for x_a, x_b in bays:
                if x_b - x_a > 1.0:
                    p.rect(cx + u * (x_a + x_b) * 0.5, Y(t + 0.4), x_b - x_a, 0.7, lit, 6, hd=True)

        # Inset key at the crown, tapering into the ring like a torii plaque.
        kwb = 0.62 * kwt
        if inked:
            poly(
                p,
                [
                    (cx - kwt, Y(t - 0.3)),
                    (cx + kwt, Y(t - 0.3)),
                    (cx + kwb, Y(t + kh_ + 0.4)),
                    (cx - kwb, Y(t + kh_ + 0.4)),
                ],
                ink,
                9,
                bleed=0.02,
            )
            gi, gt, gb = 0.75, t + 0.35, t + kh_ - 0.2
        else:
            gi, gt, gb = 0.0, t - 0.25, t + kh_ + 0.3
        bw = kwb - (0.5 if inked else 0.0)
        poly(
            p,
            [
                (cx - (kwt - gi), Y(gt)),
                (cx + (kwt - gi), Y(gt)),
                (cx + bw, Y(gb)),
                (cx - bw, Y(gb)),
            ],
            key,
            11,
            bleed=0.02,
        )
        p.rect(cx, Y((gt + gb) * 0.5 + 0.1), 2 * bw * 0.72, (gb - gt) * 0.42, sink, 13, hd=True)

        # Broken reflection column inside the arch opening.
        top_open = dcen + rw * 0.5
        span = D - top_open
        if nref > 2:
            md = top_open + span * 0.5
            mist(p, cx, Y(md), xa * 1.1, -s * span * 0.8, (glint, 0.26), 0, hd=True)
        fracs = (0.3, 0.56, 0.82) if nref > 2 else (0.38, 0.74)
        for j, fr in enumerate(fracs):
            hh = (0.7, 0.6, 0.5)[j]
            dr = min(top_open + span * fr, D - 0.15 - hh * 0.5)
            ratio = _clamp((dr - rw * 0.5 - dcen) / rise, 0.0, 1.0)
            room = 0.7 * xa * ratio ** (1.0 / expo) - 0.4
            L = min(xa * (0.34, 0.24, 0.15)[j] * (0.85 + 0.3 * rng.random()), 2 * room)
            if L < 1.0:
                continue
            slack = max(0.0, room - L * 0.5)
            jx = _clamp((rng.random() - 0.5) * 0.12 * xa, -slack, slack)
            p.rect(cx + jx, Y(dr), L, hh, (glint, (0.62, 0.46, 0.32)[j]), 1, hd=True)

    if not twin:
        kwt = _clamp(0.07 * w, 3.2, 6.0)
        posts = (0.40 + 0.04 * rng.random(), 0.72 + 0.05 * rng.random())
        arch(0.0, X0, 6, kwt, posts, 3, kh, True)
        # Gilt end fittings on the kasagi face.
        for u in (-1, 1):
            p.rect(u * (edge(t * 0.5) - 2.0), Y(t * 0.5), 1.5, t * 0.55, gold, 15, hd=True)
    else:
        g = 0.9
        xa2 = (X0 - g) * 0.5
        kwt = _clamp(0.045 * w, 3.2, 5.0)
        for u in (-1, 1):
            q = 0.55 + 0.06 * rng.random()
            arch(u * (g + xa2), xa2, 5, kwt, (q,), 2, kh * 0.82, False)
        # Short pendant where the two arches meet (stops at the foot line).
        p.line(0, Y(t - 0.2), 0, Y(df), 2.0, ink, 2)
        p.line(0, Y(t + 0.2), 0, Y(df - 0.6), 0.8, post, 5, hd=True)
