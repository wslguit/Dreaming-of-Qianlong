# Additional modelling pass. Local features live in the same frames as the principal meshes.
site(1)
for d in S:
    for j in range(8):
        a = j / 8
        x = d * (3.23 + 11.6 * (a + 0.0625))
        y = -4.4 - 7.3 * (a + 0.0625) ** 2 - 2.51
        z = 5.04 * (1 - a) - 0.95
        if j < 5:
            curl(x, y, z, 0.86, d)
            for k in S:
                for l in range(4):
                    ball(x + 0.095 * k * l, y, z - 0.34 - l * 0.08, 0.073, 0.067, 0.13, white)
    for j in range(3):
        x = d * (7.2 + 3.6 * j)
        y = -0.37 if j < 2 else -1.19
        for m in S:
            path(
                [(x + 1.49 * m * cos(t), y, 8.45 + 1.23 * sin(t)) for t in np.linspace(0, pi / 2, 25)],
                0.066,
                white,
            )
        fin(x, y, 9.23, 0.54)
    for j in range(2):
        x = d * (14.4 + j * 3.6)
        panel(x, -1.054, 5, 2.81, 0.64)
flush("双阶卷草 · 石窗线脚")
# South facade of reservoir end walls and continuation across short link
for d in S:
    for j in range(3):
        inst(win, d * (2.66 * j + 1.56), 40.55, 1.21, (1, 1, 1.49), pi)
    if d == 1:
        box(0, 10.43, 2.62, 7, 2.9, 5.24, cream)
    if d == 1:
        corn(0, 10.43, 5.38, 7, 2.9)
    for j in range(2):
        inst(win, d * 9.02, 14 + j * 24, 1.28, (1.2, 1, 1.4), d * pi / 2)
flush("水楼 · 后窗与连廊")
site(2)
for d in S:
    for j in range(6):
        i = 2 * j + int(d < 0)
        x = d * (3.18 + 1.125 * j)
        y = -9.14 - 1.37 * j
        ang = -d * 0.884
        # add folds to both sleeves and crossed feet
        for k in S:
            h = 0.28 + 0.12 * ((i + k) % 3)
            for n in range(6):
                v = n / 7
                X = k * (0.34 - 0.185 * v)
                Y = -0.103 - 0.207 * v
                Z = 0.62 * (1 - v) + (h + 0.162) * v
                path(
                    [
                        (X + 0.109 * cos(t), Y - 0.101 * k * cos(t), Z + 0.142 * sin(t))
                        for t in np.linspace(0, tau, 19)
                    ],
                    0.01,
                    white,
                )
            for n in range(5):
                path(
                    [
                        (
                            k * (0.118 + 0.22 * t),
                            -0.21 - 0.143 * t,
                            0.94 - 0.06 * n - 0.24 * t + 0.082 * t * t,
                        )
                        for t in np.linspace(0, 1, 12)
                    ],
                    0.012,
                    limestone,
                )
            for n in range(5):
                ball(k * (0.144 + 0.02 * n), -0.426, 0.239 - 0.018 * n, 0.027, 0.052, 0.024, limestone)
            if i in (0, 2, 3, 4):
                for n in range(5):
                    path(
                        [
                            (k * 0.098, -0.304, 1.27 + n * 0.012),
                            (k * 0.218, -0.327, 1.25 + n * 0.026),
                            (k * (0.334 + n * 0.008), -0.311, 1.21 + n * 0.046),
                        ],
                        0.004,
                        copper,
                    )
            if i == 2:
                ball(k * 0.088, -0.308, 1.28, 0.089, 0.058, 0.075, copper, 0, True)
                for n in range(3):
                    path(
                        [
                            (0, -0.24, 1.488 + n * 0.033),
                            (k * 0.061, -0.227 + n * 0.013, 1.478 + n * 0.033),
                            (k * 0.127, -0.169 + n * 0.015, 1.492 + n * 0.033),
                        ],
                        0.009,
                        eye,
                    )
            if i == 4:
                for n in range(7):
                    tube(
                        (k * 0.107, -0.095 + n * 0.035, 1.5),
                        (k * 0.243, 0.08 + n * 0.045, 1.728 - 0.055 * n),
                        0.049,
                        copper,
                        9,
                        0.003,
                    )
                for n in range(6):
                    path(
                        [
                            (k * n * 0.02, -0.309, 1.2),
                            (k * n * 0.02, -0.34, 1.1),
                            (k * (n * 0.03 + 0.01), -0.29, 1.005),
                        ],
                        0.013,
                        copper,
                    )
            if i == 6:
                ball(k * 0.076, -0.48, 1.324, 0.043, 0.027, 0.032, copper, 0, True)
                ball(k * 0.076, -0.503, 1.33, 0.023, 0.01, 0.018, eye)
            if i == 8:
                ball(k * 0.093, -0.192, 1.37, 0.094, 0.052, 0.076, copper, 0, True)
            if i == 10:
                ball(k * 0.19, -0.003, 1.353, 0.072, 0.095, 0.144, copper)
        inst(flush("衣褶与细部 · " + animals[i], True), x, y, 1.68, 1, ang)
site(3)
for d in S:
    for j in range(15):
        a = j * pi / 7.5
        X = d * 5.34 + 0.72 * cos(a)
        Z = 4.69 + 1.66 * sin(a)
        ball(X, 3.76, Z, 0.13, 0.087, 0.15, white)
    for j in range(8):
        x = d * (4.94 + 0.46 * sin(j * 1.02))
        curl(x, 3.74, 6.11 - j * 0.422, 0.46, d)
        for m in S:
            ball(x + m * 0.16, 3.72, 6.11 - j * 0.422, 0.086, 0.083, 0.149, white)
    for j in range(11):
        a = j * pi / 10
        ball(d * 5.34 + 0.76 * cos(a), 3.72, 7.27 + 0.38 * sin(a), 0.106, 0.11, 0.13, white)
flush("石龛 · 缠枝纹")
