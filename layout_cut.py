"""Alternate high and low catches, with motif variations on the second drop."""

from itertools import pairwise

from develop import clear
from hardcraft import Axle
from interlock import Bolt
from layout_duet import other
from route import X


def ring(r, b, y, i, size=1.06, degrees=0, duration=0.146):
    r.orb(b, y, i, False)
    r.items[-1].d.update({32: size, 6: degrees})
    r.hold(b, duration)


def snap(r, b, y, landing):
    ring(r, b, y, 3004, 1.10, 180, 0.096)
    r.item(1813, b + 0.042, landing + 15, {128: 1.5, 129: 1.05})


def plunge(r, b, y, landing):
    ring(r, b, y, 1330, 1.08, 0, 0.103)
    r.item(1813, b + (y - landing - 15) / (X(b + 1) - X(b)) * 0.44, landing + 15, {128: 1.9, 129: 1.08})


def arch(r, a, b, y):
    r.platform(a, b, y, -1, "inverted")


def step(r, a, b, y, depth=24):
    r.platform(a, b, y, kind="pontoon", depth=depth)


def cross(r, b, y, side):
    r.tap(b)
    r.mark(b, y + side * 14, 90 * side, "cross")


def dash(r, b, y, angle, length, ey, inverse=False):
    ring(r, b, y, 1751 if inverse else 1704, 1.07, angle, length)
    end = b + length + 0.055
    r.item(1829, end, ey, {128: 0.94, 129: 2.4})
    r.dash.append((b, end, y))


def opening(r):
    clear(r, -2, 10.14)
    # One tall entrance, then a succession of landings tucked partway
    # under the next arch. The player walks off the third step into pink.
    r.platform(-2.8, 2.62, 0)
    r.jump(2, 0, 1, 0.43, 0.83)
    ring(r, 2.5, 77, 84)
    arch(r, 2.58, 3.72, 173)
    r.bed(2.65, 3.03)
    snap(r, 3.25, 158, 55)
    r.spikes(3.62, 173, 1, -1)
    r.platform(3.03, 4.59, 55)
    r.jump(4, 55, 2, 0.425, 0.71)
    r.platform(4.59, 5.285, 84)
    # Rise above the lower lock, then snap directly onto the edge.
    ring(r, 4.50, 130, 36, 0.98)
    snap(r, 5.125, 179, 84)
    arch(r, 3.96, 4.92, 239)
    r.spikes(4.50, 239, 1, -1, 0.77)
    arch(r, 4.92, 5.43, 236)
    r.spikes(5.165, 236, 2, -1, 0.61)
    arch(r, 5.43, 5.86, 132)
    r.bed(5.32, 6.044, 0, sz=0.79)
    ring(r, 5.75, 60, 141, 1.12)
    r.platform(6.044, 6.97, 36)
    r.jump(6.75, 36, 0)
    r.bed(6.97, 7.38)
    ring(r, 7.125, 111, 36)
    plunge(r, 7.625, 173, 90)
    r.platform(7.38, 8.045, 90)
    arch(r, 7.92, 8.245, 168)
    r.spikes(8.226, 168, 1, -1, 0.51)
    r.bed(8.065, 9.33, 0, sz=0.85)
    # A second, longer fall. The same body language now takes the high lane.
    ring(r, 8.5, 68, 36, 1.14)
    ring(r, 9, 132, 84)
    arch(r, 9.01, 9.91, 210)
    snap(r, 9.5, 195, 60)
    r.spikes(9.842, 210, 1, -1, 0.83)
    r.platform(9.335, 9.66, 60)
    # Preserve the exit deck and time the first UFO takeoff as before.
    r.spines = [v for v in r.spines if not (9.30 < X.beat(v[0]) < 9.58 and v[1] == 0)]


