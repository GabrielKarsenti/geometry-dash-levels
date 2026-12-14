INK = "0a0f24"


def draw(s):
    indigo = "2b3a7a"
    celadon = "7fb7a0"
    pale = "b9dcc6"
    ivory = "f3e9d0"

    # tall hood, painted over the contact circle
    s.oval(0.15, 0.30, 2.50, 2.30, indigo, 2, angle=-18)
    # bonnet brim swept back to the right
    s.oval(0.95, 0.70, 1.90, 0.90, indigo, 2, angle=-25)
    # celadon veil layer
    s.oval(0.05, 0.40, 1.90, 1.60, celadon, 3, angle=-18)
    # deep indigo interior, leaving a celadon band
    s.oval(0.25, 0.20, 1.40, 1.00, indigo, 4, angle=-18)
    # pale crown glint
    s.oval(-0.25, 0.80, 0.90, 0.40, pale, 5, angle=28)
    # frilled bell margin
    s.seam((-1.00, -0.40), (1.05, -0.72), 0.16, pale, 6)
    # single small warm ivory accent
    s.oval(0.60, 0.82, 0.22, 0.14, ivory, 7, angle=-25)
    # flecks in the water
    s.oval(1.72, 1.22, 0.10, 0.10, pale, 1)
    s.oval(-1.05, 1.15, 0.09, 0.09, celadon, 1)

    # trailing tendrils, pivot at the bell margin
    s.limb("tail", root=(0.30, -0.66))
    s.oval(0.90, -1.20, 1.90, 0.26, celadon, 3, angle=-32)
    s.seam((0.65, -0.72), (1.55, -1.35), 0.09, pale, 2)
    s.seam((1.55, -1.35), (2.00, -2.05), 0.08, pale, 2)
    s.seam((-0.35, -0.58), (0.35, -1.55), 0.09, celadon, 2)
    s.seam((0.35, -1.55), (1.10, -2.05), 0.08, celadon, 2)
    s.limb()
