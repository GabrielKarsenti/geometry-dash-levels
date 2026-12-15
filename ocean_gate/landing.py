"""A single real launch hull over open water. Nothing is anchored at Y=0."""


def projection(p, base):
    # Preview the game's natural follow above ground. There is no opening
    # camera offset, custom zoom or transfer trigger in the exported level.
    points = [(0, 147), (1.66, 147), (2.9, 162), (5, 160), (6.18, 128), (9.25, 139)]
    p.bands = list(zip(*points, *base[2:]))


def launch(p, w):
    """A single floating front above the first reflection."""
    from .drift import DRAFT, LEFT, RIGHT
    from .woodblock import front

    assert abs(w - (RIGHT - LEFT)) < 0.001 and DRAFT == 24
    p.rect(0, -DRAFT * 0.5, w, DRAFT, ("092637", 0.04), 0)
    front(p, w, DRAFT, 1, 0, launch=True)
    p.islets = getattr(p, "islets", [])
    p.islets.append((0, w, w, "opening", True))
