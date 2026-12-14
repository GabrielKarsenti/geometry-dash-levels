"""Upper works. Change floors on the snare, then cut across the shaft diagonally."""

from hardcraft import Axle
from interlock import Bolt
from route import X


def route(r):
    r.items = [o for o in r.items if o.i != 1933]
    r.touches = [(b, d) for b, d in r.touches if not 136 < b < 140.29]
    r.mode(136.052, 1331, 134, 1.55)
    r.platform(136.03, 137.05, 56, kind="landing")
    r.platform(136.21, 137.25, 253, -1, "inverted")
    r.platform(136.81, 137.93, 117, kind="pontoon", depth=24)
    r.tap(136.5, 137)
    r.mark(136.5, 70, 90, "cross")
    r.mark(137, 239, -90, "cross")
    r.spikes(136.82, 56, 1, 1, 0.77)
    r.spikes(137.205, 253, 1, -1, 0.54)
    r.mode(137.287, 12, 145, 1.14)
    r.jump(137.5, 117, 1, 0.33, 0.78)
    r.orb(138, 202, 1751, False)
    r.items[-1].d.update({6: 20, 32: 1.16})
    r.hold(138, 0.84)
    r.item(1829, 138.888, 139, {128: 0.87, 129: 2.15})
    r.dash.append((138, 138.888, 202))
    r.orb(139, 154, 3004)
    r.items[-1].d[6] = 180
    r.items[-1].d[32] = 1.22
    r.item(1813, 139.045, 15, {128: 1.52, 129: 1.08})
    r.platform(138.885, 140.21, 0)
    r.jump(139.5, 0, 2, 0.355, 0.69)
    r.orb(140, 84, 1330)
    r.item(1813, 140.15, 15, {128: 1.6, 129: 1.10})
    r.touches.sort()


def geometry(r):
    r.forms = [f for f in r.forms if not 136.24 < f.b < 140.23]
    r.wheels = [w for w in r.wheels if not 136.24 < w.b < 140.23]
    for b, y, radius in [
        (136.267, 188, 16),
        (136.753, 157, 15),
        (137.28, 183, 16),
        (137.76, 252, 19),
        (138.15, 111, 28),
        (138.48, 242, 28),
        (138.66, 89, 17),
        (139.37, 148, 24),
        (139.89, 157, 23),
    ]:
        r.wheels.append(
            Axle(X(b), y, radius, "bell" if radius < 20 else "axle", -41 if y < 130 else 51)
        )


def latches():
    # Each hit changes what is safe ahead. The roof, bridge and lower rail
    # each answer a different input rather than following a timer.
    return [
        Bolt(124.232, 0, 201, 124.80, 216, 92, -1, 216),
        Bolt(126.97, 0, 45, 127.62, 30, 94, 1, 30),
        Bolt(136.64, 0, 239, 137.305, 117, 70, 1, 117),
        Bolt(137.27, 0, 131, 137.982, 0, 223, 1, 0),
        Bolt(138.285, 0, 177, 138.821, 0, 169, 1, 0),
        Bolt(139.22, 0, 15, 139.811, 0, 125, 1, 0),
        Bolt(140.171, 0, 4, 140.769, 0, 93, 1, 0),
        Bolt(153.61, 0, 78, 154.285, 212, 77, -1, 64),
        Bolt(154.98, 0, 45, 155.64, 30, 116, 1, 30),
        Bolt(159.432, 0, 15, 160.75, 0, 111, 1, 0),
    ]
