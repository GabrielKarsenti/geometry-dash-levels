def crest(s):
    # Rising half sun: broad copper disc with a pale gold core, lower half hidden by wine water.
    s.oval(0.0, 0.75, 1.40, 1.10, "e89649", 2)
    s.oval(0.0, 0.75, 0.90, 0.74, "ffdf97", 3)
    s.rect(0.0, 0.445, 1.60, 0.61, "451b2e", 4)
    # Subtle ripple veiling the horizon line.
    s.oval(0.0, 0.78, 1.70, 0.14, "160f22", 5)
    s.seam((-0.60, 0.78), (0.60, 0.78), 0.075, "64cdbd", 6)
    # Calm reflection bands below.
    s.seam((-0.50, 0.55), (0.50, 0.55), 0.08, "e89649", 6)
    s.seam((-0.28, 0.36), (0.28, 0.36), 0.08, "ffdf97", 6)
