INK = "1a0a14"


def draw(s):
    # Veil-tail betta: deep wine body, warm red fins, apricot belly, scalloped veil tail.
    WINE = "6e1530"
    RED = "c2392f"
    APRICOT = "f2a065"
    IVORY = "f4e6cc"

    # Streaming fins (static, behind body)
    s.oval(0.35, 0.62, 1.50, 0.56, RED, 3, angle=-14)  # long dorsal sweeping back
    s.oval(0.30, -0.58, 1.50, 0.60, RED, 3, angle=16)  # long anal fin sweeping back
    s.seam((-0.35, -0.30), (0.00, -1.00), 0.10, APRICOT, 4)  # pelvic streamer

    # Body and head over the contact circle
    s.oval(-0.05, 0.04, 1.90, 1.00, WINE, 5)  # main body
    s.oval(-0.78, 0.06, 0.82, 0.66, RED, 6, angle=-6)  # head, nose to x ~ -1.19
    s.oval(-0.20, -0.20, 1.25, 0.30, APRICOT, 6, angle=5)  # apricot belly band
    s.seam((-0.42, 0.30), (-0.36, -0.20), 0.08, WINE, 7)  # gill sweep

    # Single expressive eye (the one ivory accent)
    s.oval(-0.86, 0.18, 0.20, 0.20, IVORY, 8)
    s.oval(-0.84, 0.18, 0.11, 0.11, INK, 9)

    # Veil tail: animated group pivoting at the caudal peduncle
    s.limb("tail", root=(0.85, 0.04))
    s.oval(1.30, 0.85, 1.50, 0.95, WINE, 1, angle=40)  # upper veil lobe, top ~ +1.45
    s.oval(1.30, -0.75, 1.50, 0.95, RED, 1, angle=-40)  # lower veil lobe, bottom ~ -1.35
    s.oval(1.45, 0.05, 1.20, 1.10, APRICOT, 2)  # central veil, tip ~ x 2.05
    s.oval(1.15, 0.52, 1.00, 0.60, RED, 2, angle=35)  # inner scallop layer (upper)
    s.oval(1.15, -0.48, 1.00, 0.60, WINE, 2, angle=-35)  # inner scallop layer (lower)
    s.limb()
