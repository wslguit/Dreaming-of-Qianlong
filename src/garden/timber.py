def lantern(x, y, z, radius=0.26):
    R = radius
    lathe(
        x,
        y,
        z,
        [
            (-1.08 * R, 0.31 * R),
            (-0.94 * R, 0.67 * R),
            (-0.69 * R, 0.91 * R),
            (0, R),
            (0.69 * R, 0.91 * R),
            (0.94 * R, 0.67 * R),
            (1.08 * R, 0.31 * R),
        ],
        silk,
        24,
    )
    for j in S:
        for t, d, c in [(1, 0.59, bronze), (0.92, 0.71, gold), (1.13, 0.36, gold)]:
            tube((x, y, z + j * R * t - 0.019), (x, y, z + j * R * t + 0.019), R * d, c, 20)
    for sign in S:
        for j in range(2):
            rad = R * (0.868 - j * 0.018)
            t = sign * (0.75 + j * 0.036) * R
            lathe(x, y, z, [(t - 0.002, rad), (t + 0.002, rad)], gold, 32)
    for m in range(16):
        u = cos(tau * m / 16)
        v = sin(tau * m / 16)
        path(
            [
                (x + u * R * q, y + v * R * q, z + R * w)
                for q, w in [(0.7, -0.93), (0.92, -0.68), (1.01, 0), (0.92, 0.68), (0.7, 0.93)]
            ],
            0.0038,
            red,
            4,
        )
    tube((x, y, z - 1.1 * R), (x, y, z + 2.42 * R), 0.015, bronze)
    ball(x, y, z - 1.34 * R, 0.045, 0.045, 0.055, gold)
    for j in range(24):
        th = j * tau / 24
        tube(
            (x + 0.021 * cos(th), y + 0.021 * sin(th), z - 1.42 * R),
            (x + 0.048 * cos(th), y + 0.048 * sin(th), z - R * (2.351 + 0.06 * sin(j * 4))),
            0.0057,
            red,
            4,
        )
    tube((x, y, z - 1.42 * R), (x, y, z - 1.6 * R), 0.032, gold, 10, 0.03)
    for j in range(24):
        a = j * tau / 24
        b = (j + 1) * tau / 24
        for k in S:

            def ribbon(t, v):
                return x + 0.863 * R * cos(t), y + 0.863 * R * sin(t), z + k * R * (0.776 + v)

            tube(ribbon(a, -0.036), ribbon(b, 0.05), 0.003, gold, 4)
            tube(ribbon(a, 0.05), ribbon(b, -0.036), 0.003, gold, 4)


def railing(x, y, z, length, axis=0, stone=False):
    def P(u, w, v=0):
        return (x + v, y + u, z + w) if axis else (x + u, y + v, z + w)

    def B(u, w, l, h, d, a):
        box(*P(u, w), d if axis else l, l if axis else d, h, a)

    a = limestone if stone else red
    b = limestone if stone else chest
    n = ceil(length / 1.55)
    wid = length / n
    for j in range(n + 1):
        u = -length / 2 + j * wid
        B(u, 0.445, 0.135, 0.89, 0.135, a)
        B(u, 0.8, 0.161, 0.064, 0.161, b)
        lathe(*P(u, 0.88), [(-0.04, 0.08), (0.025, 0.103), (0.127, 0.056), (0.161, 0.006)], b, 9)
        if j == n:
            continue
        for k in range(1, 6):
            B(u + k * wid / 6, 0.43, 0.043, 0.43, 0.047, a)
        for dh in [0.17, 0.29, 0.62, 0.744]:
            B(u + wid / 2, dh, wid, 0.065, 0.092, b if dh > 0.7 else a)


def bracket(P, u):
    for level in range(3):
        h = 2.99 + 0.18 * level
        v = 0.14 + level * 0.179
        B = 0.57 + level * 0.35

        def bar(x, y, z, w, d, h, a):
            beam(P(x - w / 2, y, z), P(x + w / 2, y, z), d, h, a)

        bar(u, v * 0.5, h, 0.178, v + 0.37, 0.125, blue if level != 1 else jade)
        bar(u, v, h + 0.018, B, 0.166, 0.106, jade if level != 1 else blue)
        for k in S:
            bar(u + k * (B * 0.5 - 0.06), v, h + 0.102, 0.192, 0.188, 0.087, red)
            bar(u + k * (B * 0.5 - 0.06), v, h + 0.051, 0.119, 0.164, 0.029, gold)
            beam(P(u + k * 0.095, v, h - 0.035), P(u + k * B * 0.46, v, h + 0.045), 0.146, 0.084, blue)
        bar(u, v + 0.14, h, 0.12, 0.027, 0.071, gold)


