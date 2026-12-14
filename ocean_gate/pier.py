"""Ocean gate piers. A drop-in replacement for joinery.face.

One family of lacquered surfaces (same rim, same inset keyline, same brass) with
a different material and silhouette per biome. Local y is up, the panel is
centred on its origin, and every piece stays inside [-w/2, w/2] x [-h/2, h/2].
z runs 0..45 relative: body 0, interior 1..31, playable rim 40..45 on top.

Seigaiha are laid back to front. Each row is a set of complete nested discs
(3621, gold / jade alternating) and one field-coloured rect then clips the
bottoms of that whole row before the next row is laid in front of it. No
quarter-arc sprites (1830 / 1837) anywhere.
"""

from itertools import pairwise
from math import cos, hypot, pi, radians, sin

from .atelier import streak

# Family pigments, shared with regalia.py.
INK = "0a1424"
KEEL = "06202a"
FOAM = "d8fff8"
LAV_DEEP = "5e4a80"
LAV = "b5a6ee"
LAV_HI = "ffe2ff"
BRASS = "b07a3c"
GOLDS = ("a8763a", "c48d42", "dcaa58")  # back, middle and front row of a wave
VERMILION = "8e3a30"
ROSE = "9a5a5e"
WARM = "4c2a36"
# Additive light. One alpha per hue so each stays a single channel.
LAMP = ("ffb060", 0.2, True)
TEAL_GLOW = ("37e6d6", 0.28, True)
LAV_GLOW = ("ba89ff", 0.28, True)
EMBER_GLOW = ("ff7a3a", 0.16, True)
CRACK = ("7fd0d8", 0.4)
FLOOD = (KEEL, 0.45)
WATERLINE = ("90ffef", 0.2)

# Body and inlay per biome. Neighbouring scenes share pigments where they can.
MAT = {
    "opening": ("15313a", "0f4140"),
    "harbor": ("15313a", "1d4148"),
    "koi": ("1b1a3e", "2e4562"),
    "dive": ("0e2c46", "17405e"),
    "memory": ("1a2436", "2e4562"),
    "manta": ("0b3134", "0f4140"),
    "glass": ("0e2c46", "17405e"),
    "furnace": ("29152a", "3f1d2c"),
    "whale": ("122744", "2e4562"),
    "bay": ("1d4148", "17505c"),
    "ship": ("36202e", WARM),
}

RINGS = (1.0, 0.8, 0.6, 0.4)
RICH = (1.0, 0.8, 0.62, 0.44, 0.24)


def biome(b):
    if b < 12:
        return "opening"
    for end, kind in (
        (28, "harbor"),
        (40, "koi"),
        (64, "dive"),
        (80, "memory"),
        (96, "manta"),
        (112, "glass"),
        (128, "furnace"),
        (144, "whale"),
        (160, "memory"),
        (176, "bay"),
    ):
        if b < end:
            return kind
    return "ship"


def light(p, name, fallback):
    """A named scene light when the palette has locked it, else a fixed pigment."""
    return p.lights.get(name, fallback)


def mid(a, b):
    return (a + b) * 0.5


def split(u, lo, hi, bh):
    """Band beside the playable edge, and the shaft for the rest of the panel."""
    bh = min(bh, hi - lo)
    if u > 0:
        return (hi - bh, hi), (lo, hi - bh)
    return (lo, lo + bh), (lo + bh, hi)


def reach_of(u, shaft):
    """Edge of the shaft nearest the play, and the direction away from it."""
    return (shaft[1] if u > 0 else shaft[0]), -u


# ---------------------------------------------------------------- primitives


def keyline(p, w, lo, hi, field, body, z, m=1.2, t=0.9):
    """Inset frame: a field rect with the body re-laid inside it. Two pieces."""
    if w < 10 or hi - lo < 4:
        return
    p.rect(0, mid(lo, hi), w - 2 * m, hi - lo, field, z)
    p.rect(0, mid(lo, hi), w - 2 * m - 2 * t, hi - lo - 2 * t, body, z + 1)


