def crest(s):
    # Jade leading edges: swept planes set just above each ink wing
    s.oval(-0.424, 0.777, 1.0, 0.32, "64cdbd", 2, 145)
    s.oval(0.424, 0.777, 1.0, 0.32, "64cdbd", 2, 35)
    # Ink manta wings lifting from a low central point
    s.oval(-0.45, 0.74, 1.0, 0.32, "160f22", 3, 145)
    s.oval(0.45, 0.74, 1.0, 0.32, "160f22", 3, 35)
    # Low central body where the wings meet
    s.oval(0.0, 0.42, 0.3, 0.16, "160f22", 4)
    # Tiny pale gold highlight along the left leading edge
    s.seam((-0.464, 0.860), (-0.584, 0.932), 0.075, "ffdf97", 5)
