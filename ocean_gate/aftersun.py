"""Goldbreak. The glass around the stolen sunset splits on the downbeat of 96.

Four kintsugi splinters leave the sun's true centre, arc up through the open
water above the lane, and lay themselves down one after another as a single
S of gold whisker sparks. The spark front reaches the brow of the sea dragon
on beat 102, the moment it lifts. The dragon itself belongs to ascent.py and
is never drawn here.

Inside the plane, x is editor units ahead of the player and y is world
height (up), because the plane is locked to the player with no drift of its
own. One beat is 60/128 s.
"""

from math import atan2, cos, degrees, radians, sin

from .art import Ink, plane
from .atelier import path, pivot, poly, sparkle, streak, taper
from .manta import PEAK, S
from .motifs import GILT, GLINT, HONEY

DOWNBEAT = 96
CURRENT = 99.4  # the splinters' water begins to travel with the dragon
RAISE = 102.0  # the spark front reaches the dragon's brow
DONE = 104.8
Z = -300  # plane depth; inner offsets keep every shape in -313..-269
LAYER = 22

# shrine.sunset: plane(cx=1, y=144, speed=8.5, scale=S, peak=PEAK), then
# p.place(*Ink(p).at(1088, 225)); heart() draws the disc about that origin.
SUN_CX, SUN_Y, SUN_SPEED = 1, 144, 8.5

# ascent.sea_spirit: plane(cx=47, y=148, speed=-36.72, peak=107.85, scale=0.84).
DRAGON_CX, DRAGON_Y, DRAGON_SPEED, DRAGON_PEAK, DRAGON_S = 47, 148, -36.72, 107.85, 0.84
RIDE = (101.9, 25, 1.87)  # the dragon's first rise in "tide | bounding"

# The S winds through open water at the height of the active camera
# before following the illuminated brow in the dragon's first pose.
WHISKER = (
    (579, 75),
    (525, 148),
    (311, 132),
    (292, 75),
    (256, -12),
    (463, 3),
    (340, -58),
    (248, -108),
    (143, -40),
    (160, 70),
)

# Start one shard along each major fracture. The upper and lower pieces
# part in two directions so the spread remains visible through the beams.
# landing index, angle, length, scale, swing, end, easing, lift, lift end
SPLINTERS = (
    (0, 22, 55, 0.91, 0, None, 3, 32, 97.62),
    (7, 146, 59, 1.19, -122, 97.58, 1, 37, 97.6),
    (14, -21, 52, 0.89, 107, 97.99, 1, -87, 98.6),
    (21, -127, 49, 0.8, -86, 98.4, 1, -101, 98.44),
)

# The splinter outline in (length, width) fractions: a tapering sliver whose
# wide shoulder faces the viewer and whose needle point recedes.
RIM = ((0.60, 0.02), (0.12, 0.50), (-0.30, 0.34), (-0.40, -0.06), (-0.18, -0.40), (0.22, -0.30))
CRACK = ((-0.40, -0.06), (-0.22, 0.10), (-0.06, -0.04), (0.12, 0.08), (0.30, -0.02), (0.50, 0.02))


def sun_centre(b):
    """The disc's centre, relative to the player, at beat b."""
    u, v = Ink(None).at(1088, 225)
    return SUN_CX + SUN_SPEED * (PEAK - b) + u * S, SUN_Y + v * S


def dragon_point(b, lx, ly):
    """A point of the dragon's local art, relative to the player, at beat b (ride excluded)."""
    return (
        DRAGON_CX + DRAGON_SPEED * (DRAGON_PEAK - b) + DRAGON_S * lx,
        DRAGON_Y + DRAGON_S * ly,
    )


def chain(nodes, n=8):
    """Joined cubic curves, n samples each."""
    out = [nodes[0]]
    for i in range(0, len(nodes) - 1, 3):
        a, b, c, d = nodes[i : i + 4]
        for k in range(1, n + 1):
            t = k / n
            u = 1 - t
            out.append(
                tuple(
                    u**3 * a[j] + 3 * u * u * t * b[j] + 3 * u * t * t * c[j] + t**3 * d[j]
                    for j in (0, 1)
                )
            )
    return out


def heading(pts, i):
    (a, b), (c, d) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
    return degrees(atan2(d - b, c - a))


def front(i, count):
    return CURRENT + i * (RAISE - CURRENT) / (count - 1)