def niche(p, x, y0, wd, ht, frame, inner, z, glow=None):
    """Round-headed recess standing on y0, ht tall including its head. Four pieces."""
    ht = max(ht, wd)
    stem = ht - wd * 0.5
    p.rect(x, y0 + stem * 0.5, wd, stem, frame, z)
    p.dot(x, y0 + stem, wd, frame, z)
    m = min(1.3, wd * 0.14)
    iw = wd - 2 * m
    p.rect(x, y0 + m + (stem - m) * 0.5, iw, stem - m, inner, z + 1)
    p.dot(x, y0 + stem, iw, inner, z + 1)
    if glow:
        p.glow(x, y0 + ht * 0.45, wd * 0.8, ht * 0.7, glow[0], z + 2, glow[1], hd=True)


def current(p, x0, y0, x1, y1, amp, turns, width, c, z, phase=0.0, hd=None):
    """A sine ribbon of overlapping tapered strokes, fine at both tips."""
    n = max(4, round(turns * 4))
    dx, dy = x1 - x0, y1 - y0
    d = hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    pts = []
    for i in range(n + 1):
        t = i / n
        o = amp * sin(phase + 2 * pi * turns * t)
        pts.append((x0 + dx * t + nx * o, y0 + dy * t + ny * o))
    for k, ((ax, ay), (bx, by)) in enumerate(pairwise(pts)):
        gx, gy = (bx - ax) * 0.18, (by - ay) * 0.18
        if k > 0:
            ax, ay = ax - gx, ay - gy
        if k < n - 1:
            bx, by = bx + gx, by + gy
        wk = width * (0.55 + 0.45 * sin(pi * (k + 0.5) / n))
        streak(p, ax, ay, bx, by, wk, c, z, hd=hd)


def crack(p, cx, cy, box, j, z, n=3, hd=None):
    """A few straight fractures from one point, stopped short of the box."""
    x0, x1, y0, y1 = box
    if x1 - x0 < 6 or y1 - y0 < 4:
        return
    cx = min(max(cx, x0 + 2), x1 - 2)
    cy = min(max(cy, y0 + 1), y1 - 1)
    a0 = (j * 53) % 360
    for k, da in enumerate((0, 131, 238)[:n]):
        a = radians(a0 + da + (j * 17) % 23)
        dx, dy = cos(a), sin(a)
        t = 42.0
        if dx > 1e-6:
            t = min(t, (x1 - cx) / dx)
        elif dx < -1e-6:
            t = min(t, (x0 - cx) / dx)
        if dy > 1e-6:
            t = min(t, (y1 - cy) / dy)
        elif dy < -1e-6:
            t = min(t, (y0 - cy) / dy)
        t *= 0.9
        if t < 2:
            continue
        p.line(cx, cy, cx + dx * t, cy + dy * t, 0.8, CRACK, z, hd=True if hd or k > 0 else None)


# ------------------------------------------------------------------ seigaiha


