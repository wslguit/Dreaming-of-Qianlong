# A narrow, real source behind the lattice. Retain lit stripes in the shadow of the desk.
for ob in s.objects:
    if ob.type == "LIGHT":
        if ob.name.startswith("斜阳 · 长窗"):
            ob.data.size = 0.104
            ob.data.energy = 1450
            ob.data.color = (1, 0.565, 0.284)
        elif ob.name.startswith("釉面 · 长条柔光"):
            ob.data.energy = 2.52
            ob.data.color = (1, 0.89, 0.72)
        elif ob.name.startswith("窗格侧光"):
            ob.data.energy = 3.68
        elif ob.name.startswith("炉烟背光"):
            ob.data.energy = 4.46
        elif ob.name.startswith("绢窗漫反射"):
            ob.data.energy = 10.4
        elif ob.name.startswith("窗光") and ob.location.x < 1310:
            ob.data.energy *= 0.63
    if ob.name.startswith("内衬绢") and ob.location.x < 1296.6:
        ob.visible_shadow = False
for m in ma:
    if m.name.startswith("西窗薄霭"):
        for n in m.node_tree.nodes:
            if n.type == "VOLUME_SCATTER":
                n.inputs["Density"].default_value = 0.0034
                n.inputs["Anisotropy"].default_value = 0.38
    if m.name == "光尘":
        q = shader(m)
        q.inputs["Emission Strength"].default_value = 1.52
    if m.name.startswith("暖绢窗."):
        q = shader(m)
        t = m.node_tree
        t.animation_data_clear()
        pos = t.nodes.new("ShaderNodeNewGeometry")
        sep = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(pos.outputs[0], sep.inputs[0])
        mapp = t.nodes.new("ShaderNodeMapRange")
        for j, v in enumerate([1298.36, 1301.8, 0.72, 0.10]):
            mapp.inputs[j + 1].default_value = v
        t.links.new(sep.outputs[0], mapp.inputs[0])
        no = t.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = 2.87
        no.inputs["Detail"].default_value = 3.7
        t.links.new(pos.outputs[0], no.inputs[0])
        gain = t.nodes.new("ShaderNodeMapRange")
        for j, v in enumerate([0.31, 0.675, 0.32, 1.25]):
            gain.inputs[j + 1].default_value = v
        t.links.new(no.outputs[0], gain.inputs[0])
        amp = t.nodes.new("ShaderNodeMath")
        amp.operation = "MULTIPLY"
        t.links.new(gain.outputs[0], amp.inputs[0])
        t.links.new(mapp.outputs[0], amp.inputs[1])
        t.links.new(amp.outputs[0], q.inputs["Emission Strength"])
        q.inputs["Emission Color"].default_value = (1, 0.61, 0.307, 1)
    if m.name == "宫灯红纱.003":
        q = shader(m)
        t = m.node_tree
        t.animation_data_clear()
        q.inputs["Emission Strength"].default_value = 1.82
# Cool reflection from the shaded boughs and narrow glints from the courtyard.
area(
    zoo,
    "砚边 · 冷绢反光",
    (1301.26, 1.018, 2.97),
    (1299.77, 1.109, 2.307),
    (0.10, 1.11),
    (0.54, 0.754, 1.0),
    6.43,
)
area(
    zoo,
    "西窗 · 烟缕背光",
    (1299.484, 2.204, 3.15),
    (1300.054, 1.18, 2.65),
    (0.517, 0.136),
    (1.0, 0.658, 0.332),
    11.96,
)
area(
    zoo,
    "绛灯 · 收边",
    (1297.75, -3.01, 4.181),
    (1297.23, -2.86, 3.36),
    (0.107, 0.618),
    (1, 0.68, 0.315),
    4.2,
)
for f, v in [
    (553, -0.48),
    (624, -0.48),
    (625, -0.34),
    (682, -0.34),
    (683, -0.35),
    (792, -0.35),
    (793, -0.32),
    (936, -0.32),
]:
    key(s.view_settings, "exposure", f, v)


def hang():
    # Gold thread follows the actual contour bands, with a small jade tassel bead.
    bronze0 = ma["包浆铜.002"]
    leafgold = ma["铜鎏金.002"]
    ink = ma["大漆 · 朱砂.002"]
    jade0 = ma["天青小开片"]
    for ob in [
        o
        for o in s.objects
        if o.name.startswith("十六骨")
        and o.type == "MESH"
        and 1290 < o.matrix_world.translation.x < 1308
    ]:
        w = Work()
        R = 0.294

        def pt(a, z):
            # Match the twenty-four planar faces of the silk.
            dz = (a + tau * 50) % (tau / 24) - pi / 24
            r = (
                R
                * np.interp(abs(z), [0, 0.69, 0.94, 1.08], [1, 0.91, 0.67, 0.31])
                * cos(pi / 24)
                / cos(dz)
                + 0.0024
            )
            return (r * cos(a), r * sin(a), R * z)

        for i in range(16):
            a = tau * (i + 0.5) / 16
            for sign in [-1, 1]:
                w.tube(
                    [
                        pt(a + u * 0.189, sign * (0.688 - 0.155 * cos(pi * 0.5 * u) ** 2))
                        for u in np.linspace(-1, 1, 21)
                    ],
                    0.00255,
                    bronze0,
                    8,
                )
                w.tube(
                    [
                        pt(a + u * 0.189, sign * (0.715 - 0.134 * cos(pi * 0.5 * u) ** 2))
                        for u in np.linspace(-1, 1, 21)
                    ],
                    0.00156,
                    leafgold,
                    8,
                )
                w.tube(
                    [
                        pt(a + 0.035 * sin(t), sign * (0.468 - 0.083 * cos(t)))
                        for t in np.linspace(0, tau, 19)
                    ],
                    0.00195,
                    ink,
                    7,
                )
                w.ball(pt(a, sign * 0.376), (0.0057, 0.0057, 0.0075), leafgold, 10)
            for d in [-1, 1]:
                w.tube(
                    [pt(a + 0.19635 + d * 0.012, u) for u in np.linspace(-0.689, 0.689, 17)],
                    0.00136,
                    bronze0,
                    6,
                )
        for sign in [-1, 1]:
            for t in [0.965, 0.992, 1.033]:
                ring(w, 0.177, t * sign * R, 0.00256, leafgold, 56)
        turn(
            w,
            [(-0.426, 0.019), (-0.418, 0.034), (-0.388, 0.047), (-0.373, 0.039), (-0.361, 0.026)],
            jade0,
            36,
        )
        for zz, rad in [(-0.417, 0.034), (-0.378, 0.044), (-0.409, 0.041), (-0.355, 0.023)]:
            ring(w, rad, zz, 0.0031, leafgold, 44)
        w.finish("垂丝 · 云肩与玉节", ob)


hang()
