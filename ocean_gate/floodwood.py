"""Floodwood. Lacquered shrine portcullis leaves that slide into their socket.

Local t runs toward the free edge (y = u * t). A gilded koi swims down a carved
channel toward -u, the open destination, trailing a flowing gold wake. The free
edge carries a stepped, notched black foot with a lit seam. Everything stays
inside w by h. Relative z 0..24.
"""

from math import sin

from vectors import gem

from .atelier import blade, streak

INK = "0b0710"
# face, shade, gold edge, seam light, glow, carved channel
_PAL = {
    "base": ("d9452b", "7d1f24", "f7b84f", "ffe9b0", "ff8a3a", "1a0c14"),
    "flight": ("2c9c90", "135352", "f7b84f", "dcfff4", "56e6cf", "0b1d24"),
    "code": ("e8dcc2", "8a7c66", "c99a4c", "fff8e6", "ffd48a", "1c2440"),
}


def leaf(p, w, h, u, code=False, flight=False, b=0):
    face, shade, edge, hi, glow, carve = _PAL["code" if code else "flight" if flight else "base"]
    top = h / 2
    fwd = 0 if u > 0 else 180  # blade angle toward the free edge
    back = 180 - fwd  # toward the open destination

    def y(t):
        return u * t

    # Body: black keyline, gold edge, lacquer stiles, carved channel.
    p.rect(0, 0, w, h, INK, 0)
    p.rect(0, 0, w - 1.2, h - 1.2, edge, 1)
    p.rect(0, 0, w - 3, h - 3, face, 2)
    cw = w * 0.5
    p.rect(0, y(-2), cw, h - 14, carve, 3)
    for s in (-1, 1):
        p.rect(s * (cw / 2 + 0.45), y(-2), 0.7, h - 14, edge, 4, hd=True)

    # Lattice rails behind the koi.
    n = 0 if code else max(0, min(3, int((h - 40) // 70)))
    for k in range(n):
        t = -top + 10 + (k + 0.5) * (h - 22) / n
        p.rect(0, y(t), w - 3, 2.4, shade, 5, hd=True)
        p.rect(0, y(t + 1.6), w - 3, 0.6, edge, 6, hd=True)

    # Trailing end that disappears into the socket first.
    p.rect(0, y(-top + 2.2), w, 4.4, INK, 7)
    p.rect(0, y(-top + 4.9), w - 2, 0.8, edge, 8, hd=True)

    # Gilded koi heading into the opening.
    Lk = min(h * 0.44, w * 2.5, 72)
    tk = -h * (0.1 if h > 90 else 0.02)
    p.glow(0, y(tk), w * 0.9, Lk * 0.9, glow, 8, 0.3, hd=True)
    gem(p, 0, y(tk - Lk * 0.06), w * 0.44, Lk * 0.66, edge, 9)
    gem(p, 0, y(tk - Lk * 0.04), w * 0.26, Lk * 0.46, face, 10, hd=True)
    blade(p, 0, y(tk - Lk * 0.34), w * 0.32, Lk * 0.22, edge, 10, back)
    for s in (-1, 1):
        blade(p, s * w * 0.11, y(tk + Lk * 0.36), w * 0.26, Lk * 0.26, edge, 9, fwd - s * u * 24)
        gem(p, s * w * 0.19, y(tk - Lk * 0.14), w * 0.18, Lk * 0.13, edge, 9, -s * u * 35, hd=True)
    streak(p, 0, y(tk - Lk * 0.32), 0, y(tk + Lk * 0.22), w * 0.05, hi, 11, hd=True)

    # Current inlay ahead of the snout, pointing into the destination.
    head = tk - Lk * 0.47
    gap = head + top - 6
    if gap > 8:
        blade(p, 0, y(head - gap / 2), w * 0.14, gap, edge, 9, back)

    # Flowing wake behind the tail.
    t0, t1 = tk + Lk * 0.5, top - 9
    if not code and t1 - t0 > 10:
        m = min(4, int((t1 - t0) // 16) + 1)
        pts = [(w * 0.12 * sin(1.9 * i + 0.6), t0 + (t1 - t0) * i / m) for i in range(m + 1)]
        for i in range(m):
            (a, c), (d, e) = pts[i], pts[i + 1]
            streak(p, a, y(c), d, y(e), w * (0.13 - 0.02 * i), edge, 7, hd=True)

    # Locking free edge: stepped black foot, notched gold step, lit seam.
    p.rect(0, y(top - 3.4), w, 6.8, INK, 20)
    p.rect(0, y(top - 3.6), w - 2.4, 3.2, edge, 21)
    for s in (-1, 1):
        p.rect(s * w * 0.27, y(top - 2.8), w * 0.14, 2.4, INK, 22, hd=True)
    blade(p, 0, y(top - 3.6), w * 0.3, 3.2, INK, 22, back, hd=True)
    p.rect(0, y(top - 0.7), w, 1.4, hi, 23)
    p.glow(0, y(top - 2.5), w * 0.96, 5, glow, 24, 0.55, hd=True)
