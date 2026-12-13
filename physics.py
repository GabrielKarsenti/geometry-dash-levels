import base64

from canvas import Canvas
from tempo import Clock, plan

bm = Clock([(0, 1), (8, 0), (12, 2), (28, 0), (46, 2)])
p = Canvas(bm, 1)
p.start()
p.trigger(0.01, 2899, {161: 1})
p.zoom(0.01, 0.78)
bm.gates(p)
for x in range(-180, round(bm(65)) + 400, 360):
    p.rect(x, 150, 362, 660, "0a1626", -451)
    for y in range(0, 400, 30):
        p.rect(x, y, 360, 0.72, "34515c" if y % 90 else "3e6e89", -400)
    p.rect(x, -35, 361, 70, "06111d", -10)
    p.rect(x, 0, 361, 1.3, "42cfc7", -9)
for i in range(65):
    x = bm(i)
    p.rect(x, 135, 1.0, 540, "426374", -398)
    p.rect(x, -9, 5, 15, "ffa449", -9)
    p.obj(
        914,
        x,
        -28,
        {
            31: base64.urlsafe_b64encode(str(i).encode()).decode(),
            32: 0.5,
            21: p.color("fff3ba"),
            20: 3,
            64: 1,
            67: 1,
        },
    )
for b, id, y in [
    (4.5, 36, 80),
    (7, 35, 0),
    (10.5, 141, 80),
    (14.5, 1333, 80),
    (16, 13, 70),
    (28, 12, 120),
    (30, 47, 65),
    (38, 1331, 65),
    (45, 12, 65),
    (48, 660, 65),
    (60, 12, 145),
]:
    p.obj(id, bm(b), y, {20: 0, 64: 1, 67: 1, 13: 1, **({32: 2.8} if b in [28, 60] else {})})
for i in [
    1,
    2.5,
    4,
    4.5,
    8.6,
    10,
    10.5,
    12.6,
    14,
    14.5,
    31,
    32.5,
    34,
    35,
    36,
    37,
    39,
    40,
    41,
    42,
    43,
    44,
]:
    if i == 1:
        touch = []
    touch.append((i, 0.14))
touch += [(17, 1), (19, 0.75), (20.75, 0.8), (22.5, 0.65), (24, 0.85), (25.75, 0.75)]
touch += [(49, 1), (50.5, 0.5), (52, 1), (53.5, 0.5), (55, 1), (56.5, 0.5), (58, 0.7)]
p.wall(bm(65))
p.export("phys01")
plan("phys", touch, 63)
