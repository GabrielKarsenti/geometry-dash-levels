def crest(s):
    # Tapered trailing current along the base
    s.cut((-0.85, 0.20), (0.15, 0.24), (-0.40, 0.36), "e17e54", 2)
    # Broad rising swell of jade water
    s.oval(-0.15, 0.55, 1.30, 0.50, "e17e54", 3, angle=30)
    # Wine hollow carves the swell into a rising crescent
    s.oval(-0.126, 0.749, 1.10, 0.36, "140e22", 4, angle=30)
    # Lip of the wave lifting forward
    s.seam((0.38, 0.86), (0.58, 1.10), 0.12, "e17e54", 5)
    # Lip curling over and down
    s.seam((0.58, 1.10), (0.74, 0.96), 0.10, "e17e54", 5)
    # Small warm crest riding the curl
    s.oval(0.50, 1.16, 0.28, 0.10, "e89649", 6, angle=-15)
    # Pale gold glint on the crest
    s.seam((0.42, 1.18), (0.56, 1.16), 0.075, "ffdf97", 7)
