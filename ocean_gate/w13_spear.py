def paint(s, colors):
    # Spindle conch, vertical: proud spire tip up, siphonal foot down,
    # aperture bulge on the right, S-curve enamel ridge with a gold glint.
    # 32 calls total (30 oval/cut/seam + 2 arcs), one call per line.
    ink, base, wash, gold, foam = colors

    # --- ink silhouette (z1-2) ---
    s.oval(-0.05, -0.15, 1.70, 1.90, ink, 1, 8)  # 1 body whorl
    s.oval(0.45, -0.25, 1.10, 1.50, ink, 1)  # 2 aperture lip bulge (right)
    s.cut((-0.42, 0.45), (0.36, 0.50), (0.02, 1.36), ink, 1)  # 3 spire, proud tip
    s.cut((-0.22, -0.80), (0.20, -0.78), (-0.06, -1.24), ink, 1)  # 4 siphonal foot
    s.oval(-0.02, 0.55, 0.92, 0.40, ink, 2, -10)  # 5 spire whorl A
    s.oval(0.00, 0.82, 0.66, 0.30, ink, 2, -10)  # 6 spire whorl B
    s.oval(0.01, 1.03, 0.44, 0.22, ink, 2, -10)  # 7 spire whorl C

    # --- base bodies (z3) ---
    s.oval(-0.10, -0.12, 1.44, 1.66, base, 3, 8)  # 8 body whorl face
    s.oval(-0.03, 0.56, 0.80, 0.30, base, 3, -10)  # 9 whorl A face
    s.oval(0.00, 0.83, 0.56, 0.22, base, 3, -10)  # 10 whorl B face
    s.oval(0.01, 1.04, 0.36, 0.16, base, 3, -10)  # 11 whorl C face
    s.cut((-0.07, 1.08), (0.09, 1.10), (0.02, 1.30), base, 3)  # 12 apex face
    s.cut((-0.12, -0.82), (0.08, -0.80), (-0.05, -1.12), base, 3)  # 13 canal face

    # --- broad midtones (z4-5) ---
    s.oval(-0.40, -0.10, 0.60, 1.20, wash, 4, 12)  # 14 body shading band
    s.oval(0.42, -0.30, 0.70, 1.10, wash, 4, 10)  # 15 aperture interior
    s.oval(-0.20, 0.60, 0.30, 0.18, wash, 4, -10)  # 16 whorl A sheen
    s.oval(0.36, -0.32, 0.40, 0.85, ink, 5, 10)  # 17 aperture depth

    # --- spire sutures (z5) ---
    s.seam((-0.42, 0.62), (0.40, 0.45), 0.040, ink, 5)  # 18
    s.seam((-0.30, 0.90), (0.30, 0.76), 0.040, ink, 5)  # 19
    s.seam((-0.19, 1.10), (0.19, 1.00), 0.036, ink, 5)  # 20

    # --- spiral grooves, columella, canal (z6) ---
    s.seam((-0.78, -0.05), (0.08, -0.52), 0.040, ink, 6)  # 21 groove
    s.seam((-0.70, -0.40), (0.00, -0.82), 0.040, ink, 6)  # 22 groove
    s.seam((-0.76, -0.22), (0.05, -0.66), 0.050, wash, 6)  # 23 enamel ridge
    s.seam((0.20, -0.05), (0.16, -0.70), 0.040, wash, 6)  # 24 columella fold
    s.seam((0.02, -0.78), (-0.05, -1.10), 0.035, ink, 6)  # 25 canal groove
    s.seam((-0.36, 0.66), (-0.06, 0.69), 0.040, gold, 6)  # 26 whorl A gilt

    # --- S-curve enamel ridge and gold crest (z7-8) ---
    s.arc(
        [(-0.74, 0.30), (-0.34, 0.30), (-0.02, -0.08), (0.12, -0.28)], [0.05, 0.12, 0.10, 0.05], wash, 7
    )  # 27 S ridge
    s.arc(
        [(-0.60, 0.46), (-0.25, 0.44), (0.05, 0.12)], [0.04, 0.06, 0.04], gold, 8
    )  # 28 gold crest glint
    s.seam((0.93, -0.05), (0.84, -0.66), 0.045, gold, 7)  # 29 burnished outer lip

    # --- pearl accents (z8-9) ---
    s.seam((0.70, 0.10), (0.74, -0.58), 0.035, foam, 8)  # 30 pearl inner lip
    s.seam((0.03, 1.20), (0.13, 0.90), 0.035, foam, 8)  # 31 apex glint
    s.oval(-0.38, 0.42, 0.12, 0.06, foam, 9, 15)  # 32 crest highlight
