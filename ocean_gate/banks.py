"""The long scroll between the principal shrines. Reuse two parallax strips."""

from random import Random

from vectors import arc, bezier, gem

from .art import bubbles, coral, kelp, plane
from .atelier import mist, path, poly, taper
from .bay import postgate
from .coast import runner
from .islands import shoal, shrine, terrace, wall
from .manta import stroke
from .motifs import braid, lantern, mon, paper, smallgate


def distant(p, width, seed):
    rnd = Random(seed)
    q = [(0, 90)]
    for i in range(1, 22):
        x = i * width / 22
        y = rnd.uniform(64, 178)
        if i in (5, 14):
            y += 34
        q.append((x, y))
    q.append((width, 90))
    col = p.lights["range"]
    ink = p.lights["ink"]
    wall(p, q, col, 0, shade=("071329", 0.32), rim=("3681a1", 0.37), seed=seed, columns=29)
    for j, i in enumerate((2, 5, 8, 12, 15, 17, 20)):
        x, y = q[i]
        s = rnd.uniform(0.6, 1.36)
        if j in (2, 5):
            smallgate(p, x, y - 4, s, 3, col=ink, rim=col, ink=ink)
        else:
            shrine(p, x, y - 5, s, 3, levels=2 + j % 2, thin=True, wall=col, hd=j % 2 == 1)
        if j % 3 == 0:
            terrace(p, *q[i], width / 22, q[i + 1][1] - q[i][1], 5, ink, 4)
    # Haze below the roofs unites otherwise disconnected pieces of coast.
    mist(p, width / 2, 33, width + 0.2, 314, p.lights["deep"], 38)
    p.shape(1888, width * 0.5, 150, width * 1.01, 279, ("253b62", 0.29), 39)
    for j in range(4):
        x = width * (0.15 + 0.223 * j)
        y = rnd.uniform(59, 243)
        shoal(
            p,
            x,
            y,
            108,
            rnd.randint(12, 21),
            seed * 40 + j,
            "326886" if j % 2 else "273856",
            40,
            h=7,
            rise=(-1) ** j * 23,
            scale=0.86,
        )


def near(p, width, seed):
    rng = Random(seed)
    ink = p.lights["ink"]
    q = [(0, 38)]
    for i in range(1, 21):
        x = i * width / 21
        y = rng.uniform(22, 68)
        if i in (6, 17):
            y += 41
        q.append((x, y))
    q.append((width, 38))
    wall(p, q, ink, 0, rim="26344c", shade=("193656", 0.47), columns=22, seed=seed, miny=-18)
    for j, (x, y) in enumerate(q[1:-1]):
        h = rng.uniform(16, 46)
        if j in (1, 6, 11, 17, 8):
            coral(
                p,
                x,
                y - 9,
                h,
                "4e263b" if j % 2 else "352e49",
                p.lights["coral"],
                3,
                seed + j,
                n=4,
                sg=(-1) ** j,
                hd=j % 2 != 0,
            )
        else:
            kelp(p, x, y - 14, h, ink, "364567", 2, n=4, seed=seed + j)
        if j % 3 == 1:
            bubbles(p, x, y - 6, 2.15, seed + j, 12, 4, dx=32, height=rng.uniform(65, 172))
    mist(p, width * 0.5, -9, width + 0.15, 169, ("071128", 0.59), 6)
    p.glow(width * 0.5, 29, width * 0.98, 72, "266e87", 7, 0.27, hd=True)


def scroll(p):
    # At the cipher the screen doors take the far bank's place. At the
    # guardian the detailed mural has its own shoals and coral.
    far=((6.72,29.4,.93),(36.85,63.17,.88),(97.6,113.2,.72),(125.72,143.41,.85))
    bed=((7.06,38.54,.72),(41.37,63.63,.9),(98.47,111.9,.68),(126.3,143.84,.92),
         (153.22,169.36,.62))
    runner(p,"tapestry | distant",1064,far,86,-565,13,distant)
    runner(p,"tapestry | seabed",1086,bed,17,-179,24,near)


def lift(p, group, rise, at, period):
    p.move(at, group, 0, rise, period, ease=1)
    p.move(at + period + 0.04, group, 0, -rise, period, ease=1)


