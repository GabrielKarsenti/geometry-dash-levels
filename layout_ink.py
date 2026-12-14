"""Sparse, playable layout language. Each layer can be hidden independently in the editor."""

import itertools

from route import X
from signalwork import contact_light, small_type
from tunnel import wedge
from vectors import gem, tooth

INK = "0a1224"
EDGE = "79e9dd"
FACE = "233953"
LINE = "416582"
CORAL = "fe7968"
HOT = "ffc380"
WHITE = "fff2cb"
GOLD = "ffda68"
VIOLET = "a393f3"


def label(p, caption, x, y, u, color):
    """Draw a sparse nameplate with the same stroke shapes as the memory note."""
    paths = alphabet()
    for j, c in enumerate(caption):
        if c == " ":
            continue
        xx = x + ((j - (len(caption) - 1) / 2) * 6.28 - 2) * u
        for line in paths[c]:
            for (a, b), (d, e) in itertools.pairwise(line):
                p.line(xx + a * u, y + (b - 3) * u, xx + d * u, y + (e - 3) * u, 1.06 * u, color, 4)


def titles(p):
    label(p, "OCEANGATE", X(1.205), 195, 2.40, WHITE)
    label(p, "AURA / CREO", X(1.205), 168, 1.38, EDGE)
    for y in (151, 213):
        p.rect(X(1.205), y, 131, 1.32, LINE, -23)
    # Three accents close the gates as the ferry coasts. Keep the nameplate
    # on the same camera carriage through the final beat and clear the icon.
    frame = p.group("ferry reprise")
    p.move(181.35, frame, 0, 0, 4.0, lock=True)
    with p.place(X(182.12), 212, g=frame):
        label(p, "OCEANGATE", 0, 12, 3.23, WHITE)
        label(p, "AURA / CREO", 0, -18, 1.67, EDGE)
        for j, b in enumerate((179, 181, 183)):
            g = p.group()
            p.alpha(b - 4, g, 0)
            p.alpha(b - 0.08, g, 1, 0.10)
            gem(p, 21 * (j - 1), -46, 10, 15, GOLD, 0, g=g)
            for sign in (-1, 1):
                p.rect(sign * (124 - 9 * j), -4, 2.4, 88 - 19 * j, [LINE, EDGE, GOLD][j], 0, g=g)


def backing(p):
    p.initial.update({1000: "08162a", 1001: "0a1930", 1009: "071128"})
    # Channels rather than geometry drive the changes in weather.
    with p.place(layer=5):
        sky = p.color("0c192e", key="atmosphere")
        ridge = p.color("1c3650", key="bars")
        for x in range(-128, int(X(184)) + 100, 340):
            p.rect(x, 180, 342, 735, sky, -480)
        for b in range(185):
            x = X(b)
            if b % 4 == 0:
                p.rect(x, 140, 1.15, 555, ridge, -463, hd=True)
        for b, c in [
            (0, "141832"),
            (8, "1b1b39"),
            (16, "132441"),
            (28, "172044"),
            (40, "0d2540"),
            (56, "142443"),
            (64, "211f3e"),
            (73, "241e41"),
            (80, "11203f"),
            (91, "0c1830"),
            (96, "142843"),
            (103, "10213a"),
            (112, "211c41"),
            (120, "122749"),
            (128, "152239"),
            (144, "202140"),
            (160, "191f3a"),
            (168, "102840"),
            (176, "102939"),
            (181, "0d1933"),
        ]:
            p.tint(max(0.01, b - 0.31), sky, c, 0.33)
        # The accents are taken from the kick, pickup and snare positions on Aura.
        for b in range(1, 184):
            if b < 16:
                on = b in [2, 4, 6, 8, 11, 12, 13, 14, 15]
            elif b < 80:
                on = b % 4 == 0 or b % 8 == 7
            elif b < 96:
                on = b in [80, 84, 88, 92, 95]
            elif b < 160:
                on = True
            else:
                on = b in [160, 161, 163, 165, 167, 169, 171, 173, 175, 176, 177, 179, 181, 183]
            if on:
                if b % 2 == 0:
                    p.pulse(b, ridge, "437792" if b % 4 == 0 else "2c5878", 0.53)
                p.pulse(b, EDGE, "efffd9" if b % 4 == 0 else "a5ffeb", 0.42)
            if (16 < b < 80 and b % 8 == 3) or (96 <= b < 160 and b % 4 in (1, 3)):
                p.pulse(b + 0.5, LINE, "73628c", 0.34)
        titles(p)
        for b in [48, 96, 120, 128, 144, 160]:
            for d in range(4 if b in (48, 96) else 2 if b == 128 else 3 if b in (120, 144) else 1):
                x = X(b) - 67 + 11 * d
                p.line(x - 5, 13, x, 7, 2.2, EDGE, 7)
                p.line(x, 7, x - 5, 1, 2.2, EDGE, 7)


