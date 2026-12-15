group("73 · 纱影与案头")
r.seed(807)


def emission(m, amount):
    shader(m).inputs["Emission Strength"].default_value = amount


# Silk backing with non-uniform falloff across the windows, soft hints of garden foliage beyond.
mat = ma["暖绢窗"]
t = mat.node_tree
q = shader(mat)
worldpos = node(t, "NewGeometry")
sep = node(t, "SeparateXYZ")
link(t, worldpos, 0, sep, 0)
mult = node(t, "MapRange")
link(t, sep, 0, mult, 0)
for i, vv in enumerate([1297.65, 1302.62, 1.05, 0.146]):
    mult.inputs[1 + i].default_value = vv
n = noise(t, coords(t, (1.15, 1.035, 0.765), True), 1.7, 4, 0.535, 0.213)
var = grad(t, n, [(0.18, 0.12), (0.42, 0.58), (0.58, 0.95), (0.79, 1)])
m = mathn(t, "MULTIPLY", mult, var)
link(t, m, 0, q, "Emission Strength")
q.inputs["Emission Color"].default_value = (1, 0.618, 0.312, 1)
q.inputs["Base Color"].default_value = (0.44, 0.259, 0.098, 1)
bump(t, q, noise(t, coords(t, (1, 1, 1), True), 484, 2), 0.28, 0.00021)
for ob in s.objects:
    if ob.type == "LIGHT" and ob.name.startswith("窗光"):
        ob.data.energy *= 0.48
    if ob.name.startswith("斜阳 · 长窗"):
        ob.data.size = 0.317
        ob.data.energy = 1620
        ob.data.color = (1, 0.587, 0.29)
    if ob.name.startswith("釉面 ·"):
        ob.data.energy = 4.2
    if ob.name.startswith("炉烟背光"):
        ob.data.energy = 6.64
    if ob.name.startswith("微尘"):
        ob.visible_shadow = False
    if ob.name.startswith("07 篆烟"):
        ob.data.dof.aperture_fstop = 1.49
    if ob.name.startswith("05 窗影"):
        ob.data.dof.aperture_fstop = 2.32
    if ob.name.startswith("04 临水"):
        ob.data.dof.aperture_fstop = 2.3
    if ob.name.startswith("06 天青茶汤"):
        ob.data.dof.aperture_fstop = 4.7
    if ob.name.startswith("内衬绢") and ob.location.x > 1303:
        ob.visible_shadow = True
emission(ma["光尘"], 0.51)
for m in list(ma):
    if m.name.startswith(("大漆 ·", "紫檀", "楠木油饰", "窗棂")):
        noise_tone(m, (5.1, 3.87, 1.62), [(0.28, "604635"), (0.55, "c9b595"), (0.72, "ffffff")], 0.49)
    if m.name.startswith(("沉香", "茶气", "清茗")):
        qq = shader(m)
        pin = qq.inputs["Alpha"]
        if pin.is_linked:
            link(
                m.node_tree,
                mathn(m.node_tree, "MULTIPLY", pin.links[0].from_node, 1.55),
                0,
                qq,
                "Alpha",
            )
# Softbox reflected as a long, broken glint at the rim of porcelain.
l = lamp("窗格侧光", (1298.91, 0.844, 2.842), (1299.852, 1.243, 2.311), 0.513, 6.3, (0.711, 0.841, 1))
l.shape = "RECTANGLE"
l.size_y = 0.094
# Traditional side-hinges, brass studs and suspended pull rings.
for ob in list(s.objects):
    if not ob.name.startswith("雕花隔扇") or not 1294 < ob.location.x < 1306:
        continue
    for h in [0.355, 0.916, 2.366]:
        box(-0.239, -0.05, h, 0.041, 0.013, 0.116, bronze)
        tube((-0.26, -0.05, h - 0.058), (-0.26, -0.05, h + 0.058), 0.011, bronze, 16)
        for f in S:
            ball(-0.23, -0.06, h + 0.037 * f, 0.006, 0.004, 0.006, gold)
    if int(ob.location.x * 10) % 2:
        tube((0.176, -0.043, 0.757), (0.176, -0.071, 0.757), 0.036, bronze, 26)
        ball(0.176, -0.078, 0.757, 0.013, 0.015, 0.014, gold)
        pipe(
            [(0.176 + 0.034 * cos(u), -0.083, 0.726 + 0.034 * sin(u)) for u in np.linspace(0, tau, 37)],
            [0.0034] * 37,
            gold,
        )
    attach("隔扇 · 铜活", ob)
