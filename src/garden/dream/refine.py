import bpy as b, sys
from pathlib import Path
from mathutils import Vector

s = b.context.scene
out = Path(b.data.filepath).parent
exec(compile((out.parent / "palette.py").read_text("utf8"), "palette.py", "exec"), globals())
group("44 · 湖茶")
for a in b.data.materials:
    if not a.use_nodes:
        continue
    if a.name.startswith("肤色"):
        q = shader(a)
        q.inputs["Subsurface Weight"].default_value = 0.15
        q.inputs["Subsurface Scale"].default_value = 0.006
    if a.name.startswith("缎"):
        t = a.node_tree
        q = shader(a)
        q.inputs["Sheen Weight"].default_value = 0.44
        w = node(t, "TexWave", Scale=178, Distortion=3)
        link(t, node(t, "TexCoord"), "Object", w, 0)
        bn = node(t, "Bump", Strength=0.29, Distance=0.00029)
        link(t, w, 0, bn, "Height")
        if q.inputs["Normal"].is_linked:
            t.links.new(q.inputs["Normal"].links[0].from_socket, bn.inputs["Normal"])
        link(t, bn, 0, q, "Normal")
porcelain = surface("天青小开片", "427a78", "b0d3c5", 0.23, 11, 0.00022)
shader(porcelain).inputs["Coat Weight"].default_value = 0.41
cream = material("白釉云纹", "f3eddd", 0.247)
shader(cream).inputs["Coat Weight"].default_value = 0.44
darktea = material("普洱", "662908", 0.14)
leaf = surface("小叶", "22401d", "768727", 0.55, 11, 0.0007)


