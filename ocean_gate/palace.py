"""The rift opens onto the Hall of the Sun. Warm light sweeps across a folding screen."""

from random import Random

from vectors import gem, mirrored

from .art import plane
from .atelier import blade, center, mist, path, pivot, poly
from .bay import cloud, postgate
from .breakers import roller
from .islands import shrine, terrace
from .koi import ripple
from .manta import stroke
from .motifs import GILT, HONEY, INK, braid, lantern, mon


def imperial(p):
    # Temple on piles. Fitted three-tier gold-swept roof.
    p.glow(0, 125, 433, 399, "f44c16", -3, 0.61)
    p.dot(0, 153, 185, "df582f", -2)
    p.dot(0, 153, 163, "ee7831", -1)
    p.glow(0, 163, 228, 224, "ff9d29", 0, 0.65)
    p.glow(0, 189, 411, 41, "ff9231", 0, 0.27)
    for i in range(3):
        s = 1 - i * 0.211
        with p.place(0, 44 + i * 56, s=s, z=i * 17):
            p.rect(0, 5, 252, 86, "210f26", 1)
            p.rect(0, 12, 229, 71, "9b382d", 2)
            p.rect(0, 8, 244, 57, "542339", 3)
            p.rect(0, -8, 227, 11, "2b1729", 5)
            p.rect(0, -12, 223, 1.5, GILT, 6, hd=True)
            p.rect(0, 13, 224, 22, "c54a2e", 5)
            p.rect(0, 14, 219, 17, "ec782d", 6)
            p.glow(0, 14, 236, 58, "ffb331", 7, 0.55)
            for j in range(-7, 8):
                p.rect(15 * j, 5.3, 4.2, 55, "2f182b", 8, hd=j % 2 != 0)
                if not j % 2:
                    p.rect(15 * j + 1.2, 4, 1.18, 39, "7a302e", 9, hd=True)
            ridge = stroke(
                (-169, 61), (-109, 36), (-42, 60), (0, 87), (42, 60), (109, 36), (169, 61), n=7
            )
            eave = stroke(
                (169, 61), (156, 28), (55, 30), (0, 38), (-67, 30), (-148, 30), (-169, 61), n=6
            )
            poly(p, ridge + eave[1:-1], "241128", 10)
            path(p, ridge, 2.16, "e88b44", 11)
            path(p, eave, 2.15, "b05435", 11)
            for j in (-1, 1):
                with mirrored(p, horizontal=j < 0):
                    p.line(2, 78, 38, 42, 1.78, "673044", 12, hd=True)
                    p.line(39, 65, 66, 39, 1.68, "542738", 12, hd=True)
                    p.line(77, 54, 92, 37, 1.57, "542738", 12, hd=True)
                    p.line(103, 49, 117, 40, 1.2, "542738", 12, hd=True)
                    gem(p, 158, 57, 14, 18, "aa552e", 12, 27, hd=True)
                    p.rect(111, 0, 12, 77, "331126", 8)
                    p.rect(111, 0, 7.66, 71, "a6382b", 9)
                    p.rect(109, 0, 1.3, 69, GILT, 10)
                    lantern(p, 128, 14, 1.69, 8, lit=True, cord=5, hd=True)
                    p.glow(134, 24, 54, 66, "ff8735", 13, 0.31, hd=True)
            if i == 2:
                p.rect(0, 87, 3, 43, INK, 11)
                gem(p, 0, 112, 12, 33, "702133", 11)
                p.rect(0, 95, 21, 4, INK, 12)
                p.dot(0, 110, 4, HONEY, 12)
    mon(p, 0, 121, 12, 42, dark=True, light=False)
    mon(p, 0, 86, 19, 44, dark=True)
    terrace(p, -193, 17, 386, 0, 42, "20162b", 60)
    p.rect(0, -6, 386, 47, "1e1528", 57)
    mist(p, 0, 29, 640, 258, ("1f132c", 0.87), 63)
    p.glow(0, 17, 601, 37, "fa5927", 64, 0.42, hd=True)


