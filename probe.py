from canvas import Canvas

p = Canvas()
p.start()
p.trigger(0.01, 2899, {161: 1})
p.zoom(0.01, 0.82)
for i in range(30):
    x = p.x(i)
    p.rect(x, 130, 1, 440, "254250", -400)
    p.rect(x, 0, 4, 13, "dc925c", -395)
    p.obj(
        914,
        x,
        35,
        {
            31: __import__("base64").urlsafe_b64encode(str(i).encode()).decode(),
            32: 0.52,
            21: p.color("fce399"),
            20: 3,
            64: 1,
            67: 1,
        },
    )
for y in range(0, 390, 30):
    for x in range(-120, 4470, 320):
        p.rect(x, y, 320, 1, "24404e", -401)
for x in range(-120, 4470, 320):
    p.rect(x, 130, 322, 600, "0c1b2d", -410)
    p.rect(x, -26, 321, 52, "0b131f", -5)
    p.rect(x, 0, 321, 2, "49dcd3", -3)
for a, col in enumerate(
    [
        [211, 693, 694, 1764, 1766, 216, 917, 1753],
        [3621, 3622, 3624, 3625, 3628, 3636, 3637, 3627],
        [1888, 1886, 503, 1011, 1292, 1754, 1887, 1837],
        [1830, 1835, 1838, 3638, 3629, 916, 3080, 3085],
    ]
):
    for j, k in enumerate(col):
        x = 145 + 500 * a + j % 4 * 100
        y = 180 - 90 * (j // 4)
        p.shape(
            k,
            x,
            y,
            30,
            30,
            "ffcd86" if j % 2 == 0 else "58eee1",
            -105,
            base=30,
            more={22: p.color("cd4656")},
        )
        p.rect(x, y, 2, 2, "f8166f", -99)
g = p.group()
p.rect(2180, 118, 64, 39, "c98862", -45, g=g)
p.move(12, g, 580, 20, 5)
pivot = p.group()
p.dot(2240, 142, 12, "ff8f4f", -37, g=pivot)
g = p.group()
p.line(2240, 142, 2240, 212, 4, "42d5f8", -38, g=g)
p.rotate(12, g, pivot, 720, 8)
g2 = p.group()
p.dot(2240, 142, 10, "ffd858", -39, g=g2)
p.scale(13, g2, pivot, 7, 3)
g3 = p.group()
p.rect(2540, 170, 100, 60, "076388", -64, g=g3)
p.move(16, g3, 0, 0, 6, lock=True)
for b in range(15, 23):
    p.pulse(b, "076388", "cdfafd")
p.zoom(20, 1.05, 4)
for j, k in enumerate((211, 693, 3621, 3637, 1888, 503, 3622, 3636, 1764, 1837)):
    p.shape(
        k,
        3320 + 140 * (j % 5),
        75 + 120 * (j // 5),
        80,
        80,
        "ec9031" if j % 2 == 0 else "58eee1",
        -30,
        base=60 if k in (3637, 3636, 1888) else 8 if k == 1764 else 30,
    )
p.wall(4450)
p.export("cal01")
