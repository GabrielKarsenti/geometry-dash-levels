"""The glass sluice gives way to five opening flower valves."""

from rails import palettes
from vectors import at, gem, mirrored, polar, star, tooth


def valve(p, f, k):
    sh, d, m, q, au, iv, _co, hot = palettes[k]
    w = f.width * 1.75
    h = abs(f.height)
    b = f.b
    s = 1 if f.height > 0 else -1
    with p.place(f.x, f.y + f.height, g=f.g, z=-5, layer=26), mirrored(p, vertical=s < 0):
        # The glass wall ends flush with the physical tip, with an uninterrupted side rail.
        p.rect(0, -h / 2, w, h, sh, 0)
        p.rect(0, -h / 2, w - 7, h, d, 1)
        p.rect(0, -h / 2, w * 0.68, h, m, 2)
        p.rect(0, -h / 2, w * 0.46, h, "134051", 3)
        for i in (-1, 1):
            p.rect(i * (w / 2 - 3.1), -h / 2, 1.75, h, au, 3)
            p.rect(i * (w / 2 - 6), -h / 2, 1.6, h, q, 4, hd=True)
        p.rect(0, -h / 2, 3, h, au, 3)
        p.rect(0, -h / 2, 1.5, h, p.rim[k], 4, hd=True)
        # Opposing leaves fold out one pair at a time. Everything remains inside the glass tube.
        layers = max(1, int((h - 16) / 51))
        for j in range(layers):
            pos = -12 - j * 51
            depth = min(45, h + pos)
            if depth < 15:
                break
            p.dot(0, pos, 6, au, 8)
            for side in [-1, 1]:
                color = "4bb5a4" if (j + int(b)) % 2 else "73c289"
                u = w * 0.205 * side
                gem(p, u, pos - depth * 0.57, w * 0.33, depth, sh, 4, 24 * side)
                gem(p, u, pos - depth * 0.56, w * 0.265, depth * 0.87, color, 5, 24 * side)
                gem(p, u, pos - depth * 0.61, w * 0.21, depth * 0.65, "21807d", 6, 24 * side, hd=True)
                p.line(0, pos - 4, side * w * 0.31, pos - depth * 0.88, 1.3, "b6e8b6", 7, hd=True)
        # Seven gold and coral blades fan out, echoing the large botanical clock.
        c = at(p, 0, -5)
        for j in range(-3, 4):
            a = 270 + j * 18.25
            reach = min(h - 4, (w * 0.41 if abs(j) == 3 else w * 0.62 if abs(j) == 2 else w * 0.82))
            x, y = polar(reach * 0.5, a)
            g = p.group()
            with p.place(x, y - 5, g=g, z=10):
                u = w * (0.207 if j % 2 == 0 else 0.17)
                gem(p, 0, 0, u + 2, reach + 3, sh, 0, a - 90)
                gem(p, 0, 0, u, reach, "ffbf65" if not j % 2 else "d57843", 1, a - 90)
                gem(p, 0, 0, u * 0.62, reach * 0.76, "ad4656" if j % 2 else "ec6855", 2, a - 90)
                gem(p, 0, 0, u * 0.35, reach * 0.59, "ffdc7c", 3, a - 90, hd=True)
            p.scale(b - 3.37, g, c, 0.44, 0)
            p.scale(b - 1.26 + abs(j) * 0.116, g, c, 2.22, 0.73, ease=3)
            if j:
                angle = s * j * 9.5
                p.rotate(b - 3.35, g, c, angle, 0)
                p.rotate(b - 1.25 + abs(j) * 0.116, g, c, -angle, 0.81, ease=3)
        p.oval(0, -7, w * 0.67, 18, sh, 15)
        p.oval(0, -7, w * 0.49, 13, au, 16)
        p.rect(0, -4, w, 8, sh, 17)
        p.rect(0, -3.7, w - 2.3, 5.6, p.spark[k], 18)
        p.rect(0, -1.3, w - 0.2, 3, iv, 19)
        star(p, 0, -8, 19, 16, iv, 20)
        for i in (-1, 1):
            tooth(p, i * (w / 2 - 5), -12, 6, 12, 180 if i < 0 else 0, au, 20)
        p.glow(0, -12, w, 46, hot, 22, 0.37, hd=True)
