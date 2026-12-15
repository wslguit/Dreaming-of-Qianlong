def brocade():
    # Gold silk stitches on the edge of the passing stole. Geometry in the walker's local frame.
    walker = b.data.objects["捧扇过廊"]
    w = Work()
    m = ma["金线挑绣"]

    def uv(d, u, v):
        return Vector(
            (
                d * (0.1512 + 0.143 * v + 0.034 * sin(u * 2.92)),
                -0.025 - 0.394 * u - 0.082 * sin(v * pi) + 0.015 * sin(v * 23 + u),
                1.38 - 0.242 * sin(u * pi / 2) - 0.186 * v + 0.035 * sin(7 * v) * u,
            )
        )

    for d in [-1, 1]:
        for edge in [0.108, 0.87]:
            w.tube([uv(d, t, edge) for t in np.linspace(0.016, 0.99, 80)], 0.00104, m, 7)
        for k in range(12):
            u = (k + 0.5) / 12
            w.tube(
                [
                    uv(d, u + 0.027 * cos(t), 0.739 + 0.10 * sin(t) * abs(sin(2 * t)))
                    for t in np.linspace(0, tau, 39)
                ],
                0.0013,
                m,
                7,
            )
            w.ball(uv(d, u, 0.74), (0.003, 0.003, 0.003), m, 10)
        for k in range(6):
            u = (k + 1) / 7
            for j in range(6):
                f = j * tau / 6
                w.tube(
                    [
                        uv(
                            d,
                            u + 0.027 * cos(f) + 0.019 * cos(v),
                            0.37 + 0.087 * sin(f) + 0.052 * sin(v),
                        )
                        for v in np.linspace(0, tau, 15)
                    ],
                    0.0012,
                    m,
                    6,
                )
    w.finish("衣上金线 · 花叶绣", walker)
    for ob in walker.children_recursive:
        if ob.name.startswith("侍者 · 滚金披帛"):
            for slot in ob.material_slots:
                if slot.material and slot.material.name == "缎1d565b":
                    m = slot.material.copy()
                    m.name = "玄青 · 宫绸"
                    q = shader(m)
                    q.inputs["Sheen Weight"].default_value = 0.22
                    q.inputs["Sheen Roughness"].default_value = 0.547
                    slot.material = m


brocade()