def ball(r):
    clear(r, 17.05, 21.039)
    r.mode(17.16, 47, 64, 1.16)
    # Play a blue return on the way up. The second bay has a pink catch
    # on the way down. In both, the return passes a moving rotor.
    r.platform(16.64, 18.092, 30)
    arch(r, 17.04, 18.34, 212)
    cross(r, 17.5, 30, 1)
    r.spikes(17.92, 30, 2, 1, 0.78)
    ring(r, 18, 145, 84, 1.13)
    r.platform(18.26, 19.486, 46)
    r.bed(18.095, 18.24, 0, sz=0.8)
    cross(r, 18.875, 46, 1)
    r.spikes(19.294, 46, 2, 1, 0.77)
    arch(r, 18.58, 20.297, 212)
    cross(r, 19.75, 212, -1)
    r.spikes(20.145, 212, 2, -1, 0.67)
    ring(r, 20.125, 135, 141, 1.07)
    r.platform(19.51, 20.65, 45)
    r.spikes(20.084, 45, 2, 1, 0.78)
    r.platform(20.65, 21.04, 90)
    r.mode(21.02, 1331, 134, 1.34)


def ship(r):
    from layout_air_response import SHIP

    # The last two lengths are part of the layout now. The score, simulator
    # and future controller read the identical press and release times.
    r.touches = [q for q in r.touches if q not in r.ship]
    r.ship = list(SHIP)
    r.touches.extend(r.ship)
    # The stretched climb compresses into two offsets and a brief mini slot.
    r.mode(43.305, 101, 215, 1.31)
    r.mode(45.98, 99, 225, 1.34)


def chorus(r):
    clear(r, 95.5, 119.54)
    r.platform(95.55, 96.27, 0)
    r.jump(96, 0, 0)
    arch(r, 96.08, 96.465, 160)
    r.spikes(96.30, 160, 2, -1, 0.87)
    arch(r, 96.75, 97.425, 283)
    r.spikes(97.05, 283, 3, -1, 0.75)
    # One tall gate sill fills the former bed of fifteen small spikes.
    step(r, 97.09, 97.68, 87, 87)
    r.spikes(97.33, 87, 2, 1, 0.8)
    r.spikes(96.442, 0, 2, 1, 0.89)
    r.platform(96.622, 97.09, 37)
    r.spikes(96.879, 37, 1, 1, 1.16)
    # The old launch sat directly over a saw. A later press should still
    # lift cleanly into the downward dash without clipping a reset tooth.
    ring(r, 96.50, 79, 1333, 1.42)
    dash(r, 97, 207, 20, 0.875, 124, True)
    r.items[-2].d.pop(32)
    r.items[-2].d.update({128: 1.29, 129: 1.62})
    r.items[-1].d[129] = 3.2
    arch(r, 97.745, 98.56, 208)
    r.spikes(98.407, 208, 2, -1, 0.80)
    snap(r, 98.125, 145, 48)
    r.items[-2].d[32] = 1.37
    r.platform(97.94, 99.326, 48)
    arch(r, 98.79, 99.21, 206)
    r.spikes(99.021, 206, 3, -1, 0.8)
    r.jump(98.75, 48, 2, 0.456, 0.87)
    ring(r, 99.25, 132, 141, 1.12)
    plunge(r, 99.75, 157, 0)
    r.bed(99.36, 99.63)
    r.platform(99.63, 100.91, 0)
    r.mode(100.122, 47, 49, 1.19)
    # Two different vertical spans lead to the paired section.
    cross(r, 100.25, 0, 1)
    arch(r, 100.15, 101.65, 207)
    r.spikes(100.742, 0, 3)
    cross(r, 101.125, 207, -1)
    r.spikes(101.545, 207, 3, -1, 0.85)
    r.platform(101.28, 102.424, 61)
    cross(r, 101.875, 61, 1)
    r.spikes(102.26, 61, 2, 1, 0.87)
    arch(r, 101.79, 103.28, 244)
    cross(r, 102.75, 244, -1)
    r.spikes(103.19, 244, 3, -1, 0.84)
    r.platform(102.65, 108.97, 0)
    coupling(r)
    # The same step-off and catch as the opening, now stretched to 4x.
    r.mode(112.19, 745, 61, 1.30)
    r.hold(112.5, 0.539)
    r.mark(112.5, 14, 44, "long")
    r.spikes(112.918, 0, 2, 1, 0.98)
    r.platform(113.376, 114.148, 84)
    arch(r, 113.52, 114.28, 165)
    r.spikes(114.036, 165, 3, -1, 0.70)
    r.spikes(114.47, 0, 2, 1, 1.03)
    r.platform(114.745, 115.42, 42)
    ring(r, 114.50, 69, 36)
    ring(r, 115.00, 126, 84)
    arch(r, 115.07, 116.085, 222)
    r.spikes(115.94, 222, 2, -1, 0.88)
    snap(r, 115.625, 207, 66)
    r.platform(115.42, 116.345, 66)
    r.mode(116.04, 12, 99)
    r.jump(116.25, 66, 0)
    r.platform(116.345, 116.98, 36)
    arch(r, 116.56, 117.28, 248)
    r.spikes(116.9, 248, 4, -1, 0.97)
    step(r, 116.98, 117.69, 94, 94)
    r.spikes(117.43, 94, 3, 1, 0.89)
    dash(r, 116.75, 151, -13, 0.81, 199)
    plunge(r, 117.875, 166, 30)
    r.platform(117.80, 118.85, 30)
    r.jump(118.625, 30, 0)
    ring(r, 119.125, 115, 141)
    r.platform(118.85, 119.638, 30)
    r.spikes(119.233, 30, 2, 1, 0.96)
    arch(r, 118.24, 118.725, 129)
    r.spikes(118.47, 129, 2, -1, 0.91)
    arch(r, 119.21, 119.698, 228)
    r.spikes(119.546, 228, 2, -1, 0.82)
    r.platform(119.75, 120.17, 0)


