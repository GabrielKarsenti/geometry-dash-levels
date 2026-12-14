"""Offline, approximate rendering of the original level data. No game code or game assets."""

import io
import math
import sys
from collections import defaultdict

import resvg_py
from PIL import Image

from canvas import T, mix
from route import X
from view_motion import camera_y, markers, prepare, visible


def ease(t, k):
    t = min(1.0, max(t, 0.0))
    if k == 3:
        return 1 - (1 - t) ** 2
    if k == 2:
        return t * t
    if k == 1:
        return 2 * t * t if t < 0.5 else 1 - 2 * (1 - t) ** 2
    return t


def world(p, b):
    prepare(p)
    colors = {i: [c, a, m] for (c, a, m, _), i in p.ch.items()}
    g = defaultdict(lambda: [0, 0, 1])
    wheels = defaultdict(list)
    z = 0.80
    for at, i, d in p.tween:
        if at > b:
            break
        dt = (b - at) * T
        n = d.get(10, 0)
        t = ease(dt / n if n else 1, d.get(30, 0))
        q = d.get(51, 0)
        if i == 901:
            g[q][0] += d[28] * t + (X(min(b, at + n / T)) - X(at) if d.get(58) else 0)
            g[q][1] += d[29] * t
            if d.get(59) and getattr(p, "track_vertical", False):
                g[q][1] += p.m.at(min(b, at + n / T)) - p.m.at(at)
        if i == 1007:
            g[q][2] += t * (d[35] - g[q][2])
        if i == 1346:
            wheels[q].append((d[71], -(d[68] + 360 * d.get(69, 0)) * t, 1))
        if i == 2067:
            wheels[q].append((d[71], 0, 1 + (d[150] - 1) * t))
        if i == 1913:
            z += (d[371] - z) * t
        if i == 899 and d[23] in colors:
            ch = colors[d[23]]
            ch[0] = mix(ch[0], bytes([d[7], d[8], d[9]]).hex(), t)
            ch[1] += t * (d[35] - ch[1])
        if i == 1006 and q in colors:
            ch = colors[q]
            if dt < d[45] + d[46] + d[47]:
                power = min(
                    dt / max(0.0001, d[45]), 1 - max(0.0, dt - d[45] - d[46]) / max(0.0001, d[47])
                )
                ch[0] = mix(ch[0], bytes([d[7], d[8], d[9]]).hex(), power)
    return colors, g, wheels, z