def addlight(name, xyz, at, size, power, tint):
    l = b.data.lights.new(name, "AREA")
    l.size = size
    l.energy = power
    l.color = tint
    ob = place(l, xyz)
    ob.rotation_euler = (Vector(at) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
    return l


addlight("茶 · 轮廓", (182, -717.15, 2.5), (181, -718, 1.63), 1.7, 52, (1, 0.67, 0.33))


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


nails = material("凤仙花色", "d68b77", 0.287)
for o in list(s.objects):
    if not o.name.startswith("随腕茶盏"):
        continue
    if o.parent.parent.name not in ["持盏", "听茶"]:
        continue
    m = next(a for a in o.parent.data.materials if a.name.startswith("肤色"))
    o.hide_render = True
    o.hide_viewport = True
    if o.parent.location.x < 0:
        o.parent.rotation_euler.x = 0.361
        # Resting fingers curled down at the lap.
        for j in range(4):
            X = (j - 1.5) * 0.014
            P = [
                (X, -0.026, 0),
                (X, -0.053, 0.007 - j * 0.002),
                (X, -0.066, -0.007),
                (X, -0.066, -0.022 + 0.003 * j),
            ]
            for u, v in zip(P, P[1:]):
                tube(u, v, 0.0083, m, 12, 0.007)
            for p in P:
                ball(*p, 0.0079, 0.008, 0.0079, m)
        ob = flush("扶膝")
        ob.parent = o.parent
        ob.location = o.location
        continue
    bowl(0, -0.064, 0)
    for j in range(4):
        h = 0.019 + j * 0.0117
        reach = [0.52, 0.94, 1, 0.835][j]
        rad = [0.0061, 0.00675, 0.0071, 0.007][j]
        P = [
            (-0.016, 0.005, h - 0.014),
            (-0.032, -0.015, h - 0.009),
            (-0.038 - j * 0.0021, -0.04, h + 0.0007),
            (-0.034 - j * 0.0022, -0.065 - (0.006 * reach), h + 0.003),
            (-0.033 - j * 0.0024, -0.077 - 0.006 * reach, h + 0.002),
            (-0.023 - j * 0.003, -0.078 - 0.015 * reach, h + 0.001),
            (-0.016 - j * 0.003, -0.08 - 0.016 * reach, h + 0.001),
        ]
        for i in range(len(P) - 1):
            tube(P[i], P[i + 1], rad * (1.22 - 0.072 * i), m, 16, rad * (1.18 - 0.072 * i))
        for i, p in enumerate(P):
            R = rad * (1.23 - 0.071 * i)
            ball(*p, R, R, R, m, hi=True)
        u, v, w = P[-1]
        ball(u - 0.0012, v - 0.0042, w, 0.0045, 0.0014, 0.0036, nails)
    path(
        [(0.024, 0.004, 0.019), (0.038, -0.018, 0.024), (0.046, -0.042, 0.052), (0.041, -0.06, 0.062)],
        0.009,
        m,
        12,
    )
    ball(0.041, -0.059, 0.062, 0.009, 0.011, 0.008, m)
    ball(0.046, -0.06, 0.064, 0.006, 0.007, 0.005, nails)
    flush("茶杯与指节").parent = o
for o in s.objects:
    if o.name.startswith("海棠鼓凳与茶具"):
        o.hide_render = True
        o.hide_viewport = True
plank = b.data.materials.get("花梨木") or chest
x, y, z = 181, -718, 0.81
lathe(
    x,
    y,
    z,
    [
        (0, 0.44),
        (0.056, 0.44),
        (0.081, 0.29),
        (0.17, 0.238),
        (0.42, 0.18),
        (0.59, 0.26),
        (0.66, 0.46),
        (0.689, 0.57),
        (0.765, 0.59),
        (0.77, 0.55),
        (0.77, 0.002),
    ],
    plank,
    128,
)
for h, R in [(0.709, 0.578), (0.725, 0.582), (0.767, 0.586)]:
    lathe(x, y, z, [(h, R), (h + 0.004, R)], gold, 128)
for d in S:
    lathe(
        x + d * 0.886,
        y,
        z,
        [
            (0, 0.231),
            (0.056, 0.233),
            (0.086, 0.176),
            (0.276, 0.208),
            (0.39, 0.183),
            (0.43, 0.24),
            (0.47, 0.229),
            (0.471, 0),
        ],
        jade,
        48,
    )
    bowl(x + d * 0.36, y + 0.14, z + 0.771)
z = 1.58
lathe(
    x,
    y,
    z,
    [
        (0, 0.073),
        (0.013, 0.077),
        (0.022, 0.093),
        (0.054, 0.12),
        (0.103, 0.134),
        (0.131, 0.13),
        (0.155, 0.114),
        (0.183, 0.078),
        (0.191, 0.098),
        (0.197, 0.096),
        (0.198, 0.086),
        (0.21, 0.071),
        (0.218, 0.04),
        (0.223, 0.003),
    ],
    porcelain,
    96,
)
path(
    [
        (x + 0.081, y, z + 0.089),
        (x + 0.129, y, z + 0.104),
        (x + 0.165, y, z + 0.149),
        (x + 0.188, y, z + 0.174),
        (x + 0.213, y, z + 0.183),
    ],
    0.022,
    porcelain,
    22,
)
ball(x + 0.118, y, z + 0.091, 0.042, 0.036, 0.047, porcelain)
tube((x + 0.202, y, z + 0.178), (x + 0.216, y, z + 0.185), 0.023, gold, 32)
tube((x + 0.214, y, z + 0.184), (x + 0.217, y, z + 0.186), 0.017, darktea, 32)
ball(x, y, z + 0.23, 0.022, 0.022, 0.019, gold)
# elliptical swept ear handle
vv = []
ff = []
for i in range(49):
    a = pi * i / 48
    for j in range(16):
        phi = tau * j / 16
        vv.append(
            (
                x - 0.086 - (0.103 + 0.014 * cos(phi)) * sin(a),
                y + 0.015 * sin(phi),
                z + 0.106 + (0.068 + 0.014 * cos(phi)) * cos(a),
            )
        )
        if i:
            p = 16 * (i - 1)
            k = (j + 1) % 16
            ff.append((p + j, p + k, p + k + 16, p + j + 16))
add(vv, ff, porcelain, True)
for h, R in [(0.023, 0.095), (0.054, 0.121), (0.13, 0.131), (0.194, 0.099), (0.203, 0.081)]:
    lathe(x, y, z, [(h, R), (h + 0.0026, R)], gold, 96)
for i in range(48):
    t = i * tau / 48
    path(
        [
            (x + R * cos(t + delta), y + R * sin(t + delta), z + h)
            for h, R, delta in [
                (0.058, 0.122, 0.0),
                (0.086, 0.131, 0.025),
                (0.103, 0.135, 0.044),
                (0.124, 0.132, 0.0),
            ]
        ],
        0.0015,
        cream,
        5,
    )
lathe(
    x,
    y - 0.296,
    z,
    [(0, 0.063), (0.012, 0.075), (0.028, 0.155), (0.034, 0.153), (0.016, 0.084), (0.015, 0)],
    jade,
    60,
)
orange = surface("金橘", "953b08", "f6b331", 0.37, 37, 0.00064)
for j in range(7):
    u = x + 0.09 * cos(tau * j / 7)
    v = y - 0.296 + 0.084 * sin(tau * j / 7)
    ball(u, v, z + 0.062, 0.037, 0.037, 0.039, orange, 0.023, True)
    ball(u, v, z + 0.101, 0.005, 0.005, 0.002, leaf)
    add(
        [
            (u, v, z + 0.101),
            (u + 0.018, v - 0.02, z + 0.105),
            (u + 0.039, v - 0.04, z + 0.09),
            (u + 0.029, v - 0.012, z + 0.102),
        ],
        [(0, 1, 2), (0, 2, 3)],
        leaf,
    )
for j in range(3):
    ball(
        x + cos(j * 2.09) * 0.039,
        y - 0.296 + sin(j * 2.09) * 0.039,
        z + 0.093,
        0.04,
        0.041,
        0.038,
        orange,
        0.02,
        True,
    )
flush("漆案 · 青瓷与金橘")
s.frame_set(601)
cam = s.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.data.lens = 75
dof = cam.data.dof
dof.use_dof = True
dof.aperture_fstop = 1.32
for f, x in [(601, 180.56), (720, 181.32)]:
    cam.location = (x, -720.41, 2.291)
    v = Vector((181.00, -718, 1.668)) - cam.location
    cam.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    dof.focus_distance = v.length - (0.251 if f == 601 else 0.058)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    dof.keyframe_insert("focus_distance", frame=f)
group("45 · 天水")
s.frame_set(1)
sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
sun.data.angle = 0.035
# Vary azimuth between cuts, keep the direction stable through each dolly.
for f, xyz in [
    (1, (0.82, -0.5, -0.273)),
    (240, (0.82, -0.5, -0.273)),
    (241, (0.7, 0.59, -0.51)),
    (936, (0.7, 0.59, -0.51)),
    (937, (0.75, 0.47, -0.46)),
    (1176, (0.75, 0.47, -0.46)),
    (1177, (0.74, -0.59, -0.39)),
    (1512, (0.74, -0.59, -0.39)),
    (1513, (0.81, 0.54, -0.37)),
    (1752, (0.81, 0.54, -0.37)),
    (1753, (0.84, 0.24, -0.237)),
    (1872, (0.84, 0.24, -0.237)),
    (1873, (0.82, 0.45, -0.186)),
    (2160, (0.82, 0.45, -0.186)),
]:
    sun.rotation_euler = Vector(xyz).to_track_quat("-Z", "Y").to_euler()
    sun.keyframe_insert("rotation_euler", frame=f)


def keys(socket, values):
    for f, v in values:
        socket.default_value = v
        socket.keyframe_insert("default_value", frame=f)


def lerp(t, u, v, m):
    mix = node(t, "MixRGB")
    for i, x in enumerate([m, u, v]):
        if type(x) == tuple and len(x) == 2:
            link(t, x[0], x[1], mix, i)
        else:
            mix.inputs[i].default_value = x
    return mix


t = s.world.node_tree
bg = next(n for n in t.nodes if n.type == "BACKGROUND")
tex = node(t, "TexCoord")
sep = node(t, "SeparateXYZ")
link(t, tex, "Normal", sep, 0)
a = node(t, "Math")
a.operation = "MULTIPLY"
link(t, sep, 2, a, 0)
a.inputs[1].default_value = -1.6
grad = ramp(
    t,
    a,
    [
        (0, (1.25, 1.13, 0.95, 1)),
        (0.14, (0.61, 0.78, 1.04, 1)),
        (0.51, (0.24, 0.48, 0.85, 1)),
        (0.98, (0.097, 0.245, 0.53, 1)),
    ],
)
w = node(t, "VectorMath")
w.operation = "MULTIPLY"
w.inputs[1].default_value = (2.8, 2.8, 16)
link(t, tex, "Normal", w, 0)
n = node(t, "TexNoise", Scale=2.1, Detail=6.5, Roughness=0.56, Distortion=0.28)
n.noise_dimensions = "4D"
keys(n.inputs["W"], [(1, 1.2), (2160, 1.51)])
link(t, w, 0, n, 0)
density = ramp(
    t, n, [(0.412, (0, 0, 0, 1)), (0.54, (0.16, 0.16, 0.16, 1)), (0.685, (0.84, 0.84, 0.84, 1))]
)
sky = lerp(t, (grad, 0), (1.66, 1.61, 1.43, 1), (density, 0))
# Warm clouds at either end of the film
keys(
    sky.inputs[2],
    [
        (1, (2.51, 1.25, 0.66, 1)),
        (425, (1.72, 1.64, 1.53, 1)),
        (1350, (1.72, 1.64, 1.53, 1)),
        (1805, (2.74, 1.12, 0.41, 1)),
        (1980, (0.53, 0.63, 1, 1)),
    ],
)
tint = lerp(t, (sky, 0), (0.35, 0.48, 0.83, 1), 0)
tint.blend_type = "MULTIPLY"
keys(tint.inputs[0], [(1, 0.015), (1752, 0.015), (1988, 0.95)])
link(t, tint, 0, bg, 0)
# ridges of varying depth, better than a hard horizon
ridge = surface("西山 · 层峦", "192833", "546559", 0.92, 0.038, 0.5)
for j in range(3):
    N = 425
    v = []
    fa = []
    for i in range(N + 1):
        t = i * tau / N
        R = 982 + j * 456 + 46 * cos(4 * t) + 13 * sin(14 * t)
        H = (
            66
            + 54 * j
            + 22 * sin(7 * t + j * 3)
            + 23 * cos(13 * t + 2 * j)
            + 9 * sin(34 * t + j)
            + 4 * sin(83 * t + 4 * j)
        )
        H *= 0.8 + 0.22 * cos(t * 6 + 3) + 0.16 * cos(16 * t)
        for u in range(8):
            D = R + u * 65 + 19 * cos(t * 45 + u * 0.2)
            h = H * (sin(u * pi / 7) ** 1.4) + U(-4, 4) - 9
            v.append((392 + D * cos(t), -533 + D * sin(t), h))
            if u and i:
                f = len(v) - 1
                fa.append((f - 9, f - 1, f, f - 8))
    add(v, fa, ridge, True)
flush("长天 · 西山余脉")
s.view_layers[0].use_pass_mist = True
mist = s.world.mist_settings
mist.start = 12
mist.depth = 2600
mist.falloff = "LINEAR"
tree = b.data.node_groups.new("轻霭 · 空气透视", "CompositorNodeTree")
s.compositing_node_group = tree
tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
layer = tree.nodes.new("CompositorNodeRLayers")
fog = ramp(
    tree,
    layer,
    [
        (0, (0, 0, 0, 1)),
        (0.044, (0.055, 0.055, 0.055, 1)),
        (0.204, (0.295, 0.295, 0.295, 1)),
        (0.52, (0.705, 0.705, 0.705, 1)),
        (0.991, (0.91, 0.91, 0.91, 1)),
        (1, (0.045, 0.045, 0.045, 1)),
    ],
    "Mist",
)
mix = node(tree, "Mix")
mix.data_type = "RGBA"
link(tree, fog, 0, mix, 0)
link(tree, layer, 0, mix, 6)
keys(
    mix.inputs[7],
    [
        (1, (0.7, 0.52, 0.37, 1)),
        (330, (0.52, 0.59, 0.69, 1)),
        (1650, (0.56, 0.6, 0.68, 1)),
        (1752, (0.67, 0.48, 0.31, 1)),
        (1753, (0.19, 0.145, 0.12, 1)),
        (1872, (0.19, 0.145, 0.12, 1)),
        (1873, (0.61, 0.337, 0.213, 1)),
        (2010, (0.048, 0.086, 0.15, 1)),
    ],
)
strength = node(tree, "Math")
strength.operation = "MULTIPLY"
link(tree, fog, 0, strength, 0)
keys(strength.inputs[1], [(1, 1), (1752, 1), (1753, 0.29), (1872, 0.29), (1873, 1)])
link(tree, strength, 0, mix, 0)
ou = tree.nodes.new("NodeGroupOutput")
link(tree, mix, 2, ou, 0)
for f, v in [(1, 0), (1752, 0), (1753, 0.78), (1872, 0.78), (1873, 0), (2050, 0.24)]:
    s.view_settings.exposure = v
    s.view_settings.keyframe_insert("exposure", frame=f)
for a in b.data.materials:
    if a.name.startswith(("池水", "水花")):
        t = a.node_tree
        q = shader(a)
        q.inputs["Coat Weight"].default_value = 0.36
        q.inputs["Coat Roughness"].default_value = 0.094
        q.inputs["IOR"].default_value = 1.333
        if a.name.startswith("水花"):
            q.inputs["Transmission Weight"].default_value = 0.31
            q.inputs["Emission Strength"].default_value = 0.115
        else:
            q.inputs["Metallic"].default_value = 0.48
        tex = node(t, "TexCoord")
        w = node(t, "VectorMath")
        w.operation = "MULTIPLY"
        w.inputs[1].default_value = (0.83, 2.31, 0.94)
        link(t, tex, "Object", w, 0)
        n = node(
            t, "TexNoise", Scale=12 if a.name.startswith("水花") else 1.2, Detail=4.3, Roughness=0.53
        )
        n.noise_dimensions = "4D"
        keys(n.inputs["W"], [(1, 1.2), (2160, 134 if a.name.startswith("水花") else 18)])
        link(t, w, 0, n, 0)
        v = node(t, "Bump", Strength=0.38, Distance=0.037)
        link(t, n, 0, v, "Height")
        if q.inputs["Normal"].is_linked:
            t.links.new(q.inputs["Normal"].links[0].from_socket, v.inputs["Normal"])
        link(t, v, 0, q, "Normal")
group("46 · 植栽与廊下")


def put(n, x, y, z, d, aspect=1):
    m = b.data.meshes.get(n)
    if m:
        place(m, (x, y, z), (d, d, d * aspect), U(0, tau))


def arcpoint(a, R, z):
    return (193 + R * cos(a), -576 + R * sin(a), z)


# low planting in formal stone jardinieres, winding paths kept open
for side in range(4):
    for a in np.linspace(0.273, pi / 2 - 0.273, 9) + side * pi * 0.5:
        x, y, z = arcpoint(a, 34.3, 0.32)
        lathe(
            x,
            y,
            z,
            [
                (0, 0.93),
                (0.16, 0.98),
                (0.24, 0.8),
                (0.55, 1.02),
                (0.64, 1.12),
                (0.75, 1.12),
                (0.75, 0.914),
                (0.66, 0.914),
            ],
            edge,
            26,
        )
        tube((x, y, 0.92), (x, y, 1.022), 0.932, ground, 26)
        put("庭前芍药", x, y, 1.02, U(0.56, 0.71))
        if sin(a * 24) > 0.4:
            put("虬松", x, y, 1.02, 0.41, 0.78)
    for a in np.linspace(0.23, pi / 2 - 0.23, 12) + side * pi * 0.5:
        x, y, z = arcpoint(a, 38.05, 0.32)
        box(x, y, z + 0.33, 0.34, 0.34, 0.66, limestone)
        ball(x, y, z + 0.75, 0.18, 0.18, 0.18, limestone)
        if a - side * pi * 0.5 < 1.33:
            beam(
                (x, y, z + 0.51),
                arcpoint(a + (pi / 2 - 0.46) / 11, 38.05, z + 0.51),
                0.135,
                0.13,
                limestone,
            )
    for a in np.linspace(0.31, pi / 2 - 0.31, 6) + side * pi * 0.5:
        x, y, z = arcpoint(a, 31.44, 0.32)
        put("阶草山石", x, y, z, 0.69)
    for a in np.linspace(0.13, pi / 2 - 0.13, 14) + side * pi * 0.5:
        x, y, z = arcpoint(a, 25.49, 2.4)
        if r.random() < 0.33:
            put("庭前芍药", x, y, z, 0.736)
    for i in range(5):
        x, y, z = arcpoint(side * pi * 0.5 + U(0.14, 1.05), U(45, 52), -0.534)
        put("荷叶 · 粉荷", x, y, z, U(0.76, 1.18))
for j in range(3):
    R = 12.7 - j * 2.47
    z = 4.48 + 5.39 * j
    for i in range(24):
        a = i * pi / 12
        for u in (0.026, 0.087, 0.131, 0.175, 0.236):
            tube(arcpoint(a + u, R - 1.98, z + 1.03), arcpoint(a + u, R - 1.98, z + 3.73), 0.036, red)
        for h in (1.04, 1.8, 2.66, 3.6, 3.725):
            beam(
                arcpoint(a, R - 1.96, z + h), arcpoint(a + pi / 12, R - 1.96, z + h), 0.062, 0.058, red
            )
        for step in range(4):
            wid = 0.66 + 0.33 * step
            beam(
                arcpoint(a, R - 0.14, z + 3.46 + step * 0.19),
                arcpoint(a, R + 0.58 + step * 0.385, z + 3.46 + step * 0.19),
                0.245,
                0.172,
                C((jade, blue, jade)),
            )
            pos = Vector(arcpoint(a, R + 0.46 + step * 0.36, z + 3.49 + step * 0.19))
            delta = Vector((-sin(a), cos(a), 0)) * wid * 0.5
            beam(pos - delta, pos + delta, 0.18, 0.18, blue if step % 2 else jade)
            for d in S:
                ball(*(pos + delta * d), 0.108, 0.109, 0.099, gold)
        for k in range(4):
            t = a + (k + 0.5) * pi / 48
            beam(arcpoint(t, R + 1.2, z + 4.23), arcpoint(t, R + 2.415, z + 4.282), 0.112, 0.116, red)
            ball(*arcpoint(t, R + 2.414, z + 4.282), 0.068, 0.068, 0.071, gold)
flush("海岳开襟 · 石槛花台和檐下斗拱")
# More active at night
for i in range(8):
    a = i * pi / 4
    l = addlight("阁 · 灯影", arcpoint(a, 16.2, 6.4), arcpoint(a, 10.4, 6.61), 4.5, 0, (1, 0.36, 0.092))
    for f, e in [(1, 35), (1710, 40), (1890, 213), (1980, 832)]:
        l.energy = e
        l.keyframe_insert("energy", frame=f)
# planted copses on the edges of the islands
for x, y, w, h, n in [
    (574, 720, 20, 35, 52),
    (597, 784, 28, 12, 37),
    (654, 788, 13, 12, 25),
    (605, 654, 25, 21, 42),
    (668, 695, 8, 18, 22),
    (407, 795, 27, 14, 32),
    (475, 796, 17, 12, 23),
    (493, 617, 10, 26, 24),
    (429, 588, 30, 6, 21),
    (387, 675, 4, 53, 24),
    (505, 724, 7, 32, 39),
    (366, 825, 25, 12, 23),
    (201, 821, 33, 5, 27),
    (806, 862, 10, 50, 31),
    (753, 235, 51, 9, 29),
    (740, 322, 31, 25, 45),
    (501, 323, 69, 11, 61),
    (100, 356, 45, 9, 42),
    (357, 232, 8, 20, 24),
]:
    for i in range(n):
        u = x + U(-w, w)
        v = -y + U(-h, h)
        if i % 4 == 0:
            put(C(["虬松", "垂柳", "丹枫", "海棠", "虬松"]), u, v, 0, U(0.83, 1.94))
        else:
            put(C(["阶草山石", "阶草山石", "庭前芍药"]), u, v, 0, U(0.95, 2.15))
# avoid empty crop beyond the walls seen from airborne shots
for x, y, w, h, n in [
    (421, 2, 453, 28, 125),
    (894, 512, 45, 498, 108),
    (-31, 512, 39, 499, 118),
    (380, 1135, 571, 62, 141),
]:
    for i in range(n):
        put(C(["虬松", "丹枫", "虬松", "垂柳"]), x + U(-w, w), -y + U(-h, h), -0.8, U(1.44, 3.4))
group("47 · 西洋厅细部")
X = 1400
ivory = surface("绢上云母", "98704a", "f4cb92", 0.57, 14, 0.00082)
indigo = surface("蓝缎", "081322", "163649", 0.63, 22, 0.00052)
pale = material("粉彩花瓣", "f3dac0", 0.48)
pink = material("胭脂花瓣", "b53430", 0.38)
cinnabar = material("掐丝珐琅", "711b14", 0.3, 0.29)
crystal = material("垂晶", "ecdcb9", 0.123, 0.28)
sh = shader(crystal)
sh.inputs["Transmission Weight"].default_value = 0.54
for i in range(5):
    x = X + (i - 2) * 1.75
    # painted lacquer panels with gilded borders
    box(x, 5.53, 3, 1.275, 0.043, 4.467, indigo)
    for z in (1.21, 4.79):
        for u in S:
            path(
                [
                    (x + u * (0.35 + 0.13 * cos(t)), 5.478, z + 0.246 * sin(t))
                    for t in np.linspace(0, tau, 25)
                ],
                0.012,
                gold,
            )
            for j in range(7):
                t = tau * j / 7
                ball(
                    x + u * 0.351 + 0.081 * cos(t), 5.472, z + 0.134 * sin(t), 0.043, 0.027, 0.069, gold
                )
        for k in S:
            box(x, 5.49, z + k * 0.353, 1.18, 0.031, 0.017, gold)
    for k in (0, 1):
        verts = [(x, 5.486, 3)]
        for a in np.linspace(0, tau, 97):
            u = 0.526 - 0.032 * k + 0.021 * cos(12 * a)
            verts.append((x + u * cos(a), 5.486 - 0.024 * k, 3 + 2.18 * u * sin(a)))
        add(verts, [(0, j + 1, j + 2) for j in range(96)], gold if k == 0 else ivory)
    for j in range(3):
        v = []
        f = []
        for l in range(51):
            a = -0.92 + 1.84 * l / 50
            u = x + 0.48 * a
            H = 0.91 * sqrt(1 - a * a)
            h = 3 + min(
                H,
                (-0.12 + 0.137 * sin(a * 6 + 2 * j + i) + 0.083 * cos(a * 12 + i)) * H
                + 0.144
                - 0.235 * j,
            )
            v.extend([(u, 5.407 - 0.008 * j, h), (u, 5.407 - 0.008 * j, 3 - H)])
            if l:
                f.append((2 * l - 2, 2 * l - 1, 2 * l + 1, 2 * l))
        add(v, f, [jade, blue, indigo][j])
    for j in range(3):
        u = x + U(-0.21, 0.23)
        h = U(3.23, 3.72)
        y = 5.348
        path([(u - 0.073, y, h + 0.043), (u, y, h), (u + 0.062, y, h + 0.052)], 0.011, bronze, 6)
    u = x + 0.21 * (-1) ** i
    for j in range(4):
        R = 0.184 - j * 0.038
        z = 2.61 + 0.158 * j
        box(u, 5.35, z, 0.117, 0.08, 0.16, red)
        for d in S:
            beam((u, 5.29, z + 0.13), (u + R * d, 5.29, z + 0.061), 0.041, 0.042, gold)
    tube((u, 5.31, 3.15), (u, 5.31, 3.39), 0.021, bronze, 9, 0.004)
    for j in range(4):
        t = j * pi / 2 + 0.785
        ball(x + 0.656 * cos(t), 5.435, 3 + 1.67 * sin(t), 0.059, 0.06, 0.11, gold)
for z in (0.15, 0.21, 0.51, 5.48, 5.58, 5.64):
    box(X, 5.61, z, 9.81, 0.27, 0.051, gold)
# inlaid runner, rosettes and trailing vines
for d in S:
    box(X + d * 1.565, 0, 0.066, 0.134, 9.94, 0.006, indigo)
    for j in range(48):
        y = (j - 23.5) * 0.205
        for k in S:
            beam((X + d * 1.56, y, 0.074), (X + d * 1.513, y + 0.088 * k, 0.074), 0.018, 0.008, ivory)
        ball(X + d * 1.607, y, 0.074, 0.021, 0.036, 0.003, ivory)
for y in [-3.27, 0, 3.27]:
    for h, R, m in [
        (0.069, 1.21, ivory),
        (0.071, 1.174, indigo),
        (0.073, 1.122, cinnabar),
        (0.075, 0.914, indigo),
        (0.077, 0.811, ivory),
        (0.079, 0.776, cinnabar),
    ]:
        v = [(X, y, h)] + [
            (X + R * (1 + 0.115 * cos(8 * t)) * cos(t), y + R * (1 + 0.115 * cos(8 * t)) * sin(t), h)
            for t in np.linspace(0, tau, 129)
        ]
        add(v, [(0, i + 1, i + 2) for i in range(128)], m)
    for j in range(16):
        a = j * pi / 8
        for rr in (0.154, 0.292, 0.423, 0.596, 1.008):
            x = X + rr * cos(a)
            u = y + rr * sin(a)
            beam(
                (x - 0.062 * cos(a), u - 0.062 * sin(a), 0.081),
                (x + 0.062 * cos(a), u + 0.062 * sin(a), 0.081),
                0.051,
                0.004,
                ivory if j % 2 else jade,
            )
for d in S:
    for y in [-1, 2, 4]:
        x = X + d * 2.9
        for R, z in [(0.172, 1.15), (0.211, 1.33), (0.092, 1.561), (0.109, 1.704), (0.129, 1.75)]:
            lathe(x, y, z, [(0, R), (0.019, R)], gold, 44)
        for j in range(27):
            a = U(0, tau)
            L = U(0.14, 0.39)
            z = U(2, 2.49) - 0.54 * L
            u = x + L * cos(a)
            v = y + L * sin(a)
            pt = Vector((u, v, z))
            path(
                [(x, y, 1.69), (x + 0.33 * L * cos(a), y + 0.33 * L * sin(a), 1.92), pt],
                0.0057,
                leaf,
                5,
            )
            for j2 in range(4):
                Q = Vector((x, y, 1.74)).lerp(pt, U(0.55, 0.97))
                t = U(0, tau)
                w = Vector((cos(t), sin(t), 0.253))
                ort = Vector((sin(t) * 0.038, -cos(t) * 0.038, 0))
                add(
                    [Q, Q + w * 0.084 + ort, Q + w * 0.168, Q + w * 0.071 - ort],
                    [(0, 1, 2), (0, 2, 3)],
                    leaf,
                )
            mat = C([pink, pale, pale, cinnabar])
            for j2 in range(6):
                a = j2 * pi / 3
                ball(
                    u + 0.05 * cos(a), v + 0.05 * sin(a), z + U(0, 0.03), 0.041, 0.044, 0.044, mat, 0.16
                )
            ball(u, v, z + 0.029, 0.031, 0.031, 0.042, ivory)
        for k in S:
            for c in S:
                lathe(
                    x + k * 0.34,
                    y + c * 0.29,
                    0.07,
                    [
                        (0, 0.067),
                        (0.076, 0.07),
                        (0.139, 0.04),
                        (0.49, 0.038),
                        (0.552, 0.067),
                        (0.612, 0.084),
                        (0.71, 0.063),
                        (0.813, 0.064),
                    ],
                    chest,
                    22,
                )
        for h in (0.764, 0.844, 0.988):
            box(x, y, h, 0.958, 0.752, 0.033, chest)
for y in (0, 3.8):
    for j in range(12):
        a = j * pi / 6
        for k in range(19):
            t = k / 18
            D = 0.743 * t
            h = 5.414 - 1.499 * t - 0.24 * sin(pi * t)
            ball(X + D * cos(a), y + D * sin(a), h, 0.028, 0.028, 0.051, crystal)
        for v in range(5):
            D = 0.537 + 0.038 * v
            lathe(
                X + D * cos(a),
                y + D * sin(a),
                3.27 + abs(v - 2) * 0.047,
                [(-0.092, 0.002), (0.044, 0.034), (0.11, 0.009)],
                crystal,
                8,
            )
    l = b.data.lights.new("琉璃吊灯", "POINT")
    l.energy = 161
    l.color = (1, 0.532, 0.193)
    l.shadow_soft_size = 0.68
    place(l, (X, y, 3.98))
flush("西洋厅 · 五屏山水、花枝、织毯、垂晶")
addlight("窗棂映金", (1396.6, 1.4, 4.1), (1400, 4.7, 2), 1.26, 724, (1, 0.54, 0.218))
group("48 · 笔墨与炉烟")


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


wisp("沉香 · 一缕", (1300.08, 1.213, 2.514), 0.55, 0.34, 43, 721, 936, 0)
wisp("沉香 · 回旋", (1300.074, 1.218, 2.514), 0.43, 0.32, 19, 721, 936, 0.23)
wisp("茶烟 · 吐香", (181.215, -718, 1.765), 0.224, 0.16, 23, 601, 720, 0.04)
for d in S:
    wisp("茶烟 · 盏中", (181 + d * 0.36, -717.86, 1.652), 0.189, 0.128, 12, 601, 720, 0.19 * d)
addlight("炉烟背光", (1299.76, 1.552, 2.91), (1300.1, 1.21, 2.474), 0.34, 8.35, (1, 0.83, 0.547))
# Gilt trim, openwork and stone finial on the censer
x = 1300.054
y = 1.213
z = 2.249
for h, R in [
    (0.058, 0.114),
    (0.11, 0.151),
    (0.178, 0.145),
    (0.199, 0.15),
    (0.218, 0.142),
    (0.266, 0.077),
    (0.273, 0.038),
]:
    lathe(x, y, z, [(h, R), (h + 0.003, R + 0.001)], gold, 72)
for j in range(42):
    a = tau * j / 42
    for i in range(3):
        t = a + i * 0.029
        H = [0.23, 0.242, 0.253][i]
        R = [0.126, 0.111, 0.096][i]
        ball(x + R * cos(t), y + R * sin(t), z + H, 0.0056, 0.0057, 0.0052, bronze)
    for i in S:
        P = []
        for q in range(12):
            u = pi * q / 11
            h = 0.112 + 0.057 * q / 11
            t = a + i * 0.063 * sin(u)
            P.append((x + 0.152 * cos(t), y + 0.152 * sin(t), z + h))
        path(P, 0.00135, gold, 5)
flush("铜炉 · 错金与镂空")
group("49 · 袖边、壶盖与茶席")
thread = material("金线挑绣", "d7a653", 0.34, 0.36)
border = surface("茶席 · 水纹织绣", "17292b", "3c5142", 0.78, 31, 0.00031, (4, 1, 0.5))
shader(border).inputs["Sheen Weight"].default_value = 0.54
for o in list(s.objects):
    if not o.name.startswith("执物 · 茶") or not o.parent or o.parent.name not in ["持盏", "听茶"]:
        continue
    end = Vector((-0.182, -0.201, 0.006) if o.location.x < 0 else (-0.023, -0.296, 0.132))
    Z = end.normalized()
    U1 = Z.orthogonal().normalized()
    U2 = Z.cross(U1)

    def cuff(t, z, r):
        return end * z + (U1 * cos(t) + U2 * sin(t)) * r

    for z, R in [(0.65, 0.103), (0.697, 0.104), (0.756, 0.098), (0.79, 0.094), (0.8, 0.093)]:
        path([cuff(t, z, R) for t in np.linspace(0, tau, 73)], 0.00189, thread, 5)
    for j in range(20):
        a = tau * j / 20
        ball(*cuff(a, 0.76, 0.097), 0.0028, 0.0028, 0.0028, thread)
        pts = [
            cuff(a + 0.114 * cos(t), 0.581 + 0.031 * sin(t), 0.1047) for t in np.linspace(0, tau, 17)
        ]
        path(pts, 0.0014, thread, 5)
        for i in range(5):
            p = cuff(a + 0.047 * cos(i * tau / 5), 0.58 + 0.013 * sin(i * tau / 5), 0.104)
            ball(*p, 0.0024, 0.0024, 0.0024, cream)
    # slim jade bangle
    path([cuff(t, 0.876, 0.046) for t in np.linspace(0, tau, 65)], 0.007, porcelain, 10)
    for t in np.linspace(0, tau, 32, endpoint=False):
        ball(*cuff(t, 0.932, 0.043), 0.0056, 0.0056, 0.0056, cream)
    flush("双色滚边 · 玉镯").parent = o
x = 181
y = -718
z = 1.58
for j in range(80):
    t = tau * j / 80
    path(
        [
            (x + d * cos(t), y + d * sin(t), z + h)
            for h, d in [(0.198, 0.084), (0.209, 0.072), (0.218, 0.04)]
        ],
        0.00084,
        cream,
        5,
    )
    ball(x + 0.1291 * cos(t), y + 0.1291 * sin(t), z + 0.133, 0.0012, 0.00124, 0.0016, gold)
for i in S:
    box(x + i * 0.161, y, 1.5819, 0.006, 1.069, 0.0007, thread)
    box(x + i * 0.15, y, 1.5817, 0.002, 1.069, 0.0009, thread)
    for j in range(63):
        Y = y - 0.519 + j * 0.01666
        beam((x + i * 0.137, Y - 0.008, 1.5816), (x + i * 0.128, Y, 1.5816), 0.0013, 0.0009, thread)
        beam((x + i * 0.128, Y, 1.5816), (x + i * 0.137, Y + 0.008, 1.5816), 0.0013, 0.0009, thread)
box(x, y, 1.58015, 0.361, 1.074, 0.00127, border)
for i in range(190):
    xx = x + U(-0.179, 0.179)
    for k in S:
        tube(
            (xx, y + 0.537 * k, 1.581), (xx + U(-0.004, 0.004), y + 0.553 * k, 1.581), 0.0008, border, 5
        )
flush("茶案 · 双绲与暗绣")
# make long-lived figures look toward one another through their shots
for o in s.objects:
    if not o.name.startswith("转首 · ") or o.parent.name in ["听茶", "持盏"]:
        continue
    p = o.rotation_euler.z
    for i in range(17):
        o.rotation_euler.z = p + 0.23 * sin(i * 0.726 + o.parent.location.x)
        o.keyframe_insert("rotation_euler", index=2, frame=846 + i * 83)
group("50 · 水法流珠")
glint = material("溅珠", "a2cdd4", 0.098, 0.45, 0.36)
shader(glint).inputs["Coat Weight"].default_value = 0.54
sides = [(0.73, 0, 0), (0, 0.73, 0), (-0.73, 0, 0), (0, -0.73, 0), (0, 0, 1.39), (0, 0, -1.39)]
triangles = [(i, (i + 1) % 4, 4) for i in range(4)] + [((i + 1) % 4, i, 5) for i in range(4)]


def drops(title, source, T, begin, end):
    print("开始水法", title, flush=True)
    centers = []
    for jetStart, B, H, width, count in source:
        for k in range(count):
            centers.append(
                (jetStart, B, H, U(0, 1), U(0.16, 0.57) * width, U(-2, 2) * width, U(-2, 2) * width)
            )

    def vertices(t):
        vs = []
        for a, b1, h, ph, R, dx, dy in centers:
            u = (t + ph) % 1
            w = R * min(u * 11, (1 - u) * 9, 1)
            x = a[0] + (b1[0] - a[0]) * u + dx * u
            y = a[1] + (b1[1] - a[1]) * u + dy * u
            z = a[2] + (b1[2] - a[2]) * u + 4 * h * u * (1 - u)
            for i, j, k in sides:
                vs.append((x + i * w, y + j * w, z + k * w))
        return vs

    add(
        vertices(0),
        [(k * 6 + i, k * 6 + j, k * 6 + h) for k in range(len(centers)) for i, j, h in triangles],
        glint,
        True,
    )
    o = flush(title)
    o.shape_key_add(name="流珠")
    for j in range(T):
        shape = o.shape_key_add(name="喷溅 %02d" % j)
        shape.data.foreach_set("co", np.asarray(vertices(j / T), dtype="f").ravel())
        for f in range(begin + j, end + T, T):
            for i, w in [(-1, 0), (0, 1), (1, 0)]:
                shape.value = w
                shape.keyframe_insert("value", frame=f + i)
    for frame, v in [(1, True), (begin - 1, True), (begin, False), (end, False), (end + 1, True)]:
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=frame)