def ledges(p, r):
    from layout_channels import exposed

    with p.place(layer=1):
        for a in r.blocks:
            h = a.depth or (a.y + 107 if a.up > 0 else 445 - a.y)
            u = a.up
            c = VIOLET if u < 0 else EDGE
            g = a.g or None
            if a.kind == "pool":
                c = "a35267"
            with p.place(a.x, a.y, g=g, z=-50):
                p.rect(0, -u * h / 2, a.w + 0.08, h, FACE, 0)
                p.rect(0, -u * 1.65, a.w, 3.4, c, 4)
                if h > 75 and a.w > 117:
                    p.rect(0, -u * 7.2, a.w, 1, LINE, 2, hd=True)
                if h < 100:
                    p.rect(0, -u * (h - 1.1), a.w, 2.2, VIOLET if u == 1 else EDGE, 4)
                if a.kind not in ("lockbase", "gallery"):
                    for d in (-1, 1):
                        if h > 72 and a.w > 118:
                            p.rect(d * (a.w / 2 - 1), -u * h / 2, 1.85, h, LINE, 2, hd=True)
                        if a.w > 84 and a.y > 0:
                            p.rect(d * (a.w / 2 - 4), -u * 1.65, 7.7, 3.4, WHITE, 5, hd=True)
        for f in r.forms:
            h, w = f.height, f.width
            c = EDGE if h > 0 else VIOLET
            with p.place(f.x, f.y, g=f.g, z=-35):
                if f.kind == "wing":
                    p.rect(0, h / 2, w * 1.75, abs(h), FACE, 1)
                    p.rect(0, h, w * 1.75, 3.5, c, 2)
                    if abs(h) > 40:
                        p.rect(0, h - (6 if h > 0 else -6), w * 1.75, 1.6, LINE, 2, hd=True)
                else:
                    for side in (1, -1) if f.kind == "diamond" else (1,):
                        z = h * side
                        wedge(p, 0, 0, w, z, FACE if f.kind == "fin" else "30375b", 1)
                        for d in (-1, 1):
                            if f.kind == "fin":
                                for x0, y0, x1, y1 in exposed(f, r.forms, d):
                                    p.line(x0, y0, x1, y1, 3.15, c, 2)
                            else:
                                p.line(d * w, 0, 0, z, 3.25, "dfa1df", 2)
                        if f.kind == "fin":
                            p.dot(0, z, 4.2, WHITE, 4)
                        else:
                            gem(p, 0, z, 6, 8, WHITE, 4)
                    if f.kind == "diamond" and w > 40:
                        gem(p, 0, 0, 17, 23, LINE, 2)
                        gem(p, 0, 0, 7, 11, "dfa1df", 3)


def hazards(p, r):
    with p.place(layer=2):
        for a in r.arrays:
            if a.kind != "coral":
                continue
            for x, y, u, s in a.points:
                with p.place(x, y, s=s, g=a.g or None):
                    tooth(p, 0, 14.65 * u, 29.5, 29, 0 if u == 1 else 180, CORAL, 7)
                    with p.place(hd=True):
                        tooth(p, 0, 11 * u, 22.5, 22, 0 if u == 1 else 180, "542e47", 8)
                        if s > 1.01:
                            p.line(-14, 0, 0, 28 * u, 1.7, HOT, 10)
        for w in r.wheels:
            gs = [w.g] + ([w.parent] if w.parent else [])
            d = w.radius * 2.05
            with p.place(w.x, w.y, g=gs, z=11):
                p.dot(0, 0, d, CORAL, 0)
                p.dot(0, 0, d * 0.81, "3e233c", 1)
                if not w.spin:
                    if w.radius < 15:
                        continue
                    gem(p, 0, 0, d * 0.22, d * 0.32, HOT if w.kind in ("needle", "bell") else CORAL, 3)
                    continue
                with p.place(g=w.rotor, hd=True):
                    for rot in [0, 60, 120]:
                        p.rect(0, 0, d * 1.06, 2.1, HOT, 2, rot)
                p.dot(0, 0, d * 0.61, INK, 3, g=w.pivot, hd=True)
                if w.kind in ("bell", "needle"):
                    gem(p, 0, 0, d * 0.22, d * 0.4, HOT, 4)
                else:
                    p.dot(0, 0, d * 0.26, CORAL, 4)


