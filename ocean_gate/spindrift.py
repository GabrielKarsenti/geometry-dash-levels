"""Two painted breakers, one lit by the bell and one by the sun."""

from random import Random

from vectors import bezier, gem

from .atelier import path, streak, taper
from .manta import stroke


def foam(p, cold):
    salt, lit, cave = ("a9ecda", "d9ffe0", "0d4f74") if cold else ("efae63", "ffe79d", "9a3e40")
    # The curled fingers have a wet underside, concavities and a few
    # long torn threads, unlike a row of round foam stamps.
    r = Random(884)
    with p.place(z=6):
        edge = stroke(
            (-133, -29),
            (-100, 20),
            (-94, 41),
            (-47, 89),
            (22, 157),
            (92, 104),
            (97, 68),
            (102, 51),
            (80, 24),
            (83, 22),
            n=12,
        )
        for j in range(3):
            pts = [(x - 2.4 * j - 3, y + 4.7 * j) for x, y in edge]
            path(p, pts, 1.23 - j * 0.2, lit if j == 0 else salt, 0, hd=j > 0)
        for idx in (4, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 25, 27):
            x, y = edge[idx]
            q = r.uniform(0.52, 1.26)
            if idx == 21:
                q = 1.55
            if idx >= 23:
                q *= 0.78
            with p.place(x, y, s=q):
                pts = stroke((-7, 0), (-5, 13), (13, 20), (18, 13), (24, 6), (15, -4), (14, 3), n=6)
                taper(p, pts, [2, 3, 7, 10, 10, 8, 7, 7, 6, 4, 3, 2, 0.31], salt, 1)
                inside = stroke((-3, 2), (5, 17), (20, 18), (19, 9), (19, 4), (13, 5), (14, 9), n=5)
                path(p, inside, 1.4, lit, 2, hd=True)
                tip = bezier((8, 15), (21, 26), (30, 24), (31, 9), n=7)
                taper(p, tip, [5.1, 5.31, 3.0, 2.1, 1.87, 1.26, 1.9, 0.7], lit, 3)
                taper(p, bezier((2, 1), (11, 9), (13, 14), (19, 8), n=6), [1.2, 0.31], cave, 3, hd=True)
                p.oval(29, 6, 3.63, 6.7, lit, 2, 14, hd=True)
                p.oval(27.3, -1, 1.93, 3.2, salt, 2, -11, hd=True)
                for k in range(4):
                    p.oval(
                        r.uniform(1, 39),
                        r.uniform(23, 41),
                        r.uniform(0.8, 2.7),
                        r.uniform(1.4, 3.3),
                        lit,
                        2,
                        hd=True,
                    )
        # Paths under the foam describe the volume of the tunnel.
        for k in range(4):
            pts = stroke(
                (-206 + 23 * k, -87),
                (-37 + 3 * k, -76),
                (14 * k - 75, 47 - 8 * k),
                (-5 + 11 * k, 62 - 12 * k),
                (33, 72 - 14 * k),
                (42, 39 - 9 * k),
                (68, 49 - 6 * k),
                n=9,
            )
            taper(p, pts, [0.84, 1.38], (lit, 0.77) if k == 0 else (salt, 0.57), 1, hd=k != 0)
            for j in [7, 12, 14, 16]:
                a, b = pts[j]
                u, v = pts[j + 1]
                streak(p, a, b, u, v, 2.06, (salt, 0.72), 2, hd=True)
        # Fans of spray driven directly by the phrase change.
        beat = 49.03 if cold else 122.16
        for j in range(3):
            splash = p.group()
            t = beat + j * 1.45
            p.alpha(beat - 6, splash, 0)
            p.alpha(t, splash, 0.98, 0.37)
            p.move(t, splash, (61 + 9 * j) * (1 if cold else -1), 53, 1.68, ease=3)
            p.move(t + 1.7, splash, 37 * (1 if cold else -1), -98, 1.12, ease=2)
            p.alpha(t + 1.49, splash, 0, 1.33)
            with p.place(42, 84, g=splash, hd=True):
                for k in range(33):
                    x = r.gauss(0, 27)
                    y = r.gauss(10, 22) - x * x * 0.003
                    p.oval(x, y, r.uniform(1, 4.03), r.uniform(1.2, 3.44), lit, 3, -11)
                    if k % 5 == 1:
                        gem(p, x, y - 1, 0.86, 8.16, salt, 3, -37)
