"""One uninterrupted timber landing. The old floor contact remains at y=0."""

# The first camera overlooks the water below the spawn point. Only the
# framing changes. A jump on the first beat still starts on the original lip.
DIP = -33.0
RAISE = 1.16
HOLD = 2.48


def framing(p):
    from canvas import T

    for b, y, duration in ((0.002, DIP, 0), (RAISE, 0, HOLD)):
        p.trigger(b, 1916, {28: 0, 29: y, 155: 1, 10: duration * T, 30: 1, 85: 2}, 6)


def projection(p, base):
    # Match the two art-only camera keys on the first bars of the offline
    # readback. Compensate the follow term, independently of the player.
    import numpy as np

    from canvas import T
    from layout import X

    keys = [q for q in p.ob if q[1] == 1916]
    if not keys:
        return
    start = X.beat(keys[1][2])
    span = keys[1][10] / T
    height = keys[0][29]

    def at(b):
        f = np.clip((b - start) / span, 0, 1)
        return height * np.where(f < 0.5, 1 - 2 * f * f, 2 * (1 - f) ** 2)

    p.height = p.height.copy()
    p.height += at(np.arange(len(p.height)) * p.m.step) / 0.62
    pts = np.r_[0, np.linspace(start, start + span, 21)]
    p.bands = list(zip(*([(float(b), base[0][1] + float(at(b))) for b in pts] + list(base[1:]))))


def launch(p, lo, hi):
    w = hi - lo
    deep = "041224"
    wood = "521e28"
    sea = "0b4247"
    gold = "eeb163"
    with p.place():
        p.rect(0, -14.2, w, 28.4, deep, 0)
        p.rect(0, -10.4, w - 2, 17.2, sea, 1)
        p.rect(0, -21.7, w - 4, 3.3, wood, 1)
        p.rect(0, -18.5, w - 1, 0.9, gold, 2)
        p.rect(0, -2.9, w, 4.8, "0c6065", 3)
        p.rect(0, -1.12, w, 2.24, p.lights["jade"], 4)
        p.rect(0, -0.47, w, 0.94, "d7fff2", 5)
        p.oval(0, -1.1, w * 0.77, 1.5, "f8ffdd", 6)
        # Underwater stilts recede behind the launch. Leave a long,
        # clean moving reflection under the first jump.
        for n, x in enumerate((-261, -145, -29, 87, 203)):
            x -= p.ox
            p.rect(x, -53.2, 12, 62, deep, 1)
            p.rect(x - 1, -52, 7.8, 59, wood, 2)
            p.rect(x - 3, -51, 1.41, 58, "a95139", 3)
            for k in (-1, 1):
                p.line(x + k * 16, -25, x + k * 3.81, -39, 3.5, deep, 2)
                p.line(x + k * 15, -25, x + k * 4.24, -38, 1.4, "8e4733", 3)
            p.rect(x, -25, 24, 5.0, deep, 4)
            p.rect(x, -26, 20, 1.1, gold, 5)
            p.rect(x, -80.3, 16, 5.1, deep, 4)
            p.rect(x, -78.5, 13.2, 1, "be694a", 5)
            p.oval(x, -84, 41, 2.1, "34607b", 4)
            p.oval(x - 2, -86.3, 28, 1.4, "518799", 5)
            p.oval(x - 3, -94, 11, 1, "ac6d53", 5)
            p.oval(x, -97, 19, 0.9, "27506a", 5)
            p.oval(x + 5, -91.1, 20, 0.9, "54869b", 5)
            if n == 4:
                continue
            for k, a in enumerate((0.66, 1, 0.68)):
                d = 13 * a
                u = x + 58 + (k - 1) * 19
                p.oval(u, -17.3, 2 * d, 1.47 * d, gold, 2)
                p.oval(u, -17.6, 2 * d - 2, 1.47 * d - 1.5, sea, 3)
                p.oval(u, -17.75, 1.32 * d, 0.95 * d, gold, 4)
                p.oval(u, -18.2, 1.32 * d - 2, 0.95 * d - 1.3, sea, 5)
            p.rect(x + 58, -22.6, 65, 7.55, deep, 6)
            p.rect(x + 58, -21, 67, 2.6, wood, 7)
            p.rect(x + 58, -18.83, 65, 1.2, gold, 8)
        p.rect(0.5 * w - 2, -11, 3.0, 17, gold, 8)
    p.islets = getattr(p, "islets", [])
    p.islets.append((0, w, w, "opening", True))
