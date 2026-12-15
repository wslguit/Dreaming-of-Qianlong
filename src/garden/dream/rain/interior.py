group("62 · 三希堂意境 · 一席一炉")
r.seed(193)
# Direct warm light through the open carved side panels.
for o in list(s.objects):
    if o.name.startswith("内衬绢") and o.location.x < 1296.6:
        o.visible_shadow = False
    if o.name.startswith("窗光") and o.type == "LIGHT":
        o.data.energy *= 0.62
lamp("斜阳 · 长窗", (1294.1, -0.17, 4.22), (1300, 1.12, 2.31), 0.54, 1890, (1, 0.556, 0.233))
lamp("天光 · 廊下", (1298.9, -5.93, 3.4), (1298.2, -2.43, 2.4), 3.5, 264, (1, 0.75, 0.44))
lamp(
    "釉面 · 长条柔光", (1300.1, 0.68, 3.45), (1299.83, 1.1, 2.28), 0.71, 9, (1, 0.82, 0.56)
).shape = "DISK"
for j in range(16):
    place(
        b.data.meshes[C(["丹枫", "虬松", "垂柳"])],
        (1306 + U(1, 8), U(-14, 3), -0.6),
        (1.3, 1.3, U(1, 1.9)),
        U(0, tau),
    )
# Fresh celadon, etched gold rings and tea meniscus
darktea = ma["普洱"]
crack = porcelain.node_tree
q = shader(porcelain)
voro = node(crack, "TexVoronoi")
voro.feature = "DISTANCE_TO_EDGE"
voro.inputs["Scale"].default_value = 142
link(crack, node(crack, "TexCoord"), "Object", voro, 0)
vein = ramp(crack, voro, [(0.001, "526460"), (0.014, "ffffff")])
multiply(crack, q, vein, 0.42)
q.inputs["Coat Roughness"].default_value = 0.089
q.inputs["Subsurface Weight"].default_value = 0.066
q.inputs["Subsurface Scale"].default_value = 0.0017


def bowl(x, y, z):
    lathe(
        x,
        y,
        z,
        [
            (0, 0.001),
            (0.002, 0.028),
            (0.004, 0.059),
            (0.011, 0.066),
            (0.013, 0.066),
            (0.012, 0.045),
            (0.009, 0.023),
            (0.012, 0.021),
            (0.019, 0.022),
            (0.025, 0.032),
            (0.041, 0.043),
            (0.076, 0.055),
            (0.08, 0.057),
            (0.081, 0.055),
            (0.079, 0.052),
            (0.073, 0.05),
            (0.024, 0.021),
        ],
        porcelain,
        56,
    )
    for h, R in [(0.011, 0.0665), (0.074, 0.0555), (0.079, 0.0574)]:
        lathe(x, y, z, [(h, R), (h + 0.0015, R)], gold, 56)
    tube((x, y, z + 0.069), (x, y, z + 0.071), 0.05, darktea, 56, sm=False)
    for i in range(14):
        a = tau * i / 14
        tube(
            (x + 0.044 * cos(a), y + 0.044 * sin(a), z + 0.041),
            (x + 0.052 * cos(a + 0.09), y + 0.052 * sin(a + 0.09), z + 0.065),
            0.0019,
            cream,
            6,
            0.00065,
        )


x, y, z = 1299.818, 1.078, 2.245
bowl(x, y, z)
for h, R in [(0.029, 0.032), (0.069, 0.0538), (0.078, 0.057)]:
    lathe(x, y, z, [(h, R), (h + 0.0008, R)], gold, 80)
for j in range(21):
    a = tau * j / 21
    path(
        [
            (
                x + (0.037 + 0.016 * u) * cos(a + 0.079 * sin(pi * u)),
                y + (0.037 + 0.016 * u) * sin(a + 0.079 * sin(pi * u)),
                z + 0.036 + 0.033 * u,
            )
            for u in np.linspace(0, 1, 11)
        ],
        0.00051,
        gold,
        6,
    )
lathe(x, y, z, [(0.071, 0.041), (0.0713, 0.048), (0.073, 0.051)], darktea, 72)
flush("御用天青茶盏 · 缠枝金线")
# Small matching lidded ewer and a pair of silk-bound hand scrolls.
x1, y1 = 1299.698, 1.323
lathe(
    x1,
    y1,
    z,
    [
        (0, 0.051),
        (0.008, 0.055),
        (0.017, 0.057),
        (0.052, 0.083),
        (0.082, 0.084),
        (0.108, 0.075),
        (0.132, 0.049),
        (0.139, 0.056),
        (0.141, 0.056),
        (0.145, 0.044),
        (0.154, 0.031),
        (0.16, 0.001),
    ],
    porcelain,
    80,
)
ball(x1, y1, z + 0.166, 0.014, 0.014, 0.011, gold, hi=True)
for h, R in [(0.008, 0.055), (0.108, 0.075), (0.139, 0.057), (0.145, 0.046)]:
    lathe(x1, y1, z, [(h, R), (h + 0.0016, R)], gold, 72)
