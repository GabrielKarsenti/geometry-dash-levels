"""Oceangate exit. Normal-size ship, four swells and a last held line to open water."""

from math import hypot, radians, tan

from hardcraft import Axle
from route import X

ENTRY = 176.42
STRIKES = ((177, 0.690), (179, 0.266), (179.5, 0.268), (181, 0.767), (183, 0.375))
CATCH = 185
ANGLE = 12.0
DECK = 67
HORIZON = DECK + 15
SLOPE = tan(radians(ANGLE))
# The last tap stays down through the estimating margin beyond the final gate.
HOLD = 5.08
EXIT = 186.58

# Fitted normal-ship parameters from the earlier runs, before the size portal.
# Update the new section entirely from input and collisions, without forcing
# a path or borrowing the old entrance spline.
PHYSICS = (1221.0, 700.0, 1.831, 1.088, 0.136)


def advance(a, dt, dx, pressed, active, physics=PHYSICS):
    radius = a.radius
    if a.dash is not None:
        a.y += dx * a.dash
        a.vy = dx * a.dash / dt
        a.footing = False
        return
    up, down, brake, reverse, drag = physics
    accel = up * (reverse if a.vy < 0 else 1) if pressed else -down * (brake if a.vy > 0 else 1)
    v = max(-384.0, min(480.0, a.vy + dt * (accel - drag * a.vy)))
    target = a.y + (v + a.vy) * dt / 2
    floor = max([0.0] + [top for top, bot, kind in active if top <= a.y - radius + 1.0])
    a.footing = v <= 0 and target <= floor + radius
    if a.footing:
        target, v = floor + radius, 0.0
    a.y, a.vy = target, v


def height(x):
    return HORIZON + (x - X(CATCH)) * SLOPE


def route(r):
    r.mode(ENTRY, 13, 47, 1.25)
    for b, d in STRIKES:
        r.hold(b, d)
        r.ship.append((b, d))
    # Mark the two launches from the sea floor. Shorter lifts fall in
    # between. The two cross-current switches open opposite sides.
    for b in (177, 181):
        r.mark(b, 12, 42)
    r.platform(176.84, 177.27, 83, -1, "inverted")
    r.platform(178.08, 178.57, 59)
    r.platform(178.127, 179.02, 217, -1, "inverted")
    r.platform(179.32, 179.81, 180, -1, "inverted")
    r.platform(180.23, 181.16, 124, -1, "inverted")
    r.platform(182.047, 182.95, 240, -1, "inverted")
    r.platform(183.25, 183.81, 214, -1, "inverted")
    r.platform(184.42, 185.08, 138, -1, "inverted")
    r.platform(185.25, 185.88, 49)
    r.platform(185.68, 186.27, 176, -1, "inverted")
    # The raised quay catches a descent. It gives the final lift a consistent
    # height regardless of how quickly the preceding arc fell.
    r.platform(182.02, 183.80, 46, kind="landing")
    r.platform(183.80, 185.25, DECK, kind="landing")
    r.orb(CATCH, HORIZON + 5, 1704, False)
    r.items[-1].d.update({6: -ANGLE, 128: 0.78, 129: 0.92})
    r.hold(CATCH, HOLD)
    r.dash.append((CATCH, CATCH + HOLD, HORIZON))


def latches():
    # The closing flight has no invisible floor switches.
    return []


def wheels(r):
    for b, y, radius, travel in [
        (178.235, 69, 27, -28),
        (178.48, 199, 26, 28),
        (178.881, 193, 24, 28),
        (179.452, 168, 26, 28),
        (179.92, 3, 11, -12),
        (180.77, 117, 24, 28),
        (182.12, 64, 27, -28),
        (182.49, 221, 26, 28),
        (183.407, 201, 23, 28),
        (183.57, 62, 17, -24),
    ]:
        r.wheels.append(Axle(X(b), y, radius, "axle", travel))
    # Allow for the square ship body swept past each round tooth.
    # Arrive late and catch the lower tip, early and catch the upper one.
    radius = 24
    clearance = 15 * (1 + SLOPE) + radius * hypot(1, SLOPE) + 2.65
    for b, side in [(185.62, -1), (185.93, 1)]:
        x = X(b)
        r.wheels.append(Axle(x, height(x) + 0.45 + side * clearance, radius, "axle", side * 28))
