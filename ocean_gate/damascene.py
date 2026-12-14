"""Damascene. Gold wire laid into carved jade, and gilt collars at the gate tips.

shaft: a carved current runs the length of a jade post. It rises into an
etched seigaiha wave at the opening edge and settles into a cloud scroll at
the far end. Gold wire is inlaid only in the scrolls and the outer wave.

shrinepins: two tapered gilt collars hug the portal frame near each tip,
set with a thin line of the portal's own enamel.

Static vector art only: no triggers, no glow. Every primitive is checked
against its commissioned bounds (including stroke width) before it is drawn,
so an unusually small post or portal simply loses detail.
"""

import itertools
from math import asin, cos, hypot, radians, sin

from vectors import bezier, gem

from .atelier import streak

BRONZE = "813f2a"
HONEY = "ffbd62"
IVORY = "fff0b7"


def _spiral(cx, cy, r0, r1, a0, a1, n, mirror=1):
    """Points on an arc whose radius eases from r0 to r1 (a scroll when r1 < r0)."""
    pts = []
    for k in range(n + 1):
        t = k / n
        r = r0 + (r1 - r0) * t
        a = radians(a0 + (a1 - a0) * t)
        pts.append((mirror * (cx + r * cos(a)), cy + r * sin(a)))
    return pts


def shaft(p, w, h, u, code, flight, b):
    """Carved and inlaid line on a jade post. Origin at the post centre.

    u=+1 opens upward, u=-1 downward. code quietens the work (no gold wire,
    no highlight lip, fewer arcs). flight and b (the beat) only pick the
    material tones the pane itself uses, and b sets the sway direction.
    """
    if h < 35:
        return
    cap = min(18, 0.82 * w, 0.323 * h)
    # Strict limits with a small safety margin already removed.
    xlim = 0.30 * w - 0.2
    ylim = h / 2 - cap - 2 - 0.2
    if ylim < 5.5 or xlim < 2.2:
        return
    u = 1 if u >= 0 else -1
    night = 27 <= b < 42 or 62 <= b < 80 or 96 <= b < 112 or 141 <= b < 155
    if code:
        groove, lip, wire, eye = "090f28", None, None, "ce864a"
    elif b > 174.6:
        groove, lip, wire, eye = "210b22", "f9a760", "f0ab4f", "ffe8af"
    elif flight:
        groove, lip, wire, eye = "041e31", "85ebd6", "e5a352", "ffe093"
    elif night:
        groove, lip, wire, eye = "06172f", "5fa7b3", "e5a352", "ffe093"
    elif 111 <= b <= 128 or b > 176:
        groove, lip, wire, eye = "110e27", "5fb3a3", "e5a352", "ffe093"
    else:
        groove, lip, wire, eye = "031d2d", "6fcbac", "e5a352", "ffe093"

    gw = min(2.0, max(0.9, 0.07 * w)) * (0.8 if code else 1)
    ww = max(0.5, 0.4 * gw)
    lw = 0.42

    # Work in (x, s): s runs along the post toward the opening edge, y = u * s.
    def fits(pts, pad):
        return all(abs(x) + pad < xlim and abs(s) + pad < ylim for x, s in pts)

    def run(pts, r, c, z, dx=0.0, hd=None):
        # p.line extends each end by 0.06 and spreads r/2 sideways.
        pad = r / 2 + 0.07
        for (x1, s1), (x2, s2) in itertools.pairwise(pts):
            seg = ((x1 + dx, s1), (x2 + dx, s2))
            if fits(seg, pad):
                p.line(x1 + dx, u * s1, x2 + dx, u * s2, r, c, z, hd=hd)

    def bead(x, s, d, c, z, hd=None):
        if fits(((x, s),), d / 2 + 0.05):
            p.dot(x, u * s, d, c, z, hd=hd)

    top = ylim - 0.4
    bottom = -top

    # 1. Etched seigaiha wave at the opening edge.
    R = min(0.24 * w, xlim - gw / 2 - 0.3, 0.42 * top)
    if R >= 2.2:
        sc = top - R - gw / 2 - 0.1
        radii = (1,) if code or w < 19 else (1, 0.55)
        for j, f in enumerate(radii):
            arc = _spiral(0, sc, R * f, R * f, 0, 180, max(3, round(5 * f)))
            run(arc, gw * (1 if j == 0 else 0.85), groove, 5)
            if j == 0 and wire:
                run(arc, ww, wire, 7)
            if j == 1 and lip:
                run(arc, lw, lip, 6, dx=0.3 * gw, hd=True)
        gx, gy = 0.24 * R, 0.42 * R
        if fits(((0, sc),), max(gx, gy) / 2 + 0.05):
            gem(p, 0, u * sc, gx, gy, eye, 8, hd=not code)
        spine_end = sc - 0.12 * R
    else:
        spine_end = top - gw

    # 2. Cloud scroll at the far end: two curls parting from the current.
    start = bottom + gw
    rc = min(0.085 * w, 0.16 * top)
    if rc >= 2.15 and (flight or b > 176):
        st = bottom + rc + gw / 2 + 0.1
        join = st + 1.05 * rc
        if join + 6 < spine_end:
            for side in (-1, 1):
                curl = [(0, join), *_spiral(1.3 * rc, st, rc, 0.42 * rc, 150, -180, 7, side)]
                run(curl, gw * 0.9, groove, 5)
                if wire:
                    run(curl[1:], ww, wire, 7)
                    bead(*curl[-1], max(0.8, 1.6 * ww), eye, 8, hd=True)
            start = join

    # 3. The current itself: one or two slow S-curves, carved with a lit lip.
    span = spine_end - start
    if span > 5:
        pieces = 2 if span > 120 else 1
        sg = 1 if int(abs(b) * 2) % 2 == 0 else -1
        d = span / pieces
        A = 0.33 * w * min(1.0, d / 60)
        n = max(3, min(6, round(d / 19)))
        for i in range(pieces):
            a0 = start + i * d
            pts = bezier((0, a0), (sg * A, a0 + d / 3), (-sg * A, a0 + 2 * d / 3), (0, a0 + d), n)
            run(pts, gw, groove, 4)
            if lip:
                run(pts, lw, lip, 6, dx=0.3 * gw, hd=True)
        if pieces == 2 and wire and flight:
            # A single small curl leaves the current where the two curves meet.
            sm = start + d
            rk = min(0.075 * w, 0.2 * d)
            knot = [(0, sm), *_spiral(1.6 * rk, sm, rk, 0.4 * rk, 180, -120, 6, -sg)]
            run(knot, gw * 0.85, groove, 5)
            run(knot[1:], ww, wire, 7)
            bead(*knot[-1], max(0.8, 1.6 * ww), eye, 8, hd=True)