def hai(x, y, z):
    return (275 + y, -260 - x, z)


flow = []
for d in S:
    for j in range(6):
        i = j * 2 + int(d < 0)
        x = d * (3.18 + 1.125 * j)
        y = -9.14 - 1.37 * j
        ang = -d * 0.884
        y0 = [0.3, 0.31, 0.24, 0.237, 0.345, 0.298, 0.405, 0.29, 0.19, 0.25, 0.33, 0.325][i] + 0.097
        jetStart = hai(x + sin(ang) * y0, y - cos(ang) * y0, 2.912)
        B = hai(d * (0.4 + 0.31 * j), y - 2.35, 0.36)
        flow.append((jetStart, B, 0.85, 0.026, 41))
        for n in range(3):
            t = n * pi / 1.5
            P = (B[0] + 0.23 * cos(t), B[1] + 0.23 * sin(t), 0.362)
            flow.append((B, P, 0.123, 0.024, 9))
        for k in range(4):
            D = 0.14 + k * 0.112
            for u in range(3):
                t = 2.094 * u + U(-0.25, 0.25)
                path(
                    [
                        (B[0] + D * cos(a), B[1] + D * sin(a), 0.3628)
                        for a in np.linspace(t, t + 1.45, 12)
                    ],
                    0.006,
                    glint,
                    4,
                )
