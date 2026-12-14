"""The shrine's dragon blows a rolling wake upstream.

Large tongues leave the jaws in amber, curl into turquoise breakers and
dissolve into small whitecaps. Each painted wavelet belongs to one of
the old collision centres. Leave open water between the distant curls.
"""

SURF = (1597, 1598, 1599, 1600, 1601, 1603, 1604, 1605, 1606, 1607, 1608)
FIRE = (1610, 1611, 1612, 1615)


def stream(f, n):
    """One filament small at the mouth, expanding to cold spray."""
    from .emissaries import fan, thread

    # The ribbon is continuous across four separate moving surfaces.
    low = (
        -0.58,
        -0.5,
        -0.63,
        -0.89,
        -0.72,
        -0.52,
        -0.63,
        -0.87,
        -0.92,
        -0.74,
        -0.85,
        -0.93,
        -0.57,
        -0.74,
        -0.81,
        -0.67,
        -0.31,
    )
    high = (
        -0.47,
        0.12,
        0.59,
        0.96,
        0.57,
        0.72,
        0.96,
        0.87,
        0.48,
        0.68,
        0.97,
        0.74,
        0.42,
        0.76,
        0.89,
        0.66,
        0.04,
    )
    middle = (
        -0.52,
        -0.23,
        -0.05,
        0.17,
        0.27,
        0.31,
        0.23,
        0.05,
        -0.24,
        -0.21,
        -0.08,
        0.04,
        0.12,
        0.13,
        -0.01,
        -0.15,
        -0.18,
    )
    edge, shade, base, glint = (
        ("197ea7", "8d3422", "f4b14c", "ffe396"),
        ("b54423", "8d3422", "de782b", "ffe396"),
        ("ec6131", "8d3422", "f4b14c", "fff5da"),
        ("b54423", "992f26", "de782b", "fff5da"),
    )[n]
    x = (-1.085, -0.53, 0, 0.53, 1.085)
    lo, top, under, over = [
        [(x[i], q[4 * n + i] + offset * (0.28 if 4 * n + i in (0, 16) else 1)) for i in range(5)]
        for q, offset in ((low, 0), (high, 0), (middle, -0.146), (middle, 0.085))
    ]
    for j in range(4):
        a, b = j, j + 1
        f.tri(lo[a], top[a], top[b], edge, 1)
        f.tri(lo[a], top[b], lo[b], shade, 1)
        f.tri(under[a], top[a], over[b], base, 3)
        f.tri(under[a], over[b], under[b], glint, 4)
        f.tri(under[a], over[a], over[b], glint, 4)
    thread(f, top, 0.049, "ffe396" if n else "81ebee", 5)
    thread(f, lo, 0.04, "de782b" if n else "42ad94", 4, True)
    if n == 3:
        # The lower filament lands between the two jaws.
        f.tri((0.29, -0.44), (1.32, -0.365), (0.68, 0.146), "ffb341", 6)
        f.tri((0.68, -0.03), (1.29, -0.36), (0.26, -0.21), "fff5da", 7)
    f.s.limb("tongue")
    if n == 0:
        fan(
            f,
            (0.49, 0.66),
            [(1, 0.48), (0.36, 1.13), (-0.36, 1.14), (-1.15, 0.52), (-0.26, 0.83)],
            ["42ad94", "81ebee", "fff5da", "147ed7"],
            6,
        )
        f.tri((0.23, 0.35), (-1.34, 0.31), (-0.52, 0.56), "ffe396", 7)
    elif n == 1:
        fan(
            f,
            (0.31, 0.69),
            [(0.83, 0.31), (-0.44, 1.27), (-0.91, 1), (-0.38, 0.96), (-0.03, 0.49)],
            ["de782b", "ffe396", "fff5da", "ec6131"],
            6,
        )
        f.tri((0.59, -0.38), (-0.52, -1.11), (-0.13, -0.56), "de782b", 6)
    elif n == 2:
        fan(
            f,
            (0.32, 0.68),
            [(0.98, 0.2), (-0.24, 1.17), (-1.13, 0.77), (-0.24, 0.9), (-0.1, 0.44)],
            ["b54423", "ffb341", "ffe396", "de782b"],
            6,
        )
        f.tri((-0.24, 0.26), (-1.12, 0.74), (-0.43, 0.3), "ffe396", 7)
        f.tri((0.67, -0.18), (-0.43, -0.66), (0.02, -0.26), "de782b", 7)
    else:
        fan(
            f,
            (0.21, 0.24),
            [(1, 0.0), (0.01, 1.02), (-1.25, 0.6), (-0.18, 0.65), (-0.82, 0.27)],
            ["992f26", "de782b", "ffe396", "ec6131"],
            6,
        )
        f.tri((0.36, -0.32), (-0.63, -1.07), (-0.42, -0.55), "ec6131", 6)
        f.seam((-0.64, -0.16), (0.95, -0.21), 0.048, "fff5da", 8, True)
    f.s.limb()


