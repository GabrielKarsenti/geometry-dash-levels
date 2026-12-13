"""Syncopated one-button phrases. Registered separately from the first balance pass."""

from develop import clear
from route import X


def runup(r):
    clear(r, -8, 27.36)
    r.platform(-2.8, 4.64, 0)
    r.jump(4, 0)
    r.platform(4.64, 6.32, 30)
    r.mode(5.39, 745, 73, 1.1)
    r.mark(6, 40, 51, "long")
    r.hold(6, 0.385)
    r.platform(6.32, 6.86, 0, kind="pool")
    r.bed(6.32, 6.86, 0)
    r.orb(6.75, 156, 1330)
    r.platform(6.86, 8.72, 30)
    r.mode(7.86, 12, 74, 1.10)
    r.jump(8.5, 30, 0)
    r.orb(9, 106)
    r.platform(8.72, 9.66, 0, kind="pool")
    r.bed(8.72, 9.66)
    r.platform(9.66, 10.85, 60)
    r.mode(10.40, 111, 100, 1.24)
    r.tap(10.75, 11.625)
    r.platform(10.85, 12.05, 0, kind="pool")
    r.bed(10.85, 12.05)
    r.mode(12.26, 12, 98, 1.6)
    r.platform(12.05, 14.81, 30)
    r.jump(13.25, 30, 1, 0.4)
    r.pad(14.45, 30)
    r.platform(14.81, 15.43, 0, kind="pool")
    r.bed(14.81, 15.43)
    r.platform(15.43, 16.64, 0)
    r.mode(15.65, 745, 53, 1.25)
    r.mark(16, 12, 42, "short")
    r.hold(16, 0.206)
    r.spikes(16.43, 0, 2, sz=0.85)
    r.platform(16.64, 17.77, 30)
    r.mode(17.12, 12, 72, 1.1)
    r.jump(17.5, 30, 0)
    r.orb(18, 108, 141)
    r.platform(17.77, 18.65, 0, kind="pool")
    r.bed(17.77, 18.65)
    r.platform(18.65, 19.72, 60)
    r.jump(19.5, 60, 0)
    r.orb(20, 138)
    r.platform(19.72, 20.65, 30, kind="pool")
    r.bed(19.72, 20.65, 30)
    r.platform(20.65, 21.04, 90)
    r.mode(21.02, 1331, 133, 1.2)
    r.rail(21.04, 23.91, 0, [21.5, 22.125, 22.75, 23.375], [90, 224, 46, 185, 30], "spider")
    r.mode(23.91, 12, 73, 1.05)
    r.platform(23.91, 24.52, 30)
    r.jump(24.25, 30, 0)
    r.orb(24.75, 110)
    r.platform(24.52, 25.53, 0, kind="pool")
    r.bed(24.52, 25.53)
    r.platform(25.53, 26.25, 60)
    r.mode(25.62, 745, 104, 1.18)
    r.mark(26, 72, 52, "long")
    r.hold(26, 0.344)
    r.platform(26.25, 28, 0)
    r.spikes(26.56, 0, 3)
    r.orb(26.72, 188, 1330)


def dismount(r):
    for q in r.items:
        if q.i == 12 and abs(X.beat(q.x) - 55.75) < 0.01:
            q.y = 59
            q.d[129] = 1.47
        if q.i == 111 and abs(X.beat(q.x) - 46.64) < 0.01:
            q.d[129] = 1.67
        if q.i == 660 and abs(X.beat(q.x) - 50.45) < 0.01:
            q.d[129] = 1.74
    clear(r, 55.85, 61.25)
    r.platform(55.70, 56.75, 0)
    r.jump(56.5, 0, 0)
    r.orb(57, 89, 1333)
    r.orb(57.75, 193, 1330)
    r.platform(56.75, 57.8, 0, kind="pool")
    r.bed(56.75, 57.8)
    r.platform(57.8, 59.28, 30)
    r.mode(58.49, 745, 78, 1.25)
    r.mark(59, 41, 45, "short")
    r.hold(59, 0.22)
    r.orb(59.5, 115, 36)
    r.platform(59.28, 60.20, 0, kind="pool")
    r.bed(59.28, 60.20)
    r.platform(60.20, 61.74, 60)
    r.mode(61, 12, 103, 1.18)