def guide(p, r):
    with p.place(layer=3):
        for x, y, a, kind in r.marks:
            c = EDGE if kind == "return" else GOLD
            if kind in ("cross", "return"):
                for n in [0, 1]:
                    dy = (1 if a > 0 else -1) * n * 6
                    tooth(p, x, y + dy, 10, 6, 0 if a > 0 else 180, c, 16)
            else:
                gem(p, x, y, 8, 12, c, 11)
        for o in r.items:
            if o.i in [1330, 3004]:
                side = 1 if o.i == 3004 and not o.d.get(6) else -1
                tooth(p, o.x, o.y + 27 * side, 10, 6, 0 if side == 1 else 180, GOLD, 12)
        for a, b, y in r.dash:
            end = next((o for o in r.items if o.i == 1829 and abs(X.beat(o.x) - b) < 0.1), None)
            if end is None:
                continue
            for k in range(1, 6):
                u = k / 6
                z = 114 + (end.y - 114) * u if a == 24.75 else y + (end.y - y) * u
                p.dot(X(a) * (1 - u) + end.x * u, z, 3.2, WHITE, 7)
        # Crossing lines are confined to open water. The true path is never drawn over an orb.
        from layout_duet import CROSSINGS

        for b in (*CROSSINGS, 74, 75):
            y = 115 if b < 35 or b >= 70 else 140
            for d in [-1, 1]:
                p.line(X(b) - 14, y + d * 23, X(b) + 14, y - d * 23, 2.2, ("80bdee", 0.38), -133)
        for d in r.doors:
            c = p.color("f5bb63", key=f"skim {d.group}")
            contact_light(p, X(d.front), d.strip, c, "c1fff6", *d.sensor)
            with p.place(d.x, d.base, g=d.group, z=6):
                p.rect(0, 96 * d.side, 28, 192, "5e4256", 1)
                p.rect(0, 96 * d.side, 18, 192, "372b45", 2)
                p.rect(0, 189 * d.side, 28, 5, c, 3)
                for h in (163, 171, 179):
                    tooth(p, 0, h * d.side, 10, 5, 180 if d.side > 0 else 0, c, 4)
            with p.place(X(d.front), d.base, z=43):
                p.rect(0, d.side * 2, 70, 5, c, 1)
                gem(p, 0, 13 * d.side, 11, 13, c, 2)
        for b in r.bolts:
            c = p.color(GOLD, key=f"relay{b.group}")
            contact_light(p, X(b.read), b.y, c, "93fff8", 1.1, 3.25 if b.read == 56.746 else 1.0)
            p.rect(X(b.read), b.face, 39, 5, c, 7)
            with p.place(X(b.gate), b.root, g=b.group, z=8):
                p.rect(0, b.sense * b.height / 2, 16, b.height, "794960", 1)
                p.rect(0, b.sense * b.height / 2, 10, b.height, INK, 2)
                p.rect(0, b.sense * (b.height - 2), 17, 4, c, 4)
                gem(p, 0, b.sense * b.height / 2, 8, 13, c, 4)
        for j, box in enumerate(r.musicboxes):
            banner(p, box, j)
            for k in box.notes:
                p.alpha(k.b + 0.20, k.group, 0, 0.14)
                for i, y in enumerate(box.lanes):
                    p.dot(k.x, y + 20, 35, LINE, -31)
                    p.dot(k.x, y + 20, 30, INK, -30)
                    with p.place(k.wall, y + 35.5, g=k.gates[i], z=7):
                        p.rect(0, 0, 16, 70.4, CORAL, 1)
                        p.rect(0, 0, 12, 66, INK, 2)
                        for h in [-17, 0, 17]:
                            p.rect(0, h, 10, 3.8, HOT, 3, 25, hd=h != 0)


def draw_layout(p, r):
    backing(p)
    ledges(p, r)
    hazards(p, r)
    guide(p, r)
    missed_return(p, r.musicboxes[0])


def memory_key(p, x, y, take, z=0):
    # A single silhouette per key. Even the light sweep stays outside it.
    with p.place(x, y, z=z):
        if take:
            p.dot(0, 0, 24, GOLD, 1)
            p.dot(0, 0, 14, INK, 2)
        else:
            for angle in (-45, 45):
                p.rect(0, 0, 28, 5.0, EDGE, 2, angle)


def banner(p, box, j):
    n = len(box.notes)
    start = box.reveal
    stop = box.start - 0.12
    g = p.group(f"{box.name} memory")
    y = 283 if not j else 284
    x = X(start) + 88
    p.move(start, g, 0, 0, stop - start + 0.13, lock=True)
    p.alpha(start - 4, g, 0)
    p.alpha(start, g, 1, 0.12)
    p.alpha(stop - 0.27, g, 0, 0.25)
    with p.place(x, y, g=g, z=156, layer=37):
        width = 43 * n
        p.rect(0, 0, width + 125, 48, "0a1121", 0)
        p.rect(0, 0, width + 121, 44, "263957", 1)
        for direction in (-1, 1):
            cx = direction * (width / 2 + 30)
            p.rect(cx, 0, 56, 40, INK, 2)
            p.rect(cx, 19, 56, 2, GOLD if direction < 0 else EDGE, 3)
            if direction > 0:
                small_type(p, "SKIP", cx, 0, 1.99, EDGE, 5)
            else:
                # Type the double-press count outside the key cells.
                for a in (-45, 45):
                    p.rect(cx + 11, 0, 18, 3.3, GOLD, 6, a)
                for yy in (-9, 0, 9):
                    p.rect(cx - 9, yy, 14, 3.3, GOLD, 6)
                p.rect(cx - 3.7, 4.5, 3.3, 9, GOLD, 6)
                p.rect(cx - 14.3, -4.5, 3.3, 9, GOLD, 6)
        for k, key in enumerate(box.notes):
            dx = 43 * (k - (n - 1) / 2)
            p.rect(dx, 0, 40, 40, INK, 3)
            memory_key(p, dx, 1, key.switch, 5)


