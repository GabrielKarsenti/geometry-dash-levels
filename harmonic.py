"""Water harps. One player plucks the bass string, the wave lights the treble."""

from itertools import pairwise
from math import pi, sin

from route import X
from signalwork import contact_light
from vectors import at, gem, polar, ring, spoke


def strings(p, r):
    forms = sorted(
        [a for a in r.forms if a.kind == "diamond" and 111.5 < a.b <= 119.1], key=lambda f: f.x
    )
    # Rippling ribbons tie the isolated diamond bezels together, behind both paths.
    for j, (a, b) in enumerate(pairwise(forms)):
        with p.place(z=-129, layer=41):
            for side in (-1, 1):
                points = []
                for i in range(11):
                    t = i / 10
                    x = a.x + (b.x - a.x) * t
                    y = (
                        a.y
                        + (b.y - a.y) * t
                        + side * (22 * sin(t * pi) + 13 * sin(2 * pi * t + j * 0.72))
                    )
                    points.append((x, y))
                for n, ((x, y), (u, v)) in enumerate(pairwise(points)):
                    p.line(x, y, u, v, 3.3, "171b32", 0, hd=n % 2 > 0)
                    p.line(x, y, u, v, 1.65, "d0876c" if side < 0 else "52b4bd", 1)
                    if n in [4, 5, 6]:
                        p.dot(x, y, 4.5, "ffe2b3" if side < 0 else "89e9de", 2, hd=True)
    shots = [(b, d) for b, d in r.touches if 112 <= b < 119 and b != 115.8]
    p.strings = []
    for j, ((b, d), h) in enumerate(zip(shots, [335, 306, 290, 300, 280, 295])):
        node = forms[j + 1]
        # The two halves light independently and only in response to contact.
        x = X(b)
        end = X(b + d)
        for s, base, hot in [(-1, "8b5866", "ffbd62"), (1, "416176", "58f7f5")]:
            ch = p.color(base, key=f"harp {j} {s}")
            p.strings.append(ch)
            if s < 0:
                contact_light(p, x + 29, 112 if j == 1 else 63, ch, hot, 1.1, 1.2)
            else:
                contact_light(p, end - 5, h + 7, ch, hot, 1.25, 1.37)
            with p.place(node.x, node.y, g=node.g, z=11, layer=41):
                vector = at(p, 0, 0)
                glow = p.group()
                size = min(node.width, node.height)
                with p.place(g=glow):
                    for off in (-31, -15, 0, 15, 31):
                        a = 90 * s + off
                        rad = 0.55 if off == 0 else 0.51
                        spoke(p, 0, 0, size * 0.45, size * rad, a, 2.6, ch, 1, hd=off in (-31, 31))
                        xx, yy = polar(size * (rad + 0.044), a)
                        p.dot(xx, yy, 3.9, ch, 2, hd=off in (-31, 31))
                    gem(p, 0, s * size * 0.7, 7.0, 21.0, ch, 1)
                    p.glow(0, s * size * 0.56, 74, 48, ch, 2, hd=True)
                p.scale(b - 0.21, glow, vector, 0.74, 0.24, ease=1)
                p.scale(b + 0.057, glow, vector, 1.35, 0.36, ease=3)
        # A short, graduated run of three diamonds ends where the wave must turn.
        # Keep the warm takeoff cue distinct from a cool release cue.
        lead = p.group()
        for t in (0.56, 0.77, 1.0):
            xx = x + (end - x) * t
            yy = h + (1 - t) * (end - x)
            if t < 1:
                gem(p, xx, yy, 3.4, 6.9, "ffda98", 22, 45, hd=t < 0.7)
            else:
                with p.place(xx, yy, z=39, layer=42):
                    gem(p, 0, 0, 12, 14, "07192d")
                    gem(p, 0, 0, 8, 10, "6ceff5", 1)
                    gem(p, 0, 0, 4, 5, "fff2c3", 2)
                    ring(p, 0, 0, 8, ("a4ffff", 0.68, True), 4, g=lead, thin=True)
                    p.glow(0, 0, 35, 35, "72ffff", 4, 0.37, hd=True)
                    c = at(p, 0, 0)
            if j == 1 and t == 0.56:
                gem(p, x, 367, 10.5, 14, p.hit, 42)
        p.scale(b + d - 0.032, lead, c, 2.35, 0.46, ease=3)
        p.alpha(b - 3, lead, 0)
        p.alpha(b + d - 0.034, lead, 0.82, 0.035)
        p.alpha(b + d + 0.013, lead, 0, 0.39)

    def chime(b, y, on):
        # Short light accent on each turn of the crossover. Only one lozenge
        # when the two paths cross, so a single press never reads like two.
        tint = p.hit if on else "6ceff5"
        with p.place(X(b), y, z=39, layer=42):
            gem(p, 0, 0, 13.5, 16, "101328")
            gem(p, 0, 0, 9, 12, tint, 1)
            gem(p, 0, 0, 4, 5, "fff5c4", 2)
            pulse = p.group()
            ring(p, 0, 0, 8, tint, 3, g=pulse, thin=True)
            p.glow(0, 0, 38, 38, tint, 4, 0.21, hd=True)
            pivot = at(p, 0, 0)
        p.scale(b - 0.054, pulse, pivot, 2.16, 0.39, ease=3)
        p.alpha(b - 4, pulse, 0)
        p.alpha(b - 0.061, pulse, 0.76, 0.05)
        p.alpha(b + 0.01, pulse, 0, 0.33)

    for b, y, on in [
        (104.75, 139, False),
        (104.9375, 108, True),
        (105.625, 228, False),
        (108.625, 266, False),
        (111, 115, False),
    ]:
        chime(b, y, on)
        chime(b, 387 - y, on)
    for b in [105.8125, 108.125]:
        chime(b, 193.5, True)
    chime(115.8, 339, True)
    chime(115.946, 316, False)