def grotto(r):
    clear(r, 81.08, 87.17)
    # Leave the little landing at 81.62. Jump into a spider orb, run
    # upside down along the bell and then pull yourself back to the floor.
    r.platform(81.62, 83.24, 30)
    r.spikes(81.44, 0, 1)
    r.jump(83, 30, 0)
    r.orb(83.5, 106, 3004)
    r.platform(83.28, 86.55, 208, -1, "inverted")
    r.platform(83.24, 85.52, 0, kind="pool")
    r.bed(83.24, 85.52)
    r.tap(84.375)
    r.mark(84.375, 194, -42)
    r.spikes(84.8, 208, 2, -1, 0.87)
    r.orb(85.625, 193, 3004)
    r.platform(85.52, 87.26, 30)
    r.spikes(85.99, 208, 2, -1, 0.84)
    r.jump(87, 30, 0)
    r.mode(89.58, 745, 75, 1.2)
    for j, (b, n) in enumerate(r.touches):
        if b == 90:
            r.touches[j] = (90, 0.21)
        if b == 92:
            r.touches[j] = (92, 0.32)
    r.mode(93.62, 12, 45, 1.09)


def ascent(r):
    # A robot launch, four calibrated flaps, then open the sluice into the canal.
    r.mode(129.01, 745, 129, 1.23)
    r.touches = [(b, 0.31 if b == 129.5 else d) for b, d in r.touches]
    r.orb(130.21, 211, 1330)
    clear(r, 136.3, 143.84)
    r.mode(136.21, 13, 115, 1.56)
    r.ship += [(136.5, 0.92), (138.125, 0.69), (139.5, 0.42)]
    r.touches += r.ship[-3:]
    r.mode(140.28, 660, 173, 2.27)
    r.ship += [(140.67, 0.7), (141.76, 0.48), (142.83, 0.36)]
    r.touches += r.ship[-3:]
    r.mode(143.67, 12, 109, 2.12)


def reprise(r):
    clear(r, 144.02, 161.45)
    r.platform(143.56, 145.39, 0)
    r.jump(145, 0, 0)
    # Ride the elevator: high kick, cut the rise, dash horizontally out of the arc.
    r.orb(145.5, 88, 1333)
    r.orb(146.125, 195, 1704, False)
    r.hold(146.125, 1.14)
    r.item(1829, 147.20, 195, {128: 1.2, 129: 2.6})
    r.dash.append((146.125, 147.2, 195))
    r.platform(145.39, 147.33, 30, kind="pool")
    r.bed(145.39, 147.33, 30)
    r.platform(147.33, 148.22, 60)
    r.orb(147.5, 166, 1330)
    r.mode(148.15, 47, 102, 1.18)
    r.rail(148.22, 152.47, 0, [148.625, 149.5, 150.5, 151.625], [60, 207, 52, 185, 30], "ball")
    r.mode(152.46, 1331, 74, 1.13)
    r.rail(152.47, 155.31, 0, [152.875, 153.375, 154.125, 154.75], [30, 224, 64, 212, 30], "spider")
    r.mode(155.27, 745, 81, 1.16)
    r.platform(155.31, 156.26, 30)
    r.mark(155.875, 42, 54, "long")
    r.hold(155.875, 0.41)
    r.orb(156.63, 178, 1330)
    r.platform(156.26, 156.83, 0, kind="pool")
    r.bed(156.26, 156.83)
    r.platform(156.83, 158.25, 30)
    r.mode(157.57, 12, 77, 1.24)
    r.jump(158, 30, 0)
    r.orb(158.5, 110)
    r.platform(158.25, 159.2, 0, kind="pool")
    r.bed(158.25, 159.2)
    r.platform(159.2, 161.64, 0)
    r.jump(161, 0)


def compose(r):
    runup(r)
    dismount(r)
    grotto(r)
    ascent(r)
    reprise(r)
    from carillon import compose as locks

    locks(r)
    from hardcraft import revoice

    revoice(r)
