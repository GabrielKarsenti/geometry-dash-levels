"""Fast procedural preview of the original data. Flat colors and highlights are drawn with Skia.
Player symbols and native interactives are simplified, asset-free guides.
"""

import math
from functools import lru_cache

import skia
from PIL import Image

from board import world
from route import X
from view_motion import camera_y, markers, visible

UNIT = skia.Rect.MakeXYWH(-0.5, -0.5, 1, 1)


def poly(pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    return p.close()


SHAPES = {
    3624: poly([(-0.5, 0), (0, -0.5), (0.5, 0), (0, 0.5)]),
    3628: poly([(-0.5, -0.5), (0.5, -0.5), (0, 0.5)]),
    693: poly([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5)]),
    3629: poly([(-0.5, 0), (-0.25, 0.5), (0.25, 0.5), (0.5, 0), (0.25, -0.5), (-0.25, -0.5)]),
    3625: poly([(-0.5, -0.5), (0.4, -0.5), (0.5, -0.4), (0.5, 0.5), (-0.4, 0.5), (-0.5, 0.4)]),
    1837: skia.Path()
    .moveTo(0.5, -0.5)
    .lineTo(-0.5, -0.5)
    .arcTo(skia.Rect.MakeXYWH(-0.5, -1.5, 2, 2), 180, -90, False)
    .close(),
}
PORTALS = {
    12: "65dc55",
    13: "ef4384",
    660: "5ad7ff",
    745: "d6e1ed",
    111: "ffbc42",
    47: "ff4c43",
    1331: "cf7eff",
    1933: "ffdc49",
    101: "fc72f5",
    99: "63fb85",
    286: "ffba4e",
    287: "5daef0",
    11: "ffe479",
    10: "76caff",
}
ORBS = {
    36: "fff068",
    141: "fc87ff",
    1330: "3d394d",
    1333: "ff7246",
    3004: "b053e4",
    1022: "76ff5c",
    84: "55e7ff",
    3027: "ffd961",
    1704: "68ff86",
    1751: "ff7ac8",
}
SPEED = {
    200: ("ffac48", 1),
    201: ("78ff75", 1),
    202: ("64d4ff", 2),
    203: ("ff7beb", 3),
    1334: ("ff6762", 4),
}
BASE = {
    211: 30,
    693: 30,
    3621: 30,
    3622: 30,
    3628: 30,
    1888: 60,
    1011: 30,
    1830: 15,
    1835: 30,
    1837: 30,
    3624: 30,
    3625: 30,
    3629: 30,
    3636: 60,
    3637: 60,
}
ICONS = set(PORTALS) | set(ORBS) | set(SPEED) | {35}
WHITE = "fff7da"
DARK = "14112b"


def to_int(hue, alpha):
    return (min(255, max(0, int(alpha))) << 24) + int(hue, 16)


@lru_cache(maxsize=4096)
def paint(c, alpha=255, blend=0, stroke=0.0, texture=None):
    p = skia.Paint(AntiAlias=True, Color=to_int(c, alpha))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    if blend:
        p.setBlendMode(skia.BlendMode.kPlus)
    if texture == 1888:
        p.setShader(
            skia.GradientShader.MakeRadial(
                (0, 0), 0.5, [to_int(c, j) for j in [235, 134, 45, 0]], [0.0, 0.23, 0.57, 1.0]
            )
        )
    if texture == 1011:
        p.setShader(
            skia.GradientShader.MakeLinear(
                [(0.0, -0.5), (0.0, 0.5)], [to_int(c, j) for j in [245, 74, 0]], [0.0, 0.53, 1.0]
            )
        )
    return p


def portal(cv, i, op, b):
    c = PORTALS[i]
    cv.drawOval(skia.Rect.MakeXYWH(-0.59, -1.55, 1.18, 3.10), paint(DARK, op))
    cv.drawOval(skia.Rect.MakeXYWH(-0.46, -1.41, 0.92, 2.82), paint(c, op, 0, 0.147))
    cv.drawOval(skia.Rect.MakeXYWH(-0.395, -1.36, 0.79, 2.72), paint(WHITE, op, 0, 0.036))
    for j in range(6):
        a = math.radians(60 * j + 105 * b)
        x, y = 0.57 * math.cos(a), 1.48 * math.sin(a)
        cv.drawCircle(x, y, 0.08, paint(c, op))
        cv.drawCircle(x, y, 0.036, paint(WHITE, op))
    cv.drawCircle(0, 0, 0.246, paint(c, op, 0, 0.053))
    if i in (286, 287):
        cv.drawPath(SHAPES[3624], paint(c, 0.51 * op, 0, 0.049))


