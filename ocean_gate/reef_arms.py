"""Reef arms. Original coral hazard ornaments for the Ocean gate shrine level.

Three or four pairs of faces circumscribe each invisible contact circle.
Full and low detail both keep the entire exterior. The shorter facets
and inner bevels create a splash, a talon or a fish in silhouette.

Families, chosen by kind and setting:
  kusabi talons    axles in harbor, torii bay and sunset
  koi guardian     bells everywhere, axles in the twin currents
  stinging fins    ratchets, axles in the dive and riptide
  barbed sea glass needles, axles in both ciphers and the glass fracture
  flukes           axles at the manta crossing and the cold deep
  tide teeth       boil, barnacle and crown rows, axles in the furnace
  kusabi bolt      pins
"""

from math import atan2, degrees, hypot

from vectors import gem

from .atelier import blade, center

GARNET = "3e1026"
WINE = "971626"
CORAL = "ff4c32"
EMBER = "ff8a55"
IVORY = "ffe8c4"
INDIGO = "0d0b28"


class _Arm:
    """Polar frame. rel 0 points away from the anchor, positive rel turns by m."""

    def __init__(s, p, r, up, m, anchored, kind):
        s.p, s.r, s.up, s.m, s.anchored, s.kind = p, r, up, m, anchored, kind

    def ang(s, rel):
        return s.up + s.m * rel

    def q(s, rel, k):
        return center(k, s.ang(rel))

    def at(s, rel, k):
        return center(k * s.r, s.ang(rel))

    def talon(s, rel, L, h, w, c, z, hd=None):
        """Right-triangle wedge. Straight edge on the ray, apex at L, base width w."""
        th, r, w = s.ang(rel), s.r, s.m * w
        x, y = center((L - h / 2) * r, th)
        dx, dy = center(w * r / 2, th + 90)
        s.p.shape(693, x + dx, y + dy, w * r, h * r, c, z, th - 90, hd=hd)

    def fang(s, rel, L, h, w, c, z, hd=None):
        th = s.ang(rel)
        blade(s.p, *center((L - h / 2) * s.r, th), w * s.r, h * s.r, c, z, th - 90, hd=hd)

    def shard(s, rel, L, n, w, c, z, hd=None):
        """Long diamond whose outer point sits exactly at L."""
        th = s.ang(rel)
        gem(s.p, *center((L - n / 2) * s.r, th), n * s.r, w * s.r, c, z, th, hd=hd)

    def spine(s, a, b, w, c, z, hd=None):
        """Upright blade from base point a to tip b, both in units of r."""
        (x, y), (u, v) = a, b
        r = s.r
        a = degrees(atan2(v - y, u - x)) - 90
        blade(s.p, (x + u) * r / 2, (y + v) * r / 2, w * r, hypot(u - x, v - y) * r, c, z, a, hd=hd)


def _core(A,fam,j):
    # Each family is stamped from a different blank. Shoulder length
    # controls the cut between rays, keeping at least 99.9% of the
    # inscribed contact circle covered even in low detail.
    p,r=A.p,A.r
    n=3 if fam in (_fluke,_bolt,_fish) else 4
    span=1.156 if n==3 else .829
    turn= A.up+(30 if fam is _fluke else 0)
    if fam in (_talon,_glass,_fins):
        turn+=-17 if j%2 else 11
    # Visible prongs, including a separate color for the dominant edge.
    for k in range(n):
        a=turn+180*k/n
        p.rect(0,0,2*r,r*span,("ff6b3a" if k%2 else "eb3934"),0,a,hd=False)
        p.rect(0,0,1.84*r,r*span*.94,GARNET,1,a,hd=k%2==1 and n==4)
    # A second bevel catching the sun on the playable side.
    if fam is _teeth:
        for s in (-1,1):
            A.shard(s*38,1.178,.71,.52,EMBER,2)
        A.fang(0,1.22,1.7,1.26,IVORY,3)
        A.fang(0,1.14,1.63,1.17,WINE,4)
    elif fam is _fish:
        for s in (-1,1):
            A.shard(-90+s*38,1.21,.92,.42,EMBER,2)
        A.shard(90,1.215,2,1.44,"ab1931",2)
    elif fam is _talon:
        for a in (0,124,-118):
            A.talon(a,1.215,1.38,.83,"ff985a",2)
            A.talon(a,1.151,1.29,.76,WINE,3)
    elif fam is _fluke:
        for s in (-1,1):
            A.talon(58*s,1.24,1.26,-.9*s,IVORY,2)
            A.talon(58*s,1.17,1.22,-.8*s,"c62629",3)
        A.shard(180,1.2,1.83,.52,"fb703a",2)
    elif fam is _fins:
        for a in (-30,10,50,92):
            A.spine(A.q(200,.48),A.q(a,1.225),.49,"ffad67",2)
    elif fam is _glass:
        for a in ((0,182) if A.kind=="needle" else (4,134,-116)):
            A.shard(a,1.207,1.43,.69,"ed6431",2)
    elif fam is _bolt:
        for a in (0,180):
            A.talon(a,1.209,1.25,.74,EMBER,2)