def coupling(r):
    r.mode(103.72, 286, 44, 1.14)
    arch(r, 103.57, 111.99, 266)
    other(r, 104.71, 1331, 245, 1.08)
    for j, b in enumerate([105, 106]):
        side = (-1) ** j
        y = 0 if side == 1 else 266
        cross(r, b, y, side)
        r.mark(b, 266 - y - side * 14, -side * 90, "return")
    r.mode(107.018, 12, 48, 1.07)
    step(r, 106.95, 107.86, 169, 22)
    r.jump(107.125, 0, 2, 0.36, 0.84)
    plunge(r, 107.625, 84, 0)
    r.mark(107.125, 252, -90, "return")
    r.spikes(107.421, 266, 2, -1, 0.77)
    r.mark(107.625, 183, 90, "return")
    step(r, 107.875, 109.008, 171, 22)
    step(r, 109.094, 110.088, 183, 22)
    step(r, 110.237, 111.403, 171, 22)
    r.jump(108, 0, 3, 0.40, 0.86)
    ring(r, 108.5, 85, 141)
    r.platform(108.97, 109.90, 30)
    r.jump(109.375, 30, 2, 0.4, 0.9)
    plunge(r, 109.875, 115, 0)
    r.platform(109.90, 112.75, 0)
    r.jump(110.5, 0, 2, 0.38, 0.91)
    ring(r, 111, 86, 141)
    for b, y, d in [
        (108, 266, -1),
        (108.50, 171, 1),
        (109.375, 266, -1),
        (109.875, 183, 1),
        (110.5, 266, -1),
        (111, 171, 1),
    ]:
        r.mark(b, y + 14 * d, d * 90, "return")
        r.spikes(b + 0.285, y, 1, d, 0.77)
    r.mode(111.875, 287, 45, 1.26)


def late_ball(r):
    clear(r, 140.252, 143.84)
    r.mode(140.55, 47, 45, 1.17)
    r.platform(140.21, 141.59, 0)
    arch(r, 140.69, 142.065, 170)
    cross(r, 140.92, 0, 1)
    r.spikes(141.36, 0, 3, 1, 0.8)
    cross(r, 141.62, 170, -1)
    r.spikes(141.976, 170, 1, -1, 0.86)
    r.platform(141.79, 142.82, 48)
    cross(r, 142.25, 48, 1)
    r.spikes(142.647, 48, 2, 1, 0.76)
    arch(r, 142.272, 143.705, 228)
    cross(r, 143, 228, -1)
    r.spikes(143.48, 228, 3, -1, 0.85)
    r.mode(143.96, 12, 54, 1.18)


