"""Kasago: a bristling vermilion flying scorpionfish, cut inside the dark hull.

carve(s, d, c, tip) is a drop-in replacement for the coating in points.pair.
It is drawn directly after points.shade, whose ink field stays underneath as
the dark plum silhouette.

Local +y is the pointed snout of a darting fish, local -y its fan tail. In
the sheet frame +x is the dorsal side (raked spines) and -x the ventral side
(a swept pectoral "wing", the surprise flash). Heading follows the lane and gravity. The serial sets the spine rake.
Dark plum gaps between spines, fin fingers and tail lobes are the only
negative space: small notches at the rim, never holes through the hit area.

Palette: ink plum, red-black head, crisp red and warm coral body, ochre gill
flick, gold spine tips, an ivory eye with an ink slit, and the dynamic `tip`
light on the snout and the lead spine.
"""

from .garnet import _Sheet

# Shared indexed palette.
INK = "160a1c"  # slit pupil, mouth
HEAD = "992427"  # red-black head, shade side
CROWN = "d04421"  # red-black head, lit side
LAC = "df532d"  # red lacquer cheek
RED = "e0342a"  # crisp vermilion
DEEP = "af2930"  # belly and far fins
CORAL = "f26a48"  # warm coral fins
OCHRE = "d9962c"  # gill flick
GOLD = "ffc65a"  # spine tips
IVORY = "fff0d4"  # eye


