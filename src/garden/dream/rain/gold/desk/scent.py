# Project the shadows of a carved screen over a narrow band of late sunlight.
def shutter():
    frame_mat = mat("门影 · 木", (0.035, 0.022, 0.012), 0.59)
    w = Work()
    # An out-of-frame window mask within the eave, placed at half the distance to the tea.
    sunpoint = Vector((1296.46, -0.22, 3.883))
    centre = Vector((1299.76, 1.184, 2.32))
    delta = centre - sunpoint
    origin = sunpoint + delta * 0.495
    for y in range(-4, 5):
        for h in range(-2, 3):
            v = Vector((origin.x, origin.y + 0.210 * y, origin.z + 0.228 * h))
            if h == -2:
                box(w, v + Vector((0, 0.103, 0.455)), (0.018, 0.020, 1.15), frame_mat)
            if y == -4:
                box(w, v + Vector((0, 0.83, 0.112)), (0.018, 1.91, 0.021), frame_mat)
            w.tube(
                [
                    v + Vector((0, 0.091 * cos(a), 0.096 * sin(a)))
                    for a in np.linspace(pi / 8, pi / 8 + tau, 9)
                ],
                0.007,
                frame_mat,
                6,
            )
            for j in range(4):
                sg = 1 if j < 2 else -1
                sg2 = 1 if j % 2 else -1
                w.tube(
                    [
                        v + Vector((0, 0.061 * sg, 0.064 * sg2)),
                        v + Vector((0, 0.103 * sg, 0.116 * sg2)),
                    ],
                    0.007,
                    frame_mat,
                    6,
                )
    ob = w.finish("西牖 · 窗棂投影")
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_diffuse = False
    ob.visible_transmission = False
    lamp = area(zoo, "橘晖 · 穿窗", sunpoint, centre, 0.039, (1, 0.668, 0.36), 77)
    if hasattr(lamp.data, "spread"):
        lamp.data.spread = radians(48)


shutter()


# Stagger a few loose motes in grazing light and break up the uniform fog.
def pollen():
    w = Work()
    rng = random.Random(61)
    dust = mat("飞尘 · 黄昏", (0.77, 0.638, 0.383), 0.71)
    q = shader(dust)
    q.inputs["Emission Color"].default_value = (1, 0.738, 0.37, 1)
    q.inputs["Emission Strength"].default_value = 1.87
    for g in range(4):
        w = Work()
        for j in range(39):
            x = rng.uniform(-0.99, 0.626)
            y = rng.uniform(0.64, 1.36)
            z = 2.34 + (0.65 - x) * 0.333 + rng.uniform(-0.32, 0.175)
            if z < 2.35:
                continue
            p = (x + 1300, y, z)
            rad = rng.uniform(0.00016, 0.00084)
            w.ball(p, (rad, rad, rad), dust, 6)
        grp = w.finish("逆光 · 飘尘")
        grp.visible_shadow = False
        for f in range(550, 951, 8):
            a = 0.023 * f + g * 1.29
            key(
                grp,
                "location",
                f,
                (
                    0.033 * cos(a) + 0.00051 * (f - 721),
                    0.031 * sin(a * 2),
                    0.041 * sin(a * 1.71) + 0.000142 * (f - 721),
                ),
            )


pollen()
# Shift the emergence of incense back onto the pierced course and reduce the opaque white core.
for ob in s.objects:
    if ob.name.startswith(("沉香 ·", "清茗 · 茶气")) and ob.type == "MESH":
        inc = ob.name.startswith("沉香")
        for sl in ob.material_slots:
            if not sl.material:
                continue
            q = shader(sl.material)
            inp = q.inputs["Alpha"]
            tree = sl.material.node_tree
            if inp.links:
                gain = tree.nodes.new("ShaderNodeMath")
                gain.operation = "MULTIPLY"
                tree.links.new(inp.links[0].from_socket, gain.inputs[0])
                gain.inputs[1].default_value = 0.544 if inc else 0.542
                tree.links.new(gain.outputs[0], inp)
        if inc:
            ob.delta_location = Vector((-0.049, -0.020, -0.062))

# Do not mix an aerial mist pass into interior shots at tabletop distances.
tree = s.compositing_node_group
wgt = next(n for n in tree.nodes if n.type == "MATH")
for f in [553, 624, 625, 936]:
    key(wgt.inputs[1], "default_value", f, 0)
if "clear" in flags:
    for o in s.objects:
        if o.name.startswith("书房 · 尘光"):
            bury(o)