for j in range(48):
    a = tau * j / 48
    path(
        [
            (x1 + R * cos(a), y1 + R * sin(a), z + h)
            for h, R in [(0.023, 0.062), (0.052, 0.083), (0.081, 0.084), (0.105, 0.077)]
        ],
        0.0009,
        cream,
    )


def sweep(points, radii):
    vv = []
    ff = []
    for i, pt in enumerate(points):
        tang = (points[min(len(points) - 1, i + 1)] - points[max(0, i - 1)]).normalized()
        axis = Vector((0, 1, 0))
        other = tang.cross(axis)
        for j in range(32):
            a = tau * j / 32
            vv.append(pt + (cos(a) * axis + sin(a) * other) * radii[i])
            if i:
                g = (i - 1) * 32
                k = (j + 1) % 32
                ff.append((g + j, g + k, g + k + 32, g + j + 32))
    add(vv, ff, porcelain, True)


us = np.linspace(0, 1, 40)
sweep(
    [Vector((x1 + 0.059 + 0.089 * u, y1, z + 0.065 + 0.069 * (3 - 2 * u) * u * u)) for u in us],
    [0.012 + 0.016 * (1 - u) ** 3 + 0.002 * u**8 for u in us],
)
tube((x1 + 0.144, y1, z + 0.132), (x1 + 0.15, y1, z + 0.135), 0.014, gold, 24)
tube((x1 + 0.149, y1, z + 0.134), (x1 + 0.151, y1, z + 0.135), 0.010, bronze, 24)
sweep(
    [
        Vector((x1 - 0.052 - 0.057 * sin(a), y1, z + 0.079 + 0.042 * cos(a)))
        for a in np.linspace(0, pi, 40)
    ],
    [0.0085] * 40,
)
flush("小执壶 · 天青")
paper = surface("松烟 · 宣纸", "b89967", "ffefd1", 0.78, 88, 0.00025)
for j in range(3):
    for i in range(15):
        box(
            -0.005,
            0.016 * j - 0.145,
            0.005 + j * 0.048 + i * 0.0024,
            0.403 + U(0, 0.004),
            U(0.0008, 0.0023),
            0.00132,
            paper,
        )
    for i in range(5):
        u = -0.13 + 0.016 * j + 0.063 * i
        tube((-0.219, u, 0.048 * j + 0.002), (-0.219, u, 0.048 * j + 0.049), 0.0018, paper)
        tube((-0.219, u, 0.048 * j + 0.049), (-0.182, u, 0.048 * j + 0.049), 0.0016, paper)
box(0.138, 0.036, 0.149, 0.043, 0.215, 0.0014, paper)
ob = flush("绢签 · 纸页")
ob.parent = b.data.objects["线装书"]
for j in range(2):
    Y = 1.13 + 0.094 * j
    tube((1300.298, Y, z + 0.044), (1300.64, Y, z + 0.044), 0.042, paper, 52, sm=False)
    for xx in [1300.289, 1300.635]:
        tube((xx, Y, z + 0.044), (xx + 0.022, Y, z + 0.044), 0.043, chest, 48)
    for xx in [1300.318, 1300.33, 1300.501, 1300.506, 1300.619]:
        tube((xx, Y, z + 0.044), (xx + 0.004, Y, z + 0.044), 0.043, gold, 48)
flush("卷轴 · 绫裱")


