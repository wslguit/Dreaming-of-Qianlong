site(1)
pave(0, -9, 0, 56, 40)
box(0, 4.5, 4.96, 39.6, 9, 9.92, cream)
for z in [0.55, 4.95, 10]:
    corn(0, 4.5, z, 39.6, 9)
for i in range(-5, 6):
    x = i * 3.6
    y = -0.91 if abs(i) >= 4 else -0.42 if abs(i) <= 1 else 0
    if y:
        box(x, 0, 4.88, 3.6, -2 * y, 9.74, cream)
    for h in (0.94, 5.61):
        inst(win, x, y - 0.05, h, (1.12, 1, 1.06))
        inst(win, x, 9.05, h, (1.12, 1, 1.06), pi)
        if h < 5:
            panel(x, y - 0.14, 4.48, 1.83, 0.45)
    if abs(i) > 3:
        corn(x, 3.99, 10, 3.6, 9.9)
for d in S:
    for j in range(3):
        for z in (1, 5.6):
            inst(win, d * 19.84, 1 + j * 3, z, 1, d * pi / 2)
    for i in range(6):
        x = d * (1.8 + i * 3.6)
        y = -1.21 if i >= 3 else -0.75
        for z in (0, 5):
            pillar(x, y, z, 4.84, 0.307)
    for i in range(4):
        fin(d * (1 + i * 1.48), -0.7, 11.38)
    box(d * 3.25, 0, 10.63, 5.18, 1.6, 1.43, cream)
    panel(d * 3.28, -0.86, 10.64, 3.47, 1.11)
    corn(d * 3.3, 0, 11.43, 5.16, 1.62)
crest(0, -1.21, 9.51, 2.16)
flush("十一间楼 · 正立面与番花山墙")
tiles(0, 4.5, 10.3, 28.5, 9.67, 0.59)
for d in S:
    tiles(d * 16.28, 4, 10.27, 8.24, 8.15, 0.74)
box(0, 26, 3.64, 10, 30, 7.28, cream)
corn(0, 26, 7.33, 10, 30)
box(0, 26, 7.43, 8, 22, 0.12, water)
for d in S:
    box(0, 26 + d * 12, 4.37, 18, 5, 8.74, cream)
    corn(0, 26 + d * 12, 8.77, 18, 5)
    fence(d * 5, 15, 7.35, d * 5, 37, 7.35)
    for j in range(7):
        inst(win, d * 5.06, 17.5 + j * 2.8, 1.12, (0.98, 1, 1.4), d * pi / 2)
flush("蓄水楼 · 工字形体量")
for d in S:
    tiles(0, 26 + d * 12, 9, 18.55, 5.67, 0.88)
box(0, -3.34, 2.52, 6.5, 6.7, 5.04, cream)
for d in S:

    def stair(t, q=0):
        return (d * (3.23 + 11.6 * t), -4.4 - 7.3 * t * t + q, 5.04 * (1 - t))

    for i in range(32):
        x, y, z = stair(i / 32)
        box(x + d * 0.182, y, z / 2, 0.368, 4.9, z, limestone)
        box(x + d * 0.182, y, z - 0.056, 0.4, 4.96, 0.115, white)
    for i in range(8):
        for q in (-2.35, 2.35):
            a = stair(i / 8, q)
            c = stair((i + 1) / 8, q)
            fence(*a, *c)
            for X, Y, Z in (a, c):
                box(X, Y, Z + 0.53, 0.52, 0.52, 1.1, white)
            fin(a[0], a[1], a[2] + 1.08, 0.82)
fence(-3.23, -6.71, 5.04, 3.23, -6.71, 5.04)
crest(0, -6.86, 4.2, 1.28)


def shell(t, u):
    r = u * (1 + 0.043 * cos(28 * t))
    return (2.24 * r * cos(t), -7 - 0.94 * r * r - 0.09 * cos(28 * t) * u, 1.68 + 2.48 * r * sin(t))


for i in range(168):
    a = i * pi / 168
    b1 = (i + 1) * pi / 168
    for j in range(16):
        u = j / 16
        add(
            [shell(a, u), shell(b1, u), shell(b1, u + 0.0625), shell(a, u + 0.0625)],
            [(0, 1, 2, 3)],
            white,
            True,
        )
    if i % 12 == 0:
        path([shell(a, u / 16) for u in range(17)], 0.049, white)
path([shell(a, 1) for a in np.linspace(0, pi, 169)], 0.079, white)
for j in range(70):
    x = U(-2.7, 2.7)
    ball(x, U(-8.7, -7.4), U(0.31, 1.53) - 0.23 * abs(x), 0.56, 0.5, 0.59, limestone, 0.24)
pool(0, -14.2, 9.35, 7.4)
lathe(
    0,
    -19.2,
    0,
    [
        (0.3, 0.89),
        (0.6, 0.94),
        (0.72, 0.57),
        (1.32, 0.34),
        (1.55, 0.95),
        (1.69, 1.04),
        (1.78, 1),
        (1.7, 0),
    ],
    white,
    40,
)
jet((0, -19.2, 1.75), (0.06, -19.24, 1.79), 1.89, 0.049)
for j in range(-3, 4):
    jet((j * 0.28, -8, 1.78), (j * 0.62, -10.6, 0.36), 0.42, 0.056)
flush("弧阶 · 蕃花贝壳与喷泉")
