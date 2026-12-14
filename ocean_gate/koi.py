"""Paired currents for the first dual. Two mirror carp turn around a single pearl."""

from random import Random

from vectors import arc, bezier, gem, mirrored

from .art import plane, school
from .atelier import center, path, pivot, streak, taper
from .goldleaf import carp


def arcwater(p, a, b, r, d, c, z, salt):
    """Fine cirrus converges on the turn made by a fin and breaks in its wake."""
    from math import pi, sin

    rng = Random(salt)
    pts = []
    widths = []
    for j in range(15):
        u = j / 14
        pts.append(center(r + d * (1 - u) ** 2, a + (b - a) * u))
        widths.append(0.21 + (sin(pi * u) ** 1.31) * 2.56)
    taper(p, pts, widths, c, z, hd=True)
    for j in range(11):
        angle = rng.uniform(a, b)
        t = (angle - a) / (b - a)
        u, v = center(r + d * (1 - t) ** 2 + rng.uniform(2.3, 10.7), angle)
        gem(p, u, v, rng.uniform(1.18, 6.86), rng.uniform(0.5, 1.95), c, z + 1, angle + 90, hd=True)


def pair(p, k):
    from .hingedcarp import fish, tail

    copper = k == 0
    tint = "ff944c" if copper else "2bcbe8"
    tail_g = p.group("carp | rudder " + str(k))
    joint = pivot(p, -64, 51)
    beat = 26.36 + 0.39 * k
    previous = 0
    for j in range(19):
        # Tail beats tighten into both turns. They trail the front fins.
        span = (0.73, 0.85, 0.89, 0.94, 0.86)[(j + k) % 5]
        lift = (-1 if j % 2 == 0 else 1) * (13.7 if j in (3, 4, 8, 9, 13, 14) else 9.45)
        p.rotate(beat, tail_g, joint, lift - previous, span - 0.009, ease=1)
        beat += span
        previous = lift
    p.glow(2, 73, 213, 142, tint, 0, 0.27)
    p.glow(64, 42, 78, 86, tint, 1, 0.26)
    for j in range(2):
        col = (tint, (0.26, 0.105)[j], True)
        arcwater(
            p, 63 + 22 * j, 127 + 19 * j, 107 + j * 7, 62 + j * 9, col, 3 + j * 2, 501 + j + k * 10
        )
    # Streaming filaments on the inside of the turn, revealed by the gill.
    for j in (0, 3):
        ends = bezier(
            (-72, 14 + j * 3), (-23, 46 + j * 4), (42, 66 - j * 6), (51 - j * 3, 3 - j * 6), 10
        )
        taper(p, ends, [0.19, 1.31], (tint, 0.25, True), 6, hd=True)
    with p.place(z=11):
        with p.place(g=tail_g):
            tail(p, copper)
        fish(p, copper)
        carp(p, copper)
        p.glow(41, 66, 130, 54, tint, 30, 0.16, -21, hd=True)


def ripple(p, x, y, r, z, chrom, *, hd=None):
    # A pair of fine broken arcs. The GD quarter pieces aren't oriented
    # consistently with the vector mock-up, so engrave these explicitly.
    for a in (20, 200):
        arc(p, x, y, r, a, a + 134, max(0.85, r * 0.019), chrom, z, n=9 if r > 58 else 6, hd=hd)


def twin(p):
    with plane(
        p,
        "twin | two carp",
        26.73,
        42.3,
        34.65,
        cx=123,
        y=157,
        speed=8.3,
        z=-241,
        layer=16,
        fade=1.73,
        scale=1.087,
    ):
        p.glow(0, 0, 677, 384, "265c9d", 0, 0.37)
        p.glow(-79, 56, 527, 341, "552cad", 0, 0.32)
        p.glow(119, -12, 377, 441, "bd4134", 0, 0.23)
        pivotid = pivot(p)
        rotor = p.group("twin | orbit")
        # Continuous rotation with a half-turn at the phrase change. The
        # measured angle increases clockwise, following both koi's noses.
        p.rotate(26.77, rotor, pivotid, 180, 8.0)
        p.rotate(34.78, rotor, pivotid, 179.8, 7.4)
        with p.place(g=rotor):
            for k in range(2):
                surge = p.group("twin | turn " + str(k))
                sign = 1 if not k else -1
                # The carp peel apart on the two long holds. Straightening
                # the orbit makes the two swells follow the dual paths.
                for at, distance, duration in (
                    (26.82, 62, 3.69),
                    (30.55, -62, 4.02),
                    (34.68, -88, 3.86),
                    (38.63, 87, 3.41),
                ):
                    p.move(at, surge, sign * distance, sign * distance * 0.117, duration, ease=1)
                with p.place(22 * sign, 0, g=surge), mirrored(p, horizontal=bool(k), vertical=bool(k)):
                    pair(p, k)
        for j, beat in enumerate((27.95, 31.93, 35.94, 39.8)):
            swell = p.group()
            p.alpha(24, swell, 0)
            p.alpha(beat, swell, 0.23, 0.4)
            p.scale(beat, swell, pivotid, 4.8, 2.6, ease=3)
            p.alpha(beat + 0.24, swell, 0, 2.21)
            with p.place(g=swell):
                for side in (1, -1):
                    with mirrored(p, horizontal=side < 0, vertical=side < 0):
                        seg = bezier((-44, 14), (-12, -1), (19, 23), (54, 20), n=10)
                        taper(
                            p,
                            seg,
                            [0.13, 0.2, 0.45, 0.67, 0.76, 0.73, 0.53, 0.4, 0.31, 0.27, 0.1],
                            ("fcce81", 0.53, True) if j % 2 else ("74ecef", 0.44, True),
                            0,
                            hd=True,
                        )
        # The unlit seed at the beginning of the dual becomes a warm thread.
        p.glow(0, 0, 131, 91, "d9723c", 42, 0.31)
        p.glow(0, 0, 54, 43, "ffb463", 42, 0.19)
        streak(p, -62, -1, 68, 1, 2.16, ("fcc273", 0.38, True), 43, hd=True)
        p.glow(0, 0, 27, 25, "ffb14e", 52, 0.05)
    with plane(
        p, "twin | eddies", 26.64, 43, 34, cx=99, y=177, speed=16.2, z=-427, layer=18, fade=2.05
    ):
        for side in (-1, 1):
            with mirrored(p, horizontal=side < 0, vertical=side < 0):
                for j in range(4):
                    a = bezier(
                        (-581, 46 - 7 * j),
                        (-251, -147 + 6 * j),
                        (-144, 221 + 12 * j),
                        (339, 107 + j * 9),
                        13,
                    )
                    path(
                        p,
                        a,
                        1.71 if j == 0 else 0.67,
                        ("6396cc", 0.37) if side > 0 else ("df8e6e", 0.26),
                        1,
                        hd=j > 1,
                    )
                    if not j:
                        for k in (5, 8, 11):
                            streak(p, *a[k - 1], *a[k], 2.11, "74688b", 3, hd=True)
                school(
                    p,
                    -168,
                    -6,
                    6.8,
                    13,
                    "6e4968" if side < 0 else "355478",
                    3,
                    seed=451,
                    direction=-1,
                    hd=True,
                )
