INK = "141826"


def crest(s, region):
    # Gate-end cuff at the base of the ink column (x=0, rising from y=0).
    # All shapes fit x -1.4..+1.4, y 0..1.1. Strong ink lip on y=0.
    if region == "harbour":
        BLUE = "4A6D8C"
        CREAM = "EFE3C8"
        s.rect(0, 0.55, 2.2, 0.9, BLUE, 2)
        s.cut((-1.1, 0.22), (-1.35, 0.22), (-1.1, 0.75), BLUE, 3)
        s.cut((1.1, 0.22), (1.35, 0.22), (1.1, 0.75), BLUE, 3)
        s.rect(0, 0.11, 2.7, 0.22, INK, 4)
        s.seam((-1.2, 0.29), (1.2, 0.29), 0.1, CREAM, 5)
        s.oval(0, 0.62, 0.9, 0.5, CREAM, 5)
        s.oval(0, 0.7, 0.9, 0.42, BLUE, 6)
        s.seam((-1.1, 1.0), (1.1, 1.0), 0.12, INK, 4)
    elif region == "kelp":
        AQUA = "5FC9B5"
        JADE = "2E8B6A"
        s.rect(0, 0.55, 2.0, 0.9, JADE, 2)
        s.oval(-1.08, 0.36, 0.5, 0.32, AQUA, 3)
        s.oval(1.08, 0.36, 0.5, 0.32, AQUA, 3)
        s.oval(-0.75, 0.5, 0.4, 0.8, AQUA, 3, angle=12)
        s.oval(0.75, 0.5, 0.4, 0.8, AQUA, 3, angle=-12)
        s.oval(0, 0.55, 0.44, 0.9, AQUA, 3)
        s.rect(0, 0.1, 2.6, 0.2, INK, 4)
        s.seam((-1.0, 0.98), (1.0, 0.98), 0.12, INK, 4)
    elif region == "glass":
        VIOLET = "6E5A9E"
        SILVER = "C9CCD6"
        s.rect(0, 0.6, 1.9, 0.8, VIOLET, 2)
        s.rect(0, 0.24, 2.5, 0.2, VIOLET, 3)
        s.rect(0, 0.07, 2.7, 0.14, INK, 4)
        s.seam((-1.15, 0.38), (1.15, 0.38), 0.08, SILVER, 5)
        s.oval(0, 0.68, 0.56, 0.56, SILVER, 5)
        s.oval(0.12, 0.74, 0.48, 0.48, VIOLET, 6)
        s.seam((-0.95, 1.0), (0.95, 1.0), 0.12, INK, 4)
    elif region == "shrine":
        VERMILION = "D9442B"
        GOLD = "E0A93A"
        s.rect(0, 0.55, 2.0, 0.9, VERMILION, 2)
        s.rect(0, 0.1, 2.4, 0.2, INK, 4)
        s.cut((-1.2, 0.0), (-1.38, 0.32), (-1.2, 0.2), INK, 4)
        s.cut((1.2, 0.0), (1.38, 0.32), (1.2, 0.2), INK, 4)
        s.seam((-1.0, 0.32), (1.0, 0.32), 0.1, GOLD, 5)
        s.seam((-1.0, 0.86), (1.0, 0.86), 0.1, GOLD, 5)
        s.seam((-1.0, 0.98), (1.0, 0.98), 0.12, INK, 4)