flush("水晕")
drops("生肖 · 珠落玉盘", flow, 20, 1393, 1512)
flow = []
for d in S:
    for j in range(11):
        a = tau * j / 11
        flow.append(
            (
                (414 + d * 16, -267, 9.72),
                (414 + d * 16 + 2.48 * cos(a), -267 + 2.48 * sin(a), 0.38),
                4.82,
                0.065,
                35,
            )
        )
drops("大水法 · 水沫", flow, 38, 1513, 1632)
print("水法完成", flush=True)
for a in b.data.materials:
    if not a.node_tree:
        continue
    if a.name.startswith("窗玻璃"):
        q = shader(a)
        q.inputs["Base Color"].default_value = (0.083, 0.147, 0.184, 1)
        q.inputs["Metallic"].default_value = 0.74
        q.inputs["Roughness"].default_value = 0.13
        q.inputs["Coat Weight"].default_value = 0.56
        q.inputs["Emission Color"].default_value = (1, 0.435, 0.196, 1)
        keys(q.inputs["Emission Strength"], [(1, 0.029), (1700, 0.022), (1984, 0.31)])
    if a.name.startswith(("汉白玉", "石墙", "石砖", "青白石", "水磨砖", "石阶")):
        t = a.node_tree
        q = shader(a)
        if q.inputs["Base Color"].is_linked:
            old = q.inputs["Base Color"].links[0].from_socket
            xyz = node(t, "TexCoord")
            n = node(t, "TexNoise", Scale=0.43, Detail=6, Roughness=0.64)
            link(t, xyz, "Object", n, 0)
            mottle = ramp(
                t,
                n,
                [
                    (0.22, (0.432, 0.373, 0.29, 1)),
                    (0.58, (1, 0.94, 0.86, 1)),
                    (0.79, (1.15, 1.18, 1.17, 1)),
                ],
            )
            col = lerp(t, (old.node, old.name), (mottle, 0), 0.68)
            col.blend_type = "MULTIPLY"
            link(t, col, 0, q, "Base Color")
    if a.name.startswith("兽首铜"):
        q = shader(a)
        q.inputs["Coat Weight"].default_value = 0.25
    if a.name.startswith("花木 ") or a.name.startswith("秋叶"):
        q = shader(a)
        q.inputs["Sheen Weight"].default_value = 0.13
