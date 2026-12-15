"""A low lens travels between real nacreous petals, loose seeds, filament stamens and dewdrops."""


def flowers():
    rng = random.Random(82981)
    stem = newmat("荷梗 · 苍绿", (0.062, 0.12, 0.021), 0.53)
    gold = newmat("花药 · 藤黄", (0.743, 0.325, 0.032), 0.46)
    filament = newmat("蕊丝 · 金粉", (0.818, 0.582, 0.184), 0.54)
    core = newmat("莲蓬 · 芽绿", (0.267, 0.356, 0.075), 0.49)
    dewdrop = newmat("荷瓣水珠", (0.928, 0.954, 0.96), 0.067, 0.0, 0.21)
    q = shader(dewdrop)
    q.inputs["Transmission Weight"].default_value = 0.974
    q.inputs["IOR"].default_value = 1.333
    pink = []
    for j, col in enumerate(
        [(0.478, 0.078, 0.111), (0.816, 0.233, 0.319), (0.963, 0.501, 0.527), (0.97, 0.71, 0.556)]
    ):
        m = newmat("荷瓣 · 胭脂 %d" % j, col, 0.384, 0.0, 0.093)
        q = shader(m)
        q.inputs["Sheen Weight"].default_value = 0.186
        q.inputs["Subsurface Weight"].default_value = 0.27
        q.inputs["Subsurface Scale"].default_value = 0.0036
        t = m.node_tree
        attr = t.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "Hua"
        color = t.nodes.new("ShaderNodeMixRGB")
        color.inputs[1].default_value = (*col, 1)
        color.inputs[2].default_value = (0.478, 0.026, 0.081, 1)
        t.links.new(attr.outputs["Fac"], color.inputs[0])
        t.links.new(color.outputs[0], q.inputs["Base Color"])
        grain = t.nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 521.0
        grain.inputs["Detail"].default_value = 2
        co = t.nodes.new("ShaderNodeTexCoord")
        t.links.new(co.outputs["Object"], grain.inputs["Vector"])
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.128
        bump.inputs["Distance"].default_value = 0.000184
        t.links.new(grain.outputs["Fac"], bump.inputs["Height"])
        t.links.new(bump.outputs[0], q.inputs["Normal"])
        pink.append(m)
    for idx, (x, y, z, S, openness) in enumerate(
        [
            (169.995, -690.46, -0.138, 1.19, 1.0),
            (169.195, -689.6, 0.107, 0.84, 0.41),
            (174.235, -690.165, 0.075, 0.94, 0.57),
            (175.147, -687.644, -0.16, 1.22, 0.95),
            (176.12, -687.28, -0.28, 0.85, 1),
            (167.32, -686.408, 0.046, 0.934, 0.715),
        ]
    ):
        w = Work()
        levels = []
        for level, (count, tilt, span, length) in enumerate(
            [(10, 0.255, 0.054, 0.171), (8, 0.567, 0.051, 0.158), (7, 1.03, 0.04, 0.134)]
        ):
            for j in range(count):
                a = tau * (j + 0.485 * level) / count + rng.uniform(-0.126, 0.126)
                pitch = tilt * openness + (1 - openness) * 1.34 + rng.uniform(-0.122, 0.122)
                L = length * rng.uniform(0.856, 1.107)
                tw = rng.uniform(-0.19, 0.19)

                def surf(u, v):
                    k = sin(pi * u) ** 0.718 if 0 < u < 1 else 0.003
                    width = span * k * (0.731 + 0.565 * u)
                    offset = v * width + tw * 0.03 * sin(pi * u) * u
                    zz = L * (
                        sin(pitch) * u
                        + 0.105 * sin(1.18 * pi * u)
                        + 0.089 * v * v * k
                        + 0.017 * u**5 * cos(v * 7 + a)
                    )
                    rr = 0.015 + L * (cos(pitch) * u - 0.104 * sin(pi * u))
                    return (
                        rr * cos(a) - offset * sin(a),
                        rr * sin(a) + offset * cos(a),
                        zz - 0.014 + level * 0.0073,
                    )

                cols = 13
                rows = 18
                P = []
                H = []
                for u in np.linspace(0, 1, rows):
                    for v in np.linspace(-1, 1, cols):
                        P.append(surf(u, v))
                        H.append(
                            min(
                                1.0,
                                (0.025 + 0.716 * u**3.45 + 0.11 * abs(v) ** 5)
                                * (0.955 + 0.085 * cos(11 * v)),
                            )
                        )
                F = [
                    (k, k + cols, k + cols + 1, k + 1)
                    for k in range((rows - 1) * cols)
                    if k % cols != cols - 1
                ]
                levels.extend([0.0] * (len(w.v) - len(levels)))
                levels.extend(H)
                w.add(P, F, pink[rng.choice([[1, 1, 2], [1, 2, 2], [2, 3, 3]][level])])
                for drop in range(rng.randrange(1, 4) if idx < 4 and level == 0 else 0):
                    p = Vector(surf(rng.uniform(0.28, 0.75), rng.uniform(-0.64, 0.64)))
                    R = rng.uniform(0.00127, 0.00411)
                    p.z += R * 0.62
                    w.ball(p, (R, R, R * 0.86), dewdrop, 10)
        w.ball((0, 0, 0.029), (0.031, 0.031, 0.024), core, 14)
        for j in range(55):
            a = tau * j / 55
            tr = rng.uniform(0.028, 0.045) * openness + 0.004
            pos = (tr * cos(a), tr * sin(a), rng.uniform(0.033, 0.062))
            w.tube([(0.012 * cos(a), 0.012 * sin(a), 0.002), pos], 0.00096, filament, 5)
            w.ball(pos, (0.0026, 0.0021, 0.0045), gold, 6)
        w.tube(
            [(0.031, 0.02, -1.083), (-0.014, -0.007, -0.27), (0.012, 0, -0.118), (0, 0, 0)],
            [0.012, 0.0084, 0.0081, 0.007],
            stem,
            9,
        )
        ob = w.finish("晚荷 · %02d" % idx)
        ob.location = (x, y, z)
        ob.scale = (S, S, S)
        att = ob.data.attributes.new("Hua", "FLOAT", "POINT")
        levels.extend([0.0] * (len(w.v) - len(levels)))
        att.data.foreach_set("value", np.asarray(levels, "f"))
        for f in range(1077, 1258, 7):
            theta = 0.063 * (f - 1081) + idx * 1.36
            key(
                ob,
                "rotation_euler",
                f,
                (
                    0.121 + 0.077 * sin(theta),
                    0.085 * cos(0.81 * theta) + 0.153 * idx % 1 * 0.25,
                    0.63 * idx + 0.058 * cos(theta),
                ),
            )
            key(ob, "location", f, (x + 0.018 * sin(theta), y, z + 0.012 * sin(0.89 * theta)))
    for j, (x, y, z) in enumerate([(169.995, -690.46, -0.138), (174.235, -690.165, 0.075)]):
        l = area(
            zoo,
            "舟边荷瓣 · 反光 " + str(j),
            (x + 1.06, y + 1.2, z + 1.71),
            (x, y, z),
            1.23,
            (1.0, 0.54, 0.312),
            7.75,
        )
        l.data.specular_factor = 0.156
        if hasattr(l, "visible_glossy"):
            l.visible_glossy = False


flowers()