def carve(s, d, c, tip):
    a, t, u = d.width, d.top, d.foot
    r = float(c.radius)
    big = r >= 15
    serial = int(c.serial)
    sun = -1 if d.angle % 360 < 180 else 1
    sw = 0.04 * ((serial // 2) % 3)  # spine rake: 0, 0.04 or 0.08
    lw = min(1.7, 0.1 * r)

    f = _Sheet(s, d, sun, relief=True)

    def q(x, y):
        # x in half-widths; y in top units above the centre, foot units below.
        return (x * a, y * t if y >= 0 else y * u)

    # Key points.
    T = q(0, 0.97)  # snout
    HD = q(0.86, 0.14)  # opercle spine, dorsal
    HV = q(-0.86, 0.12)  # throat, ventral
    G = q(0.05, 0.10)  # gill root on the axis
    BD, BDl = q(0.58, 0.12), q(0.50, -0.30)
    BV, BVl = q(-0.58, 0.10), q(-0.48, -0.30)
    PC = q(0, -0.46)  # peduncle
    PCv, PCd = q(-0.08, -0.42), q(0.08, -0.42)

    # z3: red-black head and the crisp red trunk.
    f.tri(T, HD, G, CROWN, 3)
    f.tri(T, G, HV, HEAD, 3)
    f.tri(BD, BDl, G, RED, 3)
    f.tri(G, BDl, PC, RED, 3)
    f.tri(BV, G, BVl, DEEP, 3)
    f.tri(G, PC, BVl, DEEP, 3)

    s.limb("tail", root=q(0, -0.40))
    # z4: fan tail in four raked lobes, slit between them, notched centre.
    f.tri(PCv, q(-0.70, -0.42), q(-0.38, -0.63), CORAL, 4)
    f.tri(PCv, q(-0.31, -0.66), q(-0.05, -0.86), RED, 4)
    f.tri(PCd, q(0.10, -0.84), q(0.40, -0.62), DEEP, 4)
    f.tri(PCd, q(0.47, -0.57), q(0.74, -0.40), CORAL, 4)
    if big:
        f.tri(q(0.22, 0.44), q(0.72, 0.22), q(0.30, 0.22), LAC, 4)
        f.tri(q(0.48, 0.06), q(0.44, -0.24), q(0.20, -0.02), CORAL, 4)
        f.seam(q(0.46, -0.12), q(0.06, -0.32), lw * 0.7, HEAD, 4, hd=True)
        f.seam(q(-0.12, -0.48), q(-0.56, -0.54), lw * 0.35, OCHRE, 5, hd=True)

    s.limb()
    # z5: dorsal spines raked back past the flank, plum membrane between.
    s1 = q(0.88, -0.02 - sw)
    s2 = q(0.84, -0.22 - sw)
    s3 = q(0.78, -0.36 - 0.5 * sw)
    f.tri(q(0.44, 0.10), q(0.56, -0.06), s1, CORAL, 5)
    f.tri(q(0.52, -0.08), q(0.54, -0.22), s2, RED, 5)
    f.tri(q(0.50, -0.22), q(0.46, -0.34), s3, CORAL, 5)

    # z5: the pectoral wing on the belly side, three swept fingers.
    p1 = q(-0.90, -0.04 - 0.5 * sw)
    f.tri(q(-0.40, 0.14), q(-0.52, -0.02), p1, CORAL, 5)
    f.tri(q(-0.50, -0.02), q(-0.52, -0.16), q(-0.84, -0.24), RED, 5)
    f.tri(q(-0.48, -0.16), q(-0.44, -0.30), q(-0.78, -0.33), DEEP, 5)

    # z6: red snout, lacquer brow rim, ochre gill flick.
    f.tri(q(0, 0.96), q(-0.16, 0.74), q(0.14, 0.80), RED, 6)
    f.seam(q(0.08, 0.90), q(0.82, 0.22), lw * 0.8, RED, 6)
    f.seam(q(-0.38, 0.24), q(0.28, 0.16), lw * 0.75, OCHRE, 6)
    f.seam(q(0.28, 0.16), q(0.46, 0.0), lw * 0.6, OCHRE, 6)

    # z7: gaping jaw, gold venom tips, gold-ringed eye.
    f.seam(q(-0.06, 0.86), q(-0.40, 0.58), lw * 0.7, INK, 7)
    f.seam(q(0.62, 0.03), s1, lw * 0.55, GOLD, 7)
    f.seam(q(-0.44, 0.10), p1, lw * 0.5, GOLD, 7)
    if big:
        f.seam(q(0.62, -0.14), s2, lw * 0.45, GOLD, 7, hd=True)
        f.seam(q(0.58, -0.30), s3, lw * 0.4, GOLD, 7, hd=True)
    # The slash of the mouth is separate from the much larger eye.
    f.tri(q(0.01, 0.76), q(0.52, 0.56), q(0.17, 0.26), INK, 7)
    f.tri(q(-0.06, 0.89), q(-0.55, 0.51), q(-0.05, 0.705), INK, 7)
    f.tri(q(-0.17, 0.738), q(-0.26, 0.70), q(-0.16, 0.62), IVORY, 8)
    f.tri(q(-0.32, 0.632), q(-0.4, 0.581), q(-0.285, 0.54), IVORY, 8)
    s.limb("tail")
    # Membrane on the tail splits to either side instead of ending on a point.
    f.tri(q(-0.048, -0.31), q(-0.7, -0.64), q(-0.36, -0.823), CORAL, 7)
    f.tri(q(0.04, -0.306), q(0.7, -0.66), q(0.38, -0.825), RED, 7)
    f.tri(q(-0.066, -0.39), q(-0.43, -0.811), q(-0.08, -0.596), LAC, 7)
    f.tri(q(0.065, -0.39), q(0.42, -0.804), q(0.1, -0.568), CORAL, 7)
    s.limb()
    # Crown of three saw-tooth dorsal spines.
    for j in range(3):
        base = 0.48 - j * 0.25
        fin_a, fin_b = q(0.45, base), q(0.42, base - 0.245)
        v = q(0.77 + 0.117 * j, base - 0.3 + sw)
        f.tri(fin_a, fin_b, v, CORAL if j != 1 else RED, 7)
        f.seam(fin_a, v, lw * 0.58, GOLD, 8, hd=j > 0)
    f.tri(q(-0.23, 0.21), q(-0.37, 0.00), q(-0.55, -0.24), GOLD, 7)
    f.tri(q(-0.37, 0.0), q(-0.56, -0.36), q(-0.06, -0.166), CORAL, 7)

    # z8-9: ivory eye with an ink slit pupil; tip light on snout and spine.
    f.tri(q(0.051, 0.694), q(0.412, 0.559), q(0.182, 0.386), IVORY, 8)
    f.tri(T, q(-0.06, 0.87), q(0.06, 0.88), tip, 8)
    if big:
        f.tri(s1, q(0.74, 0.02 - 0.5 * sw), q(0.76, -0.05 - 0.5 * sw), tip, 8)
    f.tri(q(0.158, 0.608), q(0.262, 0.57), q(0.177, 0.462), INK, 9)