# Remove detached white pins on the cup and replace with a painted lotus band.
cup = b.data.objects["御用天青茶盏 · 缠枝金线"]
bm = bmesh.new()
bm.from_mesh(cup.data)
bmesh.ops.delete(
    bm,
    geom=[f for f in bm.faces if cup.data.materials[f.material_index].name == "白釉云纹"],
    context="FACES",
)
bm.to_mesh(cup.data)
bm.free()
tea = ma["普洱"]
q = shader(tea)
q.inputs["Base Color"].default_value = (0.104, 0.031, 0.004, 1)
q.inputs["Coat Weight"].default_value = 1
q.inputs["Coat Roughness"].default_value = 0.042
q.inputs["Roughness"].default_value = 0.084
q = shader(porcelain)
q.inputs["Coat Weight"].default_value = 0.53
noise_tone(porcelain, (5.1, 6, 2.98), [(0.23, "507776"), (0.47, "bccdcc"), (0.738, "f8fff2")], 0.67)
for i in range(24):
    a = 0.262 * i
    u = U(0.041, 0.047)
    ball(1299.818 + u * sin(a), 1.078 + u * cos(a), 2.3163, 0.00094, 0.00104, 0.00045, stream, hi=True)
flush("茶面 · 沫饽")
# Fine openwork beneath the lid, warm gilded feet and concentric bands.
for i in range(60):
    a = i * tau / 60
    x = 1300.054
    y = 1.213
    for h, R in [(2.315, 0.122), (2.423, 0.147), (2.45, 0.15)]:
        ball(x + R * cos(a), y + R * sin(a), h, 0.0023, 0.0023, 0.0023, highlight)
    for d in S:
        us = np.linspace(0, pi, 14)
        pts = []
        for u in us:
            t = a + 0.047 * u / pi
            rad = 0.148 + 0.004 * sin(u)
            pts.append((x + rad * cos(t), y + rad * sin(t), 2.351 + 0.012 * d * sin(u)))
        pipe(pts, [0.00084] * len(pts), highlight, 6)
flush("炉身 · 联珠")
# Handwritten strokes on the silk book labels are generated from the installed KaiTi outline.
if os.getenv("QIANLONG_FONT"):
    font = b.data.fonts.load(os.environ["QIANLONG_FONT"])
    for j, c in enumerate("御製詩集"):
        textdata = b.data.curves.new("书签 · " + c, "FONT")
        textdata.font = font
        textdata.body = c
        textdata.size = 0.033
        textdata.align_x = "CENTER"
        textdata.align_y = "CENTER"
        textdata.extrude = 0.00008
        textdata.materials.append(ma["墨地"])
        obj = place(textdata, (0.138, 0.098 - 0.042 * j, 0.14985))
        obj.parent = b.data.objects["线装书"]
# Replace the stock raised hand silhouette with a long pleated stole; keep the attendant behind focus.
walker = b.data.objects["捧扇过廊"]
for ob in walker.children_recursive:
    if ob.type == "MESH" and ob.name.startswith(("执物", "指掌", "右手", "扇面")):
        ob.hide_render = True
    if ob.type == "MESH" and ob.name.startswith("衣身"):
        for k, m in enumerate(ob.data.materials):
            if m.name.startswith("缎a44"):
                ob.data.materials[k] = ma["缎1d565b"]
for d in S:
    vs = []
    fs = []
    for i in range(38):
        u = i / 37
        for j in range(25):
            v = j / 24
            x = d * (0.15 + 0.143 * v + 0.034 * sin(u * 2.92))
            y = -0.025 - 0.394 * u - 0.082 * sin(v * pi) + 0.015 * sin(v * 23 + u)
            z = 1.38 - 0.242 * sin(u * pi / 2) - 0.186 * v + 0.035 * sin(7 * v) * u
            vs.append((x, y, z))
            if j and i:
                g = len(vs) - 1
                fs.append((g - 26, g - 25, g, g - 1))
    add(vs, fs, ma["缎1d565b"], True)
    for j in [0, 1, 22, 24]:
        pipe([vs[25 * i + j] for i in range(38)], [0.0029] * 38, ma["金线挑绣"])
