"""A single real launch hull over open water. Nothing is anchored at Y=0."""


def projection(p, base):
    # The natural follow is the base for the separate recorded camera track.
    points = [(0, 147), (1.66, 147), (2.9, 162), (5, 160), (6.18, 128), (9.25, 139)]
    p.bands = list(zip(*points, *base[2:]))


def launch(p, w):
    """A pierced bronze causeway above the first reflection."""
    from .drift import DRAFT, LEFT, RIGHT
    from .breakwater import course

    assert abs(w - (RIGHT - LEFT)) < 0.001 and DRAFT == 24
    course(p,w,DRAFT,1,0,1)
    p.islets = getattr(p, "islets", [])
    p.islets.append((0, w, w, "opening", True))