def shrinepins(p, w, h, c):
    """Tapered gilt collars with an enamel inlay near both tips of a portal.

    w and h are the HALF width and height; c is the portal hex colour.
    """
    if w < 6 or h < 14:
        return
    xl = 0.79 * w - 0.15
    lo, hi = 0.60 * h + 0.15, 0.95 * h - 0.15

    def fits(pts, pad):
        return all(abs(x) + pad < xl and lo < abs(y) - pad and abs(y) + pad < hi for x, y in pts)

    def seg(a, q, r, col, z, hd=None):
        if fits((a, q), r / 2 + 0.07):
            p.line(a[0], a[1], q[0], q[1], r, col, z, hd=hd)

    # An ellipse running along the enamel band of the solid frame.
    ae, be = 0.805 * w, 0.893 * h
    t0 = asin(min(0.99, 0.648 * h / be))
    t1 = asin(min(0.99, 0.832 * h / be))
    n = 4
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    thick, fine = min(2.5, 0.13 * w), 0.55

    def width(f):
        return fine + (thick - fine) * f**1.25

    for j in (-1, 1):
        for s in (-1, 1):

            def at(t, off=0.0, j=j, s=s):
                cx, sy = cos(t), sin(t)
                nx, ny = s * be * cx, j * ae * sy
                m = hypot(nx, ny) or 1
                return s * ae * cx + off * nx / m, j * be * sy + off * ny / m

            for k in range(n):
                wid = width((k + 0.5) / n)
                a, q = ts[k], ts[k + 1]
                # Bronze bed, set slightly toward the rim for depth.
                seg(at(a, 0.3), at(q, 0.3), wid + 0.5, BRONZE, 0)
                if k == 0:
                    # Fine end as a pointed taper running under the next segment.
                    A, Q = at(a), at(q + 0.5 * (ts[2] - ts[1]))
                    ws = width(1.5 / n)
                    if fits((A, Q), ws / 2 + 0.05):
                        streak(p, A[0], A[1], Q[0], Q[1], ws, HONEY, 1)
                else:
                    seg(at(a), at(q), wid, HONEY, 1)
                if k >= 2:
                    seg(at(a), at(q), wid * 0.42, c, 2)
                    seg(at(a, 0.32 * wid), at(q, 0.32 * wid), 0.36, IVORY, 4, hd=True)
            # Two gold cloisons divide the enamel into three cells.
            for f in (1 / 3, 2 / 3):
                t = ts[2] + (ts[4] - ts[2]) * f
                half = 0.3 * width((2 + 2 * f) / n)
                seg(at(t, -half), at(t, half), 0.4, HONEY, 3)
            x, y = at(ts[4] - 0.25 * (ts[4] - ts[3]), 0.2)
            if fits(((x, y),), 0.5):
                p.dot(x, y, 0.9, IVORY, 5, hd=True)