attach("侍者 · 滚金披帛", walker)
# Light and shadow under a shaded eave.
reshoot(
    "05",
    39,
    2.41,
    505,
    648,
    (1298.293, -2.14, 2.417),
    (1299.95, -2.02, 2.542),
    (1299.747, 1.23, 2.597),
    (1300.03, 1.19, 2.521),
)
reshoot(
    "07",
    79,
    1.55,
    793,
    936,
    (1300.77, -0.514, 2.499),
    (1300.404, -0.217, 2.602),
    (1300.089, 1.213, 2.453),
    (1300.044, 1.215, 2.506),
)
group("74 · 晚照 · 云岫与水岸")
# The far plane must be obscured from the low aerial. Layer real belts of trees.
for k in range(294):
    X = U(-133, 886)
    Y = U(-140, 68)
    sc = U(1.3, 3.15)
    place(
        b.data.meshes[C(["虬松", "丹枫", "虬松", "垂柳"])],
        (X, Y, -0.73),
        (sc, sc, sc * U(0.87, 1.3)),
        U(0, tau),
    )
for j in range(3):
    vs = []
    fs = []
    for i in range(340):
        x = -920 + i * 7
        h = 26 + 13 * j + 16 * sin(0.051 * i + j) + 9 * cos(0.15 * i) + U(-3, 3)
        for k in range(7):
            vs.append((x + U(-1, 1), 56 + j * 131 + k * 25 + U(-7, 7), -5 + h * sin(k * pi / 6)))
            if k and i:
                p = len(vs) - 1
                fs.append((p - 8, p - 1, p, p - 7))
    add(vs, fs, ma["西山 · 层峦"], True)
flush("岭外青岚")
reshoot("08", 52, 6.3, 937, 1080, (335, -886, 147), (380, -855, 165), (245, -593, 6), (291, -591, 4))
# Handmade folded willow blades hug the edges and leave clear space for the passing barge.
mats = [
    surface("柳叶 · " + str(i), c, d, 0.433, 31, 0.00023)
    for i, (c, d) in enumerate([("1c2514", "65722f"), ("22342d", "788e46"), ("222b16", "928540")])
]
for m in mats:
    shader(m).inputs["Subsurface Weight"].default_value = 0.12
    shader(m).inputs["Subsurface Scale"].default_value = 0.0007


def willow(x, y, z, length, num, width, tag):
    for i in range(num):
        a = U(0, 6)
        h = length * U(0.56, 1.12)

        def stem(u):
            return Vector(
                (U0 + 0.127 * sin(2.8 * u + a) + 0.084 * u, V0 + 0.15 * cos(3 * u + a), -u * h)
            )

        U0 = U(-width, width)
        V0 = U(-width * 0.52, width * 0.52)
        us = np.linspace(0, 1, 31)
        pipe([stem(u) for u in us], [0.007 * (1 - 0.91 * u) for u in us], ma["松皮"], 6)
        for j in range(33):
            u = 0.025 + j * 0.029
            anchor = stem(u)
            t = j * 2.401 + a
            unit = Vector((cos(t), sin(t), 0))
            side = Vector((-sin(t), cos(t), 0))
            L = U(0.105, 0.248)
            verts = []
            for k in range(8):
                v = k / 7
                l = L * sin(v * pi) * 0.087
                H = Vector((0, 0, L * (0.08 * sin(v * pi) - 0.82 * v * v)))
                for sign in [-1, 0, 1]:
                    verts.append(
                        anchor
                        + L * v * 0.65 * unit
                        + H
                        + side * sign * l
                        + Vector((0, 0, abs(sign) * l * 0.22))
                    )
            add(verts, [(k, k + 1, k + 4, k + 3) for k in range(21) if k % 3 < 2], C(mats), True)
    ob = flush(tag)
    ob.location = (x, y, z)
    for i in range(15):
        mark(
            ob,
            "rotation_euler",
            1050 + 22 * i,
            (0.024 * cos(i * 0.81), 0.042 * sin(i * 0.89 + 0.73 * x), 0.07 * sin(i * 0.41)),
        )