def splinter(p, length, angle, glass, seam, liquid):
    """Gold-seamed glass in perspective, drawn about its own pivot."""
    w = 0.30 * length
    ca, sa = cos(radians(angle)), sin(radians(angle))

    def q(u, v):
        uu, vv = u * length, v * w
        return uu * ca - vv * sa, uu * sa + vv * ca

    rim = [q(u, v) for u, v in RIM]
    with p.place(g=glass):
        # Trapped sunset light inside the body of the glass.
        p.glow(*q(0.04, 0.02), 1.55 * length, 2.6 * w, "ffad57", 0, 0.3, angle)
        # The back face shows as a thin deep-water edge: thickness in depth.
        poly(p, [q(u - 0.035, v - 0.12) for u, v in RIM], ("123b5c", 0.55), 1)
        poly(p, rim, ("a9e6e6", 0.32), 2)
        poly(p, [q(0.60, 0.02), q(0.12, 0.50), q(-0.30, 0.34), q(-0.04, 0.06)], ("e4fbf4", 0.26), 3)
        with p.place(g=liquid):
            # Refraction: a warm pool and a cool caustic sliver bend inside.
            poly(
                p, [q(0.40, 0.02), q(0.04, 0.24), q(-0.24, 0.06), q(-0.02, -0.20)], ("ffc56c", 0.44), 4
            )
            poly(p, [q(0.30, -0.06), q(-0.10, -0.03), q(-0.28, -0.22)], ("7fe2ef", 0.42), 4)
            streak(p, *q(-0.20, 0.14), *q(0.34, 0.04), 1.1, ("fff0c8", 0.7), 5, hd=True)
        path(p, rim, 0.9, ("fff1cf", 0.8), 5, closed=True, hd=True)
        streak(p, *q(0.12, 0.50), *q(0.60, 0.02), 1.4, "fff8e2", 6, hd=True)
    with p.place(g=seam):
        crack = [q(u, v) for u, v in CRACK]
        taper(p, crack, [1.1, 2.3, 2.6, 2.2, 1.4, 0.45], "e9a64f", 7)
        path(p, crack[1:5], 0.75, HONEY, 8, hd=True)
        streak(p, *crack[2], *q(-0.14, -0.34), 1.2, GILT, 7, hd=True)
        p.dot(*crack[2], 2.6, GLINT, 8, hd=True)
        sparkle(p, *q(0.60, 0.02), 9, GLINT, 9, hd=True)
        p.glow(*q(0.60, 0.02), 24, 24, "ffe0a0", 9, 0.42, hd=True)


def breach(p, sx, sy):
    """Four short gold seams open across the disc where the splinters leave."""
    seams = p.group("aft_ | breach seams")
    p.alpha(88, seams, 0)
    p.alpha(DOWNBEAT - 0.08, seams, 1, 0.08)
    # Ride with the sun's own drift while visible.
    p.move(DOWNBEAT, seams, -SUN_SPEED * 1.8, 0, 1.8)
    p.alpha(96.35, seams, 0, 1.4)
    with p.place(sx, sy, z=12, g=seams):
        for spec in SPLINTERS:
            a = spec[1]
            ca, sa = cos(radians(a)), sin(radians(a))
            pts = [
                (r * ca - o * sa, r * sa + o * ca)
                for r, o in ((5, 0), (12, 2.2), (19, -1.8), (27, 0.6))
            ]
            taper(p, pts, [2.2, 1.9, 1.3, 0.35], "f2b65c", 0)
            path(p, pts, 0.6, "fff3d0", 1, hd=True)
            sparkle(p, *pts[-1], 6, GLINT, 2, hd=True)


