"""Kasumi: a wind-swept eave island, cut like a woodblock.

A long torii beam sweeps across the full top. Its left tip lifts in a sori
curl, and its right end is cut on the bias like a kibana beam end. Below it
hangs a lower roof tier, detached by a slit of open water, and an off-centre
keel that tapers to a slanted foot. Both bottom corners stay open.
Two ink kasumi slits, two jade planes and two gold inlays carry the light.
"""

import itertools

from vectors import poly, tri


def keel(p, w, d, s, ink, field, lit, gold, shine):
    # Every vertex keeps clear of the bounds by more than the 0.2 tri bleed.
    side = 0.3
    hw = w * 0.5 - side
    ut = 1.65 + 0.14
    ub = d - side
    D = ub - ut

    def P(fx, fu):
        x = max(-hw, min(hw, fx * w))
        u = max(ut, min(ub, ut + fu * D))
        return (x, -s * u)

    def thick(lo, f):
        # Absolute minimum thickness, given as a fraction of D.
        return max(lo, f * D) / D

    g = 1.1 + 0.5 * max(0.0, min(1.0, (d - 14) / 15))
    tl = thick(1.2, 0.08)

    # --- ink silhouette -------------------------------------------------
    # The eave: flat full-width top, sori upcurl at the left, biased cut at the right.
    eave = [
        (-hw, -s * ut),
        (hw, -s * ut),
        P(0.5, 0.20),
        P(0.43, 0.36),
        P(0.08, 0.46),
        P(-0.20, 0.30),
        P(-0.36, 0.13),
        P(-0.5, tl),
    ]
    poly(p, eave, ink, 0)

    # The keel: offset right, tapering to a slanted foot.
    body = [
        P(-0.20, 0.27),
        P(0.30, 0.34),
        P(0.24, 0.60),
        P(0.18, 0.84),
        P(0.10, 0.96),
        P(0.02, 1.0),
        P(-0.12, 0.88),
        P(-0.15, 0.60),
    ]
    poly(p, body, ink, 0)

    # The lower tier: a second swept blade, separated from the eave by a slit.
    t3 = 0.47 + thick(1.3, 0.08)
    tier = [P(-0.12, 0.42), P(-0.37, 0.47), P(-0.34, t3), P(-0.14, 0.64)]
    poly(p, tier, ink, 1)

    # --- enamel field ---------------------------------------------------
    poly(
        p,
        [P(-0.40, 0.05), P(0.45, 0.05), P(0.38, 0.29), P(0.08, 0.38), P(-0.20, 0.22)],
        field,
        2,
    )
    foot = 1.0 - thick(1.3, 0.10)
    poly(
        p,
        [P(-0.14, 0.47), P(0.21, 0.43), P(0.15, 0.80), P(0.045, foot), P(-0.08, 0.84)],
        field,
        2,
    )
    tri(p, P(-0.17, 0.475), P(-0.30, 0.495), P(-0.18, 0.575), field, 2)

    # --- lit planes -----------------------------------------------------
    band = 0.04 + thick(1.1, 0.075)
    tri(p, P(-0.44, 0.04), P(0.46, 0.04), P(0.40, band), lit, 3)
    tri(p, P(0.20, 0.44), P(0.155, 0.76), P(0.13, 0.47), lit, 3)

    # --- woodblock kasumi cuts (ink) ------------------------------------
    tri(p, P(-0.26, 0.135), P(0.26, 0.19), P(0.0, 0.1625 + thick(0.7, 0.045)), ink, 4)
    tri(p, P(-0.07, 0.50), P(0.04, 0.66), P(-0.035, 0.52), ink, 4)

    # --- gold inlays ----------------------------------------------------
    def stroke(pts, width, col, z):
        for (x, y), (X, Y) in itertools.pairwise(pts):
            p.line(x, y, X, Y, width, col, z)

    stroke([P(-0.32, 0.10), P(-0.18, 0.19), P(0.08, 0.33), P(0.34, 0.25)], g, gold, 6)
    stroke([P(-0.07, 0.78), P(0.03, 0.85), P(0.12, 0.66)], g, gold, 6)

    # --- champagne catches ----------------------------------------------
    y = -s * (ut + 0.04 * D + 0.45)
    p.line(0.05 * w, y, 0.36 * w, y, 0.7, shine, 7)
    a, b = P(-0.30, 0.478), P(-0.19, 0.462)
    p.line(a[0], a[1], b[0], b[1], 0.6, shine, 7)