willow(167.48, -686, 5.04, 3.65, 19, 1.17, "近柳 · 左")
willow(177.83, -687, 5.03, 3.36, 14, 1.08, "近柳 · 右")
# Extend the roof detail and add individual fret panels to the boat itself.
boat = b.data.objects["渡水 · 画舫总控"]
for side in S:
    for k in range(4):
        x = -3.84 + k * 1.92
        y = side * 1.302
        for dz in (1.34, 1.43, 2.76, 2.93, 3.034):
            box(x + 0.96, y, dz, 1.92, 0.112, 0.042, jade if dz != 1.43 else gold)
        for j in range(10):
            X = x + 0.096 + j * 0.192
            beam((X - 0.092, y, 2.815), (X, y, 2.956), 0.022, 0.017, gold)
            beam((X + 0.092, y, 2.815), (X, y, 2.956), 0.022, 0.017, gold)
            box(X, y, 2.987, 0.04, 0.06, 0.11, red)
        for j in range(7):
            X = x + 0.24 * (j + 1)
            box(X, y, 1.27, 0.093, 0.113, 0.079, gold)
            for d in S:
                beam((X, y, 1.086), (X + 0.106 * d, y, 0.98), 0.023, 0.033, jade)
    for j in range(50):
        x = (j - 25) * 0.19
        z = 3.19 + 0.39 * (abs(x) / 4.75) ** 5
        tube((x, side * 1.81, z), (x, side * 1.891, z), 0.065, green, 14)
        tube((x, side * 1.891, z), (x, side * 1.902, z), 0.038, gold, 14)
    for j in range(5):
        x = -3.84 + j * 1.92
        for z in (0.74, 1.42, 2.59, 2.67, 2.726):
            tube(
                (x, side * 1.29, z), (x, side * 1.29, z + 0.048), 0.106, gold if z != 2.59 else jade, 24
            )
    for j in range(4):
        pts = []
        for a in np.linspace(-0.99, 0.99, 68):
            u = 0.94 - j * 0.13
            pts.append(
                (
                    7 * a,
                    side * (1.18 + 0.58 * u) * (1 - 0.6 * a**4),
                    -0.41 + 1.05 * u + (0.57 + 0.22 * u) * a**6,
                )
            )
        pipe(pts, [0.021] * len(pts), gold if j == 0 else chest, 7)
attach("游舫 · 飞檐、绦环与水线", boat)
# Better-lit lower steps, blue hour and soft broken reflections.
for ob in s.objects:
    if ob.type == "LIGHT" and ob.name.startswith("舟灯映水"):
        ob.data.energy = 24
    if ob.type == "LIGHT" and ob.name.startswith("岸灯 · 石栏"):
        for fc in curves(ob.data):
            if fc.data_path == "energy":
                for kp in fc.keyframe_points:
                    kp.co_ui.y *= 1.27
    if ob.type == "LIGHT" and ob.data.type == "SUN":
        sun = ob
for f, energy, tint0, ang in [
    (1, 2.32, (1, 0.879, 0.731), 0.139),
    (408, 2.32, (1, 0.879, 0.731), 0.139),
    (409, 3.58, (1, 0.697, 0.42), 0.049),
    (936, 3.58, (1, 0.697, 0.42), 0.049),
    (937, 3.26, (1, 0.468, 0.18), 0.072),
    (1080, 3.26, (1, 0.468, 0.18), 0.072),
    (1081, 0.57, (1, 0.567, 0.428), 0.093),
    (1248, 0.138, (0.553, 0.691, 1), 0.093),
    (1249, 0.163, (0.516, 0.67, 1), 0.074),
    (1440, 0.163, (0.516, 0.67, 1), 0.074),
]:
    mark(sun.data, "energy", f, energy)
    mark(sun.data, "color", f, tint0)
    mark(sun.data, "angle", f, ang)
for fr, ev in [
    (1, 0.26),
    (408, 0.26),
    (409, 0.01),
    (936, 0.01),
    (937, 0.19),
    (1080, 0.19),
    (1081, -0.03),
    (1248, -0.18),
    (1249, -0.24),
    (1440, -0.24),
]:
    mark(s.view_settings, "exposure", fr, ev)
for nd in s.compositing_node_group.nodes:
    if nd.type == "MATH" and nd.operation == "MULTIPLY":
        keys(
            nd.inputs[1],
            [
                (1, 0.333),
                (408, 0.333),
                (409, 0),
                (936, 0),
                (937, 0.911),
                (1080, 0.911),
                (1081, 0.62),
                (1248, 0.657),
                (1249, 0.73),
                (1440, 0.73),
            ],
        )
# Reduce saturation in the warm timber interiors without wiping out the blue/green roof.
for mat in list(ma):
    if mat.name.startswith(("绢窗透光", "宫灯红纱", "灯芯")):
        qq = shader(mat)
        keys(qq.inputs["Emission Strength"], [(1081, 1.64), (1156, 1.95), (1248, 2.32), (1440, 2.32)])
# Control contrast on the two luminous surfaces.
emission(ma["宫纱透光 · 杏黄"], 1.96)
for mat in [ma["池水"]]:
    t = mat.node_tree
    q = shader(mat)
    ref = coords(t, (2.5, 6.7, 1), True)
    n = noise(t, ref, 1.24, 4, 0.54, 0.24)
    n.noise_dimensions = "4D"
    keys(n.inputs["W"], [(1, 0), (1440, 15.6)])
    bn = bump(t, q, n, 0.35, 0.009)
    link(t, bn, 0, q, "Coat Normal")
