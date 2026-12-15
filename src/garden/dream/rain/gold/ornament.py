exec(compile((root / "profile.py").read_text("utf8"), "profile.py", "exec"), globals())
zoo = coll("85 · 十二时辰 · 瑞兽")
cast = bronze("鎏铜 · 旧蜡暖色", (0.078, 0.031, 0.013), (0.357, 0.156, 0.069), 0.271)
hair = bronze("鬃 · 熏铜", (0.033, 0.011, 0.007), (0.229, 0.092, 0.032), 0.314)
trim = bronze("磨亮 · 金丝", (0.205, 0.077, 0.013), (0.596, 0.336, 0.122), 0.216, 0.88)
earskin = bronze("绯铜 · 内膛", (0.069, 0.019, 0.009), (0.288, 0.085, 0.028), 0.37)
dark = mat("阴刻 · 棕褐", (0.036, 0.012, 0.0048), 0.44, 0.62)
black = mat("乌金 · 瞳", (0.0098, 0.0042, 0.0024), 0.185, 0.51)
iris = mat("虎睛 · 琥珀", (0.225, 0.076, 0.021), 0.261, 0.68)
white = ma["汉白玉"]
stone = ma["青白石 · 风化"]


def robe(i, rootobj):
    w = Work()
    # Gathered mantle, alternating tucked knees and wide sleeves.
    aoff = (i % 3 - 1) * 0.42
    vv = []
    n = 112
    for z, rx, ry in [
        (0.008, 0.415, 0.32),
        (0.065, 0.455, 0.367),
        (0.135, 0.441, 0.355),
        (0.213, 0.433, 0.318),
        (0.349, 0.392, 0.283),
        (0.468, 0.35, 0.248),
        (0.614, 0.287, 0.216),
        (0.768, 0.331, 0.202),
        (0.849, 0.315, 0.183),
        (0.921, 0.273, 0.163),
        (0.96, 0.179, 0.153),
        (1.036, 0.143, 0.137),
    ]:
        for j in range(n):
            t = tau * j / n
            rr = 1 + 0.029 * sin(17 * t + 5 * z + i) + 0.017 * sin(21 * t - 4 * z + 2 * i)
            vv.append((rx * rr * cos(t), ry * rr * sin(t), z + 0.018 * cos(3 * t + z * 3 + i)))
    w.rings(vv, n, white)
    for side in (-1, 1):
        h = 0.25 + 0.057 * ((i + side) % 3)
        w.ball((side * 0.227, -0.184, 0.21), (0.217, 0.247, 0.162), white, 32)
        w.ball((side * 0.179, -0.279, 0.124), (0.231, 0.181, 0.092), white, 28)
        for k in range(3):
            w.tube(
                [
                    (
                        side * (0.18 + 0.22 * cos(t)),
                        -0.27 - 0.178 * sin(t),
                        0.093 + 0.030 * k + 0.041 * sin(t),
                    )
                    for t in np.linspace(0, pi, 23)
                ],
                0.012,
                white,
            )
        arm1 = Vector((side * 0.21, 0, 0.809))
        arm2 = Vector((side * 0.344, -0.128, 0.548))
        arm3 = Vector((side * 0.147, -0.31, h + 0.136))
        w.ball(arm1, (0.151, 0.134, 0.147), white, 24)
        w.ball(arm2, (0.148, 0.13, 0.162), white, 24)
        w.tube(
            [arm1, arm1.lerp(arm2, 0.36), arm2, arm2.lerp(arm3, 0.8), arm3],
            [0.134, 0.146, 0.142, 0.14, 0.116],
            white,
            32,
        )
        for j in range(6):
            a = 0.13 * j + 0.14
            u = arm2.lerp(arm3, a)
            w.tube([u, u.lerp(arm3, 0.075)], [0.146 - 0.019 * a, 0.154 - 0.018 * a], white, 24)
        hand = arm3 + Vector((-side * 0.055, -0.042, 0.008))
        w.ball(hand, (0.097, 0.068, 0.056), white, 24)
        for j in range(4):
            y = hand.y - 0.047 - 0.006 * j
            z = hand.z + 0.029 - 0.019 * j
            w.plume(
                [
                    (side * 0.124, y, z),
                    (side * 0.079, y - 0.02, z),
                    (side * 0.047, y - 0.034, z - 0.009),
                    (side * 0.031, y - 0.028, z - 0.014),
                ],
                0.005,
                white,
                end=0.009,
            )
        w.plume(
            [
                (side * 0.103, hand.y - 0.011, hand.z + 0.041),
                (side * 0.082, hand.y - 0.055, hand.z + 0.056),
                (side * 0.051, hand.y - 0.067, hand.z + 0.027),
                (side * 0.048, hand.y - 0.071, hand.z + 0.015),
            ],
            0.011,
            white,
            end=0.012,
        )
        for offset in [0, 0.037, 0.053]:
            w.plume(
                [
                    (side * (0.137 + offset), -0.047, 1.008),
                    (side * (0.21 + offset), -0.149, 0.876),
                    (-side * 0.067, -0.263, 0.818),
                    (-side * 0.217, -0.194, 0.571 + offset),
                ],
                0.01,
                white,
                end=0.012,
            )
    for h, wid, m in [
        (0.953, 0.174, stone),
        (0.995, 0.182, white),
        (1.009, 0.176, white),
        (1.028, 0.169, cast),
        (1.049, 0.158, trim),
    ]:
        w.hoop((0, 0.015, h), wid, 0.015, m, 0.017)
    for k in range(20):
        t = k * tau / 20
        w.ball(
            (0.168 * cos(t), 0.015 + 0.168 * sin(t), 1.021 + 0.017 * cos(2 * t)),
            (0.009, 0.009, 0.009),
            trim,
            10,
        )
    w.finish(names[i] + " · 衮服石身", rootobj)


