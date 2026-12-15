group("63 · 入夜听荷")
r.seed(914)
for o in list(s.objects):
    if (
        o.type == "MESH"
        and o.data.name.startswith("荷叶")
        and 158 < o.location.x < 185
        and -704 < o.location.y < -679
    ):
        o.hide_render = True
    if o.name == "画舫尾波":
        o.hide_render = True
# Real, individually modelled leaves, rolled margins and radial veins.
jade1 = surface("碧荷 · 新叶", "122917", "638141", 0.45, 7, 0.0015)
jade2 = surface("碧荷 · 老叶", "243929", "94a05a", 0.43, 12, 0.0015)
veins = material("藕脉", "8f9b57", 0.47)
for m in (jade1, jade2):
    q = shader(m)
    q.inputs["Coat Weight"].default_value = 0.28
for j in range(41):
    x = U(166.4, 169.68) if j % 2 else U(173.68, 177.41)
    y = U(-693, -685.2)
    if j == 1:
        x, y = 169.23, -690.05
    if j == 2:
        x, y = 173.84, -692.17
    z = -0.54 + U(0.03, 0.59)
    R = U(0.24, 0.54)
    vv = []
    ff = []

    def lotus(k, a):
        d = R * k * (1 + 0.066 * sin(7 * a + j) + 0.03 * cos(a * 13))
        return Vector(
            (
                d * cos(a),
                d * sin(a),
                R
                * (
                    0.113 * k
                    + 0.195 * k**5
                    + 0.134 * k * sin(2 * a + j)
                    + 0.061 * k**3 * cos(7 * a)
                    + 0.047 * k**6 * sin(13 * a + 0.82 * j)
                ),
            )
        )

    for i in range(14):
        for h in range(97):
            vv.append(lotus(0.001 + i * 0.07684, h * tau / 96))
            if i and h:
                g = len(vv) - 1
                ff.append((g - 98, g - 1, g, g - 97))
    add(vv, ff, C([jade1, jade2]), True)
    for i in range(15):
        a = tau * i / 15
        path(
            [lotus(k, a) + Vector((0, 0, 0.0008)) for k in np.linspace(0.01, 0.94, 12)],
            0.0018,
            veins,
            4,
        )
    for i in range(7):
        pt = lotus(U(0.13, 0.86), U(0, tau))
        d = U(0.002, 0.011)
        ball(*pt, d, d, d * 0.85, ma["水花"], hi=True)
    tube((0, 0, -1.36), (0, 0, 0.002), 0.008, jade1, 8)
    ob = flush("卷荷 · " + str(j))
    ob.location = (x, y, z)
    for i in range(10):
        mark(
            ob,
            "rotation_euler",
            1054 + 29 * i,
            (0.038 * sin(j + i), 0.127 * cos(j) + 0.083 * cos(i + j), j + 0.022 * sin(j + i)),
        )
# Thread lanterns with carved bronze collars & silk ribs
lume = material("宫纱透光 · 杏黄", "ffa342", 0.53, 0, 2.82)
q = shader(lume)
q.inputs["Subsurface Weight"].default_value = 0.28
q.inputs["Subsurface Scale"].default_value = 0.012


def lantern(x, y, z, k):
    lathe(
        x,
        y,
        z,
        [
            (k * h, k * rad)
            for h, rad in [
                (-0.217, 0.099),
                (-0.187, 0.141),
                (-0.095, 0.187),
                (0, 0.194),
                (0.095, 0.187),
                (0.187, 0.141),
                (0.217, 0.099),
            ]
        ],
        lume,
        36,
    )
    for d in S:
        tube((x, y, z + 0.208 * k * d), (x, y, z + 0.245 * k * d), 0.115 * k, bronze, 28)
        tube((x, y, z + 0.226 * k * d), (x, y, z + 0.232 * k * d), 0.119 * k, gold, 28)
    for i in range(12):
        a = i * tau / 12
        path(
            [
                (x + k * rad * cos(a), y + k * rad * sin(a), z + k * h)
                for h, rad in [
                    (-0.217, 0.1),
                    (-0.187, 0.142),
                    (-0.095, 0.188),
                    (0, 0.195),
                    (0.095, 0.188),
                    (0.187, 0.142),
                    (0.217, 0.1),
                ]
            ],
            0.0038 * k,
            bronze,
            5,
        )
    tube((x, y, z + 0.21 * k), (x, y, z + 0.61 * k), 0.012 * k, bronze)
    tube((x, y, z - 0.235 * k), (x, y, z - 0.493 * k), 0.022 * k, red, 9, 0.042 * k)


for dx in [-3.48, -1.22, 1.22, 3.48]:
    for d in S:
        lantern(dx, d * 1.356, 3.015, 0.96)
    l = b.data.lights.new("舟灯映水", "POINT")
    l.shadow_soft_size = 0.27
    l.energy = 36
    l.color = (1, 0.344, 0.085)
    place(l, (dx, -1.47, 2.83)).parent = boat
