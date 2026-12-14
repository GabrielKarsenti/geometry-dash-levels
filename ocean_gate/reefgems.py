"""Opening leaves of the tide gate, cut from the jade of the landings.

Gold caps face the direction of travel. The opening edge takes light
from its own contact. Both halves of a memory gate are deliberately alike.
"""

from .atelier import mist, streak


def pane(p, w, h, u, code, flight, b):
    night = 27 <= b < 42 or 62 <= b < 80 or 96 <= b < 112 or 141 <= b < 155
    # Keep the pillars in the same material family as the platforms. Avoid
    # hazard red and the repeating chevrons reserved for speed changes.
    field, shadow, lit = "0a3b40", "031d2d", "308974"
    if flight:
        field, shadow, lit = "0b4154", "041e31", "2ba6a0"
    elif night:
        field, shadow, lit = "142c46", "06172f", "28667c"
    elif 111 <= b <= 128 or b > 176:
        field, shadow, lit = "172c38", "110e27", "25716e"
    gold, foil, ink = "e5a352", "ffe093", "040f20"
    if b > 174.6:
        # Against the setting sun the shutters become dark plum with
        # side light from the water instead of a vertical strip of aqua.
        field, shadow, lit = "561f30", "201124", "a24b39"
        gold, foil, ink = "de8845", "fff3c3", "150e23"
    elif 41.8 < b < 59.2:
        field, shadow, lit = "104855", "051933", "298084"
    if code:
        field, shadow, lit = "102744", "090f28", "275276"
        gold, foil = "ce864a", "ffc473"
    tip = 0.5 * h
    cap = min(18, w * 0.82, 0.323 * h)
    p.rect(0, 0, w, h, ink)
    p.rect(0, 0, w - 1.54, h - 1.48, shadow, 1)
    p.rect(-w * 0.034, 0, w * 0.779, h - 1.64, field, 2)
    mist(p, 0, 0, w * 0.74, u * (h - 2), (lit, 0.64), 3)
    p.rect(-w * 0.315, 0, w * 0.051, h - 2, lit, 4, hd=True)
    p.rect(w * 0.237, 0, w * 0.1, h - 1.64, shadow, 4, hd=True)
    for j in (-1, 1):
        x = j * (0.5 * w - 1.08)
        p.rect(x, 0, 1.55, h - 1.2, "966034" if j > 0 else "d39953", 5)
        streak(
            p,
            x,
            -u * tip * 0.68,
            x,
            u * tip * 0.76,
            1.15,
            p.lights["metal"] if j < 0 and b < 174.6 else gold,
            6,
            hd=True,
        )
        if h > 63:
            streak(
                p,
                j * w * 0.227,
                -u * tip * 0.43,
                j * w * 0.227,
                u * tip * 0.78,
                1.06,
                p.lights["wax"],
                6,
                hd=True,
            )
    from .damascene import shaft

    with p.place(hd=True):
        shaft(p, w, h, u, code, flight, b)
    # The same front edge can face up, down or meet a second leaf in the middle.
    for side, depth in ((u, cap), (-u, cap * 0.58)) if code else ((u, cap),):
        t = side * tip
        center = t - side * depth * 0.52

        def bar(y, d, c, z, f=1, *, t=t, side=side):
            p.rect(0, t - side * y, w * f, d, c, z)

        bar(depth / 2, depth, ink, 9)
        bar(0.51 * depth, depth * 0.84, field, 10, 0.83)
        bar(1.42, 2.12, foil, 11)
        bar(depth - 1.44, 1.63, gold, 11)
        for k in (-1, 1):
            p.rect(k * w * 0.42, center, 1.03, depth * 0.84, gold, 12)
            if depth > 9:
                p.dot(k * w * 0.296, center, 1.48, foil, 13, hd=True)
        if depth > 8.8:
            # A rosette pressed into the cap. No freestanding plaque.
            for k in range(4):
                p.oval(0, center, depth * 0.152, depth * 0.63, gold, 13, 45 * k, hd=k % 2 == 1)
            p.dot(0, center, depth * 0.281, ink, 14)
            p.dot(0, center, depth * 0.135, foil, 15)
    y = (tip - cap * 0.21) * u
    p.rect(0, y, w * 0.86, 1.48, "85ebd6" if flight else foil, 17)
    if not code:
        p.glow(0, y, w * 1.82, cap * 1.64, "75ffe2" if flight else "eab052", 18, 0.43, hd=True)