def missed_return(p, box):
    # Three failed transfers share one static message. Center it inside
    # the intersection of all three visible frames at the failure moment.
    keys = [k for k in box.notes if k.switch]
    show = p.group("double click")
    expire = p.group("clear double click")
    p.trigger(keys[0].b - 4.2, 1049, {51: show, 56: 0}, 8)
    for key in keys:
        p.obj(
            1812,
            X(key.b + 0.659),
            box.lanes[key.to] + 68,
            {11: 1, 36: 1, 20: 81, 51: show, 56: 1, 128: 0.31, 129: 0.34},
        )
    p.alpha(keys[-1].b + 0.78, expire, 0)
    px = [X(k.b + 0.62) for k in keys]
    center = (px[0] + px[-1]) / 2 + 92
    assert all(-213 < center - 103 - x and center + 103 - x < 394 for x in px)
    with p.place(center, 164, s=0.71, z=410, layer=37, g=[show, expire]):
        p.rect(0, 0, 285, 60, GOLD, 1)
        p.rect(0, 0, 277, 52, INK, 2)
        memory_key(p, -111, 0, True, 4)
        instruction(p, 28, 0)


def alphabet():
    return {
        "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]],
        "A": [[(0, 0), (0, 4.7), (1, 6), (3, 6), (4, 4.7), (4, 0)], [(0, 2.4), (4, 2.4)]],
        "G": [[(4, 5.85), (1, 5.85), (0, 4.85), (0, 1), (1, 0), (4, 0), (4, 2.8), (2.1, 2.8)]],
        "R": [[(0, 0), (0, 6), (3.1, 6), (4, 5.1), (4, 3.9), (3, 3), (0, 3)], [(1.3, 3), (4, 0)]],
        "S": [
            [(4, 6), (0.9, 6), (0, 5.1), (0, 4), (0.9, 3), (3.1, 3), (4, 2), (4, 0.9), (3.1, 0), (0, 0)]
        ],
        "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
        "/": [[(0.7, -0.2), (3.3, 6.2)]],
        "D": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
        "O": [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]],
        "U": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]],
        "B": [
            [(0, 0), (0, 6), (3.1, 6), (4, 5), (4, 4), (3, 3), (0, 3)],
            [(3, 3), (4, 2), (4, 1), (3.1, 0), (0, 0)],
        ],
        "L": [[(0, 6), (0, 0), (4, 0)]],
        "E": [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3.35, 3)]],
        "C": [[(4, 6), (1, 6), (0, 5), (0, 1), (1, 0), (4, 0)]],
        "I": [[(0.5, 6), (3.5, 6)], [(2, 6), (2, 0)], [(0.5, 0), (3.5, 0)]],
        "K": [[(0, 6), (0, 0)], [(4, 6), (0, 2.7)], [(1.75, 4.1), (4.2, 0)]],
    }


def instruction(p, x, y):
    # Use long, squared strokes for the small death hint. Rounded corners
    # used to require several more pieces on every D, O, B, C and U.
    paths = alphabet()
    paths.update(
        D=[[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
        U=[[(0, 6), (0, 0), (4, 0), (4, 6)]],
        B=[[(0, 0), (0, 6), (3.6, 6), (3.6, 3), (0, 3)], [(3.6, 3), (4, 0), (0, 0)]],
        C=[[(4, 6), (0, 6), (0, 0), (4, 0)]],
    )
    u = 2.71
    for j, c in enumerate("DOUBLECLICK"):
        x0 = x + (j * 6.34 + (2.0 if j >= 6 else -2.0) - 33.7) * u
        color = WHITE if j < 6 else GOLD
        if c == "O":
            p.oval(x0 + 2 * u, y, 5.35 * u, 7.12 * u, color, 8)
            p.oval(x0 + 2 * u, y, 3.03 * u, 4.8 * u, INK, 9)
            continue
        for path in paths[c]:
            for (a, b), (d, e) in itertools.pairwise(path):
                p.line(x0 + a * u, y + (b - 3) * u, x0 + d * u, y + (e - 3) * u, 3.14, color, 8)