def coda(r):
    clear(r, 164.03, 190)
    r.platform(164.05, 165.26, 60)
    r.jump(165, 60, 0)
    r.bed(165.32, 165.74)
    r.platform(165.76, 166.48, 84)
    ring(r, 167, 46, 141, 1.18)
    r.platform(167.287, 169.34, 24)
    r.jump(168, 24, 0)
    r.jump(169, 24, 0)
    r.bed(169.39, 170.29)
    ring(r, 169.5, 100, 84)
    arch(r, 169.58, 171.49, 207)
    r.spikes(171.38, 207, 1, -1, 0.78)
    snap(r, 171, 192, 48)
    r.platform(170.65, 172.18, 48)
    # Two strokes to the ceiling, a blue catch in the trough and a sharp
    # dive on the second accent. Both launch edges are real platforms.
    r.mode(171.885, 47, 85)
    r.platform(172.18, 172.82, 48)
    arch(r, 172.11, 173.392, 194)
    cross(r, 172.25, 48, 1)
    r.spikes(172.72, 48, 1, 1, 0.82)
    cross(r, 173, 194, -1)
    r.spikes(173.37, 194, 1, -1, 0.79)
    ring(r, 173.5, 77, 84, 1.13)
    r.platform(173.75, 174.633, 62)
    arch(r, 173.602, 175.23, 232)
    cross(r, 174.5, 232, -1)
    r.spikes(174.98, 232, 2, -1, 0.85)
    ring(r, 175, 115, 1330, 1.12)
    r.platform(174.67, 177.42, 0)
    from layout_sunset import route as sunset

    sunset(r)


def route(r):
    opening(r)
    r.items = [o for o in r.items if not (o.i == 35 and 14 < X.beat(o.x) < 15)]
    ring(r, 14.5, 45, 1333, 1.06)
    plunge(r, 15.25, 154, 0)
    ball(r)
    ship(r)
    chorus(r)
    late_ball(r)
    from layout_air import retime

    retime(r)
    coda(r)
    r.touches.sort()
    assert not any(v.i == 660 for v in r.items)
    assert not any(v.i == 1933 for v in r.items)
    for a, b in pairwise(r.touches):
        assert a[0] + a[1] < b[0], (a, b)


def wheels(r):
    for b, y, radius in [
        (96.697, 244, 19),
        (96.986, 128, 18),
        (97.52, 243, 22),
        (97.856, 69, 23),
        (98.493, 126, 23),
        (99.479, 86, 28),
        (99.715, 240, 33),
        (99.987, 140, 14),
        (100.204, 132, 23),
        (100.493, 158, 26),
        (100.965, 91, 28),
        (101.33, 75, 22),
        (101.80, 161, 28),
        (102.18, 217, 25),
        (102.511, 113, 22),
        (102.937, 118, 27),
        (103.375, 168, 23),
        (104.034, 166, 24),
        (104.513, 72, 22),
        (104.839, 149, 22),
        (105.245, 189, 24),
        (105.805, 106, 26),
        (106.209, 85, 26),
        (106.738, 170, 23),
        (107.015, 90, 18),
        (107.846, 86, 16),
        (108.66, 37, 19),
        (109.242, 123, 16),
        (109.818, 48, 13),
        (110.257, 97, 25),
        (111.136, 45, 17),
        (111.854, 144, 29),
        (112.278, 132, 28),
        (112.802, 144, 20),
        (113.158, 43, 21),
        (113.36, 185, 27),
        (114.569, 166, 26),
        (114.794, 48, 19),
        (115.198, 85, 20),
        (115.815, 142, 18),
        (116.44, 42, 20),
        (116.725, 78, 25),
        (117.591, 273, 25),
        (118.153, 182, 32),
        (118.201, 115, 19),
        (118.988, 50, 22),
        (119.501, 67, 23),
        (119.916, 170, 28),
        (140.286, 90, 19),
        (140.694, 112, 20),
        (141.081, 132, 17),
        (141.674, 66, 19),
        (142.148, 166, 18),
        (142.85, 84, 23),
        (143.232, 86, 16),
        (143.815, 135, 27),
        (165.52, 212, 24),
        (166.75, 157, 18),
        (167, 5, 13),
        (168.386, 158, 26),
        (168.416, 35, 20),
        (169.81, 36, 24),
        (170.64, 89, 20),
        (172.28, 168, 17),
        (172.994, 55, 19),
        (173.57, 24, 18),
        (174.41, 65, 21),
        (176.022, 146, 24),
        (2.354, 156, 24),
        (2.883, 49, 18),
        (3.67, 24, 19),
        (4.763, 49, 22),
        (4.80, 111, 13),
        (5.454, 183, 19),
        (15.71, 120, 13),
        (16.92, 103, 17),
        (27.44, 112, 17),
        (28.161, 4, 8),
        (28.702, 130, 14),
        (5.64, 143, 20),
        (6.21, 151, 21),
        (6.6, 137, 19),
        (7.235, 45, 28),
        (7.55, 240, 27),
        (7.985, 44, 25),
        (8.0327, 155, 15),
        (8.426, 165, 20),
        (9.02, 61, 24),
        (9.788, 134, 18),
        (17.571, 146, 22),
        (18.06, 39, 21),
        (18.53, 161, 24),
        (19.48, 72, 28),
        (19.875, 86, 20),
        (20.36, 75, 25),
        (20.85, 238, 23),
    ]:
        r.wheels.append(Axle(X(b), y, radius, "axle", -32 if y < 100 else 37))


