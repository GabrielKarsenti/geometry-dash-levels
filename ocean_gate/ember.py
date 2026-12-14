"""One loose thread of sunlight caught in the leading wing.

The same asymmetric flare relights at the lanterns and slips underneath
the hull as the two clasps close. All positions are relative to a ray.
"""

from vectors import gem


def light(p, phase):
    x, y, z, beat = {
        "catch": (426, 141, 63, 90.32),
        "return": (43, -15, 24, 164.55),
        "release": (39, -20, 42, 186.4),
    }[phase]
    g = p.group("oath | " + phase)
    warm = p.group("oath | flash " + phase)
    p.alpha(beat - 8, warm, 0.08)
    p.alpha(beat - 0.94, warm, 1, 0.93)
    p.alpha(beat + 0.15, warm, 0.16, 1.39)
    if phase == "release":
        p.move(185.03, g, -23, -4, 0.73, ease=1)
        p.move(185.77, g, -16, 7, 0.61, ease=1)
    with p.place(x, y, s=1 / p.s, z=z, g=g):
        p.glow(0, 0, 47, 29, "ff7f1a", 1, 0.83)
        p.glow(0, 0, 21, 13, "ffdb62", 2, 0.89, 12)
        # The vertical glint is narrower than the gold jump markers.
        gem(p, 0, 0, 2.2, 12.9, "ffe294", 3, -12)
        gem(p, 0, 0, 13.7, 1.6, "fff9cc", 3, 12)
        p.oval(0, 0, 3.4, 3.54, "ffffe5", 4)
        with p.place(g=warm, z=5):
            p.glow(0, 0, 66, 29, "ff9b2e", 0, 0.62, 18)
            p.glow(0, 0, 24, 28, "ffe090", 0, 0.54)
            gem(p, 0, 0, 33, 1.57, "fffedd", 1, 12, hd=True)
            gem(p, 0, 0, 1.87, 20, "fffbee", 2, -12, hd=True)
            for s in (-1, 1):
                gem(p, 0, 0, 1.12, 12.2, "ffe5a0", 1, 45 * s, hd=True)
