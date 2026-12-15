import bpy as b, bmesh, random as r, os, sys, math, time, itertools
from mathutils import Vector
from math import *
from pathlib import Path
import numpy as np

os.chdir(Path(__file__).resolve().parent)
r.seed(381)
U = r.uniform
C = r.choice
S = (-1, 1)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
cy = s.cycles
cy.device = "CPU"
cy.samples = 16
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.denoising_use_gpu = False
cy.max_bounces = 3
cy.diffuse_bounces = 1
cy.glossy_bounces = 2
cy.sample_clamp_indirect = 4
cy.blur_glossy = 0.7
cy.use_animated_seed = False
s.render.use_persistent_data = True
s.render.resolution_x = 2400
s.render.resolution_y = 1800
s.render.resolution_percentage = 100
s.render.fps = 24
s.render.image_settings.file_format = "PNG"
s.render.image_settings.compression = 12
s.render.image_settings.color_mode = "RGB"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
b.context.preferences.filepaths.save_version = 0


def group(name):
    global coll
    coll = b.data.collections.get(name)
    if not coll:
        coll = b.data.collections.new(name)
        (root if "root" in globals() else s.collection).children.link(coll)


group("临水阁  ·  蓬岛瑶台")


def node(t, k, **kw):
    n = t.nodes.new("ShaderNode" + k)
    for key, v in kw.items():
        n.inputs[key].default_value = v
    return n


def link(t, n, i, o, j):
    t.links.new(n.outputs[i], o.inputs[j])