def latches():
    return [
        Bolt(4.836, 0, 185, 5.388, 43, 173, 1, 84),
        Bolt(6.045, 0, 92, 6.61, 36, 98, 1, 36),
        Bolt(7.50, 0, 171, 8.09, 0, 135, 1, 201),
        Bolt(8.793, 0, 120, 9.403, 210, 116, -1, 160),
        # Press the floor contact under the spider ring to unlock the
        # red launch. Falling naturally used to bypass the entire catch.
        Bolt(14.11, 0, 41, 14.834, 243, 208, -1, 30),
        Bolt(17.76, 0, 84, 18.612, 46, 90, 1, 30),
        Bolt(19.532, 0, 197, 20.453, 0, 221, 1, 212),
        Bolt(43.046, 0, 193, 43.816, 0, 242, 1, 143),
        Bolt(45.03, 0, 236, 45.797, 387, 231, -1, 315),
        Bolt(96.92, 0, 207, 97.575, 0, 190, 1, 142),
        Bolt(98.305, 0, 63, 98.872, 0, 138, 1, 48),
        Bolt(101.057, 0, 192, 101.727, 61, 103, 1, 207),
        Bolt(102.531, 0, 225, 103.13, 0, 191, 1, 244),
        Bolt(104.936, 1, 252, 105.584, 266, 158, -1, 266),
        # The upper spider could sit on the old switch without swapping.
        # This sensor belongs halfway along the ball's crossing arc.
        Bolt(105.565, 0, 146, 106.542, 0, 186, 1, 146),
        Bolt(107.225, 1, 183, 107.792, 0, 132, 1, 169),
        Bolt(108.312, 1, 185, 108.854, 0, 148, 1, 171),
        Bolt(109.54, 1, 197, 110.165, 0, 146, 1, 183),
        Bolt(110.635, 1, 185, 111.326, 0, 135, 1, 171),
        Bolt(114.83, 0, 124, 115.51, 0, 248, 1, 62),
        Bolt(116.998, 0, 167, 117.632, 0, 248, 1, 98),
        # The rising and falling contacts are both needed to clear the return.
        Bolt(133.38, 0, 128, 134.157, 0, 191, 1, 103),
        Bolt(134.495, 0, 155, 135.139, 321, 270, -1, 188),
        Bolt(142.145, 0, 63, 142.891, 228, 136, -1, 48),
        Bolt(165.982, 0, 99, 166.904, 0, 144, 1, 84),
        Bolt(170.66, 0, 192, 171.446, 48, 84, 1, 207),
    ]
