def paint(s, colors):
    # Ocean gate - fan scallop (ribbed, five fluted lobes, pearl rim, gilt rays).
    # Geometry: hinge H=(0,-0.95); lobes sit on an arc around C=(0,0.05)
    # at angles -68,-34,0,34,68 degrees from vertical. 38 calls, all explicit.
    ink, base, wash, gold, foam = colors

    H = (0.0, -0.95)

    # --- fan body: six base wedges fanning from the hinge (6 calls, z2)
    s.cut(H, (-0.84, 0.10), (-0.742, 0.350), base, 2)
    s.cut(H, (-0.742, 0.350), (-0.447, 0.713), base, 2)
    s.cut(H, (-0.447, 0.713), (0.0, 0.85), base, 2)
    s.cut(H, (0.0, 0.85), (0.447, 0.713), base, 2)
    s.cut(H, (0.447, 0.713), (0.742, 0.350), base, 2)
    s.cut(H, (0.742, 0.350), (0.84, 0.10), base, 2)

    # --- auricles (ears) flanking the hinge (2 calls, z3)
    s.cut((-0.02, -0.99), (-0.54, -0.90), (-0.30, -0.60), base, 3)
    s.cut((0.02, -0.99), (0.54, -0.90), (0.30, -0.60), base, 3)

    # --- pearl rim: foam lobes shifted outward, peeking as crescents (5 calls, z3)
    s.oval(-0.788, 0.368, 0.58, 0.68, foam, 3, 68)
    s.oval(-0.475, 0.755, 0.58, 0.68, foam, 3, 34)
    s.oval(0.0, 0.90, 0.58, 0.68, foam, 3, 0)
    s.oval(0.475, 0.755, 0.58, 0.68, foam, 3, -34)
    s.oval(0.788, 0.368, 0.58, 0.68, foam, 3, -68)

    # --- five fluted scallop lobes (5 calls, z4)
    s.oval(-0.742, 0.350, 0.58, 0.68, base, 4, 68)
    s.oval(-0.447, 0.713, 0.58, 0.68, base, 4, 34)
    s.oval(0.0, 0.85, 0.58, 0.68, base, 4, 0)
    s.oval(0.447, 0.713, 0.58, 0.68, base, 4, -34)
    s.oval(0.742, 0.350, 0.58, 0.68, base, 4, -68)

    # --- ink seams separating the ears from the fan (2 calls, z4)
    s.seam((-0.04, -0.88), (-0.29, -0.59), 0.04, ink, 4)
    s.seam((0.04, -0.88), (0.29, -0.59), 0.04, ink, 4)

    # --- raised ribs: wash wedges from the hinge into each lobe (5 calls, z5)
    A = (0.0, -0.84)
    s.cut(A, (-0.797, 0.480), (-0.872, 0.294), wash, 5)
    s.cut(A, (-0.420, 0.852), (-0.586, 0.740), wash, 5)
    s.cut(A, (-0.10, 0.95), (0.10, 0.95), wash, 5)
    s.cut(A, (0.586, 0.740), (0.420, 0.852), wash, 5)
    s.cut(A, (0.872, 0.294), (0.797, 0.480), wash, 5)

    # --- shadow grooves between ribs, opening into the rim notches (4 calls, z6)
    G = (0.0, -0.80)
    s.cut(G, (-0.740, 0.694), (-0.784, 0.640), ink, 6)
    s.cut(G, (-0.253, 0.997), (-0.320, 0.977), ink, 6)
    s.cut(G, (0.320, 0.977), (0.253, 0.997), ink, 6)
    s.cut(G, (0.784, 0.640), (0.740, 0.694), ink, 6)

    # --- gilt rays flowing outward along each rib (5 calls, z7)
    s.seam((-0.217, -0.485), (-0.723, 0.342), 0.038, gold, 7)
    s.seam((-0.131, -0.379), (-0.436, 0.697), 0.038, gold, 7)
    s.seam((0.0, -0.339), (0.0, 0.83), 0.038, gold, 7)
    s.seam((0.131, -0.379), (0.436, 0.697), 0.038, gold, 7)
    s.seam((0.217, -0.485), (0.723, 0.342), 0.038, gold, 7)

    # --- luminous flank edges sweeping up the fan sides (2 arcs, z7)
    s.arc([(-0.309, -0.508), (-0.561, -0.193), (-0.80, 0.08)], [0.035, 0.06, 0.04], wash, 7)
    s.arc([(0.309, -0.508), (0.561, -0.193), (0.80, 0.08)], [0.035, 0.06, 0.04], wash, 7)

    # --- small hinge beneath (2 calls, z8-9)
    s.oval(0.0, -0.95, 0.36, 0.11, wash, 8)
    s.seam((-0.11, -0.95), (0.11, -0.95), 0.04, gold, 9)
