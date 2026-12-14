INK = "0a1124"

MID = "1e3a72"
CREAM = "f1dc96"
DAFF = "f4c22b"
IVORY = "fff1d6"


def draw(s):
    # Night-sea moorish idol: tall disc, tapering snout, arched streamer.
    s.cut((-1.20, -0.05), (-0.75, 0.30), (-0.70, -0.38), MID, 2)
    s.oval(0.05, 0.05, 2.15, 2.30, MID, 2)
    s.cut((-0.35, 0.95), (0.60, 0.98), (0.42, 1.50), MID, 1)
    s.seam((0.05, 1.10), (0.42, 1.50), 0.16, CREAM, 1)
    s.seam((0.42, 1.50), (1.30, 1.38), 0.11, CREAM, 1)
    s.seam((1.30, 1.38), (1.95, 1.05), 0.08, CREAM, 1)
    s.cut((-0.15, -0.85), (0.45, -0.90), (0.35, -1.40), MID, 1)
    s.oval(-0.25, 0.05, 0.42, 2.05, CREAM, 3, angle=-8)
    s.oval(0.70, 0.00, 0.30, 1.50, CREAM, 3, angle=-10)
    s.oval(-0.50, -0.45, 0.70, 0.55, DAFF, 4, angle=25)
    s.oval(-0.58, 0.30, 0.26, 0.26, INK, 6)
    s.oval(-0.61, 0.34, 0.08, 0.08, IVORY, 7)
    s.limb("tail", root=(0.9, 0.00))
    s.oval(1.22, 0.00, 0.45, 0.32, MID, 2)
    s.cut((1.15, 0.04), (2.05, 0.55), (1.72, 0.02), MID, 2)
    s.cut((1.15, -0.04), (2.05, -0.50), (1.72, -0.02), MID, 2)
    s.limb()
