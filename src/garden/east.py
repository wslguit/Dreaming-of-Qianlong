def villa(name, x, y, n, levels, d=9, angle=0):
    zone(name, x, y, 0, angle)
    L = 3.8 * n
    box(0, 0, 2.45 * levels, L, d, 4.9 * levels, cream)
    for i in range(levels):
        z = i * 4.9
        corn(0, 0, z + 4.91, L, d)
        for j in range(n):
            for k in S:
                inst(
                    win, 3.8 * (j - (n - 1) / 2), k * (d * 0.5 + 0.09), z + 0.65, 1, pi if k == 1 else 0
                )
        for j in range(n + 1):
            pillar(3.8 * (j - n * 0.5), -d * 0.5 - 0.43, z, 4.62, 0.31)
        for k in S:
            for j in range(3):
                inst(win, k * (L * 0.5 + 0.1), d * (j - 1) / 3, z + 0.6, 1, k * pi / 2)
    for k in S:
        fin(k * (L * 0.5), -d / 2, levels * 4.9, 1.18)
    crest(0, -d * 0.5 - 0.6, 4.9 * levels - 0.47, 1.58)
    flush(name + " · 柱廊")
    tiles(0, 0, levels * 4.9 + 0.33, L + 1.06, min(d + 1, L + 0.8), 0.68)


villa("09 谐奇趣", 71, 257, 5, 2)
pave(0, -16, 0, 84, 64)
pool(0, -24, 17, 10)
for k in S:
    for i in range(18):
        t = i / 18
        a = t * pi / 2
        x = k * (8 + 21 * sin(a))
        y = -3 - 20 * (1 - cos(a))
        X = k * (8 + 21 * sin(a + pi / 36))
        Y = -3 - 20 * (1 - cos(a + pi / 36))
        beam((x, y, 3.55), (X, Y, 3.55), 3.45, 0.53, white)
        fence(x, y, 3.81, X, Y, 3.81)
        if i % 2 == 0:
            pillar(x, y, 0, 3.52, 0.23)
    for j in range(24):
        x = k * (1 + j * 0.5)
        z = 4.8 - 0.196 * j
        box(x, -9, z * 0.5, 0.52, 6, z, white)
    fence(k, -12, 4.8, k * 13, -12, 0)
for j in range(24):
    a = j * pi / 12
    jet(
        (14 * cos(a), -24 + 8 * sin(a), 0.36),
        (6 * cos(a), -24 + 4 * sin(a), 0.36),
        3 + 0.97 * cos(a * 4),
        0.044,
    )
for z, R in [(0.36, 3), (2.3, 2), (4.5, 1)]:
    lathe(0, -24, z, [(0, 0.5), (1.17, 0.46), (1.52, R), (1.78, R), (1.79, 0)], white, 32)
jet((0, -24, 6.3), (0.1, -24, 6.3), 3)
flush("弧廊 · 叠泉")
for k in S:
    villa("10 谐奇趣翼楼" + str(k), 71 + k * 29, 282, 3, 2, 10)
villa("11 方外观", 197, 257, 3, 2, 10, -pi / 2)
villa("12 养雀笼", 148, 254, 5, 1, 8, -pi / 2)
for i in range(35):
    box(0, -4.8 + i * 0.29, 1.85, 18, 0.044, 0.062, bronze)
flush("笼架")
villa("13 储水楼", 71, 211, 3, 1)
zone("14 观水法", 414, 310)
pave(0, 0, 0.01, 37, 18)
for j in range(-3, 4):
    x = j * 3.9
    y = -6 + j * j * 0.41
    box(x, y, 2.69, 3.89, 1, 5.38, cream)
    corn(x, y, 5.47, 3.89, 1.03)
    box(x, y + 0.51, 2.9, 3.2, 0.15, 4.45, white)
    for k in S:
        pillar(x + k * 1.75, y + 0.64, 0, 5.3, 0.25)
    fin(x, y, 5.52)
box(0, 0, 0.42, 4, 3, 0.84, white)
box(0, -1, 1.5, 4, 0.36, 2.16, white)
flush("屏风与御座")
for j, x in enumerate([480, 608]):
    zone("15 线法山门" + str(j), x, 263, 0, pi / 2)
    for k in [-8, -3, 3, 8]:
        pillar(k, 0, 0, 7.4, 0.63)
        fin(k, 0, 7.51)
    corn(0, 0, 7.54, 18, 2)
    for k in [-5.5, 0, 5.5]:
        path(
            [(k + 2.51 * cos(a), 0, 4.78 + 2.34 * sin(a)) for a in np.linspace(0, pi, 32)], 0.49, white
        )
    crest(0, -1, 7.42, 2)
    flush("三券门")
zone("16 线法山", 546, 263)
lathe(0, 0, 0, [(-1, 29), (0, 29), (6, 20), (9, 11), (10, 7), (10, 0)], grassmat, 64)
for i in range(240):

    def P(t):
        return ((28 - 22 * t) * sin(t * 6 * pi), (28 - 22 * t) * cos(t * 6 * pi), 0.2 + 10.7 * t)

    beam(P(i / 240), P((i + 1) / 240), 2.48, 0.2, limestone)
flush("螺旋山径")
hall(0, 0, 10.82, 5, 5, 1, green, True, False)
zone("17 方河与线法墙", 702, 267)
box(0, 0, 0.04, 137, 40, 0.16, water)
for k in S:
    box(0, k * 20, 0.12, 139, 1, 0.52, white)
    box(k * 69, 0, 0.12, 1, 41, 0.52, white)
for j in range(7):
    y = (j - 3) * 6
    box(94, y, 5, 1, 6, 10, cream)
    box(93.44, y, 5, 0.13, 5.7, 9, shade)
    for k in S:
        pillar(93, y + 2.89 * k, 0, 10, 0.37)
flush("方河石岸与画墙")
for j in range(5):
    inst(win, 93.2, 6 * (j - 2), 1.15, (1.88, 1, 1.91), -pi / 2)
stamp("west")
