"""A restrained set of site details at the nocturnal scale. Set lights become visible at the cut to water."""


def finish_pavilion():
    matblue = newmat("坊额 · 石青", (0.013, 0.057, 0.067), 0.303, 0.06, 0.17)
    wood = newmat("坊额 · 新漆", (0.196, 0.032, 0.012), 0.27, 0.04, 0.24)
    gold = newmat("坊额 · 金箔", (0.64, 0.337, 0.088), 0.292, 0.686, 0.21)
    aged = newmat("坊额 · 金铜背光", (0.245, 0.092, 0.023), 0.329, 0.55)
    bright = newmat("坊额 · 暖金", (0.811, 0.571, 0.198), 0.27, 0.513)
    q = shader(bright)
    q.inputs["Emission Color"].default_value = (0.973, 0.583, 0.184, 1)
    q.inputs["Emission Strength"].default_value = 0.326
    glass = newmat("夜灯 · 绢纸", (0.761, 0.219, 0.045), 0.58)
    q = shader(glass)
    q.inputs["Emission Color"].default_value = (1, 0.324, 0.079, 1)
    q.inputs["Emission Strength"].default_value = 3.08
    q.inputs["Subsurface Weight"].default_value = 0.44

    def apron(j, ang):
        mount = at("坊额 · " + str(j), (193 + 35 * sin(ang), -576 - 35 * cos(ang), 0.32))
        mount.rotation_euler.z = ang
        w = Work()
        box(w, (0, -0.322, 5.943), (3.365, 0.109, 1.012), matblue)
        for x in [-1.65, 1.65]:
            w.tube([(x, -0.392, 5.469), (x, -0.392, 6.421)], 0.045, gold, 10)
        for z in [5.456, 5.519, 6.363, 6.427]:
            w.tube(
                [(-1.652, -0.394, z), (1.652, -0.394, z)],
                0.022 if z in [5.519, 6.363] else 0.042,
                gold,
                8,
            )
        for side in [-1, 1]:
            for x1, z1 in [(3.0, 6.62), (6.0, 5.1)]:
                x = x1 * side
                for z in [1.587, 1.672, z1 - 1.636, z1 - 1.724]:
                    w.tube(
                        [(x, 0, z), (x, 0, z + 0.074)],
                        [0.309, 0.315],
                        gold if z == 1.587 else matblue,
                        16,
                    )
            for x0, z0 in [(2.308, 5.94), (4.996, 4.44)]:
                R = 0.351
                w.ball((side * x0, -0.292, z0), (0.262, 0.096, 0.27), matblue, 14)
                for j1 in range(2):
                    w.tube(
                        [
                            (
                                side * x0 + cos(a) * (R + 0.043 * j1),
                                -0.352,
                                z0 + sin(a) * (R + 0.043 * j1),
                            )
                            for a in np.linspace(0, tau, 33)
                        ],
                        0.033 if not j1 else 0.017,
                        gold if j1 else aged,
                        7,
                    )
                for j1 in range(8):
                    a = tau * j1 / 8
                    u = 0.157 * cos(a)
                    v = 0.157 * sin(a)
                    w.ball((side * x0 + u, -0.387, z0 + v), (0.104, 0.046, 0.105), gold, 8)
                w.ball((side * x0, -0.403, z0), (0.11, 0.046, 0.11), wood, 8)
            # Corner brackets and their silhouetted heart openings.
            for x0, z0, sg in [(3, 5.32, -1), (3, 3.835, 1), (6, 3.835, -1)]:

                def corner(x, z):
                    return (side * (x0 + sg * x), -0.113, z0 - z)

                outline = [
                    corner(0.102, 0.737),
                    corner(0.335, 0.656),
                    corner(0.422, 0.308),
                    corner(0.661, 0.217),
                    corner(0.817, 0.226),
                    corner(1.01, 0.069),
                ]
                w.tube(outline, [0.095, 0.149, 0.114, 0.082, 0.075, 0.031], wood, 9)
                w.tube([(x, y - 0.109, z) for x, y, z in outline], 0.027, gold, 7)
                w.tube(
                    [
                        corner(
                            0.53 + 0.18 * (1 - 0.84 * t) * cos(2 * pi * t),
                            0.153 + 0.163 * (1 - 0.84 * t) * sin(2 * pi * t),
                        )
                        for t in np.linspace(0, 1, 27)
                    ],
                    0.04,
                    matblue,
                    8,
                )
            # Paper lanterns hung from the timber beam. The tiny bronze cages are true geometry.
            x = side * 4.485
            y = -0.257
            z = 3.108
            w.tube([(x, y, 3.498), (x, y, 3.996)], 0.031, aged, 7)
            w.ball((x, y, z), (0.278, 0.278, 0.366), glass, 22)
            for h in [-0.357, 0.352]:
                w.tube([(x, y, z + h - 0.042), (x, y, z + h + 0.042)], 0.154, aged, 19)
            for a in np.linspace(0, tau, 15)[:-1]:
                w.tube(
                    [
                        (x + 0.281 * cos(a) * cos(v), y + 0.281 * sin(a) * cos(v), z + 0.367 * sin(v))
                        for v in np.linspace(-1.246, 1.246, 14)
                    ],
                    0.009,
                    aged,
                    6,
                )
            w.tube([(x, y, z - 0.354), (x, y, z - 0.756)], [0.029, 0.071], wood, 8)
            li = pt(zoo, "门灯 · 漫入", (x, -0.628, z + 0.027), 0.419, (1, 0.437, 0.145), 74)
            li.parent = mount
        w.finish("坊门 · 透雕与悬灯 %d" % j, mount)
        lp = area(
            zoo,
            "坊额 · 反天",
            (1.78, -4.61, 6.551),
            (0, -0.215, 5.834),
            3.566,
            (0.678, 0.762, 1),
            106.3,
        )
        lp.parent = mount
        lp.data.specular_factor = 0.261
        if hasattr(lp, "visible_glossy"):
            lp.visible_glossy = False
        path = os.getenv("QIANLONG_BRUSH") or os.getenv("QIANLONG_FONT")
        if path:
            # Bake glyphs at the scale of the plaque. The source font is never packed or distributed.
            face = b.data.fonts.load(str(path), check_existing=True)
            deps = b.context.evaluated_depsgraph_get()
            for i, c in enumerate("海岳开襟"):
                cu = b.data.curves.new("榜书", type="FONT")
                cu.font = face
                cu.body = c
                cu.align_x = "CENTER"
                cu.align_y = "CENTER"
                cu.size = 0.786
                cu.extrude = 0.021
                cu.bevel_depth = 0.0041
                cu.bevel_resolution = 1
                cu.resolution_u = 5
                tmp = obj(zoo, "题榜临时", cu)
                b.context.view_layer.update()
                mesh = b.data.meshes.new_from_object(tmp.evaluated_get(deps), depsgraph=deps)
                assert len(mesh.vertices) > 18, c
                mesh.materials.append(bright)
                o = obj(zoo, "坊额 · " + c, mesh)
                o.parent = mount
                o.location = (1.143 - 0.762 * i, -0.4, 5.934)
                o.rotation_euler.x = pi / 2
                b.data.objects.remove(tmp, do_unlink=True)
                b.data.curves.remove(cu)
            if not face.users:
                b.data.fonts.remove(face)

    for j, a in enumerate([0, pi / 2]):
        apron(j, a)
    # Raised stone courses. Many short, individually varied joints at the base meet the long masonry bands.
    stone = [
        newmat(
            "台明 · 石色 " + str(i), (0.264 + k, 0.213 + 0.88 * k, 0.157 + 0.78 * k), 0.585, 0.0, 0.107
        )
        for i, k in enumerate([0.013, 0.049, -0.034, 0.069, -0.012])
    ]
    seam = newmat("台明 · 洇水", (0.066, 0.058, 0.045), 0.684)
    rng = random.Random(189)
    w = Work()

    def polar(r, a, z):
        return (193.0 + cos(a) * r, -576.0 + sin(a) * r, z)

    for tier, R in enumerate([29.0, 23.0]):
        z0 = 0.32 + 2.08 * tier
        for h, wid in [(0.087, 0.041), (0.172, 0.052), (1.883, 0.04), (2.006, 0.064)]:
            w.tube(
                [polar(R + 0.023, a, z0 + h) for a in np.linspace(0, tau, 226)],
                wid,
                stone[3 if h > 1.9 else 4],
                7,
            )
        # Alternate-course running bond. Stay short of the existing stairs.
        for row in range(4):
            z = z0 + 0.222 + row * 0.403
            n = 112 - tier * 19
            for j in range(n):
                a = tau * (j + 0.5 * (row % 2)) / n
                if min(abs(sin(a)), abs(cos(a))) < 0.145:
                    continue
                w.tube(
                    [polar(R + 0.017, a, z + 0.018), polar(R + 0.017, a, z + 0.399)], 0.0134, seam, 5
                )
                if j % 5 == 2:
                    w.tube(
                        [polar(R + 0.018, a, z + 0.357), polar(R + 0.018, a + 0.018, z + 0.362)],
                        0.0066,
                        rng.choice(stone),
                        5,
                    )
            w.tube([polar(R + 0.016, a, z) for a in np.linspace(0, tau, 257)], 0.012, seam, 6)
    w.finish("台明 · 分层砌缝")
    # A glint on the lantern-facing edges of the upturned roofs; soft pools of light leave dark bays between.
    for j, a in enumerate([-pi * 0.703, -pi * 0.364, -pi * 0.139, 0.145 * pi]):
        x, y, z = polar(19.2, a, 6.58)
        l = area(
            zoo,
            "重檐回光 %d" % j,
            (x, y, z),
            polar(11.2, a, 8.39),
            (4.82, 1.17),
            (1, 0.492, 0.192),
            184.61,
        )
        l.data.specular_factor = 0.28
        if hasattr(l, "visible_glossy"):
            l.visible_glossy = False


finish_pavilion()
