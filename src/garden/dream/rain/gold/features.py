def detail(i, g, tree):
    w = Work()
    B, H, D, M, _, _, _ = casting.morph[i]
    X, Y, Z, alpha = casting.eyeinfo(i)
    rng = random.Random(998 + i)

    def front(x, z, offset=0):
        p, n, _, _ = tree.ray_cast(Vector((x, -0.78, z)), Vector((0, 1, 0)))
        if p is not None:
            return p + n * offset

    def flank(d, y, z, offset=0):
        p, n, _, _ = tree.ray_cast(Vector((d * 0.57, y, z)), Vector((-d, 0, 0)))
        if p is not None:
            return p + n * offset

    def ridge(pts, r, m, thin=0.2, n=7):
        ps = []
        width = []
        for j, p in enumerate(pts):
            if p is None:
                continue
            if ps and (p - ps[-1]).length > 0.047:
                if len(ps) > 2:
                    w.tube(ps, width, m, n)
                ps = []
                width = []
            ps.append(p)
            width.append(
                r * (thin + (1 - thin) * sin(pi * (0.025 + 0.95 * j / (len(pts) - 1))) ** 0.72)
            )
        if len(ps) > 2:
            w.tube(ps, width, m, n)

    def drop(x, y, rad):
        p, n, _, _ = tree.ray_cast(Vector((x, y, 1.96)), Vector((0, 0, -1)))
        if p and n.z > 0.33 and p.z > 1.23:
            w.ball(p + n * (0.16 * rad), (rad, rad, 0.75 * rad), ma["新雨 · 凝露"], 10)

    def horn(ps, width, base=cast, flute=9):
        w.plume(ps, width, base, 24, 0.90, 0.0009, flute)
        a, b1, c, d = map(Vector, ps)

        def point(t):
            return a * (1 - t) ** 3 + b1 * (3 * t * (1 - t) ** 2) + c * (3 * t * t * (1 - t)) + d * t**3

        for j in range(15):
            u = 0.085 + j * 0.038
            if i == 4 and j > 4:
                break
            r = width * (1 - u) ** 0.72 * (1 + 0.18 * sin(pi * u))
            w.tube(
                [point(t) for t in (u - 0.006, u + 0.001, u + 0.013)],
                [r * 0.99, r * 1.085, r * 0.992],
                trim if j in (1, 3) else base,
                20,
                0.91,
            )

    for j in range(247):
        drop(rng.uniform(-B, B), rng.uniform(-D, 0.11), rng.uniform(0.0011, 0.0041))
    for d in [-1, 1]:
        a = radians(alpha)
        side = Vector((d * cos(a), sin(a), 0))
        out = Vector((d * sin(a), -cos(a), 0))
        up = Vector((0, 0, 1))
        origin = Vector((d * X, Y, Z))
        sz = [0.038, 0.039, 0.046, 0.039, 0.044, 0.034, 0.039, 0.037, 0.036, 0.031, 0.04, 0.034][i]
        fr = [side, out, up]
        w.ball(origin - out * 0.005, (sz * 1.08, 0.031, sz * 0.897), hair, 28, fr)
        w.ball(origin + out * 0.014, (sz * 0.74, 0.014, sz * 0.70), iris, 24, fr)
        w.ball(
            origin + out * 0.023, (sz * (0.214 if i == 5 else 0.476), 0.0085, sz * 0.53), black, 24, fr
        )
        for sign in [-1, 1]:
            ps = []
            rs = []
            for t in np.linspace(0, pi, 35):
                pos = (
                    origin
                    + side * (cos(t) * sz * 1.36)
                    + up
                    * (
                        (
                            sign * (0.81 if i in (0, 3) else 0.68) * sin(t)
                            + (0.042 if i in (0, 3, 8) else 0.29 if i == 5 else 0.193) * cos(t)
                        )
                        * sz
                    )
                    + out * (0.022 * sin(t) - 0.004)
                )
                ps.append(pos)
                rs.append(0.005 + sin(t) * (0.009 if sign == 1 else 0.004))
            w.tube(ps, rs, cast, 14)
            w.tube(
                [p + out * 0.009 + up * sign * 0.002 for p in ps],
                [x * 0.28 for x in rs],
                trim if sign == 1 else hair,
                8,
            )
        if i in (2, 4, 10):
            for j in range(3):
                p = [
                    (d * x, y, z + j * 0.012)
                    for x, y, z in [
                        (X * 0.55, Y - 0.035, Z + 0.031),
                        (X * 0.94, Y - 0.06, Z + 0.048),
                        (B * 0.95, -0.194, Z + 0.054),
                        (B * 1.13, -0.095, Z + 0.124 - j * 0.017),
                    ]
                ]
                w.plume(p, 0.013 - j * 0.002, trim if j == 1 else cast, 12, 0.9, 0.0007)
        # Radiating, individually tapered chasing. Trace the casting to avoid floating wire lines.
        for j in range(32):
            z = 1.166 + 0.0115 * j
            rngphase = rng.random()
            y = -0.15 + 0.032 * cos(j * 0.148) + rngphase * 0.026
            path = [
                flank(d, y + t * 0.198, z + 0.069 * t + 0.012 * sin(t * 5 + j * 0.2), -0.00072)
                for t in np.linspace(0, 1, 16)
            ]
            ridge(path, 0.0027 if i != 5 else 0.0013, hair if j % 6 == 1 else cast)
        if i in (2, 4, 5):
            for j in range(6):
                for k in range(6):
                    zz = 1.213 + 0.045 * j
                    yy = -0.129 + 0.046 * k + (j % 2) * 0.022
                    if j > 3 and k < 2:
                        continue
                    ridge(
                        [
                            flank(d, yy + 0.025 * cos(t), zz + 0.022 * sin(t), 0)
                            for t in np.linspace(-pi * 0.56, pi * 0.56, 14)
                        ],
                        0.0028,
                        trim if (j + k) % 5 == 0 else cast,
                    )
        if i in [0, 2, 3, 10]:
            for row in range(3):
                for column in range(4):
                    p = front(d * M * (0.345 + 0.126 * column), 1.28 + row * 0.012 - 0.004 * column)
                    if p:
                        w.ball(p, (0.003, 0.0025, 0.003), hair, 10)
            for j in range(4):
                p = front(d * M * 0.60, 1.271 + 0.012 * j)
                if p:
                    w.plume(
                        [
                            p,
                            p + Vector((d * 0.07, -0.042, 0.011)),
                            p + Vector((d * 0.125, 0.033, 0.014 * (j - 1))),
                            p + Vector((d * 0.188, 0.118, 0.041 * (j - 1))),
                        ],
                        0.0026,
                        trim if j == 3 else cast,
                        8,
                    )
        if i in (0, 2, 8):
            cx, cz, rad = [(0.177, 1.525, 0.092), (0.199, 1.525, 0.081), (0.205, 1.373, 0.089)][
                [0, 2, 8].index(i)
            ]
            mid = Vector((d * cx, 0.017, cz))
            t1 = Vector((d * 0.87, 0.5, 0))
            t2 = Vector((d * 0.5, -0.87, 0))
            w.ball(mid, (rad, 0.047, rad * 1.09), cast, 30, [t1, t2, up])
            w.ball(mid + t2 * 0.023, (rad * 0.78, 0.027, rad * 0.817), earskin, 26, [t1, t2, up])
            for q, th in [(0.882, 0.012), (0.697, 0.005)]:
                w.tube(
                    [
                        mid + t1 * rad * q * cos(t) + up * rad * q * 1.08 * sin(t) + t2 * 0.029
                        for t in np.linspace(0, tau, 46)
                    ],
                    th,
                    cast if q > 0.8 else trim,
                    12,
                )
            curled(w, mid + t2 * 0.047, t1 * rad * 0.539, up * rad * 0.58, 5.78, cast, 0.012)
        if i == 1:
            horn(
                [
                    (d * 0.145, 0.004, 1.514),
                    (d * 0.266, -0.025, 1.601),
                    (d * 0.442, 0.014, 1.562),
                    (d * 0.48, 0.162, 1.782),
                ],
                0.087,
            )
            leafear(w, d, (0.193, -0.003, 1.42), (0.468, 0.086, 1.399), 0.082, -0.043, 1)
            for k in range(5):
                w.plume(
                    [
                        (d * 0.007, -0.197, 1.53 + k * 0.012),
                        (d * 0.073, -0.16, 1.52 + k * 0.019),
                        (d * 0.093, -0.185, 1.56 + k * 0.016),
                        (d * 0.194, -0.037, 1.619),
                    ],
                    0.014,
                    cast,
                )
        if i == 2:
            for j in range(4):
                ridge(
                    [
                        front(
                            d * (0.006 + 0.124 * u),
                            1.493 + 0.032 * j + 0.052 * u + 0.012 * sin(u * 6),
                            0,
                        )
                        for u in np.linspace(0, 1, 28)
                    ],
                    0.007,
                    hair,
                )
            for j in range(4):
                ridge(
                    [
                        flank(d, -0.187 + 0.26 * u, 1.335 + 0.054 * j - 0.102 * sin(u * 2), 0.001)
                        for u in np.linspace(0, 1, 30)
                    ],
                    0.009,
                    hair,
                )
            for j in range(5):
                z = 1.18 + 0.041 * j
                w.plume(
                    [
                        (d * 0.184, -0.072, z + 0.039),
                        (d * 0.247, -0.149, z + 0.053),
                        (d * 0.307, -0.047, z + 0.027),
                        (d * (0.261 + j * 0.018), 0.012, z - 0.067),
                    ],
                    0.041,
                    cast,
                    14,
                    0.72,
                    0.0006,
                    5,
                )
            w.plume(
                [
                    (d * 0.099, -D + 0.018, 1.276),
                    (d * 0.116, -D - 0.012, 1.238),
                    (d * 0.108, -D + 0.001, 1.194),
                    (d * 0.088, -D + 0.014, 1.155),
                ],
                0.019,
                trim,
                14,
            )
        if i == 3:
            leafear(w, d, (0.066, 0.015, 1.475), (0.237, 0.121, 1.976 if d < 0 else 1.928), 0.097, 0.07)
        if i == 4:
            horn(
                [
                    (d * 0.112, 0.005, 1.533),
                    (d * 0.172, 0.019, 1.66),
                    (d * 0.245, 0.263, 1.766),
                    (d * 0.31, 0.302, 1.901),
                ],
                0.071,
                cast,
            )
            for k in range(2):
                w.plume(
                    [
                        (d * (0.135 + 0.067 * k), 0.029 + 0.094 * k, 1.575 + 0.112 * k),
                        (d * 0.222, 0.068, 1.66 + 0.106 * k),
                        (d * 0.227, 0.015, 1.711 + 0.113 * k),
                        (d * (0.284 + 0.052 * k), -0.007, 1.738 + 0.096 * k),
                    ],
                    0.034,
                    cast,
                    18,
                    1,
                    0.0009,
                    6,
                )
            leafear(w, d, (0.138, 0.048, 1.444), (0.322, 0.215, 1.611), 0.06, 0.047, 1)
            for j in range(8):
                z = 1.137 + 0.042 * j
                t = j / 8
                w.plume(
                    [
                        (d * 0.159, -0.046, z + 0.054),
                        (d * (0.302 + 0.023 * t), -0.064, z + 0.111),
                        (d * 0.317, 0.21, z - 0.061),
                        (d * (0.231 + 0.079 * t), 0.284, z + 0.097),
                    ],
                    0.05,
                    hair if j % 2 else cast,
                    14,
                    0.69,
                    0.002,
                    4,
                )
                w.plume(
                    [
                        (d * 0.159, -0.151, z + 0.055),
                        (d * 0.312, -0.063, z + 0.139),
                        (d * 0.313, 0.133, z - 0.021),
                        (d * 0.301, 0.197, z + 0.026),
                    ],
                    0.007,
                    trim,
                )
            for k in range(6):
                w.plume(
                    [
                        (d * (0.018 + 0.017 * k), -0.369, 1.157),
                        (d * (0.087 + 0.033 * k), -0.409, 1.092),
                        (d * (0.049 + 0.023 * k), -0.262, 1.03),
                        (d * (0.087 + 0.037 * k), -0.206, 0.942 + 0.055 * sin(k)),
                    ],
                    0.017,
                    cast,
                    12,
                    0.87,
                    0.001,
                    5,
                )
            ts = np.linspace(0, 1, 62)
            w.tube(
                [
                    (
                        d * (0.102 + 0.304 * t + 0.041 * sin(t * 2 * pi)),
                        -0.396 + 0.353 * t,
                        1.305 + 0.066 * sin(8 * t) + 0.046 * t,
                    )
                    for t in ts
                ],
                [0.012 * (1 - t * 0.955) for t in ts],
                trim,
                14,
            )
            for k in range(3):
                w.plume(
                    [
                        (d * (0.067 + 0.022 * k), -0.415 + 0.018 * k, 1.277),
                        (d * (0.071 + 0.022 * k), -0.429 + 0.018 * k, 1.25),
                        (d * 0.09, -0.405, 1.237),
                        (d * (0.057 + 0.022 * k), -0.407, 1.204 + 0.007 * k),
                    ],
                    0.011,
                    trim,
                )
        if i == 5:
            w.plume(
                [
                    (d * 0.076, -0.335, 1.281),
                    (d * 0.095, -0.364, 1.252),
                    (d * 0.086, -0.356, 1.216),
                    (d * 0.069, -0.327, 1.189),
                ],
                0.012,
                trim,
                14,
            )
            for j in range(6):
                z = 1.08 + j * 0.048
                ridge(
                    [flank(d, -0.16 + 0.26 * t, z + 0.112 * t, 0.001) for t in np.linspace(0, 1, 21)],
                    0.0045,
                    trim,
                )
            for j in range(4):
                ridge(
                    [
                        front(d * (0.028 + u * 0.122), 1.398 + j * 0.021 + 0.037 * sin(pi * u))
                        for u in np.linspace(0, 1, 19)
                    ],
                    0.004,
                    cast,
                )
        if i == 6:
            leafear(w, d, (0.089, 0.041, 1.502), (0.176, 0.134, 1.782), 0.064, 0.041, 1)
            for k in range(16):
                u = k / 16
                z = 1.586 - 0.514 * u
                w.plume(
                    [
                        (d * 0.04, 0.075, z),
                        (d * 0.125, 0.176, z + 0.12),
                        (d * 0.052, 0.243, z + 0.065),
                        (d * 0.153, 0.288, z - 0.059),
                    ],
                    0.027,
                    hair if k % 4 else cast,
                    12,
                    0.719,
                    0.002,
                    5,
                )
            for j in range(6):
                w.plume(
                    [
                        (d * 0.011 * j, 0.079, 1.579),
                        (d * 0.045, -0.018, 1.692),
                        (d * (0.09 + 0.011 * j), -0.116, 1.631),
                        (d * (0.045 + 0.019 * j), -0.207, 1.477 + 0.007 * j),
                    ],
                    0.014,
                    hair if j % 3 else cast,
                    12,
                    0.8,
                )
        if i == 7:
            leafear(w, d, (0.126, 0.022, 1.452), (0.329, -0.09, 1.317), 0.052, 0.021, 1)
            w.ball((d * 0.139, 0.004, 1.544), (0.104, 0.098, 0.093), hair, 34)

            def helix(t):
                t = 5.84 * t
                return Vector(
                    (
                        d * (0.14 + 0.241 * (1 - exp(-0.53 * t))),
                        0.016 + 0.166 * sin(t) - 0.033 * t,
                        1.393 + (0.213 - 0.0187 * t) * cos(t - 0.61),
                    )
                )

            ts = np.linspace(0, 1, 103)
            w.tube(
                [helix(t) for t in ts], [0.083 * (1 - t * 0.91) for t in ts], cast, 20, 0.95, 0.04, 8
            )
            for k in range(25):
                t = k / 29 + 0.056
                w.tube(
                    [helix(t + j) for j in [-0.008, 0, 0.008]],
                    [0.086 * (1 - t * 0.91) * v for v in [0.975, 1.1, 0.978]],
                    trim if k % 5 == 0 else hair,
                    18,
                )
            for k in range(4):
                w.plume(
                    [
                        (d * 0.023 * k, -0.236, 1.161),
                        (d * 0.049, -0.278, 1.106),
                        (d * 0.019 * k, -0.207, 0.99),
                        (d * 0.015 * k, -0.243, 0.917),
                    ],
                    0.019,
                    cast,
                )
        if i == 8:
            for k in range(8):
                w.plume(
                    [
                        (d * 0.012 * k, -0.088, 1.553),
                        (d * 0.026, -0.064, 1.619),
                        (d * 0.073, 0.022, 1.613),
                        (d * (0.06 + 0.008 * k), 0.145, 1.536 - 0.009 * k),
                    ],
                    0.018,
                    cast,
                )
            ridge(
                [
                    front(d * (0.062 + 0.124 * t), 1.349 - 0.039 * sin(t * pi))
                    for t in np.linspace(0, 1, 27)
                ],
                0.0029,
                cast,
            )
        if i == 9:
            w.ball((d * 0.035, -0.193, 1.135), (0.047, 0.066, 0.106), earskin, 24)
            for k in range(9):
                z = 1.42 - k * 0.043
                w.plume(
                    [
                        (d * 0.103, -0.079, z),
                        (d * 0.161, -0.113, z + 0.04),
                        (d * 0.233, 0.082, z + 0.02),
                        (d * 0.163, 0.159, z - 0.168),
                    ],
                    0.036,
                    cast if k % 2 else hair,
                    12,
                    0.639,
                    0.001,
                    5,
                )
            w.plume(
                [
                    (d * 0.072, -0.185, 1.404),
                    (d * 0.056, -0.303, 1.38),
                    (d * 0.043, -0.385, 1.353),
                    (0, -0.435, 1.267),
                ],
                0.023,
                trim,
            )
        if i == 10:
            leafear(w, d, (0.114, 0.035, 1.44), (0.217, 0.002, 1.739), 0.095, 0.03, 1)
        if i == 11:
            leafear(w, d, (0.132, 0.016, 1.425), (0.337, -0.126, 1.645), 0.116, -0.05, 1)
            w.plume(
                [
                    (d * 0.097, -0.35, 1.209),
                    (d * 0.133, -0.404, 1.209),
                    (d * 0.156, -0.423, 1.263),
                    (d * 0.162, -0.409, 1.321),
                ],
                0.022,
                trim,
            )
    if i == 9:
        for k in range(6):
            z = 1.56 + 0.161 * sin(0.42 + 0.53 * k)
            w.plume(
                [
                    (0, -0.095 + 0.047 * k, 1.485),
                    (0, -0.181 + 0.074 * k, 1.59),
                    (0, -0.14 + 0.066 * k, z),
                    (0, -0.10 + 0.075 * k, z + 0.037),
                ],
                0.055,
                earskin,
                14,
                0.75,
                0.004,
                5,
            )
    if i in [0, 2, 3, 10]:
        w.ball((0, -D - 0.02, 1.338), (M * 0.442, 0.032, 0.025), hair, 26)
    if i in [2, 4, 7]:
        ridge([front(0, 1.467 + j * 0.004) for j in range(29)], 0.005, trim)
        for k in range(2):
            ridge(
                [front(0.063 * t, 1.499 + k * 0.034 + 0.031 * t * t) for t in np.linspace(-1, 1, 35)],
                0.006,
                hair,
            )
    if i in (5, 6, 11, 1):
        for t in np.linspace(0.03, 0.15, 6):
            ridge(
                [front(j * 0.078, 1.346 + t + 0.016 * j * j) for j in np.linspace(-1, 1, 31)],
                0.0021,
                cast,
            )
    # Dark socket with narrow bronze edge. Coordinate is shared with the water simulation.
    mouth = Vector((0, -D + 0.022, 1.232))
    w.tube([(0, -D + 0.094, 1.232), mouth], [0.031, 0.028], dark, 36)
    for offset, rad in [(0.004, 0.027), (0.012, 0.025)]:
        w.tube(
            [(rad * cos(t), mouth.y - offset, 1.232 + rad * sin(t)) for t in np.linspace(0, tau, 37)],
            0.0036,
            cast,
            8,
        )
    w.finish(names[i] + " · 錾花与金丝", g)
    return g.matrix_world @ (mouth + Vector((0, -0.01, 0)))
