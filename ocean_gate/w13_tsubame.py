def paint(s, colors):
    # Tsubame: origami swallow diving down-LEFT, an emissary of the sea.
    # Beak (leading point) at lower-left, forked tail at upper-right,
    # wings swept back with wave-crest claws and pearl leading edges.
    # 29 calls total: 27 cut/seam/oval + 2 arcs. No loops.
    ink, base, wash, gold, foam = colors
    wash = "c06e50" if gold == "ffc15d" else "8d9ccc"

    # A metal inlay the colour of the shrine. Its four corners extend
    # beyond the old disc, so the bird sits on a folded silk kite.
    for k in (-1, 1):
        s.cut((-0.84, k * 0.56), (0, k * 1.31), (0.84, k * 0.56), ink, 0)
        s.cut((0.52 * k, 0.89), (1.24 * k, 0), (0.51 * k, -0.89), ink, 0)
        s.cut((0, 1.24 * k), (-0.72 * k, 0.62 * k), (0.63 * k, 0.69 * k), base, 1)
        s.cut((0, 1.24 * k), (-0.64 * k, 0.711 * k), (-0.33 * k, 0.812 * k), gold, 2)
        s.cut((1.24 * k, 0), (0.68 * k, -0.63 * k), (0.83 * k, 0.48 * k), base, 1)
        s.cut((1.24 * k, 0), (0.772 * k, -0.51 * k), (0.871 * k, -0.18 * k), gold, 2)
    # ---- Forked, folded tail (behind everything), z 1-2 : 4 calls ----
    s.cut((0.18, 0.10), (0.55, 0.44), (1.12, 0.38), ink, 1)  # lower prong
    s.cut((0.15, 0.30), (0.55, 0.44), (0.84, 0.86), ink, 1)  # upper prong
    s.cut((0.32, 0.20), (0.55, 0.44), (1.12, 0.38), base, 2)  # fold plane
    s.cut((0.30, 0.38), (0.55, 0.44), (0.84, 0.86), wash, 2)  # fold plane

    # ---- Far wing, swept back up-right, z 3-5 : 9 cuts/seams + 1 arc ----
    s.cut((-0.58, 0.02), (-0.72, 0.55), (0.05, 0.12), base, 3)
    s.cut((-0.72, 0.55), (0.10, 0.70), (0.05, 0.12), base, 3)
    s.cut((-0.72, 0.55), (-0.25, 1.00), (0.10, 0.70), base, 3)
    s.cut((-0.25, 1.00), (0.42, 1.22), (0.10, 0.70), wash, 4)  # tapered tip plane
    s.cut((-0.62, 0.40), (-0.20, 0.80), (-0.05, 0.40), wash, 4)  # broad fold
    # wave-crest claws curling off the trailing edge
    s.cut((0.10, 0.70), (0.26, 0.90), (0.40, 0.70), wash, 4)
    s.cut((0.07, 0.42), (0.12, 0.64), (0.32, 0.46), wash, 4)
    s.seam((0.27, 0.88), (0.38, 0.73), 0.035, foam, 5)
    s.seam((0.13, 0.60), (0.30, 0.47), 0.035, foam, 5)
    # razor-light leading edge (arc 1 of 2)
    s.arc(
        [(-0.60, 0.02), (-0.74, 0.55), (-0.26, 1.02), (0.42, 1.23)], [0.04, 0.06, 0.05, 0.035], foam, 5
    )

    # ---- Compact body and head, two-tone carving, z 6-8 : 6 calls ----
    s.oval(-0.22, -0.08, 1.20, 0.50, ink, 6, angle=33)
    s.cut((-1.20, -0.58), (-0.62, -0.06), (-0.52, -0.50), ink, 6)  # head/beak
    s.oval(-0.30, -0.20, 0.90, 0.22, base, 7, angle=33)  # belly tone
    s.cut((-1.12, -0.55), (-0.62, -0.20), (-0.56, -0.46), base, 7)  # head facet
    s.cut((-0.62, -0.10), (0.25, 0.28), (-0.10, 0.12), wash, 7)  # back plane
    s.seam((-0.70, -0.36), (0.18, 0.20), 0.04, gold, 8)  # gold seam

    # ---- Near wing, swept back down-right, z 9-12 : 8 calls + 1 arc ----
    s.cut((-0.50, -0.30), (-0.15, -0.68), (0.05, -0.18), base, 9)
    s.cut((-0.15, -0.68), (0.50, -0.50), (0.05, -0.18), base, 9)
    s.cut((-0.15, -0.68), (0.45, -0.86), (0.50, -0.50), wash, 9)
    s.cut((0.45, -0.86), (1.06, -0.80), (0.50, -0.50), base, 9)
    s.cut((0.55, -0.53), (0.88, -0.44), (0.80, -0.66), wash, 10)  # crest claw
    s.seam((-0.20, -0.40), (0.62, -0.68), 0.05, ink, 10)  # carved groove
    s.seam((0.62, -0.50), (0.86, -0.45), 0.035, foam, 11)  # claw spray
    s.seam((-0.10, -0.31), (0.50, -0.54), 0.04, gold, 11)  # gold seam
    # razor-light leading edge (arc 2 of 2)
    s.arc(
        [(-0.52, -0.31), (-0.16, -0.70), (0.45, -0.88), (1.05, -0.81)],
        [0.045, 0.06, 0.05, 0.035],
        foam,
        12,
    )
