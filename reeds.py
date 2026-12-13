"""A live punched strip, split pins and the two carillon voices."""

from canvas import T
from route import X
from vectors import at, gem, ring, star, tooth


def echo(p, key, y, group):
    # Same touch location and dimensions as the mechanical gate. An ordinary
    # alpha trigger records what has been played. Nothing indicates future notes.
    p.alpha(key.b - 4.0, group, 0)
    p.obj(
        1007,
        key.x + 32,
        y + 16,
        {11: 1, 36: 1, 20: 81, 51: group, 35: 1, 10: 0.048 * T, 128: 1, 129: 1.3},
    )


def register(p, box, j):
    from signalwork import note

    start, end = box.start - 0.16, box.end + 0.12
    y = 282 if not j else 24
    iv = "ffde92"
    g = p.group(f"{box.name} played strip")
    p.move(start, g, 0, 0, end - start + 0.08, lock=True)
    p.alpha(start - 5, g, 0)
    p.alpha(start, g, 1, 0.245)
    p.alpha(end - 0.44, g, 0, 0.44)
    w = 37 * len(box.notes) + 16
    with p.place(X(start) + 91, y, g=g, z=143, layer=38):
        p.rect(0, 0, w, 35, "110f27")
        for side in (-1, 1):
            p.rect(0, side * 16.8, w, 1.85, iv, 1)
            tooth(p, side * (w / 2 + 8), 0, 35, 17, -side * 90, "110f27", 0)
            gem(p, side * (w / 2 + 4.5), 0, 10, 17, iv, 1)
        g2 = p.group()
        dx0 = -37 * (len(box.notes) - 1) / 2
        for i, k in enumerate(box.notes):
            x = dx0 + i * 37
            p.dot(x, 0, 26, "413047", 2)
            p.dot(x, 0, 21, "171730", 3)
            gem(p, x, 0, 6.8, 8, "987572", 4)
            g1 = p.group()
            echo(p, k, box.under(k.answer), g1)
            with p.place(x, 0, g=g1, z=6):
                p.dot(0, 0, 25, "12112b")
                note(p, 0, 0, k.switch, 1)
                p.glow(0, 0, 40, 40, "f7cb71", 3, 0.18, hd=True)
            if i:
                p.move(k.b - 0.406, g2, 37, 0, 0.18, ease=1)
        with p.place(dx0, 0, g=g2, z=10):
            for s in (-1, 1):
                p.rect(s * 14, 0, 1.67, 15, "ffcd74")
                tooth(p, 0, 16 * s, 9, 7, 180 if s > 0 else 0, "fff3b7", 1)
                p.glow(0, 11 * s, 24, 20, "ffae34", 1, 0.37, hd=True)


def hall(p, box, j):
    # Each column has three equally unlit pins and matching guides until it answers.
    from rails import palettes

    k = 3 if not j else 7
    sh, d, _m, q, au, iv, _co, _hot = palettes[k]
    register(p, box, j)
    for n, key in enumerate(box.notes):
        target = box.under(key.answer) + 17
        y0 = box.under(key.floor) + 17
        for i, y in enumerate(box.lanes):
            with p.place(key.x, y, z=-52, layer=39):
                if not j:
                    # Fanfold scales and pipes. Dark brass gives way to the daylight case.
                    for s in (-1, 1):
                        p.line(s * 12, 63, s * 24, 45, 3.2, q, 3)
                        p.rect(s * 29, 27, 3.4, 46, sh, 2)
                        p.rect(s * 29, 30, 1.2, 37, au, 3, hd=True)
                        p.line(s * 20, 50, s * 11, 50, 2, au, 4, hd=True)
                    gem(p, 0, 58, 17, 13, d, 2)
                    gem(p, 0, 58, 13, 9, au, 3)
                else:
                    # The return is cut from salmon lacquer with a six-leaf iris in relief.
                    with p.place(y=20):
                        for d1 in [-1, 1]:
                            p.line(d1 * 28, 30, d1 * 23, -10, 5, sh, 2)
                            p.line(d1 * 28, 30, d1 * 23, -10, 1.1, au, 3, hd=True)
                            p.line(0, 31, d1 * 25, 23, 3.4, sh, 2)
                        star(p, 0, 37, 32, 23, "ec9168", 4)
                        p.dot(0, 37, 4.1, iv, 5)
            if j:
                with p.place(key.x, y + 20, z=-24, layer=39):
                    for ang in (22.5, 67.5, 112.5, 157.5):
                        gem(p, 0, 0, 9, 29, au, 1, ang, hd=True)
                    p.dot(0, 0, 14, d, 3)
                    star(p, 0, 0, 12, 13, "ffc199", 4)
        # A real touch reveals the connecting chord, played note and the lane that opened.
        output = p.group(f"{box.name} {n + 1} answered")
        echo(p, key, target - 17, output)
        p.alpha(key.b + 0.22, output, 0, 0.55)
        with p.place(key.x, target, g=output, z=29, layer=39):
            if key.switch:
                h = y0 - target
                p.rect(0, h / 2, 6.5, abs(h), ("ffde76", 0.45, True), 0)
                p.rect(0, h / 2, 2.4, abs(h), "fff19b", 1)
                for k1 in range(1, int(abs(h) // 12)):
                    gem(p, 0, h * k1 / (abs(h) // 12), 8, 12, "fff4d1", 2, hd=k1 % 2 != 0)
                p.glow(0, h / 2, 69, abs(h) * 1.36, "ffa451", 2, 0.52)
            for f in (-1, 1):
                p.line(11 * f, 0, 23 * f, 12, 2.8, "ffdf74", 1)
                star(p, 21 * f, 12, 17, 21, "ffffc9", 2)
            ring(p, 0, 0, 20, "ffed98" if key.switch else "80faff", 3, thin=True)
            p.glow(0, 0, 101, 85, "ff9748" if key.switch else "42e7f5", 4, 0.63)
        # A row of spring teeth advances as each gate sounds. Its parents share one point.
        with p.place(key.x, box.lanes[-1] + 78.7, z=14, layer=39):
            spin = p.group()
            center = at(p, 0, 0)
            p.rotate(key.b - 0.05, spin, center, (90 if not j else -90), 0.48, ease=3)
            p.dot(0, 0, 23, sh)
            for ang in [0, 45, 90, 135]:
                gem(p, 0, 0, 6, 18, au, 2, ang, g=spin, hd=ang % 90 != 0)
            p.dot(0, 0, 9.5, d, 3)
            gem(p, 0, 0, 4.5, 7, iv, 4, g=spin)
