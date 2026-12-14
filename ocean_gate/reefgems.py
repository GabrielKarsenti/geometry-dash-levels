"""Glass jaws for the real gates."""

from vectors import gem

from .atelier import blade, streak


def pane(p, w, h, u, code, flight, b):
    # Tall door leaves have a transparent center. The coral/brass edge
    # and the crosspiece move as one with each actual jaw. No fixed shaft.
    base = "302235" if code else "083542" if flight else "391724"
    warm = "fed287" if code else "66eede" if flight else "ff9250"
    bright = "ffedc1"
    p.rect(0, 0, w, h, (base, 0.89 if code or h <= 88 else 0.53))
    t = u * h * 0.5
    cap = min(24.0, 0.36 * h)
    for s in (-1, 1):
        x = s * (w / 2 - 1.22)
        p.rect(x, 0, 2.1, h, "102039", 1)
        p.rect(x, 0, 1.16, h, warm, 2)
        if h >= 72 and not code:
            streak(p, x, t, x, -t, w * 0.15, warm, 3, hd=True)
    p.rect(0, -t + 1.2 * u, w, 2.4, base, 2)
    p.rect(0, -t + 2.63 * u, w, 1.19, warm, 3)
    p.rect(0, t - cap * 0.5 * u, w, cap, base, 4)
    p.rect(0, t - cap * u + 1.14 * u, w, 1.45, warm, 5)
    p.rect(0, t - 1.13 * u, w, 2.26, warm, 6)
    y = t - cap * u * 0.5
    # Folded arrowhead points toward the rail on release.
    blade(p, 0, y, w * 0.56, 0.39 * cap, bright, 7, 180 if u == 1 else 0)
    blade(p, 0, y + u * 0.115 * cap, w * 0.52, 0.36 * cap, base, 8, 180 if u == 1 else 0)
    if code:
        gem(p, 0, 0, w * 0.46, min(20, 0.29 * h), warm, 7)
        gem(p, 0, 0, w * 0.27, min(16, 0.21 * h), base, 8, hd=True)
    else:
        gem(p, 0, -t + u * cap * 0.78, w * 0.29, cap * 0.82, warm, 9, hd=True)
        p.glow(0, y, w * 1.25, cap * 1.36, warm, 9, 0.33, hd=True)