def leafear(w, d, base, tip, width, fold, kind=0):
    a = Vector((d * base[0], base[1], base[2]))
    b1 = Vector((d * tip[0], tip[1], tip[2]))
    long = (b1 - a).normalized()
    normal = Vector((d * 0.27, -1, 0.16))
    side = long.cross(normal).normalized()
    normal = side.cross(long).normalized()
    vv = []
    n = 28
    for t in np.linspace(0, 1, 26):
        mid = a.lerp(b1, t) + normal * (fold * sin(pi * t))
        rad = (
            width
            * (sin(pi * (0.09 + t * 0.909)) ** (0.52 if kind == 0 else 0.72))
            * (1.16 - t * 0.40 if kind else 1)
        )
        for j in range(n):
            ang = j * tau / n
            vv.append(
                mid
                + side * (rad * cos(ang))
                + normal * (rad * (0.355 * sin(ang) + 0.48 * abs(cos(ang)) ** 2))
            )
    w.rings(vv, n, cast, True, True)
    # Raised pinna and fluted inner folds.
    for sign in [-1, 1]:
        pts = []
        shaft = []
        for t in np.linspace(0.135, 0.955, 24):
            mid = a.lerp(b1, t) + normal * fold * sin(pi * t)
            rad = (
                width
                * sin(pi * (0.09 + t * 0.909)) ** (0.52 if kind == 0 else 0.72)
                * (1.16 - t * 0.40 if kind else 1)
            )
            pts.append(mid + side * (sign * 0.855 * rad) + normal * (0.535 * rad))
            shaft.append(mid + side * (sign * 0.395 * rad) + normal * (0.396 * rad))
        w.tube(pts, [0.010 * (1 - u * 0.91) for u in np.linspace(0, 1, 24)], trim if kind else cast)
        w.tube(shaft, [0.013 * (1 - u * 0.95) for u in np.linspace(0, 1, 24)], earskin, 9)


def curled(w, p, q, h, turn, m, wd):
    pts = []
    ts = np.linspace(0, 1, 38)
    for t in ts:
        a = t * turn
        pts.append(
            Vector(p) + Vector(q) * (cos(a) * (1 - 0.82 * t)) + Vector(h) * (sin(a) * (1 - 0.82 * t))
        )
    w.tube(pts, [wd * (1 - t * 0.94) for t in ts], m, 10)
