"""The eighth sun. Native damage circles are concealed beneath scarlet calyxes.

The radius argument denotes the assessed damage circle. The inner red envelope
bounds it, and the leafs point slightly beyond like the native rotating teeth.
"""

from vectors import gem

from .atelier import blade, center, pivot
from .motifs import GLINT, HONEY, mon

EMBER = "ff562a"
COAL = "300e21"
CINDER = "530f21"
CARMINE = "cb3025"
PETAL = "f33e21"
HOT = "ffad56"
GLOW = "ff5126"


def starwheel(p, r, b, j, kind):
    prime = True
    row = kind in ("boil", "barnacle", "crown") and not prime
    pin = kind in ("needle", "pin", "bell") and not prime
    large = r >= 22.35
    needle = kind == "needle" and not prime
    # Rotors turn about a hidden point carried by the same track as the hitbox.
    spin = not row and not pin and (prime or (large and j % 3 == 0) or r >= 30 or 110 < b < 117)
    rot = None
    if spin:
        rot = p.group()
        axle = pivot(p)
        da = 1 if j % 2 else -1
        if 88 < b < 94:
            # The signature bouquet faces the camera on the breakdown.
            p.rotate(86.31, rot, axle, da * 90, 4.01, ease=1)
            p.rotate(90.34, rot, axle, da * 122, 4.1, ease=1)
        else:
            p.rotate(max(0.025, b - 3.1), rot, axle, da * (110 if b < 80 or b >= 160 else 189), 6.15)
    if row:
        if 121.7 < b < 127.9:
            firebud(p, r, j)
            return
        clamshell(p, r, j, kind)
        return
    # Copper-red is reserved for damaging teeth. Small ones get a heavier rim.
    n = 8 if (prime or large) else 6 if not needle else 4
    phase = 0 if prime or j % 2 else 180 / n
    if r >= 18:
        p.glow(0, 0, 3.91 * r, 3.91 * r, "ff3b1a", -2, 0.43 if prime else 0.26, hd=True)
    with p.place(g=rot):
        p.dot(0, 0, 2.07 * r, "fa5126", -1)
        if prime:
            for k in range(4):
                a = phase + 22.5 + k * 45
                p.oval(0, 0, 2.26 * r, 1.12 * r, CARMINE, 0, a, hd=True)
        for k in range(n):
            a = phase + 360 * k / n
            w = r * (0.68 if n == 8 else 0.91)
            h = r * (0.78 if r >= 18 else 0.66)
            dx = r * (1.402 if prime else 1.29 if large else 1.236)
            # One long diamond cuts two opposite rays. The hidden middle
            # falls behind the opaque hub and both exposed tips stay exact.
            if k < n // 2:
                gem(p, 0, 0, dx * 2, w * dx / h, "ffad54" if k % 2 else "ffcd75", 1, a)
            if prime:
                # Broad buds with a sharp, gold-lined spearhead.
                uv = center(0.989 * r, a)
                p.oval(*uv, 0.529 * r, 0.426 * r, "f64a27", 2, a, hd=True)
                gem(p, *center(1.105 * r, a), r * 0.55, r * 0.424, PETAL, 3, a)
                p.glow(*center(1.235 * r, a), r * 0.87, r * 0.65, GLOW, 4, 0.61, a, hd=True)
                if k % 2 == 0:
                    gem(p, *center(1.11 * r, a), r * 0.37, r * 0.042, GLINT, 6, a - 12, hd=True)
            elif (r >= 15 or needle) and k < n // 2:
                length = dx - h * 0.06
                gem(p, 0, 0, length * 2, w * 0.78 * length / (h * 0.88), PETAL, 2, a, hd=True)
        if r >= 17:
            p.dot(0, 0, 1.829 * r, "ff8450", 3, hd=True)
        p.dot(0, 0, 1.761 * r, CINDER, 4)
        if r > 14 or prime:
            p.dot(0, 0, 1.637 * r, COAL, 5, hd=True)
        if prime or (large and not pin):
            for k in range(4):
                a = phase + 45 * k
                p.oval(0, 0, 1.435 * r, 0.263 * r, "78222b", 6, a, hd=not prime)
                p.oval(0, 0, 1.385 * r, 0.192 * r, "460e20", 7, a, hd=True)
            if prime:
                for k in range(8):
                    a = phase + 45 * k
                    x, y = center(0.62 * r, a)
                    gem(p, x, y, 0.255 * r, 0.126 * r, EMBER, 8, a, hd=True)
                    p.glow(x, y, 0.57 * r, 0.29 * r, "ff511c", 9, 0.78, a, hd=True)
                    gem(p, x, y, 0.142 * r, 0.065 * r, "ffe399", 10, a, hd=True)
        elif pin:
            gem(p, 0, 0, 1.54 * r, 1.54 * r, "86202b", 6, phase, hd=True)
            gem(p, 0, 0, 1.29 * r, 1.29 * r, "320c22", 7, phase, hd=True)
    if prime:
        mon(p, 0, 0, 0.328 * r, 10, brass="f4ac4d")
        p.glow(0, 0, 1.04 * r, 1.04 * r, "ff8225", 17, 0.62, hd=True)
        p.dot(-0.075 * r, 0.11 * r, 0.22 * r, "fff5c9", 18, hd=True)
        p.glow(-r * 0.068, r * 0.118, 0.39 * r, 0.39 * r, "ffffbe", 19, 0.45, hd=True)
    elif needle or kind == "ratchet":
        gem(p, 0, 0, 0.887 * r, 0.992 * r, "b9452a", 8)
        gem(p, 0, 0, 0.615 * r, 0.815 * r, HONEY, 9)
        gem(p, 0, 0.05 * r, 0.277 * r, 0.458 * r, GLINT, 10, hd=True)
    else:
        p.dot(0, 0, 0.781 * r, "953323", 8, hd=True)
        p.dot(0, 0, 0.665 * r, "ffc467", 9)
        if r > 19:
            for a in (0, 60, 120):
                gem(p, 0, 0, 0.68 * r, 0.065 * r, "d17627", 10, a, hd=True)
            p.dot(0, 0, 0.17 * r, p.lights["embers"], 11, hd=True)
        p.dot(-0.127 * r, 0.122 * r, 0.185 * r, GLINT, 12, hd=True)
    if not prime:
        p.glow(0, 0, 1.29 * r, 1.29 * r, "ff702b", 13, 0.53, hd=True)