def body(l, d, opened, up, detail):
    box(0, 0, 0.105, l + 1.48, d + 1.48, 0.21, chest if up else edge)
    if up:
        for j in S:
            railing(0, j * (d / 2 + 0.61), 0.215, l + 1.28)
            railing(j * (l / 2 + 0.61), 0, 0.215, d + 1.28, 1)
    box(0, 0, 3.485, l + 1.31, d + 1.31, 0.19, chest)
    if not opened:
        box(0, 0, 1.87, l - 1.52, d - 1.52, 3.29, chest)
    for ax in range(2):
        L, D = (d, l) if ax else (l, d)
        n = max(2, round(L / 2.86))
        w = L / n
        for sign in S:

            def P(u, v, h):
                return (sign * (D / 2 + v), u, h) if ax else (u, sign * (D / 2 + v), h)

            def B(u, y, z, l, d, h, a):
                box(*P(u, y, z), d if ax else l, l if ax else d, h, a)

            for h, v, d, H, a in [
                (2.77, 0, 0.29, 0.18, red),
                (2.937, 0, 0.32, 0.18, blue),
                (2.824, 0, 0.344, 0.027, gold),
                (3.53, 0.54, 0.18, 0.13, jade),
                (3.63, 0.63, 0.19, 0.057, gold),
            ]:
                B(0, v, h, L + d + max(0, v * 2), d, H, a)
            for i in range(n + 1):
                u = L * (i / n - 0.5)
                if ax == 0 or 0 < i < n:
                    lathe(
                        *P(u, 0, 0),
                        [
                            (0.185, 0.251),
                            (0.29, 0.251),
                            (0.317, 0.212),
                            (0.364, 0.25),
                            (0.418, 0.217),
                            (0.49, 0.187),
                        ],
                        limestone,
                        16,
                    )
                    lathe(
                        *P(u, 0, 0),
                        [(0.45, 0.174), (0.51, 0.181), (2.59, 0.16), (2.82, 0.198)],
                        red,
                        24,
                    )
                    for z, t, a in [
                        (0.5, 0.046, bronze),
                        (2.55, 0.037, gold),
                        (2.618, 0.086, jade),
                        (2.691, 0.033, gold),
                    ]:
                        tube(P(u, 0, z), P(u, 0, z + t), 0.183, a, 16)
                    B(u, 0, 2.84, 0.415, 0.432, 0.17, red)
                bracket(P, u)
                if i == n:
                    continue
                u += w / 2
                bracket(P, u)
                if not ax and sign < 0 and (opened or i % 2 == 0):
                    lantern(*P(u, 0.43, 2.238), 0.247)
                for j in S:
                    beam(
                        P(u + j * (w / 2 - 0.114), 0, 2.33),
                        P(u + j * (w / 2 - 0.57), 0, 2.74),
                        0.104,
                        0.088,
                        red,
                    )
                    beam(
                        P(u + j * (w / 2 - 0.114), 0, 2.42),
                        P(u + j * (w / 2 - 0.57), 0, 2.806),
                        0.122,
                        0.031,
                        gold,
                    )
                    B(u + j * w * 0.26, 0.177, 2.935, w * 0.286, 0.012, 0.025, gold)
                    for k in range(3):
                        beam(
                            P(u + j * (0.08 + k * 0.075), 0.173, 2.998),
                            P(u + j * (0.18 + k * 0.075), 0.173, 2.863),
                            0.016,
                            0.019,
                            jade,
                        )
                if opened and not ax and sign < 0 and detail:
                    # gilt fret and leaf motifs, painted faces of the tie beams
                    for j in S:
                        for dh in (0.867, 0.997):
                            B(u + j * w * 0.248, 0.172, 2 + dh, w * 0.448, 0.015, 0.009, gold)
                        for dx in (w * 0.095, w * 0.414):
                            for k in S:
                                beam(
                                    P(u + j * dx, 0.177, 2.942 + k * 0.053),
                                    P(u + j * (dx + 0.081), 0.177, 2.94),
                                    0.014,
                                    0.011,
                                    gold,
                                )
                        for k in range(5):
                            dx = w * 0.215 + 0.082 * k
                            beam(
                                P(u + j * dx, 0.178, 2.908),
                                P(u + j * (dx - 0.044), 0.178, 2.965),
                                0.013,
                                0.018,
                                jade,
                            )
                            beam(
                                P(u + j * dx, 0.178, 2.908),
                                P(u + j * (dx + 0.044), 0.178, 2.965),
                                0.013,
                                0.018,
                                jade,
                            )
                        for m in S:
                            beam(
                                P(u + j * 0.091, 0.177, 2.933),
                                P(u, 0.177, 2.93 + m * 0.055),
                                0.015,
                                0.013,
                                gold,
                            )
                        for mh in (2.637, 2.595, 2.564):
                            tube(
                                P(u + j * w / 2, 0, mh),
                                P(u + j * w / 2, 0, mh + 0.009),
                                0.185,
                                gold,
                                24,
                            )
                if opened:
                    continue
                W = w - 0.19
                if i == 0 or i == n - 1:
                    W -= 0.64
                    u += 0.32 if not i else -0.32
                B(u, -0.731, 1.625, W, 0.069, 2.06, paper)
                for z, h, a in [
                    (0.565, 0.69, red),
                    (0.93, 0.093, chest),
                    (2.405, 0.094, red),
                    (2.58, 0.042, gold),
                    (1.024, 0.055, red),
                ]:
                    B(u, -0.67, z, W + 0.059, 0.096, h, a)
                npan = max(2, round(W / 0.52))
                for j in range(npan + 1):
                    B(u - W * 0.5 + W * j / npan, -0.643, 1.43, 0.065, 0.12, 2.41, red)
                    if j == npan:
                        continue
                    center = u - W / 2 + W * (j + 0.5) / npan
                    B(center, -0.613, 0.596, W / npan - 0.121, 0.043, 0.422, chest)
                    B(center, -0.583, 0.596, W / npan - 0.16, 0.036, 0.356, red)
                    for k in range(-1, 2):
                        B(center + k * W / npan * 0.24, -0.66, 1.717, 0.021, 0.056, 1.36, chest)
                    if detail:
                        for h in [1.264, 2.11]:
                            for ii in S:
                                beam(
                                    P(center + ii * W / npan * 0.42, -0.621, h),
                                    P(center, -0.621, h + 0.188),
                                    0.022,
                                    0.024,
                                    red,
                                )
                                beam(
                                    P(center + ii * W / npan * 0.42, -0.621, h),
                                    P(center, -0.621, h - 0.188),
                                    0.022,
                                    0.024,
                                    red,
                                )
                for k in range(1, 8):
                    B(u, -0.656, 1.03 + 0.17 * k, W, 0.046, 0.021, chest)
                if up and not ax and sign < 0 and i == n // 2 and n % 2:
                    B(0, 0.53, 2.95, 1.64, 0.131, 0.68, gold)
                    B(0, 0.606, 2.95, 1.568, 0.062, 0.616, blue)