group("51 · 晨鹭")
r.seed(325)
feather = material("鹭羽", "f2edde", 0.52)
shader(feather).inputs["Sheen Weight"].default_value = 0.24
tip = material("羽尖", "d1cebe", 0.68)
bill = material("喙", "a16422", 0.44)


def egret(k, x, y, z, f0, sc):
    root = b.data.objects.new("白鹭 · %02d" % k, None)
    coll.objects.link(root)
    root.scale = (sc, sc, sc)
    # Head turned toward the western bank, legs trailing
    root.rotation_euler.z = 2.72
    for f in [1, 31, 61, 91, 120]:
        root.location = (x - 0.468 * (f - 1), y + 0.21 * (f - 1), z + 0.39 * sin(0.046 * f + f0))
        root.keyframe_insert("location", frame=f)
    for f, value in [(1, False), (120, False), (121, True)]:
        root.hide_render = value
        root.keyframe_insert("hide_render", frame=f)
    ball(0, 0, 0, 0.252, 0.080, 0.093, feather, hi=True)
    ball(-0.17, 0, 0.029, 0.192, 0.085, 0.05, tip)
    path(
        [(0.118, 0, -0.03), (0.25, 0, -0.023), (0.224, 0, 0.069), (0.281, 0, 0.134)], 0.041, feather, 12
    )
    ball(0.3, 0, 0.143, 0.079, 0.039, 0.051, feather)
    tube((0.334, 0, 0.142), (0.491, 0, 0.129), 0.019, bill, 9, 0.0017)
    for d in S:
        tube((-0.139, d * 0.026, -0.034), (-0.47, d * 0.027, -0.097), 0.009, bronze, 8, 0.005)
        for v in S:
            tube(
                (-0.47, d * 0.027, -0.097),
                (-0.563, d * 0.027 + 0.018 * v, -0.116),
                0.005,
                bronze,
                6,
                0.0021,
            )
    ob = flush("鹭 · 身首")
    ob.parent = root
    members = [ob]
    for d in S:

        def W(t, u):
            width = 0.24 * (1 - t**3.58)
            return (
                0.138 - 0.114 * t**2 - u * width,
                d * t * 0.79,
                0.116 * sin(t * pi * 1.24) - 0.026 * u,
            )

        v = [W(t, u) for t in np.linspace(0, 1, 21) for u in (0, 0.33, 0.66, 1)]
        add(
            v,
            [
                (4 * i + j, 4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j)
                for i in range(20)
                for j in range(3)
            ],
            feather,
            True,
        )
        for i in range(15):
            t = 0.07 + 0.06 * i
            p = Vector(W(t, 0.67))
            q = Vector(W(t + 0.069, 0.67))
            u = Vector(W(t + 0.055, 1))
            add(
                [p, q, u + Vector((-0.099, d * 0.042, -0.014)), u + Vector((-0.096, 0, -0.009))],
                [(0, 1, 2, 3)],
                tip if i % 4 == 0 else feather,
            )
        wing = flush("鹭 · 飞羽")
        wing.parent = root
        members.append(wing)
        for f in range(1, 125, 2):
            beat = 0.54 * sin(0.645 * f + f0) + 0.091 * sin(1.29 * f + f0)
            wing.rotation_euler.x = d * (0.14 + beat * (0.98 if f < 62 + k * 4 else 0.134))
            wing.keyframe_insert("rotation_euler", index=0, frame=f)
    for member in members:
        for f, value in [(1, False), (120, False), (121, True)]:
            member.hide_render = value
            member.keyframe_insert("hide_render", frame=f)


for j, (dx, dy, dz) in enumerate([(0, 0, 0), (3.88, 2.4, 1.2), (10, 1, -1.8), (14.7, 5.77, -0.42)]):
    egret(j, 214 + dx, -527 + dy, 28.1 + dz, j * 1.54, U(0.91, 1.19))
s.frame_set(1)
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.028
s.render.image_settings.quality = 100
s["片名"] = "梦回乾隆 · 长春园"
s["复原说明"] = "艺术复原。书房与西洋厅属于想象布景，研究出处见同目录制作手记。"
s["后期"] = "题字及音乐见景名.ass、混音.wav，由 finish.py 合成。"
b.context.preferences.filepaths.save_version = 0
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out / "Finery.blend"), compress=True, relative_remap=False)