def render(p, b, width=847, centery=None, zoom=None, ld=False, icons=True, player=True, debug=False):
    colors, groups, rots, z = world(p, b)
    z = zoom or z
    center = centery if centery is not None else camera_y(p, b)
    vw = 495 / z
    vh = 300 / z
    left = X(b) - vw * 0.349
    lower = center - vh / 2
    W = width
    H = round(W * vh / vw)
    ds = []
    defs = {}
    anchors = p.pivots

    def gradient(c, rad):
        name = "g" + str(int(rad)) + c
        if name not in defs:
            if rad:
                tag = "radialGradient"
                args = ""
                values = [(0, 0.91), (0.23, 0.56), (0.58, 0.18), (1, 0)]
            else:
                tag = "linearGradient"
                args = 'x1="0" y1="0" x2="0" y2="1"'
                values = [(0, 0.95), (0.53, 0.29), (1, 0)]
            contents = "".join(
                f'<stop offset="{t}" stop-color="#{c}" stop-opacity="{k}"/>' for t, k in values
            )
            defs[name] = f'<{tag} id="{name}" {args}>{contents}</{tag}>'
        return f"url(#{name})"

    portals = {
        12: "5bfd3a",
        13: "f453a7",
        660: "58dafb",
        745: "faffeb",
        111: "ffbf55",
        47: "fa4d41",
        1331: "cd81ff",
        1933: "fcdf65",
        101: "ee7ef0",
        99: "5af440",
        286: "ffaf44",
        287: "8dceff",
    }
    orbs = {
        36: "fff26a",
        141: "ff8cfd",
        1330: "626270",
        1333: "fb6849",
        3004: "b534e6",
        1022: "3aff56",
        84: "29deff",
        3027: "ffbb40",
        1704: "44e44a",
        1751: "fd59f1",
    }
    base = {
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
        3636: 50,
        3637: 50,
    }
    portals.update({11: "ffe981", 10: "67adff"})
    speeds = {
        200: ("ffb551", 1),
        201: ("58fc7c", 1),
        202: ("37aeff", 2),
        203: ("ff73f9", 3),
        1334: ("ff5f65", 4),
    }
    for o, gs in visible(p, groups, left, left + vw):
        if ld and o.get(103):
            continue
        i = o[1]
        if not (i in base or icons and (i in portals or i in orbs or i in speeds or i == 35)):
            continue
        a = -o.get(6, 0)
        s = o.get(32, 1)
        x, y = o[2], o[3]
        alpha = 1.0
        for t in reversed(gs):
            for pivot, da, scale in rots.get(t, ()):
                if pivot not in anchors:
                    continue
                cx, cy = anchors[pivot]
                u = math.cos(math.radians(da)) * scale
                v = math.sin(math.radians(da)) * scale
                x, y = cx + u * (x - cx) - v * (y - cy), cy + v * (x - cx) + u * (y - cy)
                s *= scale
                a += da
        for t in gs:
            u, v, op = groups[t]
            x += u
            y += v
            alpha *= op
        if alpha < 0.004:
            continue
        d = base.get(i, 30)
        w, h = (
            s * d * o.get(128, 1) * (-1 if o.get(4) else 1),
            s * d * o.get(129, 1) * (-1 if o.get(5) else 1),
        )
        x -= left
        y -= lower
        l = (abs(w) + abs(h)) * 0.6 + 58
        if x < -l or x > vw + l or y < -l or y > vh + l:
            continue
        c, op, blend = colors.get(o.get(21), ("ffffff", 1, 0))
        alpha *= op
        # Each SVG preview uses the exact cut points and movement curves, with
        # simple approximations for the glow texture and native interactives.
        fill = "#" + c
        if i in (1011, 1888):
            fill = gradient(c, i == 1888)
        if i in (3621, 3637):
            draw = '<circle r=".5"/>'
        elif i in (3622, 3636):
            draw = f'<circle r=".398" fill="none" stroke="{fill}" stroke-width=".204"/>'
        elif i == 3628:
            draw = '<path d="M-.5 -.5L.5 -.5L0 .5Z"/>'
        elif i == 3624:
            draw = '<path d="M-.5 0L0 -.5L.5 0L0 .5Z"/>'
        elif i == 693:
            draw = '<path d="M-.5 -.5H.5V.5Z"/>'
        elif i in (1830, 1835, 1837):
            if i == 1837:
                draw = '<path d="M-.5 -.5A1 1 0 0 0 .5 .5V-.5Z"/>'
            else:
                k = 0.094 if i == 1835 else 0.049
                draw = f'<path d="M{-0.5 + k / 2} -.5A{1 - k / 2} {1 - k / 2} 0 0 0 .5 {0.5 - k / 2}" stroke="{fill}" fill="none" stroke-width="{k}"/>'
        elif i == 35:
            draw = '<path d="M-0.5 0Q0 .45 .5 0Z" fill="#ffd24a" stroke="#fff8c1" stroke-width=".05"/>'
        elif i in speeds:
            col, n = speeds[i]
            draw = "".join(
                f'<path d="M-.19 -.48L.13 0L-.19 .48" stroke="#{col}" stroke-width=".128" fill="none" transform="translate({0.29 * (k - (n - 1) * 0.5)})"/>'
                for k in range(n)
            )
        elif i in portals:
            draw = f'<ellipse rx=".53" ry="1.49" stroke="#{portals[i]}" stroke-width=".20" fill="#0b0a18"/><ellipse rx=".65" ry="1.54" stroke="white" stroke-width=".045" fill="none" />'
        elif i in orbs:
            draw = f'<circle r=".54" fill="none" stroke="white" stroke-width=".06"/><circle r=".39" fill="#{orbs[i]}" stroke="#ffeeec" stroke-width=".05"/>'
        else:
            draw = '<rect x="-.5" y="-.5" width="1" height="1"/>'
        shade = ' style="mix-blend-mode:screen"' if blend else ""
        raw = f'<g opacity="{alpha:.4f}" fill="{fill}" transform="translate({x:.3f} {y:.3f}) rotate({a:.2f}) scale({w:.3f} {h:.3f})"{shade}>{draw}</g>'
        ds.append((o.get(24, 2), o.get(25, 0), raw))
    if debug:
        for q, gs in p.hit:
            x = q[2] + sum(groups[g][0] for g in gs) - left
            y = q[3] + sum(groups[g][1] for g in gs) - lower
            w = 30 * q.get(128, 1) * q.get(32, 1)
            h = 30 * q.get(129, 1) * q.get(32, 1)
            if -w < x < vw + w:
                if q[1] == 742:
                    r = next(item.radius for item in p.route.wheels if item.g in gs)
                    raw = f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#ff00bb" stroke-width="1"/>'
                else:
                    raw = f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" fill="none" stroke="#00ff00" stroke-width=".68"/>'
                ds.append((7, 6, raw))
    if player:
        ds.append((2, 8, markers(p, b, left, lower)))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {vw} {vh}"><defs>{"".join(defs.values())}</defs><g transform="translate(0,{vh}) scale(1,-1)"><rect width="{vw}" height="{vh}" fill="#0a1929"/>'
    s += "".join(a[2] for a in sorted(ds, key=lambda q: q[:2])) + "</g></svg>"
    return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=s))).convert("RGB")


def montage(p, beats, w=515, n=2, name="checks/board.jpg", **kw):
    ims = [render(p, b, w, **kw) for b in beats]
    h = ims[0].height
    out = Image.new("RGB", (n * w, math.ceil(len(beats) / n) * h))
    for i, im in enumerate(ims):
        out.paste(im, ((i % n) * w, (i // n) * h))
    out.save(name, quality=95)


if __name__ == "__main__":
    from compose import build

    p = build(None, 0, "test")
    print("objects", len(p.ob), "channels", len(p.ch), "groups", p.ng)
    montage(p, list(map(float, sys.argv[3:])), int(sys.argv[1]), int(sys.argv[2]))
