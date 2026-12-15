group("61 · 雨痕与流珠")
r.seed(675)
assets = json.loads(Path("textures.json").read_text("utf8"))
for name, info in assets.items():
    if hashlib.sha256((here / "PBR" / name).read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError("Invalid texture: " + name)
print("VERIFIED", list(assets), flush=True)


def tex(t, key, v, mode="BOX"):
    f = next((n for n in assets if key in n), None)
    if not f:
        return None
    im = b.data.images.load(str(here / "PBR" / f), check_existing=True)
    if "diff" not in key:
        im.colorspace_settings.name = "Non-Color"
    n = node(t, "TexImage")
    n.image = im
    n.projection = mode
    if mode == "BOX":
        n.projection_blend = 0.27
    link(t, v, 0, n, 0)
    return n


exec(compile((here / "weather.py").read_text("utf8"), "weather.py", "exec"), globals())
for m in list(ma):
    if m.name.startswith(
        (
            "石墙",
            "汉白玉",
            "石砖",
            "雕花底",
            "青白石",
            "紫檀",
            "楠木油饰",
            "大漆 ·",
            "兽首铜",
            "包浆铜",
            "窗棂",
            "铜鎏金",
            "花梨木",
        )
    ):
        t = m.node_tree
        q = shader(m)
        wood = m.name.startswith(("紫檀", "楠木油饰", "花梨木", "大漆 ·", "窗棂"))
        metal = m.name.startswith(("包浆铜", "铜鎏金", "兽首铜"))
        v = coords(t, (0.52, 0.73, 0.64) if wood else (0.85, 0.85, 0.85))
        k = "wood_table_001" if wood else "rock_face_03"
        col = tex(t, k + "_diff", v)
        height = tex(t, k + "_disp", v)
        if col:
            multiply(t, q, col, 0.42 if wood else 0.47 if not metal else 0.32)
        if height:
            bump(t, q, height, 0.28 if wood else 0.46, 0.00076 if wood or metal else 0.006)
        if wood:
            q.inputs["Coat Weight"].default_value = 0.31
            q.inputs["Coat Roughness"].default_value = 0.235
            rough = tex(t, k + "_rough", v)
            if rough:
                link(t, mathn(t, "ADD", 0.14, mathn(t, "MULTIPLY", 0.37, rough)), 0, q, "Roughness")
        if metal:
            n = node(t, "TexNoise", Scale=19, Detail=5, Roughness=0.63)
            link(t, v, 0, n, 0)
            pat = ramp(t, n, [(0.24, "31958d"), (0.36, "759786"), (0.54, "edd7b1"), (0.81, "fff8e6")])
            multiply(t, q, pat, 0.83 if m.name.startswith("兽首") else 0.39)
            link(t, mathn(t, "ADD", 0.13, mathn(t, "MULTIPLY", 0.46, n)), 0, q, "Roughness")
            bump(t, q, n, 0.22, 0.00125)
        if m.name.startswith("石砖"):
            q.inputs["Coat Weight"].default_value = 0.85
            q.inputs["Coat Roughness"].default_value = 0.075
for o in list(s.objects):
    if o.type == "MESH" and o.name.startswith(
        ("须弥座", "十一间楼", "弧阶 ·", "双阶卷草", "线装书", "石龛")
    ):
        bevel(o, 0.003 if o.name.startswith("线装") else 0.012)
wet = material("雨洗青石 · 岩纹与浅水", "626566", 0.18)
t = wet.node_tree
q = shader(wet)
v = coords(t, (0.426, 0.426, 0.426), True)
col = tex(t, "stone_tiles_02_diff", v)
rough = tex(t, "stone_tiles_02_rough", v)
disp = tex(t, "stone_tiles_02_disp", v)
if col:
    link(t, col, 0, q, "Base Color")
n = node(t, "TexNoise", Scale=3.74, Detail=7, Roughness=0.62, Distortion=0.36)
link(t, v, 0, n, 0)
mask = ramp(t, n, [(0.36, "030303"), (0.515, "1f1f1f"), (0.55, "ebebeb"), (0.62, "ffffff")])
multiply(t, q, ramp(t, n, [(0.36, "676766"), (0.59, "c5bdb3"), (0.8, "dad1c1")]), 0.9)
link(t, mathn(t, "ADD", 0.036, mathn(t, "MULTIPLY", mask, rough or n)), 0, q, "Roughness")
q.inputs["Coat Weight"].default_value = 1
link(t, mathn(t, "ADD", 0.022, mathn(t, "MULTIPLY", mask, 0.24)), 0, q, "Coat Roughness")
if disp:
    bump(t, q, disp, 0.64, 0.012)
fine = node(t, "TexNoise", Scale=305, Detail=3)
link(t, v, 0, fine, 0)
bump(t, q, fine, 0.19, 0.0019)
# Damp film pools in shallow hollows. Each ring advances from a falling bead.
film = material("檐水 · 涟漪", "344651", 0.037, 0.34)
q = shader(film)
t = film.node_tree
q.inputs["IOR"].default_value = 1.333
q.inputs["Coat Weight"].default_value = 1
q.inputs["Coat Roughness"].default_value = 0.031
geom = node(t, "NewGeometry")
waves = None
for x, y, f in [(248.22, -257.4, 25), (248.59, -257.12, 62), (248.1, -257.57, 94)]:
    dist = node(t, "VectorMath")
    dist.operation = "DISTANCE"
    link(t, geom, 0, dist, 0)
    dist.inputs[1].default_value = (x, y, 0.024)
    off = node(t, "Math")
    off.operation = "SUBTRACT"
    link(t, dist, "Value", off, 0)
    keys(off.inputs[1], [(f - 15, -0.24), (f, 0), (f + 39, 0.624)])
    osc = mathn(t, "SINE", mathn(t, "MULTIPLY", off, 166), 0)
    env = mathn(t, "EXPONENT", mathn(t, "MULTIPLY", -196, mathn(t, "MULTIPLY", off, off)), 0)
    amp = node(t, "Value")
    keys(amp.outputs[0], [(f - 1, 0), (f, 0.95), (f + 26, 0)])
    R = mathn(t, "MULTIPLY", mathn(t, "MULTIPLY", osc, env), amp)
    waves = R if waves is None else mathn(t, "ADD", waves, R)
    ball(0, 0, 0, 0.005, 0.005, 0.009, film, hi=True)
    ob = flush("檐下雨滴")
    for i in range(-10, 2):
        mark(ob, "location", f + i, (x, y, 0.026 - 0.98 * i / 24 - 4.905 * (i / 24) ** 2))
    for i in (f - 11, f - 10, f, f + 1):
        mark(ob, "hide_render", i, i < f - 10 or i > f)
bn = bump(t, q, waves, 0.38, 0.0018)
link(t, bn, 0, q, "Coat Normal")
for j in range(7):
    x, y, w, h = (
        (248.4, -257.37, 1.145, 0.526)
        if not j
        else (U(247.35, 251), U(-259, -255), U(0.18, 0.5), U(0.08, 0.39))
    )
    vs = [(x, y, 0.027 - j * 0.0002)]
    for i in range(160):
        t0 = tau * i / 160
        d = (
            1
            + 0.16 * cos(t0 * 5 + j)
            + 0.16 * cos(t0 * 3)
            + 0.06 * sin(17 * t0 + j)
            + 0.039 * sin(29 * t0)
        )
        vs.append((x + d * cos(t0) * w, y + d * sin(t0) * h, 0.027 - j * 0.0002))
    add(vs, [(0, i + 1, 1 + (i + 1) % 160) for i in range(160)], film)
flush("檐水 · 浅洼")
box(248, -257.4, 0.009, 10, 12, 0.029, wet)
flush("石径 · 湿面")
maple = surface("雨中丹枫", "6c2310", "d38822", 0.39, 92, 0.0003)
for j in range(86):
    x = U(246.9, 252)
    y = U(-259.5, -255.35)
    z = 0.028
    if 247.98 < x < 248.77 and abs(y + 257.4) < 0.28:
        continue
    d = U(0.018, 0.057)
    a = U(0, tau)
    e = Vector((cos(a), sin(a), 0))
    l = Vector((-sin(a), cos(a), 0))
    p = Vector((x, y, z))
    vv = []
    for i in range(15):
        k = i / 14
        w = d * (sin(pi * k) ** 0.86) * (0.33 if i % 2 else 0.39)
        for v1 in [-1, 0, 1]:
            vv.append(
                p
                + e * (k * 2 * d)
                + l * w * v1
                + Vector((0, 0, 0.003 * sin(pi * k) + 0.12 * w * abs(v1) + 0.007 * k**5))
            )
    add(vv, [(i, i + 3, i + 4, i + 1) for i in range(42) if i % 3 < 2], C([leaf, maple, maple]), True)
    tube(p - e * 0.012, p + e * d * 1.7, 0.00062, bronze, 5, 0.00025)
flush("零落 · 湿叶")
water = ma["水花"]
q = shader(water)
t = water.node_tree
q.inputs["Base Color"].default_value = (0.67, 0.83, 0.85, 1)
q.inputs["Transmission Weight"].default_value = 0.91
q.inputs["Metallic"].default_value = 0.015
q.inputs["Emission Strength"].default_value = 0.013
q.inputs["Roughness"].default_value = 0.064
for nd in t.nodes:
    if nd.type == "BUMP":
        nd.inputs["Distance"].default_value = 0.0034
for o in s.objects:
    if o.name.startswith("水线 ·"):
        o.hide_render = True
for d in S:
    for j in range(6):
        i = 2 * j + int(d < 0)
        x = d * (3.18 + 1.125 * j)
        y = -9.14 - 1.37 * j
        ang = -d * 0.884
        y0 = [0.3, 0.31, 0.24, 0.237, 0.345, 0.298, 0.405, 0.29, 0.19, 0.25, 0.33, 0.325][i] + 0.097
        p = Vector((275 + y - cos(ang) * y0, -260 - x - sin(ang) * y0, 2.912))
        q1 = Vector((275 + y - 2.35, -260 - d * (0.4 + 0.31 * j), 0.36))
        vv = []
        ff = []
        for k in range(124):
            u = k / 123
            center = p.lerp(q1, u) + Vector((0, 0, 3.4 * u * (1 - u)))
            direction = (q1 - p + Vector((0, 0, 3.4 - 6.8 * u))).normalized()
            e = direction.cross(Vector((0, 0, 1))).normalized()
            e1 = direction.cross(e)
            for h in range(12):
                a = h * tau / 12
                rad = 0.022 * (
                    1 + 0.084 * sin(54 * u + 3 * a) + 0.031 * cos(17 * k + h) + U(-0.24, 0.29) * u
                )
                vv.append(center + (e * cos(a) + e1 * sin(a)) * rad)
                if k:
                    g = 12 * (k - 1)
                    h1 = (h + 1) % 12
                    ff.append((g + h, g + h1, g + h1 + 12, g + h + 12))
        add(vv, ff, water, True)
flush("十二道水法 · 连续水束")
# Carved scales and brows over the original bronze dragon.
for o in list(s.objects):
    if "首坐像" not in o.name:
        continue
    for side in S:
        for j in range(11):
            a = 0.26 + j * 0.157
            w = 0.208 if "龙首" in o.name else 0.18
            for k in range(4):
                z = 1.312 + k * 0.055 + 0.016 * cos(j * 1.3)
                u = w * (1 - abs(z - 1.36) * 0.99)
                x = u * sin(a) * side
                y = -0.036 - 0.194 * cos(a)
                ball(x, y, z, 0.019, 0.018, 0.022, ma["兽首铜"], 0.07)
                if r.random() < 0.19:
                    ball(x, y - 0.016, z - 0.009, 0.0042, 0.004, 0.006, water)
        if "龙首" in o.name:
            for h in range(11):
                path(
                    [
                        (
                            side * (0.11 + 0.26 * t + 0.04 * sin(t * 4)),
                            0.05 - 0.19 * t + h * 0.013,
                            1.53 - h * 0.042 + 0.052 * sin(t * 4),
                        )
                        for t in np.linspace(0, 1, 13)
                    ],
                    0.011,
                    ma["兽首铜"],
                )
        for h in range(7):
            path(
                [
                    (
                        side * (0.074 + 0.077 * t),
                        -0.16 - 0.031 * sin(t * pi),
                        1.17 - 0.022 * h - 0.068 * t,
                    )
                    for t in np.linspace(0, 1, 8)
                ],
                0.009,
                ma["兽首铜"],
            )
    ob = flush("錾鳞 · " + o.name)
    ob.parent = o
for j in range(2):
    for i in range(18):
        X = 252 + U(0, 20)
        Y = -260 + (1 if j else -1) * U(24, 30)
        place(b.data.meshes[C(["虬松", "丹枫", "垂柳"])], (X, Y, 0), (1.4, 1.4, U(1.3, 2.3)), U(0, tau))