def porcelain():
    # Translucent celadon inside a gilded lip. The liquid has a meniscus, a separate body and surface.
    old = next(o for o in s.objects if o.name.startswith("御用天青茶盏"))
    bury(old)
    saucer = at("花口茶盏 · 御案", (1299.818, 1.078, 2.2443))
    glaze = ma["天青小开片"]
    gilt = ma["铜鎏金"]
    under = mat("釉下 · 青花", (0.018, 0.113, 0.121), 0.262, 0.016)
    peptide = mat("粉彩 · 月白", (0.627, 0.689, 0.523), 0.239)
    tea = ma["普洱"].copy()
    tea.name = "清茗 · 琥珀色"
    q = shader(tea)
    q.inputs["Roughness"].default_value = 0.077
    q.inputs["IOR"].default_value = 1.337
    q.inputs["Transmission Weight"].default_value = 0.116
    q.inputs["Coat Weight"].default_value = 0.15
    q.inputs["Coat Roughness"].default_value = 0.068
    w = Work()
    turn(
        w,
        [
            (0.0012, 0.0001),
            (0.0012, 0.024),
            (0.0001, 0.026),
            (0.0001, 0.032),
            (0.0016, 0.034),
            (0.0035, 0.035),
            (0.0044, 0.042),
            (0.0063, 0.056),
            (0.0088, 0.0635),
            (0.011, 0.0664),
            (0.012, 0.0665),
            (0.013, 0.0661),
            (0.0133, 0.0645),
            (0.012, 0.061),
            (0.0105, 0.055),
            (0.0094, 0.043),
            (0.0091, 0.026),
            (0.0091, 0.0001),
        ],
        glaze,
        144,
        0.009,
        12,
    )
    turn(w, [(0.0112, 0.06649), (0.012, 0.0667), (0.01273, 0.0665)], gilt, 144, 0.009, 12)
    ring(w, 0.042, 0.00955, 0.000454, gilt, 125)
    ring(w, 0.0404, 0.00961, 0.000264, under)
    bowl = [
        (0.0092, 0.00008),
        (0.0092, 0.021),
        (0.0105, 0.0225),
        (0.015, 0.0226),
        (0.017, 0.0213),
        (0.019, 0.022),
        (0.023, 0.0286),
        (0.027, 0.0332),
        (0.033, 0.0378),
        (0.040, 0.0414),
        (0.048, 0.0449),
        (0.056, 0.0476),
        (0.065, 0.0507),
        (0.073, 0.0539),
        (0.079, 0.0568),
        (0.08025, 0.05691),
        (0.081, 0.05623),
        (0.0815, 0.05511),
        (0.0814, 0.0544),
        (0.0806, 0.0535),
        (0.079, 0.0528),
        (0.073, 0.05037),
        (0.065, 0.0473),
        (0.056, 0.0442),
        (0.048, 0.0415),
        (0.04, 0.0377),
        (0.031, 0.0323),
        (0.026, 0.026),
        (0.022, 0.017),
        (0.0215, 0.0001),
    ]
    turn(w, bowl, glaze, 148)
    for z, rad, wid in [
        (0.0139, 0.0227, 0.00049),
        (0.028, 0.0342, 0.000347),
        (0.066, 0.0511, 0.000382),
        (0.073, 0.0541, 0.00057),
        (0.0807, 0.0562, 0.00061),
        (0.078, 0.05654, 0.000283),
    ]:
        ring(w, rad, z, wid, gilt, 152)

    def pt(z, angle, delta=0.00009):
        rad = np.interp(z, [v[0] for v in bowl[:16]], [v[1] for v in bowl[:16]]) + delta
        return (rad * cos(angle), rad * sin(angle), z)

    for k in range(17):
        a = tau * k / 17
        for sign in [-1, 1]:
            w.tube(
                [
                    pt(0.049 + sign * 0.0077 * sin(pi * t), a + tau * t / 17)
                    for t in np.linspace(0, 1, 23)
                ],
                0.000276,
                under,
                7,
            )
            w.tube(
                [
                    pt(0.0615 + 0.00315 * cos(pi * t), a + sign * 0.061 * sin(pi * t))
                    for t in np.linspace(0, 1, 12)
                ],
                0.000259,
                gilt,
                6,
            )
        w.ball(pt(0.049, a + pi / 17), (0.00086, 0.00086, 0.00088), gilt, 10)
        w.tube(
            [
                pt(0.049 + 0.00356 * cos(t), a + pi / 17 + 0.072 * sin(t))
                for t in np.linspace(0, tau, 27)
            ],
            0.000305,
            peptide,
            6,
        )
    w.finish("粉青 · 描金莲托", saucer)
    w = Work()
    turn(
        w,
        [
            (0.025, 0.0001),
            (0.03, 0.027),
            (0.041, 0.0378),
            (0.056, 0.0439),
            (0.065, 0.0472),
            (0.0728, 0.0502),
            (0.0722, 0.0491),
            (0.07177, 0.0478),
            (0.07156, 0.0461),
            (0.07148, 0.0451),
            (0.07142, 0.044),
            (0.0714, 0.041),
            (0.0714, 0.01),
            (0.0714, 0.0001),
        ],
        tea,
        144,
    )
    liquid = w.finish("茶汤 · 盏沿弯月面", saucer)
    # Rayleigh-sized ripples subside toward the centre. Displace only the normals, never the rim.
    t = tea.node_tree
    pos = t.nodes.new("ShaderNodeTexCoord")
    ripple = t.nodes.new("ShaderNodeTexWave")
    ripple.wave_type = "RINGS"
    ripple.rings_direction = "Z"
    ripple.inputs["Scale"].default_value = 4.25
    ripple.inputs["Distortion"].default_value = 0.55
    ripple.inputs["Detail"].default_value = 2.2
    t.links.new(pos.outputs["Object"], ripple.inputs[0])
    anim(
        ripple.inputs["Phase Offset"],
        "default_value",
        [(625, 0.1), (755, 0.4), (799, -4.7), (863, -6.52), (893, -19), (936, -24)],
    )
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.00026
    anim(
        bump.inputs["Strength"],
        "default_value",
        [
            (625, 0.056),
            (750, 0.055),
            (769, 0.198),
            (791, 0.066),
            (825, 0.081),
            (847, 0.13),
            (871, 0.21),
            (887, 0.1),
            (936, 0.06),
        ],
    )
    t.links.new(ripple.outputs[0], bump.inputs["Height"])
    t.links.new(bump.outputs[0], q.inputs["Normal"])
    for obj0 in s.objects:
        if obj0.name.startswith("茶面 · 沫饽"):
            obj0.delta_location.z += 0.00028


porcelain()