templates = {}


def instance(key, job, x, y, z, name):
    if key not in templates:
        job()
        templates[key] = flush(name, True)
    return place(templates[key], (x, y, z))


def foot(l, d, z):
    for i in range(ceil((z + 0.4) / 0.34)):
        h = z - 0.26 - 0.34 * i
        box(0, 0, h, l + 2.15, d + 2.15, 0.349, gray)
        for ax in range(2):
            L, D = (d, l) if ax else (l, d)
            n = ceil(L + 2.2)
            for j in range(n + 1):
                a = max(-0.5, (j - 0.51 * (i % 2)) / n - 0.5) * (L + 2.19)
                c = min(0.5, (j + 1 - 0.51 * (i % 2)) / n - 0.5) * (L + 2.19)
                if c - a < 0.03:
                    continue
                for k in S:
                    v = k * (D * 0.5 + 1.067)
                    if ax:
                        box(v, (a + c) / 2, h, 0.069, c - a - 0.014, 0.322, edge)
                    else:
                        box((a + c) / 2, v, h, c - a - 0.014, 0.069, 0.322, edge)
    box(0, 0, z - 0.085, l + 2.45, d + 2.45, 0.186, limestone)
    box(0, 0, z - 0.217, l + 2.29, d + 2.29, 0.097, gray)


def hall(x, y, z, l, d, f=1, a=green, opened=False, detail=True):
    instance(("base", l, d, z), lambda: foot(l, d, z), x, y, 0, "须弥石台")
    for k in range(f):
        h = z + k * 4.37
        instance(
            ("body", l, d, opened, k > 0, detail),
            lambda: body(l, d, opened, k > 0, detail),
            x,
            y,
            h,
            "朱柱 · 雀替 · 隔扇",
        )
        top = k == f - 1
        clay = a if top else green
        instance(
            ("roof", l, d, clay, top, detail),
            lambda: roof(l / 2 + 1.84, d / 2 + 1.84, clay, not top, detail),
            x,
            y,
            h + 3.946,
            "重檐 · 筒瓦与脊饰",
        )