def procession(p):
    # Lantern ceremony. The reflection of the first torii is now overhead.
    with plane(
        p,
        "causeway | lintels",
        12.52,
        30.7,
        20.7,
        cx=73,
        y=65,
        speed=12.86,
        z=-448,
        layer=17,
        fade=2.64,
    ):
        for j, (x, y, s) in enumerate(
            [
                (-341, 1, 1.12),
                (-187, 15, 1.76),
                (-56, 18, 1.2),
                (69, 22, 1.76),
                (258, 0, 2.2),
                (464, 30, 1.74),
            ]
        ):
            postgate(p, x, y, s, 2, lit=j % 2 == 0, black=j % 2 == 1, ropes=j == 3, hd=bool(j % 2))
            p.glow(x, y + 38 * s, 52 * s, 119 * s, "ff692d", 29, 0.52 if j % 2 == 0 else 0.21)
        mist(p, 0, 26, 1073, 280, ("12223d", 0.75), 34)
        p.rect(0, 4, 1087, 13, p.lights["ink"], 36)
        p.rect(0, 11, 1087, 1.9, "a85a44", 37, hd=True)
        for j in range(19):
            p.rect(-489 + 54 * j, -32, 12, 86, p.lights["ink"], 34)
        terrace(p, -488, 12, 948, 0, 42, p.lights["ink"], 38)
        mist(p, 0, 0, 1148, 217, ("152443", 0.62), 40)
    with plane(
        p,
        "causeway | lights",
        13.02,
        30.4,
        22.51,
        cx=135,
        y=184,
        speed=37.5,
        z=-300,
        layer=19,
        fade=1.76,
    ):
        for j in range(10):
            x = -627 + j * 141
            y = 111 + (j % 3) * 21
            k = 88 + (j % 3) * 21
            # Lanterns rise in succession, peaking just before their accent.
            g = p.group()
            lift(p, g, 12.2, 14.36 + j * 1.15, 2)
            with p.place(x, y, g=g):
                p.rect(0, 29, 2.56, 92, "26172a", 0)
                p.rect(0, -k * 0.38, 1.86, k * 0.76, "281629", 0)
                p.rect(0.4, -k * 0.38, 0.67, k * 0.76, "ad6a42", 1, hd=True)
                if j % 3 == 1:
                    lantern(p, 0, -k * 0.78, 2.09, 3, lit=True)
                    lantern(p, 0, -k * 0.78 - 34, 1.57, 2, lit=True)
                else:
                    lantern(p, 0, -k * 0.84, 2.94, 3, lit=True)
                p.glow(0, -k * 0.8, 138, 174, "ff7732", 2, 0.34 if j % 2 else 0.23)
                if j % 2 == 1:
                    paper(p, 12, -31, 1.9, 4, hd=True)
        for j in range(9):
            x = -627 + j * 141
            y = 111 + (j % 3) * 21
            yy = 111 + ((j + 1) % 3) * 21
            braid(p, x, y, x + 141, yy, 56, 2.8, 0, gold="9d5734", steps=10, hd=True)
            for f in (1, 2):
                paper(p, x + 47 * f, y + (yy - y) * f / 3 - 49, 1.84, 1, col="c88852", hd=True)
        mist(p, -18, -5, 1400, 242, ("1c1832", 0.56), 25)
    with plane(
        p,
        "causeway | gliding shoal",
        14.2,
        28.31,
        21.3,
        cx=82,
        y=116,
        speed=-32,
        z=-217,
        layer=19,
        fade=1.12,
        ld=True,
    ):
        shoal(p, 0, 16, 284, 35, 142, "6a4653", 0, h=11, rise=91)
        shoal(p, -120, 42, 158, 28, 601, "643545", 0, h=7, rise=62)
    with plane(
        p, "twin | lacquer screen", 26, 41.83, 34, cx=97, y=161, speed=30, z=-452, layer=18, fade=1.65
    ):
        for j in range(6):
            x = -504 + 198 * j
            p.rect(x, 0, 18, 519, p.lights["ink"], 1)
            p.rect(x - 3, 0, 5, 519, "34223d", 2)
            p.rect(x - 6, 0, 1.21, 519, "61324f", 2)
            for k in (-1, 1):
                p.rect(x, k * 120, 27, 8, "0e172d", 3)
                p.rect(x, k * 120, 28, 1.1, "b17a47", 4, hd=True)
                p.line(x, k * 120, x + k * 41, k * 152, 6, p.lights["ink"], 4)
                p.line(x, k * 120, x + k * 41, k * 152, 0.88, "763b41", 5, hd=True)
                p.glow(x, k * 120, 54, 54, "ff7c21" if k > 0 else "47bbc4", 6, 0.31, hd=True)
        for u in (-1, 1):
            p.rect(-42, 149 * u, 1172, 11, p.lights["ink"], 2)
            p.rect(-42, 147 * u, 1172, 1.3, "7c4242", 3)
            for j in range(8):
                x = -468 + 125 * j
                mon(p, x, u * 147, 5, 4, small=True, hd=True)
        mist(p, 0, -151, 1162, 238, ("17142c", 0.81), 17)