def interact(cv, i, op, b):
    if i in PORTALS:
        portal(cv, i, op, b)
    elif i in ORBS:
        c = ORBS[i]
        cv.drawCircle(0, 0, 0.585, paint(DARK, op * 0.59, 0, 0.057))
        cv.drawCircle(0, 0, 0.55, paint(WHITE, op, 0, 0.057))
        cv.drawCircle(0, 0, 0.421, paint(c, op))
        cv.drawCircle(0, 0, 0.399, paint(WHITE, op, 0, 0.056))
        cv.drawCircle(0, 0, 0.34, paint(DARK, 0.35 * op, 0, 0.053))
        if i in (1751, 1704):
            cv.drawPath(poly([(-0.16, -0.24), (0.25, 0), (-0.16, 0.24), (-0.08, 0)]), paint(WHITE, op))
        if i == 3027:
            cv.drawCircle(0, 0, 0.24, paint(DARK, op))
            cv.drawCircle(0, 0, 0.135, paint(c, op))
        if i == 3004:
            cv.drawLine(0, -0.2, 0, 0.2, paint(WHITE, op, 0, 0.105))
            cv.drawPath(poly([(-0.22, 0.07), (0, 0.29), (0.22, 0.07)]), paint(WHITE, op))
        cv.drawCircle(-0.10, 0.18, 0.063, paint(WHITE, op * 0.72))
    elif i in SPEED:
        c, n = SPEED[i]
        for j in range(n):
            x = 0.31 * (j - (n - 1) * 0.5)
            a = -1 if i == 200 else 1
            for q, h in [(DARK, 0.219), (c, 0.157)]:
                cv.drawLine(x - 0.13 * a, -0.54, x + 0.18 * a, 0, paint(q, op, 0, h))
                cv.drawLine(x + 0.18 * a, 0, x - 0.13 * a, 0.54, paint(q, op, 0, h))
    elif i == 35:
        cv.drawPath(
            poly([(-0.52, 0), (-0.32, 0.125), (0.0, 0.18), (0.32, 0.125), (0.52, 0)]),
            paint("fff3ad", op),
        )


def draw(cv, i, c, op, blend, b):
    if i in ICONS:
        return interact(cv, i, op, b)
    if i in [1830, 1835]:
        k = 0.094 if i == 1835 else 0.049
        r = 1 - k / 2
        cv.drawArc(
            skia.Rect.MakeXYWH(0.5 - r, -0.5 - r, 2 * r, 2 * r), 180, -90, False, paint(c, op, blend, k)
        )
    elif i in [3622, 3636]:
        cv.drawCircle(0, 0, 0.394, paint(c, op, blend, 0.209))
    elif i in [3621, 3637]:
        cv.drawCircle(0, 0, 0.5, paint(c, op, blend))
    elif i in SHAPES:
        cv.drawPath(SHAPES[i], paint(c, op, blend))
    elif i in [1888, 1011]:
        cv.drawRect(UNIT, paint(c, op, blend, 0, i))
    else:
        cv.drawRect(UNIT, paint(c, op, blend))


