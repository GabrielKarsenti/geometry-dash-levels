"""Only distant, stationary sea fans on the floor of three deep-water scenes.

No edge wipes, branches, hoods or foreground frames. The plants share the
distant water's horizontal scroll and fade with it, below every playing layer.
"""

from dataclasses import dataclass

from layout import X

from .eelgrass import garden

# Middle of each quiet, underwater passage. No plants at all at the exit.
CUTS = (
    (44.12, 46.2, 2.42, 1.41, 0, "LR", 0.9),
    (49.72, 54.96, 2.14, 2.21, 1, "LR", 0.86),
    (89.28, 92.21, 3.07, 2.86, 0, "LR", 0.98),
)


@dataclass
class Mark:
    kind: str
    style: int
    g: int
    glide: int
    start: float
    peak: float
    release: float
    end: float
    x: float
    y: float
    extent: tuple


def wings(p):
    for peak, release, rise, fall, kind, keys, scale in CUTS:
        if p.showing != ('ruins' if peak < 47 else 'bloom' if peak < 75 else 'sanctum'):
            continue
        begin, end = peak - rise, release + fall
        start_alpha = 0.56 if kind == 0 else 0.41
        g = p.group(f"depth | sea fans {peak}")
        p.alpha(begin - 7, g, 0)
        p.alpha(begin, g, start_alpha, rise)
        p.alpha(release, g, 0, fall)
        p.move(begin, g, 0, 0, end - begin, lock=True)
        y = -107 if peak > 75 else -97 if peak < 15 else -84
        for key in keys:
            side = 1 if key == "L" else -1
            x = X(begin) + (-221 if side == 1 else 423)
            first = len(p.ob)
            with p.place(x, y, z=-157, s=scale, g=g, layer=40):
                garden(p, side, kind)
            p.shots.append(Mark(key, kind, g, 0, begin, peak, release, end, x, y, (first, len(p.ob))))
