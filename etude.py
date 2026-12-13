"""Three short figures in counterpoint to the main melody."""

from route import X


def turns(r):
    # Pink suspension to a spider return. The next launch is automatic.
    r.orb(13.625, 105, 141)
    r.orb(14.125, 127, 3004)
    # A blue transfer at the airlock then straight down through a skylight.
    r.orb(62.0, 145, 84)
    r.platform(62.09, 62.80, 221, -1, "inverted")
    r.orb(62.625, 206, 3004)
    # This tap plunges through the bottom door while the upper wave changes slope twice.
    r.orb(115.80, 65, 3004)
    for o in r.items:
        if o.i == 3004 and any(abs(X.beat(o.x) - b) < 0.0001 for b in (14.125, 62.625, 115.8)):
            o.d[6] = 180
    # The rebound is early enough that a simple fall misses the pad.
    for o in r.items:
        if o.i == 35 and 14 < X.beat(o.x) < 15:
            o.x = X(14.35) + 25
    for name in ["wave", "touches"]:
        v = getattr(r, name)
        v[:] = [(b, d) for b, d in v if b != 105.125]
        v.extend([(104.9375, 0.6875), (105.8125, 1.1875)])
        v.sort()
    r.touches.sort()


def counterweights(r):
    from hardcraft import Axle

    for wheel in r.wheels:
        if 114.2 < wheel.b < 114.65 and wheel.kind == "ratchet":
            wheel.y = 6
        if 13.41 < wheel.b < 13.75 and wheel.kind != "bell":
            wheel.kind = "axle"
            wheel.x = X(13.754)
            wheel.radius = 18
            wheel.y = 60
        if abs(wheel.b - 13.67) < 0.001:
            wheel.y = 205
        if abs(wheel.b - 62.79) < 0.001:
            wheel.x = X(62.992)
    for b, y, d, h in [(62.383, 11, 18, -23), (116.038, 62, 19, 41)]:
        r.wheels.append(Axle(X(b), y, d, "bell" if h > 0 else "axle", h))
