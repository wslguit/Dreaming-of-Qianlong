# Reframe the stage as an unnamed study. Loosely based on the pavilion, not its old site.
for ob in next(k for k in b.data.collections if k.name.startswith("临水阁")).all_objects:
    if ob.type == "FONT" and ob.data.body in "臺瑤島蓬":
        ob.data = ob.data.copy()
        ob.data.body = "供清案御"["臺瑤島蓬".index(ob.data.body)]
    if ob.type == "MESH" and ob.name.startswith("书房 · 尘光"):
        pass
for nd in ma["西窗薄霭"].node_tree.nodes:
    if nd.type == "VOLUME_SCATTER":
        nd.inputs["Density"].default_value = 0.00135
# A shaded veranda should stay darker than the lantern itself.
for ob in s.objects:
    if ob.type != "LIGHT":
        continue
    if ob.data.name.startswith("斜阳 · 长窗"):
        ob.data.energy *= 0.53
    if ob.data.name.startswith("天光 · 廊下"):
        ob.data.energy *= 0.38
    if ob.data.name.startswith(("檐下暖光", "湖上反射", "绢窗漫反射", "照壁 · 宫灯映射")):
        ob.data.energy *= 0.62
for f in [553, 624]:
    key(s.view_settings, "exposure", f, -0.39)
    key(sun.data, "energy", f, 5.48)
for f in [625, 936]:
    key(s.view_settings, "exposure", f, -0.22)
for f, ex, mul, am in [
    (937, -0.06, 1, 0.158),
    (1010, 0.04, 0.97, 0.145),
    (1080, 0.045, 0.95, 0.108),
    (1081, 0.0, 0.86, 0.096),
    (1164, -0.28, 0.8, 0.079),
    (1248, -0.48, 0.65, 0.069),
    (1249, -0.48, 0.65, 0.069),
    (1439, -0.47, 0.65, 0.067),
]:
    key(bg.inputs[1], "default_value", f, am)
    key(s.view_settings, "exposure", f, ex)
    if f >= 1164:
        key(sun.data, "energy", f, mul)
for o in lake.objects:
    if o.type == "LIGHT":
        n = o.data
        mult = 0.46 if "蓝绸" in n.name else 0.41 if "漫射" in n.name else 0.81
        n.specular_factor = 0.42
        if hasattr(n, "visible_glossy"):
            n.visible_glossy = False
        if hasattr(o, "visible_glossy") and "蓝绸" in n.name:
            o.visible_glossy = False
        if n.animation_data:
            for layer in n.animation_data.action.layers:
                for st in layer.strips:
                    for bag in st.channelbags:
                        for fc in bag.fcurves:
                            for knot in fc.keyframe_points:
                                knot.co_ui.y *= mult
                            fc.update()


# Break the concentric smooth cone into overlapping ceramic courses. Each tile has its own camber, hue and lip.
def courses():
    rng = random.Random(736)
    for tier in range(3):
        tilelist = []
        isgold = tier == 2
        for j, col in enumerate(
            (
                [
                    (0.64, 0.282, 0.043),
                    (0.60, 0.221, 0.028),
                    (0.522, 0.211, 0.033),
                    (0.71, 0.323, 0.057),
                    (0.57, 0.245, 0.031),
                ]
                if isgold
                else [
                    (0.015, 0.149, 0.138),
                    (0.011, 0.101, 0.108),
                    (0.019, 0.144, 0.127),
                    (0.017, 0.122, 0.119),
                    (0.014, 0.125, 0.132),
                ]
            )
        ):
            m = mat("秘色筒瓦 · %d-%d" % (tier, j), col, rng.uniform(0.231, 0.34), 0.15)
            q = shader(m)
            q.inputs["Coat Weight"].default_value = 0.31
            q.inputs["Coat Roughness"].default_value = 0.171
            tilelist.append(m)
        vv = []
        ff = []
        indices = []
        co = []
        z0 = 4.48 + tier * 5.39 + 4.35
        R = 15.15 - tier * 2.47
        length = R if isgold else 5.78
        H = 6.9 if isgold else 1.75
        rows = 26 if isgold else 15
        for row in range(rows):
            n = (239 if row < 12 else 120 if row < 20 else 60) if isgold else 239
            for j in range(n):
                a = (j + 0.5) * tau / n
                idx = rng.choices([0, 1, 2, 3, 4], [5, 1, 2, 1, 7])[0]
                phase = rng.uniform(-0.003, 0.003)

                def tile(t, w, lip):
                    radius = R - t * length
                    ang = a + w * pi / n
                    h = z0 + H * (0.26 * t + 0.74 * t * t) + 0.067 + phase + lip + 0.047 * abs(w) ** 3
                    return (193 + radius * cos(ang), -576 + radius * sin(ang), h)

                k = len(vv)
                for step, lip in (
                    (0, -0.041),
                    (0, 0.029),
                    (0.17, 0.021),
                    (0.76, 0.008),
                    (1.07, -0.008),
                ):
                    for w in (-1, -0.835, -0.58, 0, 0.58, 0.835, 1):
                        vv.append(tile((row + step) / rows, w, lip))
                for l in range(4):
                    for c in range(6):
                        h = k + l * 7 + c
                        ff.append((h, h + 1, h + 8, h + 7))
                        indices.append(idx)
        mesh = b.data.meshes.new("云瓦 · 第%d檐" % (tier + 1))
        mesh.from_pydata(vv, [], ff)
        mesh.update()
        for m in tilelist:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", np.array(indices, dtype=np.int32))
        mesh.polygons.foreach_set("use_smooth", np.ones(len(ff), dtype=bool))
        obj(lake, mesh.name, mesh)


courses()


# Evergreen and vermilion clumps grow on the two sides of the broad stone platform.
def cluster():
    rnd = random.Random(37)
    for i, ang in enumerate([0.41, 0.82, 1.06, 1.9, 2.17, 2.57, 3.47, 3.74, 4.03, 4.28, 5.75, 5.96]):
        rad = rnd.uniform(30.8, 33.1)
        p = Vector((193 + rad * cos(ang), -576 + rad * sin(ang), 0.31))
        for j, nm in enumerate([("丹枫" if i % 3 else "虬松"), "阶草山石", "阶草山石"]):
            shape = b.data.meshes.get(nm)
            if not shape:
                continue
            o = obj(lake, "山石盆景 · " + nm, shape)
            o.location = p + Vector((rnd.uniform(-1, 1) * j * 0.7, rnd.uniform(-1, 1) * j * 0.7, 0))
            q = rnd.uniform(0.52, 0.84) if j == 0 else rnd.uniform(0.78, 1.48)
            o.scale = (q, q, q)
            o.rotation_euler.z = rnd.uniform(-pi, pi)


cluster()