def wisp(name, pos, height, spread, density, start, end, phase):
    a = material(name, "eadfc8", 0.75)
    t = a.node_tree
    sh = shader(a)
    sh.inputs["Specular IOR Level"].default_value = 0.02
    sh.inputs["Emission Color"].default_value = (0.84, 0.869, 0.90, 1)
    sh.inputs["Emission Strength"].default_value = 0.31
    uv = node(t, "TexCoord")
    sep = node(t, "SeparateXYZ")
    link(t, uv, "UV", sep, 0)

    def tr(j, stops):
        return ramp(t, sep, [(h, (c, c, c, 1)) for h, c in stops], j)

    R = tr(0, [(0, 0), (0.17, 0.056), (0.38, 0.76), (0.5, 1), (0.7, 0.41), (0.86, 0.04), (1, 0)])
    H = tr(1, [(0, 0.06), (0.054, 0.96), (0.319, 0.79), (0.645, 0.271), (1, 0)])
    n = node(t, "TexNoise", Scale=5, Detail=3.4, Roughness=0.567)
    n.noise_dimensions = "4D"
    keys(n.inputs["W"], [(start, 0.7 + phase), (end, 2.24 + phase)])
    w = node(t, "VectorMath")
    w.operation = "MULTIPLY"
    w.inputs[1].default_value = (0.22, 1.7, 1)
    link(t, uv, "UV", w, 0)
    adv = node(t, "VectorMath")
    adv.operation = "ADD"
    link(t, w, 0, adv, 0)
    keys(adv.inputs[1], [(start, (0, 0, 0)), (end, (0.12, -2.2, 0))])
    link(t, adv, 0, n, 0)
    M = node(t, "Math")
    M.operation = "MULTIPLY"
    link(t, R, 0, M, 0)
    link(t, H, 0, M, 1)
    L = node(t, "Math")
    L.operation = "MULTIPLY"
    link(t, M, 0, L, 0)
    link(t, n, 0, L, 1)
    A = node(t, "Math")
    A.operation = "MULTIPLY"
    link(t, L, 0, A, 0)
    A.inputs[1].default_value = density * 0.0107
    link(t, A, 0, sh, "Alpha")
    N = 55

    def coords(f):
        for i in range(N + 1):
            h = i / N
            a = 16 * h - 2 * pi * f + phase * 15
            x = spread * h * (0.18 * sin(a) + 0.29 * h + 0.062 * sin(2.14 * a))
            y = spread * h * (0.125 * cos(a * 1.71) + 0.076 * sin(a * 1.3))
            W = spread * (0.029 + h * 0.306) * (1 + 0.213 * sin(a * 1.68))
            for k in S:
                yield (x + W * k, y + W * 0.2 * k * sin(a), height * h)

    v = list(coords(0))
    add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)], a, True)
    ob = flush(name)
    ob.location = pos
    uv = ob.data.uv_layers.new(name="烟脉")
    for loop in ob.data.loops:
        i = loop.vertex_index
        uv.data[loop.index].uv = (i % 2, (i // 2) / N)
    ob.visible_shadow = False
    ob.shape_key_add(name="初升")
    # keys interpolate between related states of each individual tendril
    k = 14 if end - start < 130 else 27
    for j in range(1, k + 1):
        shape = ob.shape_key_add(name="气流%02d" % j)
        shape.data.foreach_set("co", np.asarray(list(coords(j / 9)), dtype="f").ravel())
        for i, u in [(-1, 0), (0, 1), (1, 0)]:
            shape.value = u
            shape.keyframe_insert("value", frame=round(start + (j + i) * (end - start) / k))


wisp("清茗 · 茶气", (1299.818, 1.078, 2.317), 0.159, 0.124, 16, 648, 803, 0.3)
# fine golden dust in window light
dust = material("光尘", "ffdd98", 0.91, 0, 1.36)
for j in range(5):
    for i in range(88):
        xx = U(1298.53, 1301.29)
        yy = U(-0.58, 1.74)
        zz = U(2.19, 3.72)
        d = U(0.0003, 0.00142)
        ball(xx, yy, zz, d, d, d, dust)
    ob = flush("微尘 · 逆光")
    ob.visible_shadow = False
    for i in range(11):
        mark(
            ob,
            "location",
            495 + i * 47,
            (i * 0.021, 0.029 * sin(j + i), 0.046 * cos(j * 0.7 + i * 0.9)),
        )
# Simulated thin haze for the shaft. Real geometry and light interaction.
air = material("西窗薄霭", "ffffee")
t = air.node_tree
outp = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
t.links.remove(outp.inputs[0].links[0])
volume = node(t, "VolumeScatter", Density=0.022, Anisotropy=0.31)
link(t, volume, 0, outp, "Volume")
box(1299.99, 0.09, 3.42, 7.42, 4.71, 4.25, air)
flush("书房 · 尘光")
# Existing court attendant with a new articulated stride and flexing robe hem.
src = b.data.objects["04 团扇"] if "04 团扇" in b.data.objects else b.data.objects["执扇观荷"]


def copytree(o, parent=None):
    new = o.copy()
    new.animation_data_clear()
    new.parent = parent
    coll.objects.link(new)
    for ch in list(o.children):
        copytree(ch, new)
    return new


walker = copytree(src)
walker.name = "捧扇过廊"
walker.scale = (1, 1, 1)
for i in range(41):
    f = 794 + i * 4
    u = (f - 793) / 144
    mark(
        walker,
        "location",
        f,
        (1297.49 + 4.91 * u, 1.912 + 0.019 * sin(6 * pi * u), 1.32 + 0.023 * abs(sin(10 * pi * u))),
    )
    mark(
        walker,
        "rotation_euler",
        f,
        (0.008 * sin(10 * pi * u), 0.023 * sin(5 * pi * u), 1.49 + 0.043 * cos(10 * pi * u)),
    )
for ch in walker.children_recursive:
    if ch.name.startswith("转首"):
        for i in range(9):
            mark(ch, "rotation_euler", 793 + i * 18, (0.087, 0.02, 0.18 * sin(i * 0.73)))
    if ch.name.startswith("衣身"):
        ch.data = ch.data.copy()
        ch.shape_key_add(name="原位")
        for side in S:
            sk = ch.shape_key_add(name="步态")
            for pt in sk.data:
                xx, yy, zz = pt.co
                if zz < -0.806:
                    pt.co.y += side * copysign(0.234, xx)
                    pt.co.z += 0.048 if side * xx > 0 else 0
                elif zz < -0.185:
                    pt.co.y += side * (0.036 + 0.075 * sin(13 * xx)) * (-zz - 0.185)
            for i in range(81):
                sk.value = max(0, side * sin(i * 2 * pi / 14.4))
                sk.keyframe_insert("value", frame=793 + 2 * i)