def clamshell(p, r, j, kind):
    """A low scalloped crown with a curved back where wheels interlock."""
    if kind == "barnacle":
        for k in range(5):
            a = k * 72 + 11
            x, y = center(r * 0.94, a)
            blade(p, x, y, r * 0.88, r * 0.666, HONEY, 0, a - 90)
    else:
        for k in range(3):
            a = k * 44 + 46
            x, y = center(r * 0.916, a)
            w = r * (0.72 if k != 1 else 0.86)
            blade(p, x, y, w, r * 0.716, HONEY, 0, a - 90)
            blade(p, x, y, w * 0.85, r * 0.63, EMBER, 1, a - 90, hd=True)
    p.dot(0, 0, r * 2.033, "f9592c", 2)
    p.dot(0, 0, r * 1.82, "4a1225", 3)
    if r >= 16:
        for a in (42, 90, 138):
            x, y = center(0.53 * r, a)
            p.oval(x, y, 0.64 * r, 0.313 * r, "88232b", 4, a, hd=True)
            gem(p, x, y, 0.489 * r, 0.10 * r, "fc612f", 5, a, hd=True)
        p.dot(0, -0.19 * r, r * 0.986, COAL, 4)
    p.dot(0, -0.17 * r, r * 0.687, "fba352", 6)
    p.dot(-0.095 * r, -0.095 * r, r * 0.327, "ffcd78", 7, hd=True)
    p.glow(0, 0.18 * r, r * 2.42, r * 1.42, "ff4321", 8, 0.38, hd=True)


def firebud(p, r, j):
    # Warm lacquered lotus petals as the torii burns behind the landing run.
    p.dot(0, 0, r * 2.02, EMBER, 0)
    p.dot(0, 0, r * 1.84, "581329", 1)
    n = 3 if j % 3 == 0 else 2
    for k in range(n):
        a = 90 + (k - (n - 1) * 0.5) * 33
        x, y = center(r * 0.65, a)
        gem(p, x, y, 1.11 * r, r * 0.61, "ff9042", 2, a)
        gem(p, x, y, 0.94 * r, 0.49 * r, PETAL, 3, a, hd=True)
    if j % 3 != 1:
        p.oval(0, -r * 0.106, 1.39 * r, r * 0.976, COAL, 4)
        gem(p, 0, 0, r * 0.85, r * 1.36, "b92a26", 5)
        gem(p, 0, 0, r * 0.52, r * 0.94, HONEY, 6)
        p.glow(0, 0.22 * r, r * 1.47, r * 1.8, "ff6826", 7, 0.72, hd=True)
    else:
        p.dot(0, -r * 0.138, 1.32 * r, COAL, 4)
        for k in range(3):
            p.oval(0, -r * 0.139, r * 0.93, r * 0.236, "f69041", 5, k * 60)
        p.dot(0, -r * 0.138, 0.325 * r, HONEY, 6)
        p.glow(0, -r * 0.13, r * 1.48, r * 1.48, "ff5321", 7, 0.61, hd=True)
    if r >= 19:
        for sign in (-1, 1):
            gem(p, sign * r * 0.74, -r * 0.18, r * 0.44, r * 0.126, EMBER, 7, sign * 27, hd=True)