def carve(f, source):
    if source in FIRE:
        stream(f, FIRE.index(source))
        return
    n = SURF.index(source)
    shadow, dark, mid, sky, rim = ("0f2953", "10566b", "147ed7", "42ad94", "81ebee")
    if n in {2, 5, 9}:
        sky, mid = "42ad94", "197ea7"
    elif n in {1, 4, 10}:
        dark, mid, sky, rim = "114671", "197ea7", "3eb3bd", "a6f8e8"
    h = (0.91, 0.98, 1.19, 1.06, 0.93, 1.18, 1.05, 0.96, 0.99, 1.20, 1.1)[n]
    left, right = (-1.39, -0.42), (1.38, -0.33)
    flare = h > 1.11
    crown = (-0.22 if flare else 0.03, h)
    cheek = (0.52, 0.76)
    claw = (-0.73, 0.42)
    body = (-0.04, -0.09)
    curl = (-0.41, 0.06)
    base = (-0.41, -0.84)
    heel = (0.57, -0.75)
    f.tri(left, claw, body, dark, 1)
    f.tri(body, claw, crown, sky, 2)
    f.tri(body, crown, cheek, mid, 2)
    f.tri(body, cheek, right, dark, 2)
    f.tri(left, body, base, mid if flare else dark, 2)
    f.tri(body, base, heel, shadow, 2)
    f.tri(right, body, heel, dark, 2)
    # The stream rolling over the hollow in the wave.
    f.tri(left, (-0.68, -0.36), (0.57, 0.08), mid, 3)
    f.tri((-0.53, -0.35), right, (0.34, -0.6), mid, 3)
    f.tri(claw, (-0.03, 0.56), curl, shadow, 4)
    f.tri(claw, (-0.07, 0.53), crown, rim, 5)
    f.tri((0.84, 0.21), crown, cheek, sky, 4)
    f.seam(crown, cheek, 0.082, rim, 5)
    f.seam(cheek, right, 0.056, rim, 5, True)
    f.s.limb("tongue")
    if flare:
        tip = (-0.94, 0.96)
        hook = (-0.84, 0.52)
        f.tri(crown, tip, (-0.14, 0.58), rim, 7)
        f.tri((-0.25, 0.76), tip, hook, "fff5da", 8)
        f.tri(crown, tip, (0.25, 0.78), "fff5da", 9)
        f.tri(hook, tip, (-1.22, 0.47), rim, 9)
        f.seam((-0.49, 0.25), (-0.18, 0.43), 0.06, "fff5da", 9, True)
    elif n in (0, 4, 7):
        f.tri((-0.9, 0.29), (-0.3, 0.94), (0.2, 0.73), sky, 7)
        f.tri((-0.72, 0.38), (-0.32, 0.96), (0.12, 1.0), rim, 7)
        f.tri(crown, (-0.32, 0.96), (0.65, 0.55), "fff5da", 8)
    else:
        tip, hook = (-0.74, 0.76), (-1.25, 0.28)
        f.tri(crown, tip, (-0.14, 0.58), rim, 7)
        f.tri((-0.25, 0.76), tip, hook, sky, 8)
        f.tri(crown, tip, (0.25, 0.78), "fff5da", 9)
        if n in (3, 6, 10):
            f.tri(crown, (0.89, 1.07), (0.54, 0.32), rim, 7)
    f.s.limb()