flush("舟灯 · 八盏").parent = boat
for d in S:
    for i in range(7):
        for j in range(8):
            x0 = U(0, 9)
            path(
                [
                    (
                        -4.93 - u,
                        d * (1.26 + (0.24 + i * 0.063) * u + 0.07 * sin(u * 3 + j)),
                        0.012 + 0.009 * sin(8 * u + j),
                    )
                    for u in np.linspace(x0, x0 + U(0.27, 1.7), 10)
                ],
                U(0.006, 0.021),
                ma["船尾银波"],
                5,
            )
    for j in range(230):
        u = U(0, 9)
        D = U(0.004, 0.027)
        ball(-4.75 - u, d * (1.32 + 0.386 * u + U(-0.36, 0.38)), 0.02, D * 2, D, D * 0.53, ma["溅珠"])
flush("分波 · 船尾").parent = boat
# Relief at the lip of each roof, actual individual barrel cap tiles.
for j in range(3):
    rad = 12.7 - j * 2.47
    z = 4.48 + j * 5.39
    for i in range(239):
        a = i * tau / 239
        e = Vector((cos(a), sin(a), 0))
        p = Vector((193, -576, z + 4.35))
        m = amber if j == 2 else green
        for k in range(4):
            u = k * 0.348
            P = p + e * (rad + 2.53 - u) + Vector((0, 0, u * (0.197 if j == 2 else 0.126)))
            tube(P, P - e * 0.357 + Vector((0, 0, 0.067 if j == 2 else 0.046)), 0.097, m, 10, 0.086)
        pt = p + e * (rad + 2.536)
        tube(pt, pt + e * 0.047, 0.088, gold, 12, 0.075)
        tube(pt + e * 0.048, pt + e * 0.055, 0.047, m, 12)
    for i in range(24):
        a = i * pi / 12
        pp = Vector((193, -576, z + 3.36)) + Vector((cos(a), sin(a), 0)) * (rad + 0.74)
        for k in range(3):
            box(*pp, 0.43 + k * 0.147, 0.44 + k * 0.147, 0.114, jade if k % 2 else gold)
            pp.z += 0.126
    flush("海岳 · 瓦当与栌斗 " + str(j + 1))
for i in range(16):
    a = tau * i / 16
    lantern(193 + 26.4 * cos(a), -576 + 26.4 * sin(a), 4.87, 1.52)
    tube(
        (193 + 26 * cos(a), -576 + 26 * sin(a), 2.4),
        (193 + 26 * cos(a), -576 + 26 * sin(a), 5.87),
        0.064,
        chest,
    )
    beam(
        (193 + 26 * cos(a), -576 + 26 * sin(a), 5.77),
        (193 + 26.66 * cos(a), -576 + 26.66 * sin(a), 5.77),
        0.073,
        0.097,
        red,
    )
    l = b.data.lights.new("岸灯 · 石栏", "POINT")
    l.shadow_soft_size = 0.48
    l.color = (1, 0.335, 0.072)
    place(l, (193 + 26.4 * cos(a), -576 + 26.4 * sin(a), 4.28))
    for f, value in [(1, 0), (1020, 0), (1090, 78), (1230, 148)]:
        mark(l, "energy", f, value)
flush("台明 · 十六盏宫灯")
for m in list(ma):
    if m.name.startswith(("绢窗透光", "宫灯红纱", "灯芯")):
        q = shader(m)
        keys(
            q.inputs["Emission Strength"],
            [(1079, 1.28), (1081, 2.13), (1156, 2.54), (1248, 2.95), (1440, 2.95)],
        )
for n in ma["池水"].node_tree.nodes:
    if n.type == "BUMP":
        n.inputs["Strength"].default_value = 0.49
# Balance foreground light, neutralise bright mist edge against dark sky.
for o in s.objects:
    if o.name.startswith("石径 · 湿面"):
        for v in o.data.vertices:
            v.co.x = 248 + (v.co.x - 248) * 3.8
            v.co.y = -260 + (v.co.y + 257.4) * 5.1
    if o.name.startswith("渡水 · 画舫总控"):
        continue
    if (
        o.type == "MESH"
        and o.users_collection
        and o.users_collection[0].name.startswith("61 ·")
        and o.location.y > -240
        and o.location.x > 247
        and o.location.x < 274
    ):
        o.scale.z *= 0.59
for n in s.compositing_node_group.nodes:
    if n.type == "VALTORGB":
        for e in n.color_ramp.elements:
            if 0.5 < e.position < 0.999:
                e.color = (0.235, 0.235, 0.235, 1)
            if e.position == 1:
                e.color = (0.15, 0.15, 0.15, 1)