def _talon(A):
    # Three unequal woodcut claws grip a dark kusabi wedge.
    A.talon(0, 1.10, 1.06, 0.70, CORAL, 2)
    A.talon(124, 1.07, 0.88, 0.60, CORAL, 1)
    A.talon(-118, 1.04, 0.80, 0.54, WINE, 1)
    A.fang(58, 0.64, 0.92, 0.34, INDIGO, 3)
    A.talon(0, 1.10, 0.36, 0.238, IVORY, 5, hd=True)
    A.talon(124, 1.07, 0.30, 0.205, IVORY, 5, hd=True)
    A.talon(-118, 1.04, 0.27, 0.18, EMBER, 5, hd=True)
    A.fang(12, 0.86, 0.60, 0.08, WINE, 3, hd=True)


def _teeth(A):
    # Interlocking tide teeth. Row neighbours alternate hand, so they mesh.
    A.talon(6, 1.10, 1.04, 0.66, CORAL, 2)
    A.talon(58, 1.03, 0.68, -0.50, CORAL, 1)
    A.talon(-52, 1.06, 0.76, 0.50, WINE, 1)
    if A.anchored:
        # Reef basalt root sunk into the floor or ceiling.
        A.p.rect(*A.at(180, 0.70), 1.5 * A.r, 0.44 * A.r, INDIGO, 1, A.up - 90)
        A.p.rect(*A.at(180, 0.47), 1.2 * A.r, 0.06 * A.r, WINE, 2, A.up - 90, hd=True)
    else:
        A.talon(180, 1.04, 0.62, 0.44, WINE, 1)
    A.talon(6, 1.10, 0.36, 0.228, IVORY, 5, hd=True)
    A.talon(58, 1.03, 0.24, -0.176, IVORY, 5, hd=True)
    A.talon(-52, 1.06, 0.26, 0.17, EMBER, 5, hd=True)
    A.fang(14, 0.70, 0.46, 0.14, INDIGO, 3, hd=True)


def _fish(A):
    # Guardian koi in profile. Snout at rel 90, always facing the oncoming player.
    r = A.r
    A.shard(90, 1.08, 1.90, 0.94, CORAL, 1)
    A.talon(-14, 1.10, 0.86, 0.66, CORAL, 2)
    A.talon(215, 1.02, 0.50, -0.34, WINE, 1)
    root = A.q(-90, 0.5)
    A.spine(root, A.q(-56, 1.10), 0.40, CORAL, 2)
    A.spine(root, A.q(-126, 1.06), 0.36, WINE, 1)
    A.talon(-14, 1.10, 0.34, 0.26, IVORY, 5, hd=True)
    A.shard(90, 1.08, 0.36, 0.15, IVORY, 4, hd=True)
    gem(A.p, *A.at(70, 0.5), 0.24 * r, 0.08 * r, IVORY, 5, A.ang(90) - 18 * A.m, hd=True)
    gem(A.p, *A.at(90, 0.3), 0.1 * r, 0.72 * r, INDIGO, 3, A.ang(90) + 12 * A.m, hd=True)
    A.shard(-90, 0.6, 1.0, 0.1, WINE, 3, hd=True)


def _fins(A):
    # Folded stinging fins: spines fan from one low pivot, a pawl hooks back.
    base = A.q(200, 0.5)
    spines = ((-30, 1.04, 0.30, CORAL), (10, 1.10, 0.34, CORAL), (50, 1.08, 0.30, CORAL), (92, 0.98, 0.26, WINE))
    for i, (rel, L, w, c) in enumerate(spines):
        A.spine(base, A.q(rel, L), w, c, 1 + i)
    A.talon(150, 1.04, 0.60, -0.44, WINE, 1)
    for rel, L, w, c in spines[1:3]:
        tip = A.q(rel, L)
        mid = tuple(a + 0.72 * (b - a) for a, b in zip(base, tip))
        A.spine(mid, tip, w * 0.3, IVORY, 6, hd=True)
    for rel in (-10, 30):
        A.spine(base, A.q(rel, 0.88), 0.07, INDIGO, 1, hd=True)