def spring(p):
    """Follow the rising chin down to a glint when the snout meets the flame."""
    from canvas import T
    from layout import X

    from .atelier import pivot
    from .shoals import plan

    jaw = p.builtins[plan().lookup[1618]]
    flame = p.builtins[plan().lookup[1615]]
    anchors = p.companions(jaw)
    (rise,) = [o for o in p.builtins if o[1] == 901 and o[51] in anchors and o[29] == 35]
    assert abs(jaw[2] - flame[2] - 51.3) < 0.01 and flame[3] - jaw[3] == 5
    stroke = p.group("shrine | white-hot current")
    t, d = X.beat(rise[2]), rise[10] / T
    with p.place(jaw[2] - 25.6, jaw[3] - 9.1, g=anchors, z=-32, layer=31):
        anchor = pivot(p)
        with p.place(g=stroke):
            p.glow(-2, 17, 26, 47, "ffb341", 0, 0.34, hd=True)
            p.shape(3628, -2, 18, 9, 39, "de782b", 1, 177)
            p.shape(3628, -2, 22, 7, 34, "ffb341", 2, 5)
            p.line(0, 0.4, -2.7, 16, 2.33, "ffe396", 3)
            p.line(-2.7, 16, -1, 35.7, 1.59, "fff5da", 3)
    p.alpha(t - 1, stroke, 0)
    p.alpha(t - 0.108, stroke, 1, 0.112)
    p.scale(t, stroke, anchor, 0.117, d, ease=rise[30])
    p.alpha(t + d - 0.13, stroke, 0, 0.129)


def inspect(p):
    """Check the entire steam plume, including the moving tongue's junction."""
    import numpy as np
    from scipy.spatial import ConvexHull

    from layout_groups import tags

    from .clearwater import sweep
    from .schoolcheck import points
    from .shoals import plan

    g = p.labels["shrine | white-hot current"]
    i = plan().lookup[1618]
    jaw = p.ob[i]
    parent = set(p.companions(jaw))
    parts = [q for q in p.ob if g in tags(q)]
    assert all(set(tags(q)) == parent | {g} for q in parts)
    (control,) = [q for q in p.ob if q.get(51) == g and q[1] == 2067]
    (center,) = [q for q in p.ob if control[71] in tags(q)]
    assert set(tags(center)) == parent | {control[71]}
    (lift,) = [q for q in p.ob if q[1] == 901 and q[51] in parent and q[29] == 35]
    assert all(lift[k] == control[k] for k in (2, 10, 30))
    assert 0 < control[150] == control[151] < 1
    assert len(parts) == 5 and [q[1] for q in parts if not q.get(103)] == [3628, 3628, 211, 211]
    origin = (jaw[2], jaw[3])
    v = np.vstack(
        # Bound even the transparent corners of the additive glow.
        [points((q | {1: 211}) if q[1] == 1888 else q, origin) for q in parts]
        + [np.array([[center[2] - jaw[2], center[3] - jaw[3]]])]
    )
    gap = sweep()[i].gap(v[ConvexHull(v).vertices])
    assert gap > 4, gap
    idx = [plan().lookup[s] for s in (*SURF, *FIRE)]
    assert all(k in p.swimmers and k not in p.volley for k in idx)
    return {
        "jaw_clearance": round(gap, 4),
        "attached": True,
        "tongues": len(idx),
        "surface_objects": sum(p.skin_bindings[k][1] - p.skin_bindings[k][0] for k in idx),
    }