def color(c):
    return (
        tuple((int(c[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
        if isinstance(c, str)
        else c
    )


def ramp(t, n, stops, idx=0):
    a = node(t, "ValToRGB")
    for i, (pos, c) in enumerate(stops):
        e = a.color_ramp.elements[i] if i < 2 else a.color_ramp.elements.new(pos)
        e.position = pos
        e.color = color(c)
    link(t, n, idx, a, 0)
    return a


def shader(a):
    return next(n for n in a.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, h, rough=0.52, metal=0, em=0):
    a = b.data.materials.new(name)
    a.use_nodes = True
    a.diffuse_color = color(h)
    q = shader(a)
    for k, v in zip(
        ["Base Color", "Roughness", "Metallic", "Emission Color", "Emission Strength"],
        [color(h), rough, metal, color(h), em],
    ):
        q.inputs[k].default_value = v
    return a


def surface(name, c1, c2, rough, scale, dist, stretch=(1, 1, 1), metal=0):
    a = material(name, c2, rough, metal)
    t = a.node_tree
    q = shader(a)
    tex = node(t, "TexCoord")
    w = node(t, "VectorMath")
    w.operation = "MULTIPLY"
    w.inputs[1].default_value = stretch
    link(t, tex, "Object", w, 0)
    n = node(t, "TexNoise", Scale=scale, Detail=4.2, Roughness=0.67)
    link(t, w, 0, n, 0)
    cr = ramp(t, n, [(0.265, c1), (0.74, c2)])
    link(t, cr, 0, q, "Base Color")
    fine = node(t, "TexNoise", Scale=scale * 13, Detail=2.4, Roughness=0.62)
    link(t, w, 0, fine, 0)
    bump = node(t, "Bump", Strength=0.42, Distance=dist)
    link(t, fine, 0, bump, "Height")
    link(t, bump, 0, q, "Normal")
    roughen = node(t, "MapRange")
    roughen.inputs[3].default_value = rough - 0.15
    roughen.inputs[4].default_value = rough + 0.18
    link(t, n, 0, roughen, 0)
    link(t, roughen, 0, q, "Roughness")
    return a


red = surface("大漆 · 朱砂", "461912", "b4361c", 0.31, 3, 0.0023, (4, 4, 0.45))
chest = surface("楠木油饰", "180e0b", "72311c", 0.46, 4.2, 0.0028, (0.35, 0.35, 3))
blue = surface("石青地仗", "0a2331", "215678", 0.53, 5, 0.0024)
jade = surface("石绿旋子", "143835", "377d70", 0.48, 6, 0.002)
gold = surface("铜鎏金", "884617", "f4c367", 0.32, 4, 0.0016, metal=0.77)
bronze = surface("包浆铜", "1f2824", "895729", 0.46, 5, 0.003, metal=0.66)
amber = surface("黄琉璃 · 蜜蜡", "874007", "efa32a", 0.255, 3, 0.0014)
green = surface("绿琉璃 · 翡翠", "0e302e", "38756a", 0.26, 3, 0.0016)
slate = surface("青筒瓦", "17252e", "535f63", 0.36, 3, 0.0022)
for a in [red, green, amber, gold]:
    shader(a).inputs["Coat Weight"].default_value = 0.26
    shader(a).inputs["Coat Roughness"].default_value = 0.18
limestone = surface("青白石 · 风化", "847867", "e0d7c0", 0.62, 2.4, 0.014)
gray = surface("水磨砖", "343734", "777670", 0.71, 3.4, 0.012)
edge = surface("石阶", "615e52", "b4ad97", 0.62, 2.8, 0.014)
bark = surface("松皮", "1e1712", "635443", 0.86, 3, 0.065, (2.8, 2.8, 0.52))
rock = surface("湖石", "252522", "807968", 0.78, 2, 0.054)
moss = surface("青苔", "192117", "5c5823", 0.88, 4, 0.033)
ground = surface("腐殖土", "201e12", "48501b", 0.91, 1.4, 0.055)
paper = material("绢窗透光", "ffae55", 0.82, em=0.86)
silk = material("宫灯红纱", "ff5118", 0.58, em=3.8)
silklight = material("灯芯", "ffb553", 0.52, em=6)


def twigmat(h):
    a = material("秋叶 · " + h, h, 0.67, em=0.085)
    shader(a).inputs["Specular IOR Level"].default_value = 0.21
    return a


foliage = [
    [twigmat(c) for c in h.split()]
    for h in [
        "14291e 223a20 3b5324 637036",
        "45290f 936019 cf8a16 f9bd27",
        "541e0e 852006 bd3d0d ec6310",
        "292f12 465019 6e7921 959631",
        "1b3527 304728 536634 6e7b30",
    ]
]
V = []
F = []
M = []
A = []
smooth = []


def add(v, f, a, sm=False):
    k = len(V)
    V.extend(v)
    F.extend([tuple(k + i for i in face) for face in f])
    if a not in A:
        A.append(a)
    M.extend([A.index(a)] * len(f))
    smooth.extend([sm] * len(f))


def place(data, xyz=(0, 0, 0), scale=(1, 1, 1), rot=0, name=None):
    obj = b.data.objects.new(name or data.name, data)
    obj.location = xyz
    obj.scale = scale
    obj.rotation_euler.z = rot
    coll.objects.link(obj)
    return obj


def flush(name, template=False):
    mesh = b.data.meshes.new(name)
    nv = len(V)
    nf = len(F)
    lengths = np.fromiter(map(len, F), np.int32, nf)
    mesh.vertices.add(nv)
    mesh.loops.add(int(lengths.sum()))
    mesh.polygons.add(nf)
    mesh.vertices.foreach_set("co", np.asarray(V, dtype="f").ravel())
    mesh.loops.foreach_set(
        "vertex_index", np.fromiter(itertools.chain.from_iterable(F), np.int32, int(lengths.sum()))
    )
    mesh.polygons.foreach_set("loop_start", np.cumsum(lengths, dtype="i") - lengths)
    for a in A:
        mesh.materials.append(a)
    mesh.polygons.foreach_set("material_index", np.array(M, dtype="i"))
    mesh.polygons.foreach_set("use_smooth", np.array(smooth, dtype="?"))
    mesh.update(calc_edges=True)
    V.clear()
    F.clear()
    M.clear()
    A.clear()
    smooth.clear()
    return mesh if template else place(mesh)


cube = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]


def box(x, y, z, l, d, h, a):
    add([(x + i * l * 0.5, y + j * d * 0.5, z + k * h * 0.5) for k in S for j in S for i in S], cube, a)


def beam(a, b, w, h, mat):
    u, v = Vector(a), Vector(b)
    n = (v - u).normalized()
    m = n.cross(Vector((0, 0, 1))).normalized()
    if not m.length:
        m = Vector((1, 0, 0))
    z = m.cross(n)
    add([p + m * i * w * 0.5 + z * j * h * 0.5 for j in S for i in S for p in (u, v)], cube, mat)


def tube(o, p, d, a, n=8, d2=None, sm=True):
    u = Vector(p) - Vector(o)
    if u.length < 0.00001:
        return
    u.normalize()
    v = u.orthogonal().normalized()
    h = u.cross(v)
    ring = [v * cos(i * tau / n) + h * sin(i * tau / n) for i in range(n)]
    add(
        [Vector(c) + t * rad for c, rad in ((o, d), (p, d if d2 == None else d2)) for t in ring],
        [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        + [tuple(reversed(range(n))), tuple(range(n, 2 * n))],
        a,
        sm,
    )


def lathe(x, y, z, prof, a, n=16):
    add(
        [
            (x + rr * cos(tau * i / n), y + rr * sin(tau * i / n), z + zz)
            for zz, rr in prof
            for i in range(n)
        ],
        [
            (j + i, j + (i + 1) % n, j + (i + 1) % n + n, j + i + n)
            for j in range(0, n * (len(prof) - 1), n)
            for i in range(n)
        ],
        a,
        True,
    )


def path(pts, w, a, n=7):
    for x, y in zip(pts, pts[1:]):
        tube(x, y, w, a, n)


def ico(sub):
    m = bmesh.new()
    bmesh.ops.create_icosphere(m, subdivisions=sub, radius=1)
    m.verts.index_update()
    return [tuple(v.co) for v in m.verts], [tuple(v.index for v in f.verts) for f in m.faces]


ico2 = ico(2)
ico3 = ico(3)


def ball(x, y, z, l, d, h, a, j=0, hi=False):
    vs, fs = ico3 if hi else ico2
    add(
        [
            (x + i * l * g, y + k * d * g, z + m * h * g)
            for i, k, m in vs
            for g in [U(1 - j, 1 + j) if j else 1]
        ],
        fs,
        a,
        True,
    )


def stamp(label):
    print(">>>", label, round(time.time() - start, 2), flush=True)


start = time.time()

root = coll
chalk = surface("白石 · 莲花浮雕", "bdb5a2", "e9dfc6", 0.63, 3.2, 0.004)
ruby = surface("紫檀", "290e09", "72331a", 0.32, 5, 0.0016, (3, 3, 0.61))
turq = material("孔雀蓝", "1b8790", 0.36, 0.08)
lapis = material("群青", "103b5a", 0.44)
ink = material("墨地", "0c1921", 0.37)
moon = material("月白", "c4dac8", 0.39)
honey = material("泥金", "e7ac42", 0.36, 0.48)
red2 = material("珊瑚", "d54322", 0.41)
light = material("暖绢窗", "f2bd79", 0.66, em=0.48)
green2 = surface("碧釉", "0b3d39", "26796b", 0.269, 2.9, 0.0014)
lip = surface("金黄釉", "9a4e0b", "f7ae28", 0.262, 3.4, 0.002)
cache = {}


def part(key, fn, at=(0, 0, 0), rot=0, scale=(1, 1, 1), bev=0):
    if key not in cache:
        assert not V, key
        fn()
        cache[key] = flush(key, True)
    obj = place(cache[key], at, scale, rot)
    if bev:
        md = obj.modifiers.new("构件棱口倒角", "BEVEL")
        md.width = bev
        md.segments = 2
        md.limit_method = "ANGLE"
        md.harden_normals = True
    return obj


def chain(points, rad, a, n=6, loop=False):
    if loop:
        points = points + [points[0]]
    verts = []
    for i, p in enumerate(points):
        u = Vector(points[min(i + 1, len(points) - 1)]) - Vector(points[max(i - 1, 0)])
        if loop and i in (0, len(points) - 1):
            u = Vector(points[1]) - Vector(points[-2])
        u.normalize()
        w = u.cross(Vector((0, 1, 0)))
        if w.length < 0.002:
            w = u.orthogonal()
        w.normalize()
        h = u.cross(w)
        verts.extend(Vector(p) + rad * (w * cos(tau * j / n) + h * sin(tau * j / n)) for j in range(n))
    add(
        verts,
        [
            (i + j, i + (j + 1) % n, i + (j + 1) % n + n, i + j + n)
            for i in range(0, len(verts) - n, n)
            for j in range(n)
        ],
        a,
        True,
    )


def ring(x, y, z, R, d, a, n=36):
    chain([(x + R * cos(tau * i / n), y, z + R * sin(tau * i / n)) for i in range(n)], d, a, 7, True)


def petals(x, y, z, R, n, a, deep=0.01):
    for k in range(n):
        t = tau * k / n
        pts = []
        for j in range(12):
            u = tau * j / 12
            q = (0.55 + 0.39 * cos(u)) * R
            h = sin(u) * R * 0.99 / n * 2
            pts.append((x + q * cos(t) - h * sin(t), y, z + q * sin(t) + h * cos(t)))
        add(
            pts + [(x + 0.57 * R * cos(t), y - deep, z + 0.57 * R * sin(t))],
            [(j, (j + 1) % 12, 12) for j in range(12)],
            a,
            True,
        )


def roundel(x, y, z, R, base, stroke):
    tube((x, y + 0.022, z), (x, y, z), R, base, 32, sm=False)
    ring(x, y - 0.003, z, R * 0.968, 0.009, stroke)
    ring(x, y - 0.005, z, R * 0.746, 0.004, stroke)
    petals(x, y - 0.009, z, R * 0.767, 8, stroke, 0.008)
    ball(x, y - 0.012, z, R * 0.17, 0.014, R * 0.17, stroke)


def scroll(x, y, z, R, a, d=0.008, mirror=1):
    chain(
        [
            (
                x + mirror * cos(j * 0.21) * R * (1 - j * 0.024),
                y,
                z + sin(j * 0.21) * R * (1 - j * 0.024),
            )
            for j in range(38)
        ],
        d,
        a,
        6,
    )


def prism(pts, mid, dep, a):
    n = len(pts)
    add(
        [(x, mid + k * dep * 0.5, z) for k in S for x, z in pts],
        [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        a,
    )


def jeweled(name, at, rot=0):
    return part(name, lambda: roundel(0, 0, 0, 0.104, blue, honey), at, rot)


def bevelbox(key, loc, dims, mat, rt=0, bv=0.008):
    return part(key, lambda: box(0, 0, 0, *dims, mat), loc, rt, bev=bv)


def coord(x, y, z, rot, u, v=0, dz=0):
    return x + u * cos(rot) - v * sin(rot), y + u * sin(rot) + v * cos(rot), z + dz


facades = [
    (0, -2.4, 0, (-3.9, -1.625, 1.625, 3.9)),
    (3.9, 0, pi / 2, (-2.4, 0, 2.4)),
    (0, 2.4, pi, (-3.9, -1.625, 1.625, 3.9)),
    (-3.9, 0, -pi / 2, (-2.4, 0, 2.4)),
]


def levels():
    group("01  台明  /  石阶与海墁")
    for z, w, d, h, m in [
        (0.079, 10.73, 7.73, 0.158, gray),
        (0.202, 10.64, 7.64, 0.086, edge),
        (0.308, 10.41, 7.41, 0.125, limestone),
        (0.728, 10.17, 7.17, 0.725, gray),
        (1.105, 10.43, 7.43, 0.124, limestone),
        (1.192, 10.62, 7.62, 0.105, edge),
    ]:
        bevelbox("台明线脚 %.3f" % z, (0, 0, z), (w, d, h), m, bv=0.015)
    for x, y, z, n, rt in [
        (0, -3.61, 0.737, 14, 0),
        (0, 3.61, 0.737, 14, pi),
        (5.105, 0, 0.737, 10, pi / 2),
        (-5.105, 0, 0.737, 10, -pi / 2),
    ]:
        for j in range(n):
            X, Y, Z = coord(x, y, z, rt, (j - (n - 1) / 2) * 0.725)
            bevelbox("束腰分块", (X, Y, Z), (0.716, 0.07, 0.702), edge, rt)
            part("束腰  ·  团花", lambda: roundel(0, -0.051, 0, 0.226, limestone, chalk), (X, Y, Z), rt)
            for sign in S:
                bevelbox(
                    "束腰立带",
                    coord(X, Y, Z, rt, sign * 0.315, -0.05),
                    (0.054, 0.035, 0.63),
                    limestone,
                    rt,
                )
    for i in range(14):
        for j in range(10):
            bevelbox(
                "海墁方砖",
                ((i - 6.5) * 0.756, (j - 4.5) * 0.756, 1.294),
                (0.752, 0.752, 0.105),
                limestone if i in (0, 13) or j in (0, 9) else edge,
                bv=0.004,
            )
    for j in range(9):
        z = 1.344 - j * 0.149
        y = -3.956 - j * 0.314
        bevelbox("踏跺  ·  级石", (0, y, z - 0.088), (3.36, 0.312, 0.175), limestone, bv=0.012)
        bevelbox("踏跺  ·  压边", (0, y - 0.138, z - 0.023), (3.39, 0.071, 0.049), chalk, bv=0.007)
        if j < 8:
            bevelbox("阶下砌块 %d" % j, (0, y, (z - 0.156) / 2), (3.37, 0.318, z - 0.156), edge)
    for k in S:

        def side():
            prism([(-1.47, 0), (1.44, 0), (1.44, 1.452), (-1.47, 0.116)], 0, 0.279, limestone)
            beam((-1.47, 0, 0.116), (1.44, 0, 1.452), 0.314, 0.092, chalk)

        part("踏跺垂带", side, (k * 1.813, -5.238, 0), pi / 2, bev=0.009)


def pillar():
    lathe(
        0,
        0,
        0,
        [
            (0, 0.14),
            (0.03, 0.144),
            (0.07, 0.119),
            (0.14, 0.093),
            (0.16, 0.108),
            (0.196, 0.088),
            (0.788, 0.088),
            (0.814, 0.111),
            (0.84, 0.11),
            (0.884, 0.084),
            (0.908, 0.135),
            (0.94, 0.114),
            (0.964, 0.082),
        ],
        chalk,
        8,
    )
    lathe(
        0,
        0,
        0,
        [(0.93, 0.01), (0.979, 0.096), (1.04, 0.105), (1.166, 0.042), (1.205, 0.002)],
        limestone,
        18,
    )
    for i in range(8):
        th = tau * i / 8
        tube(
            (0.073 * cos(th), 0.073 * sin(th), 0.969),
            (0.112 * cos(th), 0.112 * sin(th), 1.109),
            0.036,
            chalk,
            9,
            0.006,
        )


def baluster():
    for z, w, d, h in [
        (0.11, 1, 0.124, 0.109),
        (0.243, 1, 0.09, 0.054),
        (0.657, 1, 0.094, 0.069),
        (0.78, 1, 0.131, 0.095),
    ]:
        box(0, 0, z, w, d, h, chalk)
    for k in S:
        for j in range(4):
            u = k * (0.198 + j * 0.074)
            box(u, 0, 0.446, 0.031, 0.066, 0.38, limestone)
        beam((k * 0.138, 0, 0.632), (k * 0.311, 0, 0.453), 0.081, 0.039, chalk)
        beam((k * 0.138, 0, 0.267), (k * 0.311, 0, 0.453), 0.081, 0.039, chalk)
    roundel(0, -0.04, 0.446, 0.174, limestone, chalk)
    ring(0, 0, 0.446, 0.189, 0.027, limestone)


def rails():
    group("02  汉白石  /  望柱与透雕栏板")
    seen = set()
    for x, y, R, x0, x1, n in [
        (0, -3.562, 0, -5.032, -1.822, 3),
        (0, -3.562, 0, 1.822, 5.032, 3),
        (0, 3.562, pi, -5.032, 5.032, 9),
        (5.032, 0, pi / 2, -3.562, 3.562, 6),
        (-5.032, 0, -pi / 2, -3.562, 3.562, 6),
    ]:
        w = (x1 - x0) / n
        for j in range(n + 1):
            pos = coord(x, y, 1.343, R, x0 + j * w)
            key = tuple(round(v, 3) for v in pos)
            if key not in seen:
                part("望柱  ·  莲苞头", pillar, pos, R)
                seen.add(key)
            if j < n:
                part(
                    "透雕  ·  团莲栏板",
                    baluster,
                    coord(x, y, 1.343, R, x0 + (j + 0.5) * w),
                    R,
                    (w - 0.10, 1, 1),
                )


def column():
    lathe(
        0,
        0,
        0,
        [
            (0, 0.301),
            (0.068, 0.301),
            (0.079, 0.273),
            (0.104, 0.273),
            (0.132, 0.302),
            (0.193, 0.293),
            (0.235, 0.254),
            (0.254, 0.226),
            (0.304, 0.222),
            (0.32, 0.248),
            (0.348, 0.24),
            (0.37, 0.174),
        ],
        limestone,
        48,
    )
    for i in range(24):
        t = tau * i / 24
        tube(
            (0.287 * cos(t), 0.287 * sin(t), 0.153),
            (0.222 * cos(t), 0.222 * sin(t), 0.261),
            0.027,
            chalk,
            8,
            0.01,
        )
    lathe(0, 0, 0, [(0.343, 0.206), (0.5, 0.205), (2.685, 0.182), (3.214, 0.184)], red, 48)
    for z, d, h, a in [
        (0.361, 0.216, 0.044, bronze),
        (0.407, 0.207, 0.012, gold),
        (2.596, 0.193, 0.032, gold),
        (2.628, 0.195, 0.133, blue),
        (2.663, 0.197, 0.009, turq),
        (2.732, 0.196, 0.016, gold),
        (2.758, 0.202, 0.042, red),
        (2.799, 0.212, 0.012, gold),
    ]:
        lathe(0, 0, z, [(0, d - 0.019), (0.004, d), (h - 0.003, d), (h, d - 0.019)], a, 40)
    for i in range(24):
        ball(0.197 * cos(i * tau / 24), 0.197 * sin(i * tau / 24), 2.697, 0.012, 0.012, 0.012, honey)


def pillars():
    group("03  木构  /  鼓镜柱础与收分檐柱")
    for x in (-3.9, -1.625, 1.625, 3.9):
        for y in (-2.4, 2.4):
            part("朱漆檐柱  ·  覆莲柱础", column, (x, y, 1.345))
    for x in S:
        part("朱漆檐柱  ·  覆莲柱础", column, (3.9 * x, 0, 1.345))


def screen():
    # 0.52 by 2.71 m folding leaf, framed lower panels and open lattice
    for k in S:
        box(k * 0.232, 0, 1.347, 0.051, 0.086, 2.694, ruby)
        box(k * 0.206, -0.044, 1.33, 0.011, 0.017, 2.59, gold)
    for zz in (0.05, 0.84, 1.05, 2.4, 2.632):
        box(0, 0, zz, 0.45, 0.081, 0.073, ruby)
    for zz in (0.1, 0.775, 0.901, 0.993, 1.11, 2.34, 2.462, 2.58):
        box(0, -0.042, zz, 0.408, 0.017, 0.012, gold)
    box(0, 0, 0.44, 0.439, 0.042, 0.741, red)
    box(0, -0.033, 0.44, 0.344, 0.028, 0.567, ruby)
    roundel(0, -0.053, 0.444, 0.138, blue, gold)
    for k in S:
        for m in S:
            scroll(k * 0.088, -0.052, 0.448 + m * 0.204, 0.059, gold, 0.005, k)
    for j in range(3):
        z = 1.31 + j * 0.413
        for a in range(8):
            t = tau * a / 8
            for e in S:
                beam(
                    (0.087 * cos(t), -0.017, z + 0.087 * sin(t)),
                    (
                        0.205 * cos(t) + e * 0.083 * sin(t),
                        -0.017,
                        z + 0.205 * sin(t) - e * 0.083 * cos(t),
                    ),
                    0.034,
                    0.015,
                    ruby,
                )
        ring(0, -0.023, z, 0.084, 0.012, chest, 8)
        ring(0, -0.033, z, 0.059, 0.006, honey, 8)
        for k in S:
            box(0, -0.005, z + 0.197 * k, 0.43, 0.048, 0.018, ruby)
    for j in range(5):
        for h in (0.948, 2.527):
            box((j - 2) * 0.079, 0, h, 0.017, 0.055, 0.143, ruby)
    for j in S:
        tube((j * 0.222, -0.048, 0.924), (j * 0.222, -0.048, 1.024), 0.019, bronze, 10)
        ring(j * 0.167, -0.066, 0.955, 0.029, 0.0064, gold, 18)


def screens():
    group("04  檐装  /  隔扇与步步锦")
    for x, y, rt, cuts in facades:
        for i, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            if i == 1 and len(cuts) == 4 and y < 0:
                continue
            w = hi - lo - 0.256
            num = round(w / 0.51)
            for j in range(num):
                u = lo + 0.128 + w * (j + 0.5) / num
                pos = coord(x, y, 1.395, rt, u, 0.042)
                part("雕花隔扇  ·  八角锦", screen, pos, rt, (w / num / 0.523, 1, 1))
                if y > 2 or abs(x) > 3:
                    bevelbox(
                        "内衬绢  ·  %.2f" % w,
                        coord(x, y, 1.395, rt, u, 0.098, 1.71),
                        (w / num, 0.014, 1.956),
                        light,
                        rt,
                        0.002,
                    )
                    part(
                        "隔扇背框  ·  八角锦",
                        screen,
                        coord(x, y, 1.395, rt, u, 0.153),
                        rt + pi,
                        (w / num / 0.523, 1, 1),
                    )
            bevelbox(
                "地栿  ·  %.2f" % w,
                coord(x, y, 1.395, rt, (lo + hi) * 0.5),
                (w + 0.12, 0.172, 0.099),
                ruby,
                rt,
            )


def lintel(length):
    w = length
    box(0, 0, 0.063, w, 0.304, 0.309, red)
    box(0, -0.014, 0.098, w, 0.309, 0.229, lapis)
    for z, m, h in [
        (-0.083, chest, 0.083),
        (-0.028, gold, 0.023),
        (0.013, turq, 0.021),
        (0.188, honey, 0.012),
        (0.22, jade, 0.041),
        (0.266, red, 0.054),
        (0.298, gold, 0.012),
    ]:
        box(0, 0, z, w, 0.353, h, m)
    roundel(0, -0.188, 0.094, 0.134, blue, honey)
    for k in S:
        for h in (-1, 1):
            chain(
                [
                    (k * 0.136, -0.18, 0.093 + h * 0.014),
                    (k * 0.228, -0.18, 0.092 + h * 0.085),
                    (k * (w / 2 - 0.254), -0.18, 0.092 + h * 0.085),
                ],
                0.007,
                gold,
            )
        for j in range(ceil((w * 0.5 - 0.369) / 0.156)):
            X = 0.277 + 0.153 * j
            scroll(k * X, -0.183, 0.094, 0.066, turq, 0.009, k)
            ball(k * X, -0.189, 0.094, 0.016, 0.008, 0.016, honey)
        # fretwork corner braces
        ox = k * (w / 2 - 0.076)
        pts = [
            (ox - k * q, -0.102 + z)
            for q, z in [
                (0, 0),
                (0.666, 0),
                (0.62, -0.074),
                (0.48, -0.081),
                (0.426, -0.147),
                (0.318, -0.176),
                (0.231, -0.295),
                (0.197, -0.415),
                (0.115, -0.46),
                (0, -0.471),
            ]
        ]
        prism(pts, 0, 0.199, jade)
        for t in (0, 0.029):
            chain([(u, -0.109, v + t) for u, v in pts[1:-1]], 0.009, honey)
        scroll(ox - k * 0.225, -0.122, -0.228, 0.091, honey, 0.011, k)
        beam((ox, 0, -0.62), (ox - k * 0.684, 0, -0.073), 0.156, 0.074, red)


def gong():
    for level in range(3):
        z = 0.219 * level
        w = 0.48 + 0.361 * level
        v = -level * 0.192
        box(0, v + 0.05, z + 0.047, 0.204, 0.24, 0.101, red)
        box(0, v + 0.04, z + 0.101, 0.253, 0.27, 0.039, blue)
        box(0, v + 0.037, z + 0.123, 0.251, 0.274, 0.012, gold)

        def arm(wid):
            return [
                (-wid / 2, 0.24),
                (wid / 2, 0.24),
                (wid / 2, 0.17),
                (0.43 * wid, 0.153),
                (0.397 * wid, 0.118),
                (0.334 * wid, 0.099),
                (0.23 * wid, 0.083),
                (0.16 * wid, 0.042),
                (-0.16 * wid, 0.042),
                (-0.23 * wid, 0.083),
                (-0.334 * wid, 0.099),
                (-0.397 * wid, 0.118),
                (-0.43 * wid, 0.153),
                (-wid / 2, 0.17),
            ]

        prism([(x, z + h) for x, h in arm(w)], v, 0.144, (jade, blue, jade)[level])
        for k in S:
            box(k * (w / 2 - 0.058), v, z + 0.253, 0.149, 0.197, 0.059, red)
            box(k * (w / 2 - 0.058), v, z + 0.291, 0.166, 0.224, 0.028, turq)
            box(k * (w / 2 - 0.058), v, z + 0.206, 0.144, 0.166, 0.011, honey)
            chain(
                [
                    (k * w * h, v - 0.076, z + u)
                    for h, u in [
                        (0.15, 0.072),
                        (0.23, 0.103),
                        (0.34, 0.122),
                        (0.41, 0.153),
                        (0.48, 0.177),
                    ]
                ],
                0.006,
                honey,
            )
            for j in range(3):
                box(
                    k * (w / 2 - 0.058),
                    v - 0.103,
                    z + 0.254 + (j - 1) * 0.014,
                    0.116,
                    0.006,
                    0.004,
                    gold,
                )
        beam((0, 0.19, z + 0.169), (0, v - 0.281, z + 0.166), 0.127, 0.127, blue)
        box(0, v - 0.281, z + 0.166, 0.143, 0.019, 0.134, gold)
        box(0, v - 0.298, z + 0.166, 0.124, 0.016, 0.116, jade)
        petals(0, v - 0.313, z + 0.166, 0.051, 6, honey)
    beam((0, 0.126, 0.07), (0, -0.854, 0.449), 0.098, 0.104, red)
    box(0, -0.823, 0.465, 0.128, 0.096, 0.055, bronze)


def brackets():
    group("05  斗拱  /  柱头科与平身科")
    for x, y, rt, cuts in facades:
        for j, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            w = hi - lo
            for k in range(3 if w > 3 else 2):
                u = lo + k * w / (3 if w > 3 else 2)
                part("斗拱  ·  三层出跳", gong, coord(x, y, 4.485, rt, u, -0.018), rt)
            part(
                "枋心彩画  ·  雀替 %.3f" % w,
                lambda: lintel(w),
                coord(x, y, 4.188, rt, (lo + hi) / 2),
                rt,
            )
        part("斗拱  ·  三层出跳", gong, coord(x, y, 4.485, rt, cuts[-1], -0.018), rt)
        bevelbox(
            "走马板 %.2f" % cuts[-1],
            coord(x, y, 4.876, rt, 0, 0.202),
            (2 * cuts[-1] + 0.164, 0.099, 0.839),
            blue,
            rt,
        )
        for j, (off, h, d, H, a) in enumerate(
            [
                (-0.476, 5.23, 0.239, 0.124, jade),
                (-0.526, 5.32, 0.214, 0.072, gold),
                (-0.579, 5.404, 0.244, 0.134, blue),
            ]
        ):
            bevelbox(
                "挑檐枋 %d · %.2f" % (j, cuts[-1]),
                coord(x, y, h, rt, 0, off),
                (2 * cuts[-1] - off * 2 + 0.35, d, H),
                a,
                rt,
            )


def plaque():
    group("06  匾与宫灯")
    for i, (w, h, Y, a) in enumerate(
        [
            (2.57, 0.844, -2.817, ruby),
            (2.48, 0.769, -2.883, gold),
            (2.406, 0.694, -2.928, blue),
            (2.326, 0.628, -2.961, honey),
            (2.29, 0.591, -2.972, ink),
        ]
    ):
        bevelbox("匾额 · 第%d进" % (i + 1), (0, Y, 4.475), (w, 0.079, h), a, bv=0.016)
    for j in S:
        for i in S:
            part(
                "匾角莲饰",
                lambda: roundel(0, 0, 0, 0.044, bronze, gold),
                (j * 1.19, -2.983, 4.475 + i * 0.341),
            )
        tube((j * 0.916, -2.864, 4.797), (j * 0.916, -2.864, 5.263), 0.025, bronze, 12)
    flush("匾额系件")
    ft = b.data.fonts.load(os.environ["QIANLONG_FONT"]) if os.getenv("QIANLONG_FONT") else None
    for i, c in enumerate("臺瑤島蓬" if ft else ""):
        cv = b.data.curves.new("浮雕金字 · " + c, "FONT")
        cv.body = c
        cv.align_x = "CENTER"
        cv.align_y = "CENTER"
        cv.size = 0.477
        cv.font = ft
        cv.extrude = 0.013
        cv.bevel_depth = 0.003
        cv.materials.append(gold)
        obj = place(cv, ((i - 1.5) * 0.535, -3.017, 4.478))
        obj.rotation_euler.x = pi / 2
    for x, y, rt, cuts in facades:
        for j, (l, h) in enumerate(zip(cuts, cuts[1:])):
            if h - l > 3:
                continue
            pos = coord(x, y, 3.641, rt, (l + h) / 2, -0.412)
            part("十六骨宫灯  ·  垂穗", lambda: lantern(0, 0, 0, 0.294), pos, rt)
            part(
                "宫灯横挑",
                lambda: beam((0, 0.412, 0.697), (0, -0.07, 0.697), 0.057, 0.057, bronze),
                pos,
                rt,
            )


def lantern(x, y, z, radius=0.26):
    R = radius
    lathe(
        x,
        y,
        z,
        [
            (-1.08 * R, 0.31 * R),
            (-0.94 * R, 0.67 * R),
            (-0.69 * R, 0.91 * R),
            (0, R),
            (0.69 * R, 0.91 * R),
            (0.94 * R, 0.67 * R),
            (1.08 * R, 0.31 * R),
        ],
        silk,
        24,
    )
    for j in S:
        for t, d, c in [(1, 0.59, bronze), (0.92, 0.71, gold), (1.13, 0.36, gold)]:
            tube((x, y, z + j * R * t - 0.019), (x, y, z + j * R * t + 0.019), R * d, c, 20)
    for sign in S:
        for j in range(2):
            rad = R * (0.868 - j * 0.018)
            t = sign * (0.75 + j * 0.036) * R
            lathe(x, y, z, [(t - 0.002, rad), (t + 0.002, rad)], gold, 32)
    for m in range(16):
        u = cos(tau * m / 16)
        v = sin(tau * m / 16)
        path(
            [
                (x + u * R * q, y + v * R * q, z + R * w)
                for q, w in [(0.7, -0.93), (0.92, -0.68), (1.01, 0), (0.92, 0.68), (0.7, 0.93)]
            ],
            0.0038,
            red,
            4,
        )
    tube((x, y, z - 1.1 * R), (x, y, z + 2.42 * R), 0.015, bronze)
    ball(x, y, z - 1.34 * R, 0.045, 0.045, 0.055, gold)
    for j in range(24):
        th = j * tau / 24
        tube(
            (x + 0.021 * cos(th), y + 0.021 * sin(th), z - 1.42 * R),
            (x + 0.048 * cos(th), y + 0.048 * sin(th), z - R * (2.351 + 0.06 * sin(j * 4))),
            0.0057,
            red,
            4,
        )
    tube((x, y, z - 1.42 * R), (x, y, z - 1.6 * R), 0.032, gold, 10, 0.03)
    for j in range(24):
        a = j * tau / 24
        b = (j + 1) * tau / 24
        for k in S:

            def ribbon(t, v):
                return x + 0.863 * R * cos(t), y + 0.863 * R * sin(t), z + k * R * (0.776 + v)

            tube(ribbon(a, -0.036), ribbon(b, 0.05), 0.003, gold, 4)
            tube(ribbon(a, 0.05), ribbon(b, -0.036), 0.003, gold, 4)


L, D, H, Z = 5.816, 4.316, 3.135, 5.783


def ceiling():
    group("07  藻井与天花")
    bevelbox("平棊", (0, 0, 5.354), (8.57, 5.67, 0.158), chest)
    for x in range(-4, 5):
        for y in range(-2, 3):

            def coffer():
                box(0, 0, 0, 0.89, 0.89, 0.06, blue)
                for k in S:
                    for h, a, q in [(0, red, 0.052), (-0.046, gold, 0.022)]:
                        box(0.447 * k, 0, h, 0.04, 0.9, q, a)
                        box(0, 0.447 * k, h, 0.90, 0.04, q, a)
                for R, a in [(0.365, jade), (0.317, gold), (0.28, turq)]:
                    lathe(0, 0, -0.043, [(-0.019, R - 0.02), (-0.04, R), (-0.023, R + 0.019)], a, 24)
                for i in range(12):
                    dx = cos(tau * i / 12)
                    dy = sin(tau * i / 12)
                    tube(
                        (dx * 0.064, dy * 0.064, -0.061),
                        (dx * 0.247, dy * 0.247, -0.043),
                        0.024,
                        honey,
                        8,
                        0.048,
                    )
                ball(0, 0, -0.063, 0.097, 0.097, 0.049, gold)

            part("平棊  ·  团莲", coffer, (x * 0.902, y * 0.902, 5.24))
    for j in S:
        bevelbox("梁架  ·  穿枋", (j * 1.62, 0, 5.08), (0.213, 5.52, 0.286), red)
        bevelbox("梁架  ·  沥粉贴金", (j * 1.62, 0, 4.931), (0.218, 5.524, 0.025), gold)
    # raised beam roof frame
    for j in S:
        for x in [-3.86, -1.55, 1.55, 3.86]:
            bevelbox("瓜柱 · 下层", (x, j * 2.39, 5.702), (0.24, 0.244, 0.602), red)
            bevelbox("坐斗 · 梁下", (x, j * 2.39, 5.943), (0.346, 0.347, 0.104), jade)
    for x in [-3.86, -1.55, 1.55, 3.86]:
        bevelbox("五架梁", (x, 0, 6.084), (0.229, 5.262, 0.211), ruby)
        for k in S:
            bevelbox("承檩木", (x, k * 2.39, 6.214), (0.321, 0.271, 0.121), red)
    for x in [-2.707, -1.52, 1.52, 2.707]:
        for k in S:
            bevelbox("瓜柱 · 上层", (x, k * 1.23, 6.564), (0.174, 0.196, 0.761), red)
            bevelbox("坐斗 · 上层", (x, k * 1.23, 6.941), (0.23, 0.296, 0.115), jade)
        bevelbox("三架梁", (x, 0, 7.084), (0.193, 2.921, 0.193), ruby)
    for k in S:
        bevelbox("纵向承梁", (0, k * 1.23, 6.095), (7.932, 0.24, 0.171), ruby)
        for j, (y, z, x) in enumerate([(2.39, 6.335, 3.912), (1.23, 7.275, 2.792)]):
            tube((-x, y * k, z), (x, y * k, z), 0.119, chest, 20)
            flush("桁檩")
        bevelbox("脊瓜柱", (k * 1.518, 0, 7.753), (0.181, 0.199, 1.156), red)
        for j in S:
            beam((k * 1.518, 0, 8.166), (k * 1.518, j * 0.818, 7.176), 0.115, 0.124, ruby)
        flush("叉手")
    tube((-1.62, 0, 8.391), (1.62, 0, 8.391), 0.125, chest, 24)
    flush("桁檩与叉手")


def eaveheight(v, q):
    t = v / D
    return (
        H * (0.34 * t + 0.66 * t * t)
        + 0.757 * (max(0, 1 - (v + q) / D) ** 3.45) * max(0, 1 - t) ** 0.72
    )


def roofpt(w, u, v, dz=0):
    return (u, v, eaveheight(v, max(0, w - abs(u) - v)) + dz)


def roofskin(w):
    N = 86
    for j in range(23):
        a = D * j / 23
        h = D * (j + 1) / 23
        add(
            [roofpt(w, (w - d) * (-1 + 2 * i / N), d, -0.059) for d in (a, h) for i in range(N + 1)],
            [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)],
            green2,
            True,
        )
        add(
            [roofpt(w, (w - d) * (-1 + 2 * i / N), d, -0.154) for d in (a, h) for i in range(N + 1)],
            [(i, N + 1 + i, N + 2 + i, i + 1) for i in range(N)],
            chest,
            True,
        )


def tile_strip(w, i, n):
    u = -w + (i + 0.5) * 2 * w / n
    lim = min(D, w - abs(u))
    tiles = ceil(lim / 0.332)
    for j in range(tiles):
        start = lim * j / tiles
        end = lim * (j + 1) / tiles
        ns = 10
        vv = []
        for v, radius, flange in [
            (start - 0.014, 0.067, -0.006),
            (start - 0.014, 0.076, 0.014),
            (start, 0.078, 0.014),
            (start + 0.027, 0.07, 0),
            (end + 0.017, 0.065, 0),
        ]:
            for k in range(ns + 1):
                t = k * pi / ns
                vv.append(roofpt(w, u + radius * cos(t), v, -0.043 + 0.096 * sin(t) + flange))
        add(
            vv,
            [
                (j + i, j + i + ns + 1, j + i + ns + 2, j + i + 1)
                for j in range(0, len(vv) - ns - 1, ns + 1)
                for i in range(ns)
            ],
            green2,
            True,
        )
        v = lim * j / tiles
        if i < n - 1 and v < w - abs(u + 0.1):
            ww = w / n
            add(
                [
                    roofpt(w, u + ww + q * 0.057, b, -0.047 + q * q * 0.023 + dz)
                    for b, dz in [(v - 0.012, 0.004), (v + 0.021, 0), (min(end + 0.012, D), -0.008)]
                    for q in (-1, -0.5, 0, 0.5, 1)
                ],
                [(jj + k, jj + k + 1, jj + k + 6, jj + k + 5) for k in range(4) for jj in (0, 5)],
                green,
                True,
            )


def eaves(w, n):
    for j in range(n):
        p = -w + j * 2 * w / n
        q = p + 2 * w / n
        u = (p + q) / 2
        for depth, height, thick, a in [
            (-0.142, 0.102, 0.149, green),
            (-0.229, 0.081, 0.154, red),
            (-0.286, 0.042, 0.166, honey),
            (-0.361, 0.11, 0.147, blue),
        ]:
            beam(roofpt(w, p, 0, depth), roofpt(w, q, 0, depth), thick, height, a)
        v = min(2.15, w - abs(u))
        if v > 0.13:
            beam(roofpt(w, u, -0.012, -0.358), roofpt(w, u, v, -0.279), 0.121, 0.114, red)
            tube(roofpt(w, u, 0.016, -0.439), roofpt(w, u, v, -0.422), 0.066, blue, 14)
            tube(roofpt(w, u, -0.064, -0.442), roofpt(w, u, 0.041, -0.439), 0.061, red, 14)


def endcap():
    tube((0, -0.01, 0), (0, 0.139, 0), 0.096, green2, 24, sm=False)
    ring(0, -0.021, 0, 0.081, 0.012, lip, 28)
    tube((0, -0.034, 0), (0, -0.008, 0), 0.069, jade, 24, sm=False)
    petals(0, -0.037, 0, 0.066, 8, honey, 0.008)
    ball(0, -0.044, 0, 0.012, 0.009, 0.012, gold)
    ring(0, 0.042, -0.398, 0.049, 0.006, honey, 18)
    petals(0, 0.039, -0.398, 0.045, 6, turq, 0.009)


def drip():
    pts = [
        (-0.083, 0.01),
        (0.083, 0.01),
        (0.069, -0.058),
        (0.031, -0.099),
        (0, -0.136),
        (-0.031, -0.099),
        (-0.069, -0.058),
    ]
    prism(pts, 0, 0.099, green2)
    chain([(x, -0.051, z) for x, z in pts[1:] + pts[:1]], 0.005, lip)
    petals(0, -0.052, -0.043, 0.038, 6, gold)


def beast(style):
    # small seated, horned roof figure on a glazed plinth
    a = lip if style else green2
    box(0, 0, 0.036, 0.236, 0.327, 0.143, a)
    box(0, 0, -0.026, 0.187, 0.316, 0.076, a)
    ball(0, 0.017, 0.201, 0.106, 0.146, 0.139, a)
    ball(0, -0.091, 0.277, 0.073, 0.095, 0.111, a)
    ball(0, -0.116, 0.38, 0.11, 0.096, 0.096, a)
    ball(0, -0.215, 0.36, 0.075, 0.059, 0.047, a)
    for j in S:
        tube((j * 0.066, -0.076, 0.42), (j * 0.083, 0.015, 0.533), 0.032, a, 10, 0.006)
        ball(j * 0.066, -0.187, 0.405, 0.024, 0.022, 0.018, gold)
        ball(j * 0.064, -0.204, 0.408, 0.009, 0.008, 0.009, ink)
        tube((j * 0.061, -0.092, 0.246), (j * 0.061, -0.132, 0.111), 0.029, a, 9, 0.035)
        ball(j * 0.061, -0.124, 0.111, 0.047, 0.054, 0.04, a)
        ball(j * 0.059, 0.103, 0.172, 0.069, 0.078, 0.096, a)
        for m in range(4):
            ball(j * 0.085, -0.042 + m * 0.044, 0.308 - 0.018 * m, 0.032, 0.056, 0.043, a)
    if style:
        chain(
            [
                (0, 0.106, 0.172),
                (0, 0.205, 0.254),
                (0, 0.202, 0.365),
                (0, 0.154, 0.389),
                (0, 0.117, 0.35),
            ],
            0.027,
            a,
        )
    else:
        for j in S:
            tube((j * 0.055, 0, 0.286), (j * 0.11, 0.216, 0.473), 0.062, a, 9, 0.003)


def dragon():
    # ridge finials with pierced curls, paired eyes, scales, layered crest
    prism(
        [
            (-0.27, 0),
            (0.21, 0),
            (0.3, 0.35),
            (0.266, 0.543),
            (0.146, 0.755),
            (-0.044, 0.902),
            (-0.394, 1.024),
            (-0.218, 0.716),
            (-0.169, 0.52),
            (-0.269, 0.363),
            (-0.45, 0.254),
            (-0.43, 0.134),
        ],
        0,
        0.241,
        green,
    )
    ball(-0.392, 0, 1.094, 0.067, 0.097, 0.061, lip)
    ball(0.013, 0, 0.293, 0.299, 0.21, 0.265, green2)
    ball(-0.262, 0, 0.237, 0.183, 0.222, 0.144, green2)
    for k in S:
        chain(
            [
                (0.131, k * 0.129, 0.241),
                (0.235, k * 0.122, 0.548),
                (0.116, k * 0.103, 0.786),
                (-0.308, k * 0.058, 0.971),
                (-0.392, k * 0.033, 1.094),
            ],
            0.052,
            lip,
            10,
        )
        ball(-0.138, k * 0.164, 0.428, 0.107, 0.062, 0.091, green2)
        ball(-0.151, k * 0.209, 0.437, 0.056, 0.031, 0.053, gold)
        ball(-0.168, k * 0.238, 0.44, 0.023, 0.017, 0.028, ink)
        for j in range(4):
            tube(
                (-0.42 + j * 0.063, k * 0.175, 0.22),
                (-0.413 + j * 0.063, k * 0.176, 0.146),
                0.024,
                lip,
                8,
                0.002,
            )
        for j in range(6):
            tube(
                (0.147, k * 0.11, 0.27 + j * 0.067),
                (0.428 - j * 0.027, k * 0.083, 0.28 + j * 0.088),
                0.056,
                green2,
                10,
                0.008,
            )
        for j in range(5):
            scroll(0.056 - 0.022 * j, k * (0.209 - 0.018 * j), 0.274 + 0.105 * j, 0.082, gold, 0.009)
        chain(
            [
                (-0.307, k * 0.18, 0.263),
                (-0.441, k * 0.25, 0.357),
                (-0.46, k * 0.27, 0.416),
                (-0.419, k * 0.263, 0.447),
            ],
            0.013,
            gold,
        )


def bell():
    tube((0, 0, 0), (0, 0, -0.31), 0.008, bronze)
    for j in range(5):
        ring(0, 0, -0.045 - j * 0.05, 0.029, 0.005, gold, 14)
    lathe(
        0,
        0,
        -0.28,
        [
            (-0.231, 0.123),
            (-0.208, 0.128),
            (-0.167, 0.096),
            (-0.064, 0.074),
            (-0.029, 0.036),
            (0, 0.013),
        ],
        bronze,
        32,
    )
    for p, R in [(-0.492, 0.127), (-0.461, 0.105), (-0.37, 0.085)]:
        lathe(0, 0, p, [(0, R), (0.009, R)], honey, 32)
    tube((0, 0, -0.47), (0, 0, -0.683), 0.006, bronze)
    prism([(0, -0.613), (0.06, -0.733), (0, -0.846), (-0.06, -0.733)], 0, 0.009, bronze)
    ball(0, 0, -0.52, 0.029, 0.029, 0.029, gold)


def roofbuild():
    group("08  瓦作  /  筒瓦与仰瓦")
    for x, y, w, rt, label in [
        (0, -D, L, 0, "正"),
        (L, 0, D, pi / 2, "东"),
        (0, D, L, pi, "背"),
        (-L, 0, D, -pi / 2, "西"),
    ]:
        key = "长坡" if w == L else "短坡"
        n = round(2 * w / 0.203)
        group("08  瓦作  /  筒瓦与仰瓦")
        part("望板 · " + key, lambda: roofskin(w), (x, y, Z), rt)
        for j in range(n):
            u = -w + (j + 0.5) * 2 * w / n
            part(key + "瓦垄 %02d" % (j + 1), lambda: tile_strip(w, j, n), (x, y, Z), rt)
        group("09  檐口  /  飞椽瓦当与滴水")
        part(key + " · 椽头与连檐", lambda: eaves(w, n), (x, y, Z), rt)
        for j in range(n):
            u = -w + (j + 0.5) * 2 * w / n
            part(
                "莲纹瓦当", endcap, coord(x, y, Z, rt, u, -0.122, eaveheight(0, w - abs(u)) - 0.052), rt
            )
            if j < n - 1:
                u += w / n
                part(
                    "如意滴水",
                    drip,
                    coord(x, y, Z, rt, u, -0.098, eaveheight(0, w - abs(u)) - 0.061),
                    rt,
                )
    group("10  脊饰  /  正吻走兽与风铎")
    for i in S:
        for k in S:
            rt = atan2(i, -k)

            def P(v, h=0):
                return i * (L - v), k * (D - v), Z + eaveheight(v, 0) + h

            for dz, rad, m in [
                (-0.205, 0.174, green2),
                (0.048, 0.161, green),
                (0.171, 0.127, green2),
                (0.287, 0.044, lip),
            ]:
                chain([P(D * j / 46, dz) for j in range(47)], rad, m, 12)
            chain(
                [P(0.47, 0.24), P(0.1, 0.273), P(0, 0.369), P(-0.09, 0.531), P(-0.09, 0.616)],
                0.069,
                lip,
                10,
            )
            ball(*P(0.018, 0.044), 0.201, 0.201, 0.234, green2, 0, True)
            ball(*P(-0.003, 0.175), 0.134, 0.134, 0.147, green2, 0, True)
            ball(*P(-0.09, 0.609), 0.068, 0.068, 0.072, lip)
            flush("垂脊 · 戗脊")
            part("戗脊面  ·  团花", lambda: roundel(0, 0, 0, 0.133, green, gold), P(-0.097, 0.081), rt)
            for t in range(6):
                part(
                    "瑞兽  ·  狮" if t % 2 else "瑞兽  ·  羽",
                    lambda: beast(t % 2),
                    P(0.206 + t * 0.281, 0.303),
                    rt,
                )
            part("檐铃  ·  风铎", bell, P(0.08, -0.359), rt)
    R = L - D
    for z, d, h, a in [
        (0.065, 0.385, 0.273, green),
        (0.235, 0.458, 0.091, lip),
        (0.312, 0.236, 0.071, green2),
    ]:
        bevelbox("正脊 · %.3f" % z, (0, 0, Z + H + z), (2 * R + 0.253, d, h), a, bv=0.021)
    for i in S:
        part("正吻  ·  龙首卷尾", dragon, (i * R, 0, Z + H), 0 if i > 0 else pi)
        for m in range(-4, 5):
            part(
                "脊花  ·  缠枝莲",
                lambda: roundel(0, 0, 0, 0.086, jade, honey),
                (m * 0.211, i * 0.203, Z + H + 0.074),
                0 if i < 0 else pi,
            )


def furnish():
    group("11  内檐  /  翘头案与陈设")

    def desk():
        for k in S:
            for j in S:
                beam((k * 0.932, j * 0.289, 0), (k * 0.858, j * 0.249, 0.847), 0.081, 0.077, ruby)
                box(k * 0.929, j * 0.289, 0.046, 0.093, 0.094, 0.072, bronze)
                beam((k * 0.877, j * 0.258, 0.469), (k * 0.565, j * 0.257, 0.749), 0.059, 0.053, ruby)
            for dz in (0.194, 0.302, 0.684):
                box(k * (0.924 - dz * 0.067), 0, dz, 0.054, 0.551, 0.053, ruby)
            box(0, k * 0.259, 0.733, 1.894, 0.064, 0.13, ruby)
            box(0, k * 0.293, 0.698, 1.812, 0.008, 0.009, gold)
            beam((k * 1.16, 0, 0.868), (k * 1.264, 0, 1.006), 0.674, 0.056, ruby)
            for j in range(6):
                scroll(k * (0.124 + 0.129 * j), -0.296, 0.75, 0.038, bronze, 0.005, k)
        box(0, 0, 0.85, 2.397, 0.71, 0.098, ruby)
        box(0, 0, 0.827, 2.401, 0.715, 0.009, gold)

    part("紫檀翘头案", desk, (0, 1.285, 1.345), bev=0.003)

    def vase():
        lathe(
            0,
            0,
            0,
            [
                (0, 0.08),
                (0.036, 0.082),
                (0.063, 0.075),
                (0.155, 0.143),
                (0.218, 0.134),
                (0.29, 0.061),
                (0.405, 0.048),
                (0.46, 0.082),
                (0.478, 0.081),
                (0.479, 0.061),
                (0.382, 0.034),
                (0.34, 0.008),
            ],
            green,
            42,
        )
        for z, R in [(0.029, 0.086), (0.218, 0.136), (0.303, 0.063), (0.448, 0.076), (0.475, 0.083)]:
            lathe(0, 0, z, [(0, R), (0.007, R)], gold, 36)
        for i in range(6):
            u = U(-0.335, 0.314)
            v = U(-0.187, 0.187)
            h = U(0.32, 0.86)
            pts = [
                (sin(t * 12 + i) * 0.029 + u * t, v * t, 0.354 + t * h)
                for t in [j / 8 for j in range(9)]
            ]
            path(pts, 0.006, chest, 5)
            for j in range(4, 9):
                x, y, z = pts[j]
                q = x + U(-0.127, 0.126)
                w = z + U(0.034, 0.12)
                tube((x, y, z), (q, y, w), 0.0035, chest, 4)
                petals(q, y, w, 0.03, 5, C([red2, moon]), 0.007)
                ball(q, y - 0.009, w, 0.006, 0.006, 0.006, honey)

    part("花觚  ·  折枝", vase, (0.773, 1.27, 2.247))

    def books():
        for j in range(3):
            box(0, 0.016 * j, 0.024 + 0.048 * j, 0.417, 0.29, 0.043, limestone)
            box(0.006, 0.016 * j, 0.045 + 0.048 * j, 0.434, 0.302, 0.009, blue)
            box(-0.208, 0.016 * j, 0.024 + 0.048 * j, 0.014, 0.303, 0.048, lapis)

    part("线装书", books, (-0.634, 1.255, 2.25), -0.11)

    def censer():
        lathe(
            0,
            0,
            0,
            [
                (0.053, 0.01),
                (0.061, 0.115),
                (0.111, 0.151),
                (0.17, 0.152),
                (0.193, 0.126),
                (0.196, 0.151),
                (0.217, 0.141),
                (0.23, 0.126),
                (0.266, 0.078),
                (0.27, 0.016),
            ],
            bronze,
            36,
        )
        for i in S:
            ring(i * 0.15, 0, 0.174, 0.043, 0.011, gold)
            for j in S:
                tube((i * 0.079, j * 0.081, 0.082), (i * 0.102, j * 0.1, 0), 0.018, bronze, 10, 0.011)
        ball(0, 0, 0.286, 0.032, 0.032, 0.039, gold)

    part("铜炉", censer, (0.054, 1.213, 2.249))


levels()
rails()
pillars()
screens()
brackets()
plaque()
ceiling()
roofbuild()
furnish()
stamp("woodwork")
print(
    "MODEL",
    len(root.all_objects),
    "objects",
    sum(len(o.data.polygons) for o in root.all_objects if o.type == "MESH"),
    "faces",
    flush=True,
)
del root
group("11  展台与照明")
plinth = material("展台 · 黛蓝", "303c44", 0.81)
box(0, 0, -0.076, 1000, 1000, 0.148, plinth)
floor = flush("无缝地台")
s.world = b.data.worlds.new("柔光天幕")
s.world.use_nodes = True
sky = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
sky.inputs[0].default_value = (0.43, 0.56, 0.74, 1)
sky.inputs[1].default_value = 0.48


def studio(name, loc, to, size, W, tint):
    a = b.data.lights.new(name, "AREA")
    a.energy = W
    a.shape = "DISK"
    a.size = size
    a.color = tint
    o = place(a, loc)
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


studio("案头柔光", (-0.45, 0.08, 3.623), (0.216, 1.227, 2.312), 1.62, 39, (1, 0.799, 0.548))
studio("主光 · 窗", (-7, -9, 15), (0, 0, 4), 7, 3410, (1, 0.793, 0.551))
studio("辅光 · 柔幕", (11, -5, 10), (1, 0, 4), 9, 1710, (0.638, 0.789, 1))
studio("轮廓 · 天光", (-2, 9, 15), (0, 0, 6), 6, 4200, (0.743, 0.869, 1))
studio("反光板", (1, -8, 3), (0, -2, 4.71), 5.6, 332, (1, 0.77, 0.62))
studio("檐下漫反射", (0, 0.5, 2.9), (0, 0, 5.25), 3.6, 136, (1, 0.695, 0.416))
group("12  摄影机")


def lens(name, xyz, aim, mm):
    cam = b.data.cameras.new(name)
    cam.lens = mm
    cam.clip_end = 650
    o = place(cam, xyz)
    o.rotation_euler = (Vector(aim) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
    return o


views = [
    lens("01  临水阁全貌", (15, -29, 14.6), (0, -0.73, 4.233), 57),
    lens("02  檐下彩画", (-4.49, -10.8, 4.46), (-0.84, -2.66, 4.241), 56),
    lens("03  垂脊走兽", (4.25, -9.76, 8.76), (4.84, -3.672, 6.64), 61),
    lens("04  隔扇与望柱", (6.61, -8.935, 3.81), (2.57, -2.657, 2.864), 64),
    lens("05  正立面", (0, -29.24, 5.13), (0, -0.45, 4.91), 62),
    lens("06  平棊与团莲", (0, -2.61, 1.741), (0, 0.12, 5.21), 20),
    lens("07  屋面与正吻", (6.13, -8.25, 12.16), (0.71, 0, 8.74), 66),
    lens("08  案头陈设", (-1.41, -3.258, 2.96), (0, 1.25, 2.374), 52),
]
s.camera = views[0]
s.frame_end = 1
s.render.filepath = "//临水阁.png"


def node_layout():
    for nt in [m.node_tree for m in b.data.materials if m.node_tree] + [s.world.node_tree]:
        pos = {}

        def walk(n, d):
            if pos.get(n, -1) >= d:
                return
            pos[n] = d
            for socket in n.inputs:
                for edge in socket.links:
                    walk(edge.from_node, d + 1)

        for n in nt.nodes:
            if n.type.startswith("OUTPUT"):
                walk(n, 0)
        y = {}
        for n, d in pos.items():
            n.location = (380 - 320 * d, y.get(d, 240))
            y[d] = n.location.y - 508
    for sc in b.data.screens:
        for area in sc.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_perspective = "CAMERA"
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.clip_end = 1000


node_layout()
for sc in b.data.screens:
    for area in sc.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.region_3d.view_camera_zoom = 14
            v.region_3d.view_location = (0, 0, 4.32)
            v.region_3d.view_distance = 20
            v.shading.show_cavity = True
            v.shading.cavity_type = "WORLD"
            v.shading.studiolight_rotate_z = 0.65
            v.overlay.show_overlays = True
            v.overlay.show_floor = False
            v.overlay.show_axis_x = False
            v.overlay.show_axis_y = False
            v.overlay.show_extras = False
            v.overlay.show_cursor = False
s.name = "01  临水阁  ·  完整单体"
# Independent assembly view, referencing the same collections.
expl = b.data.scenes.new("02  分层构造  ·  轴测")
expl.world = s.world
expl.render.engine = "CYCLES"
expl.cycles.samples = 12
expl.cycles.denoiser = "OPENIMAGEDENOISE"
expl.cycles.device = "CPU"
expl.cycles.use_denoising = True
expl.cycles.denoising_use_gpu = False
expl.cycles.diffuse_bounces = 1
expl.view_settings.view_transform = "AgX"
expl.view_settings.look = "AgX - Medium High Contrast"
expl.render.resolution_x = 1800
expl.render.resolution_y = 2360
expl.render.resolution_percentage = 100
expl.render.filepath = "//分层构造.png"
expl.frame_end = 1
expl.collection.children.link(b.data.collections["11  展台与照明"])
steps = {
    1: 0,
    2: 0,
    3: 2.001,
    4: 2.001,
    5: 4.05,
    6: 4.05,
    7: 6.98,
    8: 11.525,
    9: 11.525,
    10: 14.55,
    11: 2.001,
}
for c in b.data.collections["临水阁  ·  蓬岛瑶台"].children:
    o = b.data.objects.new(c.name, None)
    o.instance_type = "COLLECTION"
    o.instance_collection = c
    o.location.z = steps[int(c.name[:2])]
    expl.collection.objects.link(o)
for j in S:
    a = b.data.lights.new("轴测补光", "AREA")
    a.energy = 2306
    a.color = (1, 0.887, 0.775) if j < 0 else (0.67, 0.874, 1)
    a.shape = "DISK"
    a.size = 10
    o = b.data.objects.new(a.name, a)
    o.location = (j * 7, -7, 24)
    o.rotation_euler = (Vector((0, 0, 13)) - o.location).to_track_quat("-Z", "Y").to_euler()
    expl.collection.objects.link(o)
cam = b.data.cameras.new("轴测 · 分层")
o = b.data.objects.new(cam.name, cam)
cam.type = "ORTHO"
cam.ortho_scale = 29.3
o.location = (22, -42, 30)
o.rotation_euler = (Vector((0, 0, 11.63)) - o.location).to_track_quat("-Z", "Y").to_euler()
expl.collection.objects.link(o)
expl.camera = o
for scene in (s, expl):
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu = False

b.ops.wm.save_as_mainfile(
    filepath=os.path.abspath("Pavilion.blend"), compress=True, relative_remap=False
)