def _glass(A):
    # Barbed sea glass. Needles keep a long axis, the rest splay like a geode.
    if A.kind == "needle":
        crystals = ((0, 1.10, 1.24, 0.42, CORAL, 2), (182, 1.08, 1.12, 0.36, WINE, 1), (64, 0.98, 0.62, 0.26, CORAL, 1))
        barbs = (-40, 64)
    else:
        crystals = ((4, 1.10, 1.28, 0.46, CORAL, 2), (134, 1.06, 1.00, 0.38, CORAL, 1), (-116, 1.04, 0.96, 0.36, WINE, 1))
        barbs = (40, -64)
    for rel, L, n, w, c, z in crystals:
        A.shard(rel, L, n, w, c, z)
    A.talon(barbs[0], 0.98, 0.40, 0.22, CORAL, 3)
    for rel, L, n, w, _, z in crystals[:2]:
        A.shard(rel, L, n * 0.92, w * 0.42, EMBER, z + 2, hd=True)
    rel, L = crystals[0][:2]
    A.shard(rel, L, 0.30, 0.13, IVORY, 5, hd=True)
    A.talon(barbs[1], 0.96, 0.36, -0.20, WINE, 2, hd=True)


def _fluke(A):
    # A paired but unequal fluke over a dark notch, keel into the deep.
    A.talon(60, 1.10, 0.96, -0.62, CORAL, 2)
    A.talon(-56, 1.07, 0.90, 0.58, CORAL, 2)
    A.fang(180, 1.06, 0.90, 0.56, WINE, 1)
    A.fang(180, -0.12, 0.80, 0.50, INDIGO, 3)
    A.talon(60, 1.10, 0.32, -0.207, IVORY, 5, hd=True)
    A.talon(-56, 1.07, 0.30, 0.193, IVORY, 5, hd=True)
    A.shard(60, 0.95, 0.70, 0.10, WINE, 3, hd=True)
    A.shard(-56, 0.93, 0.66, 0.10, WINE, 3, hd=True)
    A.fang(196, 0.84, 0.26, 0.14, EMBER, 2, hd=True)


def _bolt(A):
    # Kusabi bolt: a wedge-and-key Z with one side barb.
    r = A.r
    A.talon(0, 1.10, 1.04, 0.60, CORAL, 1)
    A.talon(180, 1.06, 0.96, 0.56, CORAL, 1)
    A.talon(98, 1.00, 0.50, -0.32, WINE, 2)
    A.talon(0, 1.10, 0.34, 0.196, IVORY, 4, hd=True)
    A.talon(180, 1.06, 0.30, 0.175, IVORY, 4, hd=True)
    gem(A.p, 0, 0, 0.9 * r, 0.2 * r, INDIGO, 3, A.ang(30), hd=True)


_SCENES = (
    (176, _talon),  # into sunset
    (160, _talon),  # glowing torii over the bay
    (144, _glass),  # second cipher
    (128, _fluke),  # cold deep whales
    (112, _teeth),  # burning pagodas, basalt
    (96, _glass),  # glass shatters
    (80, _fluke),  # manta crossing
    (64, _glass),  # first cipher
    (40, _fins),  # dive and riptide
    (28, _fish),  # two koi
    (-1e9, _talon),  # missing sun, harbor
)
_KINDS = {"boil": _teeth, "barnacle": _teeth, "crown": _teeth, "pin": _bolt, "needle": _glass, "ratchet": _fins, "bell": _fish}


def hazard(p, r, b, j, kind, side):
    fam = _KINDS.get(kind) or next(f for lo, f in _SCENES if b >= lo)
    flip = -1 if side < 0 else 1
    up = 90 * flip
    if not side:
        up += (j * 37) % (22 if fam is _fish else 73) - (11 if fam is _fish else 36)
    m = flip if fam is _fish else flip * (1 if j % 2 == 0 else -1)
    A = _Arm(p, r, up, m, side != 0, kind)
    hot = 112 <= b < 128
    p.glow(*A.at(0, 0.1), 2.5 * r, 2.5 * r, "ff7a3a" if hot else CORAL, -1, 0.42 if hot else 0.3, hd=True)
    _core(A,fam,j)
    with p.place(z=4):
        fam(A)