def whiskers(p, pts):
    """The S of sparks, lit from tail to brow in eight short runs."""
    count = len(pts)
    for j in range((count - 1) // 3):
        run = p.group(f"aft_ | whisker {j + 1}")
        on = front(3 * j, count)
        p.alpha(88, run, 0)
        p.alpha(on, run, 0.57, 0.3)
        p.move(on + 0.3, run, 0, 8, 1.6, ease=3)
        p.alpha(on + 1.0, run, 0, 0.9)
        idx = list(range(3 * j, 3 * j + 4))
        seg = [pts[i] for i in idx]
        with p.place(g=run):
            taper(p, seg, [0.55 + 2.0 * i / (count - 1) for i in idx], ("ffc163", 0.9), 0)
            twin = []
            for i in idx:
                a = radians(heading(pts, i))
                o = 3 * sin(i * 0.85)
                twin.append((pts[i][0] - sin(a) * o, pts[i][1] + cos(a) * o))
            path(p, twin, 0.7, ("ffe9bd", 0.75), 1, hd=True)
            for i in idx[:-1] if j < (count - 1) // 3 - 1 else idx:
                if i % 3 == 1:
                    sparkle(p, *pts[i], 7, GLINT, 2, hd=True)
                else:
                    p.dot(*pts[i], 2.2, "ffe1a2", 2, hd=True)
            p.glow(*pts[3 * j + 1], 34, 20, "ffb257", 3, 0.34, heading(pts, 3 * j + 1), hd=j % 2 == 1)


def crown(p, x, y):
    """A small warm lift at the brow as the spark front arrives."""
    lift = p.group("aft_ | crown")
    axis = pivot(p, x, y)
    p.alpha(88, lift, 0)
    p.alpha(RAISE - 0.08, lift, 1, 0.14)
    p.scale(RAISE - 0.08, lift, axis, 1.4, 0.9, ease=3)
    p.alpha(RAISE + 0.25, lift, 0, 1.45)
    with p.place(g=lift):
        p.glow(x, y, 74, 54, "ffb25a", 4, 0.5)
        sparkle(p, x, y, 15, GLINT, 5)
        for dx, dy, d in ((-6, 10, 2.4), (5, 17, 1.8), (-2, 24, 1.4)):
            p.dot(x + dx, y + dy, d, GLINT, 5, hd=True)


def goldbreak(p):
    pts = chain([dragon_point(CURRENT, *n) for n in WHISKER])
    count = len(pts)
    sx, sy = sun_centre(DOWNBEAT)
    with plane(
        p,
        "aft_ | goldbreak",
        95.3,
        DONE + 0.1,
        DOWNBEAT,
        0,
        cx=0,
        speed=0,
        fade=0.5,
        z=Z,
        layer=LAYER,
    ):
        breach(p, sx, sy)
        # From CURRENT on, everything below travels exactly as the dragon
        # will once its plane starts at 101.85, so the S stays on its brow.
        water = p.group("aft_ | current")
        p.move(CURRENT, water, -DRAGON_SPEED * (DONE - CURRENT), 0, DONE - CURRENT)
        p.move(RIDE[0], water, 0, RIDE[1], RIDE[2], ease=1)
        with p.place(g=water):
            with p.place(z=-12):
                whiskers(p, pts)
                crown(p, *pts[-1])
            for k, (idx, a0, length, f, swing, split, ease, rise, top) in enumerate(SPLINTERS):
                land = front(idx, count)
                n = k + 1
                travel = p.group(f"aft_ | splinter {n} path")
                shard = p.group(f"aft_ | splinter {n}")
                glass = p.group(f"aft_ | splinter {n} glass")
                seam = p.group(f"aft_ | splinter {n} seam")
                liquid = p.group(f"aft_ | splinter {n} refraction")
                x0, y0 = sx + 9 * cos(radians(a0)), sy + 9 * sin(radians(a0))
                dx, dy = pts[idx][0] - x0, pts[idx][1] - y0
                a1 = heading(pts, idx)
                turn = (a1 - a0 + 180) % 360 - 180
                with p.place(x0, y0, z=10 + 4 * k, g=travel):
                    axis = pivot(p)
                    with p.place(g=shard):
                        splinter(p, length, a0, glass, seam, liquid)
                # Burst on the downbeat.
                p.alpha(88, shard, 0)
                p.alpha(DOWNBEAT - 0.06, shard, 1, 0.06)
                # An arc: a quick rise that settles, against a slower sideways sweep.
                if swing:
                    p.move(DOWNBEAT, travel, swing, 0, split - DOWNBEAT, ease=3)
                    p.move(split, travel, dx - swing, 0, land - split, ease=ease)
                else:
                    p.move(DOWNBEAT, travel, dx, 0, land - DOWNBEAT, ease=ease)
                p.move(DOWNBEAT, travel, 0, rise, top - DOWNBEAT, ease=3)
                p.move(top, travel, 0, dy - rise, land - top, ease=1)
                # Turn to lie along the S, and recede or approach in depth.
                p.rotate(DOWNBEAT, shard, axis, -turn, land - DOWNBEAT, ease=1)
                p.scale(DOWNBEAT, shard, axis, f, land - DOWNBEAT, ease=1)
                # The refraction catches the light once mid-flight.
                p.alpha(96.9 + 0.3 * k, liquid, 0.45, 0.5)
                p.alpha(97.5 + 0.3 * k, liquid, 1, 0.7)
                # Transition: the glass melts, the gold seam lingers as whisker.
                p.alpha(land - 0.35, glass, 0, 0.75)
                p.alpha(land + 0.25, seam, 0, 0.9)