def parasol(p, j, b):
    """A sunburst of between-beat picture panels with a lacquer boss."""
    g = p.group()
    axis = pivot(p)
    p.rotate(b, g, axis, (-1) ** j * 84, 9.1, ease=1)
    with p.place(g=g):
        p.dot(0, 0, 189, "431229", 0)
        for k in range(16):
            angle = 22.5 * k
            x, y = center(43, angle)
            blade(p, x, y, 35.69, 88.5, "af392c" if k % 2 else "cd482e", 2, angle + 90)
            v, u = center(93.6, angle - 11.25)
            p.line(0, 0, v, u, 1.18, "552134", 3)
            gem(p, *center(76, angle), 15, 9, "e89542", 4, angle, hd=True)
            gem(p, *center(76, angle), 8, 4, "9a2831", 5, angle, hd=True)
            if k % 2:
                p.oval(*center(51, angle), 47, 11, "7c2036", 4, angle, hd=True)
                p.dot(*center(57, angle), 3.2, GILT, 5, hd=True)
        for i, r in enumerate((88, 81, 64, 31, 13)):
            ripple(p, 0, 0, r, 6, GILT if i % 2 == 0 else "652236", hd=i % 2 == 1)
        mon(p, 0, 0, 16.4, 8, dark=True, light=False)
        p.glow(0, 0, 222, 212, "ff6c1d", 19, 0.29)
        p.glow(13, 23, 108, 198, "ff8726", 19, 0.38, 71, hd=True)


def furnace(p):
    with plane(
        p,
        "palace | gold roof",
        109.82,
        126.12,
        116.45,
        cx=130,
        y=16,
        speed=29.26,
        z=-466,
        layer=14,
        fade=2.26,
    ):
        imperial(p)
        for sign in (-1, 1):
            x = sign * 226
            shrine(p, x, 32, 1.81, 2, roof="241128", wall="51203a")
            shrine(p, x + sign * 95, 19, 1.32, 1, roof="241128", wall="411831", levels=2, thin=True)
            p.glow(x, 56, 115, 94, "fc6c1a", 34, 0.35)
            postgate(p, x + sign * 152, 39, 2.09, 14, lit=True, ropes=False)
            cloud(p, 196 * sign, 176, 1.29, "8a3147", "cd7950", 8, 5 + sign)
        mist(p, 0, 143, 1331, -514, ("250c23", 0.48), 68)
    with plane(
        p,
        "palace | painted umbrellas",
        110.32,
        124.5,
        116.7,
        cx=101,
        y=163,
        speed=49,
        z=-287,
        layer=18,
        fade=1.64,
    ):
        for j, (a, b, s) in enumerate(
            [(-402, 68, 1.21), (-261, 78, 0.48), (314, 38, 1.18), (463, -48, 0.65)]
        ):
            with p.place(a, b, s=s, hd=j % 2 == 1):
                parasol(p, j, 110.33 + j * 1.34)
        mist(p, 0, 21, 1359, 541, ("28122c", 0.77), 27)
    with plane(
        p, "palace | embers", 110.9, 129.98, 120.8, cx=110, y=0, speed=31, z=-199, layer=20, fade=1.37
    ):
        # Count the successive drum phrases in moving bands of falling petals.
        rng = Random(348)
        for j in range(8):
            x = (j - 3.5) * 92
            g = p.group()
            at = 111.41 + 1.84 * j
            p.alpha(110, g, 0)
            p.alpha(at, g, 0.75, 0.54)
            p.move(at, g, 19 + rng.uniform(-51, 61), -190, 5.96, ease=1)
            p.alpha(at + 4.01, g, 0, 1.79)
            with p.place(x, 214, g=g):
                for k in range(17):
                    a, b = rng.uniform(-205, 187), rng.uniform(-34, 155)
                    d = rng.uniform(2.7, 7.2)
                    p.oval(
                        a,
                        b,
                        d,
                        d * 0.39,
                        "f37749" if k % 3 else "ffb552",
                        1,
                        rng.uniform(9, 185),
                        hd=k % 3 != 0,
                    )
                    if k % 5 == 1:
                        p.glow(a, b, 19, 27, "ff461c", 2, 0.58, hd=True)
        for j in range(7):
            x = 186 * (j - 3)
            h = 277 + (j % 2) * 35
            braid(p, x - 93, h + 42, x + 93, h + 42, 57, 2.8, 2, gold="a25537", hd=True)
            lantern(p, x, h - 44, 2.05, 6, lit=True, cord=6, hd=True)
        mist(p, 0, 317, 1282, -210, ("42112d", 0.5), 22)
    # The warm breaking wave rises where the cold one did on the first dash.
    with plane(
        p,
        "palace | undertow",
        119,
        130.3,
        123.84,
        cx=174,
        y=130,
        speed=48.67,
        z=-367,
        layer=17,
        fade=1.4,
    ):
        with mirrored(p, horizontal=True):
            roller(p, cold=False)
        p.glow(49, 36, 472, 271, "f46c24", 10, 0.27)