def project(p, b, aspect=1.60, ld=False, centery=None):
    colors, groups, rots, z = world(p, b)
    if b < 0.002:
        z = 0.875
    vw = 495 / z
    vh = vw / aspect
    left = X(b) - vw * 0.349
    if hasattr(p, "terminal_wall"):
        left = min(left, p.terminal_wall - vw)
    lower = (camera_y(p, b) if centery is None else centery) - vh * 0.5
    anchors = p.pivots
    items = []
    bundles = {}
    for o, gs in visible(p, groups, left, left + vw):
        if o.get(103) and ld:
            continue
        i = o[1]
        if i not in BASE and i not in ICONS:
            continue
        rec = bundles.get(gs)
        if rec is None:
            dx = dy = angle = 0.0
            alpha = scale = 1.0
            for g in reversed(gs):
                for pivot, da, mul in rots.get(g, ()):
                    if pivot not in anchors:
                        continue
                    u = math.cos(math.radians(da)) * mul
                    v = math.sin(math.radians(da)) * mul
                    cx, cy = anchors[pivot]
                    dx, dy = cx + (dx - cx) * u - (dy - cy) * v, cy + (dy - cy) * u + (dx - cx) * v
                    scale *= mul
                    angle += da
            for g in gs:
                q, w, op = groups[g]
                dx += q
                dy += w
                alpha *= op
            u = math.cos(math.radians(angle)) * scale
            v = math.sin(math.radians(angle)) * scale
            rec = bundles[gs] = (dx - left, dy - lower, alpha, angle, scale, u, v)
        dx, dy, alpha, angle, sc, u, v = rec
        if alpha < 0.004:
            continue
        x0, y0 = o[2], o[3]
        x = dx + u * x0 - v * y0
        y = dy + v * x0 + u * y0
        d = BASE.get(i, 30) * o.get(32, 1) * sc
        w = d * o.get(128, 1) * (-1 if o.get(4) else 1)
        h = d * o.get(129, 1) * (-1 if o.get(5) else 1)
        angle -= o.get(6, 0)
        r = math.cos(math.radians(angle))
        s = math.sin(math.radians(angle))
        rw = r * w
        sw = s * w
        rh = r * h
        sh = s * h
        rr = 1.7 if i in ICONS else 0.518
        ext = rr * (abs(rw) + abs(sh)) + 1.2
        if x < -ext or x > vw + ext:
            continue
        ext = rr * (abs(sw) + abs(rh)) + 1.2
        if y < -ext or y > vh + ext:
            continue
        c, opa, blend = colors.get(o.get(21), ("ffffff", 1, 0))
        op = round(alpha * opa * 255)
        if not op:
            continue
        items.append((o.get(24, 2), o.get(25, 0), i, rw, -sh, x, sw, rh, y, c, op, blend))
    if getattr(p, "native_sort", False):
        # Geometry Dash batches additive art before regular art in each Z
        # layer. A higher Z order alone cannot bring it in front of a wall.
        return vw, vh, left, lower, sorted(items, key=lambda t: (t[0], -int(t[-1]), t[1]))
    return vw, vh, left, lower, sorted(items, key=lambda t: t[:2])


def render(p, b, width=1152, aspect=1.60, ld=False, player=True, centery=None, aa=1, counts=None):
    height = round(width / aspect)
    vw, vh, left, lower, commands = project(p, b, aspect, ld, centery)
    sf = skia.Surface(width * aa, height * aa)
    cv = sf.getCanvas()
    cv.clear(0xFF112030)
    sx, sy = width * aa / vw, height * aa / vh
    player_done = b >= getattr(p, "hide_at", float("inf"))
    for layer, z, i, rw, nsh, x, sw, rh, y, c, op, blend in commands + [
        (50, 0, 0, 0, 0, 0, 0, 0, 0, "", 0, False)
    ]:
        if layer > 2 and player and not player_done:
            cv.setMatrix(skia.Matrix.MakeAll(sx, 0, 0, 0, -sy, vh * sy, 0, 0, 1))
            data = f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{vh}" viewBox="0 0 {vw} {vh}">{markers(p, b, left, lower)}</svg>'
            skia.SVGDOM.MakeFromStream(skia.MemoryStream(data.encode(), True)).render(cv)
            player_done = True
        if i == 0:
            break
        cv.setMatrix(
            skia.Matrix.MakeAll(
                rw * sx, nsh * sx, x * sx, -sw * sy, -rh * sy, (vh - y) * sy, 0.0, 0.0, 1.0
            )
        )
        draw(cv, i, c, op, blend, b)
    if counts is not None:
        counts.append((b, len(commands), sum(q[2] == 1888 for q in commands)))
    arr = sf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
    im = Image.fromarray(arr).convert("RGB")
    if aa > 1:
        im = im.resize((width, height), Image.Resampling.LANCZOS)
    return im


def montage(p, beats, w=515, n=2, name="checks/film.jpg", **kw):
    ims = [render(p, b, w, **kw) for b in beats]
    h = ims[0].height
    out = Image.new("RGB", (n * w, math.ceil(len(beats) / n) * h))
    for i, im in enumerate(ims):
        out.paste(im, ((i % n) * w, (i // n) * h))
    out.save(name, quality=95)


if __name__ == "__main__":
    import sys

    from compose import build

    p = build(None, 0, "release")
    counts = []
    montage(p, list(map(float, sys.argv[3:])), int(sys.argv[1]), int(sys.argv[2]), counts=counts, aa=1)
    print(counts)
