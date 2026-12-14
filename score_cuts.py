"""Musical arrangement changes in beat coordinates."""

from develop import clear
from route import X
from tempo import Clock

REFERENCE = Clock(
    [
        (0, 1),
        (16, 0),
        (40, 2),
        (63, 0),
        (80, 1),
        (96, 2),
        (120, 3),
        (128, 2),
        (144, 3),
        (160, 1),
    ]
)
# The first locks stay at the speed of their lead-in. The denser drums
# arrive at 67.5s in Aura (45s into the level). Each entry is
# beat -> (native speed, portal height). No portal on an unchanged beat.
PACING = {
    0: (1, 15),
    16: (2, 43),
    28: (0, 52),
    40: (2, 47),
    68: (0, 39),
    80: (1, 35),
    96: (4, 34),
    128: (3, 114),
    144: (4, 53),
    160: (1, 44),
    176: (2, 44),
}
SPEED_MAP = [(b, v) for b, (v, y) in PACING.items()]
END = 190


def rephrase(r):
    # The last suspended note falls to the floor one beat before the reprise.
    r.touches = [(95 if b == 95.125 else b, d) for b, d in r.touches if b not in (90.46, 91)]
    r.items = [q for q in r.items if not (90.3 < X.beat(q.x) < 91.1)]
    for q in r.items:
        if abs(X.beat(q.x) - 95.125) < 0.0001:
            q.x = X(95)
    # Tighten the first spider accents to the sixteenth grid and
    # leave the last downward teleport on the last high drum.
    clear(r, 64, 68.05)
    r.rail(64, 67.96, 0, [64.375, 65, 65.5, 66, 66.75, 67.5], [0, 196, 72, 245, 56, 177, 0], "spider")
    r.mode(67.94, 47, 41, 1.07)
    for box, beats in zip(
        r.musicboxes, [[68.5, 69.25, 70, 71, 71.875], [148.5, 149, 150, 150.5, 151, 151.75]]
    ):
        for k, b in zip(box.notes, beats):
            if k.switch:
                r.touches = [(b if old == k.b else old, d) for old, d in r.touches]
            k.b = b
            if k.switch:
                r.hold(b + 0.375, 0.11)

    r.touches.sort()
