"""Curved waterline, inlaid bow panels, ridge ends and silk tassels. Boat coordinates in metres."""


def trim_boat():
    warm = newmat("舫上 · 水磨硬木", (0.125, 0.034, 0.009), 0.34, 0.03, 0.26)
    blue = newmat("舫上 · 螺钿青碧", (0.011, 0.104, 0.112), 0.27, 0.09, 0.31)
    ebony = newmat("舫上 · 玄漆", (0.014, 0.012, 0.008), 0.31, 0.02, 0.31)
    amber = newmat("舫上 · 贴金", (0.58, 0.291, 0.062), 0.275, 0.71, 0.18)
    brass = newmat("舫上 · 错银铜", (0.267, 0.13, 0.061), 0.327, 0.72, 0.18)
    red = newmat("舫上 · 朱丝", (0.306, 0.028, 0.007), 0.42)
    tile = newmat("舫上 · 湿绿琉璃", (0.011, 0.123, 0.109), 0.204, 0.058, 0.405)
    sh = shader(warm)
    g = warm.node_tree
    tx = g.nodes.new("ShaderNodeTexCoord")
    vecs = g.nodes.new("ShaderNodeVectorMath")
    vecs.operation = "MULTIPLY"
    vecs.inputs[1].default_value = (0.95, 8, 16)
    g.links.new(tx.outputs["Object"], vecs.inputs[0])
    n = g.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.73
    n.inputs["Roughness"].default_value = 0.593
    n.inputs["Distortion"].default_value = 1.64
    g.links.new(vecs.outputs[0], n.inputs["Vector"])
    ramp = g.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.037, 0.006, 0.002, 1)
    ramp.color_ramp.elements[1].color = (0.214, 0.068, 0.021, 1)
    g.links.new(n.outputs["Fac"], ramp.inputs[0])
    g.links.new(ramp.outputs["Color"], sh.inputs["Base Color"])
    w = Work()
    # Flat working boards support both crew on the curved fore and aft decks.
    for centre, height, width in [(-5.02, 0.887, 2.61), (4.84, 0.855, 2.58)]:
        for j in range(7):
            x = centre + (j - 3) * 0.133
            thick = max(0.072, height - 0.629 - 0.79 * (abs(x) / 7) ** 6)
            box(w, (x, 0, height - thick / 2), (0.131, width, thick), warm)
            for end in [-1, 1]:
                w.ball(
                    (x, end * (width * 0.5 - 0.065), height + 0.001), (0.008, 0.008, 0.004), brass, 6
                )
        for y in [-1, 1]:
            box(w, (centre, y * width * 0.5, height - 0.031), (0.938, 0.019, 0.061), brass)
    deck = w.finish("兰舟 · 艉踏板与艏踏板", boat)
    deck.data.polygons.foreach_set("use_smooth", np.zeros(len(deck.data.polygons), dtype=bool))
    bevel = deck.modifiers.new("磨圆踏板", "BEVEL")
    bevel.width = 0.004
    bevel.segments = 2
    for actor, x, y in [("舟中赏景", 2.491, -0.812), ("舟中交谈", 0.83, -0.822)]:
        ob = b.data.objects.get(actor)
        if ob and ob.parent == boat:
            ob.location = (x, y, 0.617)
    w = Work()

    # The hull's existing 32-station cross sections are shared by the new rails, planking and gold inlay.
    def profile(x, p, side, yoff=0.0):
        j = min(int((x + 7) / 0.4375), 31)
        t = (x + 7) / 0.4375 - j

        def fn(v):
            k = v / 16 - 1
            return (1.18 + 0.58 * p) * (1 - 0.6 * k**4), -0.41 + 1.05 * p + (0.57 + 0.22 * p) * k**6

        y0, z0 = fn(j)
        y1, z1 = fn(j + 1)
        return (x, side * (y0 * (1 - t) + y1 * t + yoff), z0 * (1 - t) + z1 * t)

    for side in [-1, 1]:
        for p, th, m in [
            (0.448, 0.014, ebony),
            (0.462, 0.007, amber),
            (0.496, 0.008, warm),
            (0.588, 0.011, brass),
            (0.80, 0.014, brass),
            (0.873, 0.012, blue),
            (0.971, 0.014, amber),
        ]:
            w.tube([profile(x, p, side, 0.021) for x in np.linspace(-6.994, 6.994, 81)], th, m, 7)
        # Low-relief gilt lotus petals follow the flare at the ends, with quiet timber in the centre.
        for direction in [-1, 1]:

            def tracing(x, p):
                return profile(direction * x, p, side, 0.041)

            for j in range(4):
                x0 = 4.422 + 0.651 * j
                w.tube(
                    [
                        tracing(x0 + 0.323 * cos(a), 0.687 + 0.078 * sin(a))
                        for a in np.linspace(0.04, tau + 0.04, 39)
                    ],
                    0.0097,
                    brass,
                    6,
                )
                for d in [-1, 1]:
                    line = []
                    for a in np.linspace(0, 1, 30):
                        line.append(
                            tracing(
                                x0 + d * (0.10 + 0.132 * (1 - a * 0.8) * cos(a * tau * 1.16)),
                                0.687 + 0.058 * (1 - a * 0.8) * sin(1.16 * tau * a),
                            )
                        )
                    w.tube(line, 0.0084, amber, 7)
                w.ball(tracing(x0, 0.688), (0.031, 0.021, 0.032), blue, 12)
            for x in np.linspace(4.16, 6.85, 12):
                w.ball(tracing(x, 0.946), (0.018, 0.02, 0.017), brass, 9)
            # bronze rubbing strip around the prow and stern
            w.tube(
                [profile(6.99 * direction, k, side, 0.023) for k in np.linspace(0.08, 0.995, 8)],
                0.034,
                brass,
                9,
            )
        for c in range(4):
            X = -3.84 + c * 1.92
            for col in range(8):
                x = X + 0.12 + 0.24 * col
                w.tube(
                    [
                        (x + 0.061 * cos(t), 1.368 * side, 1.075 + 0.095 * sin(t))
                        for t in np.linspace(0, tau, 18)
                    ],
                    0.011,
                    amber,
                    6,
                )
            w.tube([(X, 1.383 * side, 0.721), (X + 1.92, 1.383 * side, 0.721)], 0.019, blue, 8)
            w.tube([(X, 1.383 * side, 1.387), (X + 1.92, 1.383 * side, 1.387)], 0.013, brass, 7)
    # Copper ridge tiles, curved into tiny fish-tail finials.
    for i in range(45):
        xx = -4.75 + i * 9.5 / 45.0
        w.tube([(xx, 0, 4.316), (xx + 0.21, 0, 4.316)], 0.094, tile, 12)
        w.tube([(xx, 0, 4.318), (xx + 0.026, 0, 4.318)], 0.108, blue, 14)
    for sign in [-1, 1]:
        curve = [
            (sign * x, 0, z)
            for x, z in [
                (4.28, 4.338),
                (4.49, 4.405),
                (4.66, 4.503),
                (4.78, 4.683),
                (4.94, 4.724),
                (5.052, 4.695),
            ]
        ]
        w.tube(curve, [0.131, 0.165, 0.152, 0.094, 0.047, 0.008], tile, 11)
        w.tube(
            [(x, -0.11, z) for x, y, z in curve], [0.011, 0.014, 0.014, 0.011, 0.008, 0.004], amber, 7
        )
        for side in [-1, 1]:
            w.ball((4.574 * sign, 0.149 * side, 4.446), (0.04, 0.015, 0.033), brass, 9)
            w.tube(
                [
                    (sign * (4.57 + t * 0.22), side * (1.74 + 0.19 * t), 3.46 + 0.317 * t * t)
                    for t in np.linspace(0, 1, 12)
                ],
                [0.075 - 0.06 * t for t in np.linspace(0, 1, 12)],
                blue,
                10,
            )
            q = Vector((4.724 * sign, side * 1.836, 3.59))
            w.tube([q, q - Vector((0, 0, 0.18))], 0.011, brass, 7)
            for k in range(3):
                w.tube(
                    [q - Vector((0, 0, 0.177 + 0.04 * k)), q - Vector((0, 0, 0.217 + 0.04 * k))],
                    [0.037 + 0.011 * k * k, 0.039 + 0.011 * (k + 1) ** 2],
                    amber if k == 2 else brass,
                    15,
                )
            w.tube([q - Vector((0, 0, 0.281)), q - Vector((0, 0, 0.379))], 0.013, brass, 6)
            w.ball(q - Vector((0, 0, 0.373)), (0.035, 0.035, 0.032), amber, 10)
    w.finish("兰舟 · 描金水线与吻饰", boat)
    # Extra pleating on the four visible lamp shades and the spun silk ends.
    w = Work()
    for x in [-3.48, -1.22, 1.22, 3.48]:
        y = -1.356
        z = 3.015
        for j in range(24):
            a = j * tau / 24
            w.tube(
                [
                    (x + 0.96 * r1 * cos(a), y + 0.96 * r1 * sin(a), z + 0.96 * h)
                    for h, r1 in [
                        (-0.215, 0.102),
                        (-0.187, 0.145),
                        (-0.094, 0.19),
                        (0, 0.197),
                        (0.094, 0.19),
                        (0.187, 0.145),
                        (0.215, 0.102),
                    ]
                ],
                0.0036 if j % 2 else 0.0053,
                brass,
                6,
            )
        for d in [-1, 1]:
            w.tube(
                [
                    (x + 0.144 * cos(t), y + 0.144 * sin(t), z + d * (0.178 + 0.014 * cos(12 * t)))
                    for t in np.linspace(0, tau, 97)
                ],
                0.0065,
                amber,
                6,
            )
        w.ball((x, y, 2.685), (0.042, 0.042, 0.055), blue, 11)
        for j in range(15):
            a = tau * j / 15
            w.tube(
                [
                    (x + 0.043 * t * cos(a) - 0.042 * t * t, y + 0.042 * t * sin(a), 2.658 - 0.268 * t)
                    for t in np.linspace(0, 1, 8)
                ],
                [0.006, 0.008, 0.008, 0.008, 0.007, 0.006, 0.004, 0.002],
                red if j % 3 else amber,
                5,
            )
    w.finish("兰舟 · 绢灯走线与流苏", boat)
    # Two shielded strips inside the cabin throw light on the gold edges but leave the faces in shadow.
    for j in [-1, 1]:
        light = area(
            zoo,
            "船窗 · 绢灯反照",
            (j * 2.06, -0.53, 2.71),
            (j * 0.97, 0.92, 1.17),
            (2.25, 0.65),
            (1, 0.51, 0.226),
            14.3,
        )
        light.data.specular_factor = 0.31
        light.parent = boat
    rim = area(
        zoo,
        "船窗 · 湖面返光",
        (-0.7, -4.74, 0.72),
        (0.42, -0.7, 2.07),
        (7.4, 1.7),
        (0.379, 0.612, 1),
        38.6,
    )
    rim.parent = boat
    rim.data.specular_factor = 0.17
    if hasattr(rim, "visible_glossy"):
        rim.visible_glossy = False


trim_boat()
