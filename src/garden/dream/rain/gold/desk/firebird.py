"""A pierced bronze incense burner in the scale of the existing desk. Local origin at tabletop."""


def burner():
    for ob in s.objects:
        if ob.name.startswith(("铜炉", "炉身 · 联珠", "错金", "炉盖")):
            bury(ob)
    rootobj = at("御案 · 缠枝莲双耳熏炉", (1300.054, 1.213, 2.2445))
    copper = bronze("熏炉 · 熟栗铜", (0.030, 0.013, 0.009), (0.382, 0.141, 0.049), 0.255, 0.837)
    gild = bronze("熏炉 · 磨金", (0.227, 0.086, 0.029), (0.779, 0.466, 0.164), 0.237, 0.944)
    void = mat("熏炉 · 积灰", (0.014, 0.007, 0.005), 0.836, 0.09)
    enamel = mat("熏炉 · 孔雀蓝", (0.007, 0.113, 0.113), 0.197, 0.32)
    jade = mat("熏炉 · 松石", (0.029, 0.247, 0.205), 0.207, 0.245)
    carnelian = mat("熏炉 · 珊瑚红", (0.304, 0.029, 0.014), 0.226, 0.193)
    for m in [enamel, jade, carnelian]:
        shader(m).inputs["Coat Weight"].default_value = 0.31
    w = Work()
    # Feet with returned toes and collars. Small pads sit flush against the actual wooden top.
    for j in range(4):
        a = pi / 4 + j * pi / 2

        def foot(r, h):
            return Vector((r * cos(a), r * sin(a), h))

        w.tube(
            [
                foot(r, h)
                for r, h in [
                    (0.145, 0.004),
                    (0.14, 0.009),
                    (0.128, 0.018),
                    (0.135, 0.039),
                    (0.127, 0.056),
                    (0.111, 0.071),
                    (0.103, 0.082),
                ]
            ],
            [0.011, 0.014, 0.012, 0.013, 0.02, 0.024, 0.021],
            copper,
            24,
            0.94,
            0.075,
            8,
        )
        w.ball(foot(0.142, 0.006), (0.015, 0.015, 0.006), gild, 20)
        for d in [-1, 1]:
            mid = Vector((-d * sin(a), d * cos(a), 0))
            w.tube(
                [
                    foot(r, h) + mid * k
                    for r, h, k in [
                        (0.149, 0.012, 0.004),
                        (0.141, 0.021, 0.008),
                        (0.147, 0.04, 0.008),
                        (0.143, 0.055, 0.013),
                        (0.132, 0.064, 0.018),
                    ]
                ],
                0.0016,
                gild,
                9,
            )
        w.ball(foot(0.146, 0.048), (0.006, 0.006, 0.0075), jade, 18)
    profile = [
        (0.047, 0.001),
        (0.047, 0.066),
        (0.049, 0.088),
        (0.056, 0.101),
        (0.061, 0.106),
        (0.064, 0.115),
        (0.072, 0.121),
        (0.087, 0.136),
        (0.096, 0.143),
        (0.104, 0.148),
        (0.112, 0.151),
        (0.132, 0.152),
        (0.158, 0.151),
        (0.169, 0.148),
        (0.181, 0.142),
        (0.184, 0.134),
        (0.191, 0.131),
        (0.199, 0.138),
        (0.201, 0.144),
        (0.203, 0.152),
        (0.213, 0.152),
        (0.217, 0.142),
        (0.216, 0.13),
        (0.175, 0.123),
        (0.146, 0.137),
        (0.106, 0.134),
        (0.067, 0.08),
        (0.067, 0.001),
    ]
    turn(w, profile, copper, 180)
    for rad, h, breadth in [
        (0.099, 0.054, 0.003),
        (0.114, 0.066, 0.0035),
        (0.144, 0.097, 0.0021),
        (0.151, 0.111, 0.0019),
        (0.152, 0.161, 0.0016),
        (0.149, 0.169, 0.0022),
        (0.132, 0.191, 0.0029),
        (0.151, 0.205, 0.0028),
        (0.151, 0.212, 0.0021),
    ]:
        ring(w, rad, h, breadth, gild, 156)
    # Blackened recess under the open cover, with annular ribs following the profile.
    turn(
        w,
        [
            (0.187, 0.0002),
            (0.187, 0.122),
            (0.198, 0.126),
            (0.241, 0.092),
            (0.264, 0.057),
            (0.268, 0.001),
        ],
        void,
        96,
    )
    turn(w, [(0.113, 0.1517), (0.131, 0.1525), (0.158, 0.1517)], enamel, 166)

    def place(a, rad, h):
        return Vector((cos(a) * rad, sin(a) * rad, h))

    for j in range(14):
        a = (j + 0.5) * tau / 14
        # Each scroll ends in three cloisonné petals; bezels stand proud of the enamel.
        for sign in (-1, 1):
            ts = np.linspace(0, 1, 32)
            w.tube(
                [place(a + sign * t * 0.227, 0.1537, 0.135 - 0.0116 * sin(t * tau)) for t in ts],
                [0.00147 - 0.00044 * t for t in ts],
                gild,
                8,
            )
            for petal in range(2):
                ps = []
                for t in np.linspace(0, tau, 34):
                    ps.append(
                        place(
                            a + sign * (0.043 + 0.074 * petal + 0.032 * cos(t) + 0.011 * sin(t)),
                            0.15375,
                            0.1425 + 0.0077 * sin(t) - 0.003 * petal,
                        )
                    )
                w.tube(ps, 0.00091, gild, 7)
                w.ball(
                    place(a + sign * (0.043 + 0.074 * petal), 0.15335, 0.1425 - 0.003 * petal),
                    (0.0049, 0.0031, 0.0065),
                    jade,
                    14,
                    [Vector((-sin(a), cos(a), 0)), Vector((cos(a), sin(a), 0)), Vector((0, 0, 1))],
                )
        w.ball(place(a, 0.1539, 0.136), (0.0049, 0.0049, 0.0058), gild, 16)
        w.ball(place(a, 0.1564, 0.136), (0.0031, 0.0031, 0.0044), carnelian if j % 2 == 0 else jade, 16)
        w.tube(
            [
                place(a + 0.018 * sin(t * 2), 0.1537, 0.121 + 0.0058 * cos(t))
                for t in np.linspace(0, tau, 31)
            ],
            0.00086,
            gild,
            8,
        )
    for j in range(42):
        a = j * tau / 42
        for sign in [-1, 1]:
            ps = []
            for t in np.linspace(0, 1, 16):
                z = 0.068 + 0.028 * t
                ps.append(
                    place(
                        a + sign * 0.07 * (1 - t) ** 0.54, 0.1185 + 0.026 * t + 0.002 * sin(pi * t), z
                    )
                )
            w.tube(ps, 0.00105, gild, 7)
        w.ball(place(a, 0.147, 0.1745), (0.0024, 0.0024, 0.0024), gild, 10)
    # Folded side handles with carved attachments and suspended rings.
    for d in [-1, 1]:
        for h, rad in [(0.142, 0.148), (0.186, 0.131)]:
            w.ball((d * rad, 0, h), (0.019, 0.026, 0.02), copper, 30)
            for k in range(3):
                w.tube(
                    [
                        (
                            d * (rad + 0.007 * k),
                            0.024 * cos(v) * (1 - 0.13 * k),
                            h + 0.019 * sin(v) * (1 - 0.13 * k),
                        )
                        for v in np.linspace(0, tau, 37)
                    ],
                    0.00157,
                    gild,
                    9,
                )
        ps = [
            (d * x, y, z)
            for x, y, z in [
                (0.129, 0, 0.181),
                (0.144, 0, 0.197),
                (0.162, 0, 0.218),
                (0.179, 0, 0.226),
                (0.196, 0, 0.224),
                (0.205, 0, 0.21),
                (0.204, 0, 0.191),
                (0.195, 0, 0.173),
                (0.176, 0, 0.156),
                (0.151, 0, 0.142),
            ]
        ]
        # A continuous profile removes the angular highlight of a polyline handle.
        rr = [0.016, 0.014, 0.011, 0.011, 0.012, 0.011, 0.010, 0.010, 0.012, 0.016]
        pts = []
        rads = []
        for j in range(len(ps) - 1):
            a, b0, c, d0 = [Vector(ps[max(0, min(len(ps) - 1, k))]) for k in range(j - 1, j + 3)]
            for t in np.linspace(0, 1, 8, endpoint=False):
                pts.append(
                    (
                        b0 * 2
                        + (-a + c) * t
                        + (a * 2 - b0 * 5 + 4 * c - d0) * t * t
                        + (-a + 3 * b0 - 3 * c + d0) * t * t * t
                    )
                    * 0.5
                )
                rads.append((1 - t) * rr[j] + t * rr[j + 1])
        ps = pts + [Vector(ps[-1])]
        w.tube(ps, rads + [rr[-1]], gild, 24, 0.81, 0.036, 7)
        for side in [-1, 1]:
            w.tube([(x, y + side * 0.008, z) for x, y, z in ps], 0.0024, copper, 9)
        w.ball((d * 0.197, 0, 0.219), (0.011, 0.010, 0.011), gild, 22)
        w.ball((d * 0.199, -0.007, 0.222), (0.006, 0.005, 0.006), jade, 19)
        # Bronze ring hangs from the handle, fully clear of the belly.
        w.tube(
            [
                (d * (0.187 + 0.017 * cos(t)), 0.023 * sin(t), 0.148 + 0.029 * cos(t))
                for t in np.linspace(0, tau, 53)
            ],
            0.0034,
            copper,
            12,
        )
        w.tube(
            [
                (d * (0.187 + 0.017 * cos(t)), 0.023 * sin(t) - 0.0027, 0.148 + 0.029 * cos(t))
                for t in np.linspace(0, tau, 53)
            ],
            0.00107,
            gild,
            8,
        )
    w.finish("缠枝莲 · 掐丝铜胆与兽耳", rootobj)
    # True negative spaces under two courses of curled leaves. No opacity cutouts.
    w = Work()
    crown = [
        (0.217, 0.135),
        (0.223, 0.137),
        (0.229, 0.129),
        (0.242, 0.116),
        (0.256, 0.098),
        (0.266, 0.079),
        (0.273, 0.057),
        (0.277, 0.041),
    ]

    def shape(az, u):
        g = u * (len(crown) - 1)
        j = max(0, min(len(crown) - 2, int(g)))
        t = g - j
        h = (1 - t) * crown[j][0] + t * crown[j + 1][0]
        r = (1 - t) * crown[j][1] + t * crown[j + 1][1]
        return place(az, r, h)

    for u, thick, m in [
        (0, 0.0042, copper),
        (0.138, 0.0039, gild),
        (0.196, 0.0025, copper),
        (0.512, 0.0024, copper),
        (0.551, 0.0018, gild),
        (0.893, 0.0023, gild),
        (1, 0.0039, copper),
    ]:
        pt = shape(0, u)
        ring(w, pt.x, pt.z, thick, m, 180)
    for j in range(24):
        a = tau * j / 24
        w.tube(
            [shape(a + 0.031 * sin(2 * pi * t), t) for t in np.linspace(0.135, 1, 39)],
            0.0021,
            copper,
            9,
        )
        for k in range(2):
            th = a + 0.131
            oo = 0.351 if k == 0 else 0.731
            for d in [-1, 1]:
                ps = [
                    shape(
                        th + d * (0.087 * sin(pi * t) ** 0.73 + 0.014 * sin(t * tau)),
                        oo + 0.347 * (t - 0.5),
                    )
                    for t in np.linspace(0, 1, 20)
                ]
                w.tube(
                    ps,
                    [0.0018 + 0.0013 * sin(t * pi) ** 2 for t in np.linspace(0, 1, 20)],
                    gild if k == 0 else copper,
                    8,
                )
                ps = [
                    shape(th + d * (0.096 + 0.032 * cos(t)), oo - 0.018 + 0.060 * sin(t))
                    for t in np.linspace(0.24, 5.41, 23)
                ]
                w.tube(ps, 0.00135, gild, 7)
            w.ball(shape(th, oo), (0.0036, 0.0036, 0.0033), copper if k == 0 else gild, 10)
        w.ball(shape(a + 0.131, 0.932), (0.0044, 0.0044, 0.0037), jade, 14)
    turn(
        w,
        [
            (0.272, 0.054),
            (0.276, 0.057),
            (0.278, 0.042),
            (0.281, 0.034),
            (0.282, 0.023),
            (0.288, 0.014),
            (0.295, 0.019),
            (0.298, 0.014),
        ],
        copper,
        128,
    )
    for z, rad in [(0.276, 0.056), (0.278, 0.044), (0.283, 0.025), (0.295, 0.019)]:
        ring(w, rad, z, 0.00185, gild, 80)
    # The spiralled pommel carries the hard specular point into the next shot.
    turn(
        w,
        [
            (0.292, 0.008),
            (0.298, 0.015),
            (0.305, 0.022),
            (0.314, 0.023),
            (0.32, 0.02),
            (0.33, 0.011),
            (0.342, 0.0002),
        ],
        gild,
        108,
        0.051,
        12,
    )
    for j in range(12):
        ang = j * tau / 12
        w.tube(
            [
                place(ang + 0.83 * t, 0.0125 + 0.012 * sin(t * pi), 0.292 + 0.036 * t)
                for t in np.linspace(0, 1, 19)
            ],
            0.00095,
            copper,
            7,
        )
    w.finish("镂花莲瓣 · 熏笼与云珠", rootobj)


burner()
