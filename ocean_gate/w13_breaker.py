def paint(s, colors):
    # Ocean gate - "breaker": a cresting wave curling right into a talon of ivory foam.
    # 29 explicit calls (no loops): 13 oval, 10 cut, 4 seam, 2 arc.
    # (Lead edit: removed a 2.2-wide round ink ground; the brief bans disks and the
    #  unit ink circle beneath already supplies the dark ground.)
    ink, base, wash, gold, foam = colors

    # --- Body of the wave: nested broad masses (ink + base dominate) ---
    s.oval(-0.20, -0.15, 1.90, 1.70, base, 2, angle=25)  # 2 swelling body
    s.oval(0.05, 0.55, 1.30, 0.80, base, 2, angle=-10)  # 3 rising crest mass
    s.oval(-0.30, 0.20, 1.30, 0.90, wash, 3, angle=30)  # 4 back-slope midtone band
    s.oval(-0.25, 0.10, 1.00, 0.60, base, 4, angle=35)  # 5 nested shadow inside band
    s.oval(-0.25, -0.55, 1.20, 0.42, wash, 3, angle=15)  # 6 lower sweeping swell
    s.oval(-0.22, -0.60, 0.95, 0.24, base, 4, angle=15)  # 7 nested trough shadow
    s.oval(0.45, -0.62, 0.90, 0.50, base, 3, angle=-20)  # 8 lower-right swell under the curl

    # --- Deep curved hollow beneath the curl (eccentric, reads as a crescent) ---
    s.oval(0.36, 0.10, 0.86, 1.00, base, 5, angle=-15)  # 9 hollow rim
    s.oval(0.46, -0.02, 0.62, 0.78, ink, 6, angle=-15)  # 10 dark pocket

    # --- Crest overhanging the hollow ---
    s.oval(0.15, 0.62, 1.10, 0.42, wash, 7, angle=-12)  # 11 bright crest band
    s.oval(0.18, 0.56, 0.80, 0.24, base, 8, angle=-14)  # 12 inner curl shadow
    s.arc(
        [(-0.15, 0.55), (0.35, 0.62), (0.70, 0.35), (0.68, -0.05)], [0.035, 0.06, 0.05, 0.035], gold, 9
    )  # 13 burnished curl line into hollow
    s.arc(
        [(-0.80, 0.40), (-0.20, 0.90), (0.55, 0.92), (1.02, 0.52)], [0.04, 0.11, 0.12, 0.07], foam, 10
    )  # 14 pearl crest lip

    # --- Talon of ivory foam at the leading edge ---
    s.oval(0.90, 0.38, 0.50, 0.36, wash, 9, angle=-30)  # 15 spray shadow under talon
    s.oval(0.92, 0.45, 0.42, 0.30, foam, 11, angle=-30)  # 16 talon knuckle
    s.cut((0.98, 0.60), (1.10, 0.42), (1.30, 0.30), foam, 11)  # 17 leading claw (tip r~1.33)
    s.cut((1.05, 0.42), (0.95, 0.30), (1.05, 0.05), foam, 11)  # 18 down-raking claw
    s.cut((0.90, 0.34), (0.80, 0.28), (0.78, 0.02), foam, 11)  # 19 inner claw hooking the hollow
    s.cut((0.75, 0.40), (0.66, 0.36), (0.58, 0.14), foam, 11)  # 20 smallest claw

    # --- Curling limbs of spray surging up from the crest ---
    s.cut((-0.42, 0.84), (-0.20, 0.92), (-0.20, 1.16), wash, 8)  # 21 left limb
    s.cut((-0.24, 1.08), (-0.20, 1.16), (0.02, 1.18), wash, 8)  # 22 left limb curls right
    s.cut((0.05, 0.92), (0.28, 0.90), (0.30, 1.17), wash, 8)  # 23 centre limb
    s.cut((0.26, 1.10), (0.30, 1.17), (0.50, 1.10), wash, 8)  # 24 centre limb curls right
    s.cut((0.55, 0.86), (0.72, 0.80), (0.74, 0.96), wash, 8)  # 25 small limb near talon
    s.seam((-0.36, 0.88), (-0.20, 1.12), 0.035, foam, 12)  # 26 pearl edge, left limb
    s.seam((0.10, 0.94), (0.28, 1.12), 0.035, foam, 12)  # 27 pearl edge, centre limb

    # --- Sweeping bands across the body ---
    s.seam((-0.90, -0.32), (-0.20, -0.30), 0.035, gold, 9)  # 28 gold trough line
    s.seam((-0.20, -0.30), (0.40, -0.62), 0.035, foam, 9)  # 29 foam line sweeping under curl
    s.seam((-0.75, 0.10), (-0.35, 0.62), 0.07, wash, 6)  # 30 rising wash band