def plan_waves(wid, height, rmax, cap):
    """Rows, radius and fans per row that fit the box within a fan budget."""
    for rows in (3, 2, 1):
        r = min(rmax, height / (2 + 0.5 * (rows - 1)))
        if r < 5.5:
            continue
        n = min(int(wid / (2 * r)), (cap + rows // 2) // rows)
        if n >= (3 if rows > 1 else 2):
            return rows, r, n
    return None


def waves(p, cx, base, rows, r, n, field, z, sill, rich=False):
    """Gold seigaiha set in jade, standing on a sill at `base`.

    Rows interlock at half a radius, alternate rows shift by one radius, and
    every row is clipped at its own centre line by a single shared rect. The
    lowest circle touches `base` exactly: nothing leaves the box.
    """
    s = r * 0.5
    wid = 2 * r * n
    rings = RICH if rich else RINGS
    top = base + r * (2 + 0.5 * (rows - 1))
    for k in range(rows):
        y = top - r - k * s
        m = n - k % 2
        gold = GOLDS[k + 3 - rows]
        zz = z + 6 * k
        last = k == rows - 1
        for i in range(m):
            x = cx + (i - (m - 1) * 0.5) * 2 * r
            for q, f in enumerate(rings):
                p.dot(x, y, 2 * r * f, gold if q % 2 == 0 else field, zz + q, hd=True if q > 1 else None)
            if last and not rich:
                p.dot(x, y, 0.44 * r, gold, zz + 4, hd=True)
        if last:
            p.rect(cx, y - r * 0.5, wid + 0.6, r, sill, zz + 5)
            p.rect(cx, y, wid, .88,light(p,"leaf",GOLDS[0]), zz+6,hd=True)
        else:
            p.rect(cx, y - r * 0.5, wid, r, field, zz + 5)


def shrine_band(p, w, lo, hi, field, z, cap, rmax, sill, rail=None):
    """A brass-framed jade cartouche of gold waves with carved bracket ends."""
    height = hi - lo
    plan = plan_waves(w - 8.4, height - 2.6, rmax, cap)
    if not plan:
        return False
    rows, r, n = plan
    wid = 2 * r * n
    cw = wid + 2.4
    p.rect(0, mid(lo, hi), cw, height - 0.6, BRASS, z)
    p.rect(0, mid(lo, hi), cw - 1.8, height - 2.4, field, z + 1)
    waves(p, 0, lo + 1.2, rows, r, n, field, z + 2, sill, rich=rows * n - rows // 2 <= 12)
    f = (w - cw) * 0.5
    if f >= 7 and height >= 9:
        # Hijiki bracket: a bearing block, a lacquered arm, a curled kibana tip.
        c = min(6.0, height * 0.3, f * 0.5)
        ya = hi - max(2.2, c * 0.6) - 0.4
        arm = min(f - 2.5, 14.0)
        for s in (-1, 1):
            x0 = s * cw * 0.5
            p.rect(x0 + s * 2.2, ya - 1.6, 4.4, 3.2, GOLDS[0], z + 24)
            p.rect(x0 + s * arm * 0.5, ya + 0.4, arm, 1.4, BRASS, z + 25)
            xc = x0 + s * (arm - c * 0.5)
            p.dot(xc, ya - 0.2, c, BRASS, z + 26, hd=True)
            p.dot(xc - s * c * 0.13, ya - 0.2 - c * 0.15, c * 0.72, sill, z + 27, hd=True)
            if rail:
                p.rect(s * (cw * 0.5 + f * 0.5), lo + height * 0.3, f - 2, 1.2, rail, z + 22)
            if f >= 12 and height >= 14:
                # Gilt corner shoes at the outer corners of the band.
                for yc, d in ((lo + 0.8, 1), (hi - 0.8, -1)):
                    p.rect(s * (w * 0.5 - 2.0), yc + d * 2.9, 1.2, 4.6, BRASS, z + 23, hd=True)
                    p.rect(s * (w * 0.5 - 4.3), yc + d * 0.6, 4.6, 1.2, BRASS, z + 23, hd=True)
    return True


# --------------------------------------------------------------------- biomes


def deck(p, w, j, lo, hi, body, field, flooded):
    """Lantern causeway boards: seams, iron straps and one warm lamp niche."""
    height = hi - lo
    if height < 6 or w < 20:
        return
    keyline(p, w, lo, hi, field, body, 2)
    inner = w - 4.4
    if flooded and height >= 12:
        p.rect(0, lo + 0.9 + height * 0.17, inner, height * 0.34, FLOOD, 3)
        p.rect(0, lo + 0.9 + height * 0.34, inner, 0.6, WATERLINE, 9, hd=True)
    for k, f in enumerate((0.42, 0.72) if height > 20 else (0.55,)):
        p.rect(0, lo + height * f, inner, 0.7, KEEL, 4, hd=k > 0)
    n = 0 if w < 64 else 2 if w < 150 else 4
    half = (w - 8) * 0.5
    xs = [half * (2 * (i + 0.5) / n - 1) for i in range(n)]
    for x in xs:
        p.rect(x, mid(lo, hi), 2.6, height - 1.8, field, 5)
        p.rect(x - 0.7, mid(lo, hi), 0.5, height - 2.6, GOLDS[0], 6, hd=True)
    if height >= 15 and w >= 40:
        gap = xs[1] - xs[0] if n > 1 else w * 0.5
        x = (-0.5, 0, 0.5)[j % 3] * half if n == 4 else 0
        wd = min(9.0, height * 0.45, gap * 0.5)
        niche(p, x, lo + 2.0, wd, height - 4.4, field, WARM, 7, glow=LAMP)


def trestle(p, w, u, shaft, field):
    """Pier piles with braced bays, lit from the causeway above."""
    sl, sh = shaft
    height = sh - sl
    near, away = reach_of(u, shaft)
    pw = max(3.5, min(9.0, w * 0.075))
    n = 3 if w > 120 else 2
    x0 = w * 0.5 - pw * 0.5 - 1.6
    xs = [-x0 + k * 2 * x0 / (n - 1) for k in range(n)]
    for x in xs:
        p.rect(x, mid(sl, sh), pw, height - 0.6, field, 3)
        p.rect(x - pw * 0.28, mid(sl, sh), 0.6, height - 1.4, GOLDS[0], 4, hd=True)
    p.rect(0, near + away * 1.8, w - 2.4, 3.0, field, 6)
    p.rect(0, near + away * 3.0, w - 3.4, 0.6, GOLDS[0], 7, hd=True)
    gap = xs[1] - xs[0] - pw
    bay = min(height - 8, gap * 0.95, 64)
    if bay > 10 and gap > 8:
        y1 = near + away * 4.5
        y2 = near + away * (4.5 + bay)
        for k in range(n - 1):
            a = xs[k] + pw * 0.5 + 1.4
            c = xs[k + 1] - pw * 0.5 - 1.4
            p.line(a, y1, c, y2, 1.8, field, 5, hd=k > 0)
            p.line(a, y2, c, y1, 1.8, field, 5, hd=k > 0)
        p.rect(0, y2 + away * 1.2, 2 * x0, 1.6, field, 5, hd=True)
        p.glow(0, mid(y1, y2), w * 0.7, bay, LAMP[0], 2, LAMP[1], hd=True)


def harbor(p, w, u, j, lo, hi, b, tall, body, field, span, opening=False):
    band, shaft = split(u, lo, hi, 32 if tall else hi - lo)
    plank = MAT["harbor"][1]
    if not (opening and shrine_band(p, w, *band, MAT["opening"][1], 2, 11, 8.0, sill=body)):
        deck(p, w, j, *band, body, plank, flooded=u > 0 and not tall and not span)
    if tall and shaft[1] - shaft[0] > 20 and w >= 40:
        trestle(p, w, u, shaft, plank)


def opening(p, w, u, j, lo, hi, b, tall, body, field, span):
    harbor(p, w, u, j, lo, hi, b, tall, body, field, span, opening=True)


def koi(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Twin currents: a rose and a gold ribbon weaving through each other."""
    band, shaft = split(u, lo, hi, 24 if tall else hi - lo)
    bl, bh = band
    height = bh - bl
    keyline(p, w, bl, bh, field, body, 2)
    if height >= 9 and w >= 40:
        amp = min(height * 0.2, 5.5)
        wd = min(2.4, height * 0.14)
        xm = w * 0.5 - 4
        turns = max(1.0, round(w / 70) * 0.5)
        y = mid(bl, bh)
        current(p, -xm, y, xm, y, amp, turns, wd, ROSE, 5, j * 0.7)
        current(p, -xm, y, xm, y, amp, turns, wd * 0.8, GOLDS[0], 6, j * 0.7 + pi, hd=True)
    if tall and w >= 40:
        near, away = reach_of(u, shaft)
        reach = min(shaft[1] - shaft[0] - 8, 150)
        if reach > 30:
            amp = min(w * 0.22, 16)
            y1, y2 = near + away * 4, near + away * (4 + reach)
            current(p, 0, y1, 0, y2, amp, 1.0, 2.2, ROSE, 4)
            current(p, 0, y1, 0, y2, amp, 1.0, 1.8, GOLDS[0], 4, pi, hd=True)


def dive(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Fast water: one keyline and long tapered grooves. Nothing near the route."""
    keyline(p, w, lo, hi, field, body, 2)
    band, shaft = split(u, lo, hi, 14 if tall else hi - lo)
    if tall:
        sl, sh = shaft
        p.rect(0, sh if u > 0 else sl, w - 4.4, 1.4, field, 4)
        if sh - sl > 16:
            n = 1 if w < 70 else 2 if w < 150 else 3
            for k in range(n):
                x = (k - (n - 1) * 0.5) * (w - 8) / n
                streak(p, x, sl + 4, x, sh - 4, 2.0, field, 4, hd=k > 0 and b >= 48)
    bl, bh = band
    if b < 48 and bh - bl >= 8 and w >= 50:
        y = mid(bl, bh)
        streak(p, -w * 0.36, y - 1, w * 0.1, y + 1, 1.4, field, 5, hd=True)
        streak(p, -w * 0.05, y + 1.5, w * 0.38, y - 0.5, 1.2, field, 5, hd=True)


def manta(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Hero shrine: jade cartouche of gold seigaiha, vermilion nuki, arched window."""
    band, shaft = split(u, lo, hi, 36 if tall else hi - lo)
    if not shrine_band(p, w, *band, field, 2, 17, 9.5, sill=body, rail=VERMILION):
        keyline(p, w, *band, field, body, 2)
    sl, sh = shaft
    if not (tall and sh - sl > 24 and w > 40):
        return
    near, away = reach_of(u, shaft)
    reach = min(sh - sl, 150)
    pw = max(4.0, min(8.0, w * 0.06))
    xp = w * 0.5 - pw * 0.5 - 2.5
    for s in (-1, 1):
        p.rect(s * xp, mid(sl, sh), pw + 1.4, sh - sl - 1, BRASS, 3, hd=True)
        p.rect(s * xp, mid(sl, sh), pw, sh - sl - 1, field, 4)
        p.rect(s * xp, near + away * 2.2, pw + 3.6, 3.2, GOLDS[0], 6)
    wd = min(w * 0.42, 46.0, 2 * (xp - pw) - 8, reach - 12)
    if wd > 10:
        ht = min(reach - 12, wd * 1.7)
        y0 = near + away * 6 if away > 0 else near - 6 - ht
        niche(p, 0, y0, wd, ht, BRASS, INK, 7, glow=TEAL_GLOW)
        stem = max(ht, wd) - wd * 0.5
        for s in (-1, 1):
            p.rect(s * wd * 0.18, y0 + 1.3 + (stem - 1.3) * 0.5, 0.9, stem - 1.3, field, 10, hd=True)
    p.glow(0, near + away * reach * 0.5, w * 0.8, reach * 0.8, TEAL_GLOW[0], 2, TEAL_GLOW[1], hd=True)


def glass(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Sea glass: twin cold currents, then a single fracture per pane."""
    band, shaft = split(u, lo, hi, 20 if tall else hi - lo)
    bl, bh = band
    keyline(p, w, bl, bh, field, body, 2)
    height = bh - bl
    if height >= 8 and w >= 30:
        y = mid(bl, bh)
        for d in (-1, 1):
            yy = y + d * height * 0.18
            streak(p, -w * 0.4, yy, w * 0.4, yy, 1.0, field, 4, hd=d > 0)
        cx = ((j * 0.37) % 1 - 0.5) * (w - 16)
        crack(p, cx, y, (-w * 0.5 + 3, w * 0.5 - 3, bl + 1.6, bh - 1.6), j, 6)
    sl, sh = shaft
    if tall and sh - sl > 20 and w >= 40:
        near, away = reach_of(u, shaft)
        n = max(1, min(4, int(w // 60)))
        pane = (w - 4) / (n + 1)
        for k in range(1, n + 1):
            p.rect((k / (n + 1) - 0.5) * (w - 4), mid(sl, sh), 2.0, sh - sl - 1, field, 3)
        drop = min((sh - sl) * 0.5, 60)
        p.rect(0, near + away * drop, w - 4.4, 1.6, field, 3)
        i = j % (n + 1)
        x = ((i + 0.5) / (n + 1) - 0.5) * (w - 4)
        y = near + away * drop * 0.5
        box = (x - pane * 0.5 + 2.5, x + pane * 0.5 - 2.5, *sorted((near + away * 2, near + away * (drop - 2))))
        crack(p, x, y, box, j + 1, 4, hd=True)


def furnace(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Furnace pagoda: banked ember slits; tiered eaves with lit undersides."""
    band, shaft = split(u, lo, hi, 22 if tall else hi - lo)
    bl, bh = band
    keyline(p, w, bl, bh, field, body, 2)
    height = bh - bl
    sw = min(w - 10, w * 0.74)
    if height >= 8 and sw > 10:
        ys = (mid(bl, bh),) if height < 18 else (bl + height * 0.36, bl + height * 0.64)
        for y in ys:
            p.rect(0, y, sw, 1.4, VERMILION, 4)
            p.rect(0, y, sw * 0.92, 0.5, light(p, "embers", "ff974e"), 5, hd=True)
        p.glow(0, mid(bl, bh), sw, height * 0.8, EMBER_GLOW[0], 3, EMBER_GLOW[1], hd=True)
    sl, sh = shaft
    if tall and sh - sl > 24 and w >= 44:
        near, away = reach_of(u, shaft)
        p.rect(0, mid(sl, sh), max(4.0, w * 0.14), sh - sl - 0.6, field, 2)
        n = max(0, min(3, int((min(sh - sl, 150) - 8) // 34)))
        for i, y in enumerate(sorted(near + away * (10 + 34 * k) for k in range(n))):
            rw = (w - 10) * (1 - 0.15 * i)
            p.glow(0, y - 6, rw * 0.7, 8, EMBER_GLOW[0], 3, EMBER_GLOW[1], hd=True)
            p.rect(0, y, rw, 2.2, field, 5)
            p.rect(0, y + 0.9, rw - 2, 0.5, GOLDS[0], 6, hd=True)
            for s in (-1, 1):
                p.oval(s * (rw * 0.5 - 2.6), y + 1.2, 6.0, 2.2, field, 5, s * 18)


def whale(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Cold deep: one long arched bone, and a hanging rib cage on tall walls."""
    band, shaft = split(u, lo, hi, 18 if tall else hi - lo)
    bl, bh = band
    keyline(p, w, bl, bh, field, body, 2)
    height = bh - bl
    if height >= 8 and w >= 40:
        xm = w * 0.5 - 5
        y = bl + height * 0.42
        lift = min(height * 0.3, 4.0)
        bw = min(2.0, height * 0.16)
        streak(p, -xm, y, 0, y + lift, bw, field, 4)
        streak(p, 0, y + lift, xm, y, bw, field, 4)
        streak(p, -xm * 0.6, y + lift * 0.6 + bw * 0.5, xm * 0.15, y + lift + bw * 0.5, 0.5, WATERLINE, 5, hd=True)
    sl, sh = shaft
    if tall and sh - sl > 30 and w >= 44:
        near, away = reach_of(u, shaft)
        reach = min(sh - sl - 4, 150)
        p.rect(0, near + away * reach * 0.5, 2.4, reach, field, 3)
        xm = w * 0.5 - 4
        n = min(3, int((reach - 22) // 30) + 1) if reach >= 22 else 0
        for k in range(n):
            y = near + away * (18 + 30 * k)
            for s in (-1, 1):
                mx, my = s * xm * 0.55, y + away * 2.5
                streak(p, s * 1.2, y, mx, my, 2.0, field, 4, hd=k > 0)
                streak(p, mx, my, s * xm, y - away * 12, 1.6, field, 4, hd=k > 0)


def bay(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Open bay: a small airy wave cartouche and a round window onto the water."""
    band, shaft = split(u, lo, hi, 28 if tall else hi - lo)
    if not shrine_band(p, w, *band, field, 2, 9, 7.0, sill=body, rail=GOLDS[0]):
        keyline(p, w, *band, field, body, 2)
    sl, sh = shaft
    if tall and sh - sl > 30 and w >= 48:
        near, away = reach_of(u, shaft)
        reach = min(sh - sl - 6, 140)
        for s in (-1, 1):
            p.rect(s * (w * 0.5 - 4), mid(sl, sh), 3.0, sh - sl - 1, field, 3)
        wd = min(w * 0.5, 60.0, reach - 8)
        if wd > 12:
            ht = max(wd, min(reach - 8, wd * 1.4))
            y0 = near + away * 4 if away > 0 else near - 4 - ht
            niche(p, 0, y0, wd, ht, field, light(p, "upper", "3d6695"), 4)


def ship(p, w, u, j, lo, hi, b, tall, body, field, span):
    """Last ship: hull planking with a gilt strake; junk sails on tall walls."""
    band, shaft = split(u, lo, hi, 20 if tall else hi - lo)
    bl, bh = band
    height = bh - bl
    near_b = bh if u > 0 else bl
    far_b = bl if u > 0 else bh
    if height >= 6 and w >= 20:
        p.rect(0, near_b - u * 3.0, w - 2.4, 1.0, GOLDS[0], 4)
        for k, f in enumerate((0.3, 0.55) if height > 18 else (0.45,)):
            p.rect(0, near_b - u * (4 + (height - 4) * f), w - 2.4, 0.8, field, 3, hd=k > 0)
        p.rect(0, far_b + u * 1.4, w - 2.4, 2.8, field, 3)
    sl, sh = shaft
    if tall and sh - sl > 24 and w >= 36:
        near, away = reach_of(u, shaft)
        sw = w - 6
        p.rect(0, mid(sl, sh), sw, sh - sl - 2, field, 2)
        p.rect(0, mid(sl, sh), 2.2, sh - sl - 0.6, INK, 3)
        reach = min(sh - sl - 6, 170)
        sag = 2.4
        for k in range(6):
            y = near + away * (8 + 26 * k)
            if 26 * k + 8 > reach:
                break
            p.line(-sw * 0.5 + 1.5, y, 0, y - sag, 1.2, VERMILION, 4, hd=k > 2)
            p.line(0, y - sag, sw * 0.5 - 1.5, y, 1.2, VERMILION, 4, hd=k > 2)
        lit = min(sh - sl, 120)
        p.glow(0, near + away * lit * 0.5, sw * 0.8, lit * 0.8, LAMP[0], 1, LAMP[1], hd=True)


def memory(p, w, u, lo, hi, tall, body, field):
    """Identical in both seals: one lane line, two end stops, nothing else."""
    band, shaft = split(u, lo, hi, 12 if tall else hi - lo)
    bl, bh = band
    if w >= 14:
        y = mid(bl, bh)
        p.rect(0, y, w - 8, 1.2, field, 3)
        for s in (-1, 1):
            p.rect(s * (w * 0.5 - 2.4), y, 1.6, bh - bl - 1, field, 3)
    sl, sh = shaft
    if tall and sh - sl > 16 and w >= 40:
        for s in (-1, 1):
            p.rect(s * w * 0.25, mid(sl, sh), 1.4, sh - sl - 6, field, 3)


def column(p, w, u, lo, hi, kind, body, field):
    """Narrow tall piers: a keyline, a single spine and a few ties."""
    keyline(p, w, lo, hi, field, body, 2, m=1.0, t=0.8)
    height = hi - lo
    if height < 12:
        return
    if kind == "koi":
        current(p, 0, lo + 4, 0, hi - 4, min(w * 0.2, 6.0), max(1.0, round(height / 60) * 0.5), 1.8, ROSE, 4)
    else:
        spine = GOLDS[0] if kind in ("opening", "manta", "bay") else field
        streak(p, 0, lo + 4, 0, hi - 4, min(2.4, w * 0.1), spine, 4)
    near, away = (hi, -1) if u > 0 else (lo, 1)
    for k in range(3):
        y = near + away * (14 + 44 * k)
        if y - lo < 6 or hi - y < 6:
            break
        p.rect(0, y, w - 4, 1.2, field, 5, hd=k > 0)


STYLES = {
    "opening": opening,
    "harbor": harbor,
    "koi": koi,
    "dive": dive,
    "manta": manta,
    "glass": glass,
    "furnace": furnace,
    "whale": whale,
    "bay": bay,
    "ship": ship,
}


# ----------------------------------------------------------------------- rim


def rim(p, w, h, s, t):
    """The playable lip: jade above, lavender below. 1.2..3.8 units deep."""
    e = s * h * 0.5
    top = s > 0
    p.rect(0, e - s * (t + 0.5), w, 1.0, KEEL if top else INK, 40, hd=True)
    p.rect(0, e - s * t * 0.5, w, t, light(p, "jade", "166364") if top else LAV_DEEP, 41, hd=True)
    p.rect(0, e - s * t * 0.36, w, t * 0.72, light(p, "crest", "69dfd1") if top else LAV, 42)
    p.rect(0, e - s * 0.4, w, 0.8, FOAM if top else LAV_HI, 43)
    glow = TEAL_GLOW if top else LAV_GLOW
    p.glow(0, e - s * t, w, 2 * t, glow[0], 44, glow[1], hd=True)
    if w > 90:
        for d in (-1, 1):
            streak(
                p,
                d * w * 0.16,
                e - s * t * 0.62,
                d * w * 0.42,
                e - s * t * 0.42,
                0.9,
                light(p, "cold", "90ffef"),
                45,
                hd=True,
            )


def face(p, w, h, u, b, j, span=False, shaft=False):
    """Clad a panel in place without moving either physical edge."""
    kind = biome(b)
    body, field = MAT[kind]
    if kind in ("opening","bay","manta","harbor"):
        body=light(p,"panel",body)
    p.rect(0, 0, w, h, body, 0, hd=False)
    t = min(3.2, h * 0.2)
    edges = (u, -u) if span else (u,)
    hi = h * 0.5 - (t + 1.2 if 1 in edges else 0.8)
    lo = -h * 0.5 + (t + 1.2 if -1 in edges else 0.8)
    if hi - lo >= 4 and w >= 8:
        tall = shaft or h >= 64
        with p.place(z=1):
            if kind == "memory":
                memory(p, w, u, lo, hi, tall, body, field)
            elif tall and w < 40:
                column(p, w, u, lo, hi, kind, body, field)
            else:
                STYLES[kind](p, w, u, j, lo, hi, b, tall, body, field, span)
    for s in edges:
        rim(p, w, h, s, t)