def echo(p, x, y, s, z, c, *, hd=None, reverse=False):
    """A manta in plan view. A long fork, swept fins and the two rolled cephalic lobes."""
    from vectors import mirrored

    with p.place(x, y, s=s, z=z, hd=hd), mirrored(p, horizontal=reverse):
        for a in (-1, 1):
            with mirrored(p, vertical=a < 0):
                fin = stroke(
                    (24, 2),
                    (23, 18),
                    (-3, 28),
                    (-18, 69),
                    (-24, 46),
                    (-33, 39),
                    (-26, 18),
                    (-23, 13),
                    (-34, 3),
                    (-46, 0),
                    n=4,
                )
                poly(p, fin + [(24, -0.5)], c, 0)
                arc(p, 25, 6, 5, 225, 459, 2.57, c, 0, n=6)
                path(p, fin[:5], 1.17, "387992", 1, hd=True)
                for k in range(7):
                    p.oval(-k * 3, 11 + 3.3 * k, 2.7, 1.52, "4994a7", 2, hd=True)
                gem(p, 15, 6, 4.7, 1.64, "eb9963", 3, hd=True)
        tail = bezier((-29, 0), (-61, 0), (-60, -11), (-92, -4), 8)
        taper(p, tail, [4, 0.21], c, 0)


def dive(p):
    with plane(
        p, "dive | cliffs", 37.73, 50.38, 44.82, cx=94, y=0, speed=27.4, z=-420, layer=15, fade=1.68
    ):
        rng = Random(131)
        for i in range(13):
            x = -515 + i * 84
            h = rng.uniform(127, 324)
            a = rng.uniform(4, 14)
            p.rect(x, h / 2 - 19, 29, h, p.lights["range"], 0, -a)
            p.rect(x - 8, h / 2 - 20, 14, h, p.lights["ink"], 1, -a)
            p.rect(x + 3, h / 2 - 15, 2.14, h, "2e6684", 2, -a, hd=True)
            for j in range(5):
                xx = x + (j * 0.17 - 0.5) * h * 0.138
                yy = h * 0.16 * j
                p.rect(xx, yy, 39, 5, p.lights["ink"], 3, -a, hd=True)
            if i % 3 == 1:
                p.glow(x, h - 77, 116, 257, "177cc0", 4, 0.17)
        mist(p, 0, 98, 1305, 346, ("061a37", 0.74), 6)
        mist(p, 0, 305, 1279, -205, ("091b37", 0.43), 6)
    # The first, distant silhouette comes in from the left and leaves a wake.
    with plane(
        p,
        "dive | first sight",
        38.29,
        49.12,
        44.05,
        cx=119,
        y=202,
        speed=-73,
        z=-325,
        layer=17,
        fade=1.2,
    ):
        echo(p, 0, 0, 1.82, 2, "09213b")
        echo(p, -143, 94, 0.67, 1, "102f4d", hd=True)
        echo(p, -174, -36, 0.57, 1, "102f4d", hd=True)
        shoal(p, -39, 2, 396, 38, 546, "174365", 8, h=38, rise=-67, direction=-1)
        p.glow(-68, 44, 222, 264, "267dbd", 9, 0.21)
        for j in range(3):
            path(
                p,
                bezier((-245, 64 - j * 17), (-141, -22), (8, -34), (66, -140), 10),
                1.29,
                ("56e1d5", 0.16),
                10,
                hd=True,
            )
